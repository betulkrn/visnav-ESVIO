#!/usr/bin/env bash
# Repeat the contrast-threshold experiment from this package (host side).
# Arms are interleaved (arm1/r1, arm2/r1, arm1/r2, ...) so that machine drift
# over the window is spread over all arms instead of being folded into the
# difference between them. Every repeat is a fresh `docker run --rm`.
#
#   DATA_ROOT=... bash experiments/campaigns/matched-runs.sh <campaign> [N]
#   (or: make campaign CAMPAIGN=<campaign> N=<n> DATA_ROOT=...)
#
# Campaigns (arm = manifest key in config/runs.yaml; image):
#   threshold            tg-esvio-ct050-r03  (C = 0.50, IMAGE)
#                        tg-esvio-r03d       (C = 1.03, IMAGE)            default N = 5
#
# Environment:
#   DATA_ROOT     dataset root (required; README, Datasets)
#   RUNS_ROOT     run outputs (default: <package>/runs)
#   RATE          bag playback rate (default 0.3, as in all reported runs)
#   IMAGE         image (default esvio-wp1:latest)
#   PLATFORM      docker platform (default linux/amd64)
#
# Output: $RUNS_ROOT/EXP-<date>-<key>/r<i>/ with meta.json (image ID, config
# used), health.txt, eval/ (evo) and manifest-entry.yaml, so that
# scripts/results_table.py lists them next to the historical runs.
# Inputs: C = 1.03 bag  20-processed/tartanground/downtown-p2000.bag
#         C = 0.50 bag  20-processed/tartanground/downtown-p2000-ct050.bag
#         (README, "Threshold experiment", builds the C = 0.50 bag.)
set -uo pipefail

WS="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
CAMPAIGN="${1:?usage: matched-runs.sh threshold [N]}"
DATA_ROOT="${DATA_ROOT:?DATA_ROOT not set (README, Datasets)}"
RUNS_ROOT="${RUNS_ROOT:-$WS/runs}"
RATE="${RATE:-0.3}"
IMAGE="${IMAGE:-esvio-wp1:latest}"
PLATFORM="${PLATFORM:-linux/amd64}"

# arm = "key|experiment name (scripts/run-experiment.sh)|image|C label|dataset"
case "$CAMPAIGN" in
  threshold)
    N="${2:-5}"
    ARMS=("tg-esvio-ct050-r03|tartanground-ct050|$IMAGE|0.50|tartanground"
          "tg-esvio-r03d|tartanground|$IMAGE|1.03|tartanground") ;;
  *) echo "unknown campaign: $CAMPAIGN (available: threshold)" >&2; exit 2 ;;
esac

# --- preflight: images and inputs ---------------------------------------------
# (no associative arrays: macOS ships bash 3.2)
# `docker images -q` first: `docker image inspect <short tag>` was seen to fail intermittently
# on Docker Desktop 29 (containerd image store).
image_id() { { docker images -q --no-trunc "$1"; docker image inspect -f '{{.Id}}' "$1"; } 2>/dev/null | grep -m1 . ; }
for arm in "${ARMS[@]}"; do
  IFS='|' read -r _ _ img _ _ <<<"$arm"
  image_id "$img" >/dev/null || {
    echo "ERROR: image $img not found: make load (or make build)" >&2
    exit 2; }
done
need=("$DATA_ROOT/20-processed/tartanground/downtown-p2000.bag"
      "$DATA_ROOT/20-processed/tartanground/downtown-p2000-ct050.bag"
      "$DATA_ROOT/10-interim/tartanground/downtown-p2000/pose_lcam_front.txt")
for f in "${need[@]}"; do
  [ -f "$f" ] || { echo "ERROR: missing input $f (README, Datasets / Threshold experiment)" >&2; exit 2; }
done
mkdir -p "$DATA_ROOT/10-interim" "$DATA_ROOT/20-processed" "$RUNS_ROOT"

DATE="$(date -u +%Y-%m-%d)"
LOG="$RUNS_ROOT/matched-runs-$DATE-$CAMPAIGN.log"
say() { printf '%s  %s\n' "$(date -u +%FT%TZ)" "$*" | tee -a "$LOG"; }

say "=== $CAMPAIGN  N=$N  rate=$RATE  arms=${#ARMS[@]}  runs -> $RUNS_ROOT"
for arm in "${ARMS[@]}"; do
  IFS='|' read -r key name img ct _ <<<"$arm"
  id="$(image_id "$img")"
  say "    arm $key: $name on $img (${id:0:19})"
done

FAIL=""
for i in $(seq 1 "$N"); do
  for arm in "${ARMS[@]}"; do
    IFS='|' read -r key name img ct dataset <<<"$arm"
    EXP="EXP-$DATE-$key/r$i"
    if [ -e "$RUNS_ROOT/$EXP" ]; then say "SKIP  $EXP (exists; runs are never overwritten)"; continue; fi
    say "START $EXP"
    id="$(image_id "$img")"
    created="$(docker image inspect -f '{{.Created}}' "$id" 2>/dev/null || true)"
    docker run --rm -i --platform "$PLATFORM" \
      -e ESVIO_IMAGE="$id" -e ESVIO_IMAGE_TAG="$img" -e ESVIO_IMAGE_CREATED="$created" \
      -v "$WS":/ws:ro \
      -v "$DATA_ROOT":/data:ro \
      -v "$DATA_ROOT/10-interim":/data/10-interim \
      -v "$DATA_ROOT/20-processed":/data/20-processed \
      -v "$RUNS_ROOT":/runs \
      "$img" bash /ws/scripts/run-experiment.sh "$name" "$RATE" "$EXP" >>"$LOG" 2>&1
    rc=$?
    if [ -d "$RUNS_ROOT/$EXP" ]; then
      { echo "key: $key"
        echo "dataset: $dataset"
        [ -n "$ct" ] && echo "events_ct: $ct"
        echo "rate: $RATE"
        echo "runner: headless"
        echo "campaign: $CAMPAIGN"
        echo "image_tag: $img"
        echo "image_id: $id"; } > "$RUNS_ROOT/$EXP/manifest-entry.yaml"
    fi
    if [ "$rc" -eq 0 ]; then
      say "DONE  $EXP  $(grep -m1 'ATE SE3 RMSE' "$RUNS_ROOT/$EXP/eval/summary.txt" 2>/dev/null | sed 's/^ *//' || true)"
    else
      say "FAIL  $EXP (exit $rc) -- see $LOG"; FAIL="$FAIL $EXP"
    fi
  done
done

say "--- summary (ATE SE3 RMSE, % of GT path) ---"
for arm in "${ARMS[@]}"; do
  IFS='|' read -r key _ _ _ _ <<<"$arm"
  for d in "$RUNS_ROOT/EXP-$DATE-$key"/r*; do
    [ -d "$d" ] || continue
    say "    ${d#$RUNS_ROOT/}  $(grep -h 'ATE SE3 RMSE' "$d/eval/summary.txt" 2>/dev/null | sed 's/^ *ATE SE3 RMSE *: *//' || echo 'no evaluation')"
  done
done
if [ -n "$FAIL" ]; then say "FAILED:$FAIL"; exit 1; fi
say "=== $CAMPAIGN finished"
