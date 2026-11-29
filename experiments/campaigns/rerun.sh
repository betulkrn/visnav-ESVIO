#!/usr/bin/env bash
# Run one manifest entry end to end (host side).
# HISTORICAL driver of the original git workspace; needs .git for commit provenance.
# From the delivery package use experiments/campaigns/matched-runs.sh (make campaign ...).
#
#   bash experiments/campaigns/rerun.sh <key> [options]
#
# Options:
#   --repeat N      override manifest `repeats`
#   --only N        run only repeat N (folder naming unchanged: EXP-.../rN when
#                   repeats>1). To interleave two arms: --only 1 for each arm,
#                   then --only 2, ... Block-wise runs fold machine drift into the
#                   arm difference (MVSEC: same config drifted 11% over 4 h).
#   --allow-dirty   run despite uncommitted changes under
#                   scripts/launch/config/src/docker (uncommitted.patch is saved)
#   --no-check-bag  skip the topic-name check before the run
#   --no-eval       skip evo evaluation (run only)
#   --dry-run       print the plan, run nothing
#
# Manifest `runner` field: headless (default) -> run_esvio.sh
#                          rviz               -> start_gui.sh + run_esvio_rviz.sh
#
# Pipeline: manifest -> git check -> check_bag -> run_esvio.sh -> health_check
#           -> to_tum.py (container) -> eval_run.sh (host, evo)
#
# Written to each run folder:
#   meta.json config/ esvio_result*  (run_esvio.sh)
#   manifest-entry.yaml commit.txt [uncommitted.patch] rerun.log health.txt
#   eval/{gt.tum,est.tum,evo.txt,*.zip,*.pdf}
set -euo pipefail

WS="${ESVIO_WS:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)}"
RUNS_HOST="${RUNS_ROOT:?RUNS_ROOT not set: host folder for run outputs}"
MANIFEST="$WS/config/runs.yaml"

KEY=""; REPEAT=""; ONLY=""; ALLOW_DIRTY=0; CHECK_BAG=1; DO_EVAL=1; DRY=0
while [ $# -gt 0 ]; do
  case "$1" in
    --repeat) REPEAT="$2"; shift 2 ;;
    --only) ONLY="$2"; shift 2 ;;
    --allow-dirty) ALLOW_DIRTY=1; shift ;;
    --no-check-bag) CHECK_BAG=0; shift ;;
    --no-eval) DO_EVAL=0; shift ;;
    --dry-run) DRY=1; shift ;;
    -*) echo "unknown option: $1" >&2; exit 2 ;;
    *) KEY="$1"; shift ;;
  esac
done
[ -n "$KEY" ] || { echo "usage: rerun.sh <key> [--repeat N] [--allow-dirty] [--dry-run]" >&2; exit 2; }

# --- manifest ------------------------------------------------------------
MANIFEST_VARS="$(python3 - "$MANIFEST" "$KEY" <<'PY'
import sys, yaml, shlex
man, key = sys.argv[1], sys.argv[2]
d = yaml.safe_load(open(man))
r = next((x for x in d["runs"] if x["key"] == key), None)
if r is None:
    sys.stderr.write("not in manifest: %s\navailable: %s\n" % (key, ", ".join(x["key"] for x in d["runs"])))
    sys.exit(1)
dflt = d.get("defaults", {})
out = {
  "M_CONTAINER": r.get("container", dflt.get("container", "esvio")),
  "M_EPOCH":     str(r.get("epoch", dflt.get("epoch", 1735689600.0))),
  "M_GROUP":     r["group"], "M_DATASET": r["dataset"],
  "M_BAG":       r["bag"], "M_RATE": str(r["rate"]), "M_LAUNCH": r["launch"],
  "M_REPEATS":   str(r.get("repeats", 1)),
  "M_GT_BAG":    r.get("gt_bag") or "", "M_GT_POSE": r.get("gt_pose") or "",
  "M_GT_TIMES":  r.get("gt_times") or "",
  "M_PREVIOUS":  r.get("previous") or "",
  "M_RUNNER":    r.get("runner", "headless"),
}
for k, v in out.items():
    print("%s=%s" % (k, shlex.quote(str(v))))
print("M_ENTRY=%s" % shlex.quote(yaml.safe_dump(r, allow_unicode=True, sort_keys=False)))
PY
)" || exit 1
eval "$MANIFEST_VARS"
REPEATS="${REPEAT:-$M_REPEATS}"

# --- git state -----------------------------------------------------------
# Only changes in paths that can affect the result block the run. Changes
# elsewhere (docs/, tools/, README, ...) are only recorded in commit.txt.
RUN_PATHS="scripts launch config src docker"
if git -C "$WS" rev-parse --git-dir >/dev/null 2>&1; then
  DIRTY_ALL="$(git -C "$WS" status --porcelain || true)"
  DIRTY="$(git -C "$WS" status --porcelain -- $RUN_PATHS || true)"
  COMMIT="$(git -C "$WS" rev-parse HEAD)"
else
  DIRTY_ALL=""; DIRTY=""; COMMIT="no-git"
fi
# rerun.sh is the historical driver of the original workspace: it needs the persistent
# container named in the manifest (default "esvio", docker/run.sh) and a git checkout for
# commit.txt provenance. Without them it stops; --dry-run still prints the plan.
if [ "$DRY" -eq 0 ] && { [ "$COMMIT" = "no-git" ] || ! docker inspect "$M_CONTAINER" >/dev/null 2>&1; }; then
  echo "ERROR: rerun.sh is the historical campaign driver; it needs a git checkout and the persistent"
  echo "       container '$M_CONTAINER' of the original workspace. From this package, repeat runs with"
  echo "         make campaign CAMPAIGN=threshold DATA_ROOT=..."
  echo "       (experiments/campaigns/matched-runs.sh; README, Threshold experiment)."
  exit 2
fi
# The binary comes from the image; git hash alone does not identify it.
# Image ID tells which image a run used.
IMAGE_ID="$(docker inspect -f '{{.Image}}' "$M_CONTAINER" 2>/dev/null || true)"
IMAGE_CREATED="$(docker image inspect -f '{{.Created}}' "$IMAGE_ID" 2>/dev/null || true)"
DIRTY_OTHER="$(printf '%s\n' "$DIRTY_ALL" | grep -v -F -x -f <(printf '%s\n' "$DIRTY") 2>/dev/null || true)"

# Take the patch at start so it matches commit.txt (edits made while the run
# is in progress must not leak into uncommitted.patch).
PATCH_AT_START="$(mktemp)"
trap 'rm -f "$PATCH_AT_START"; bash "$WS/scripts/run_lock.sh" release >/dev/null 2>&1' EXIT
git -C "$WS" diff HEAD > "$PATCH_AT_START" 2>/dev/null || true

if [ -n "$DIRTY" ] && [ "$ALLOW_DIRTY" -eq 0 ]; then
  echo "ERROR: uncommitted changes in paths that affect the run"
  echo "      ($RUN_PATHS -- code run differs from $COMMIT):"
  echo "$DIRTY" | sed 's/^/      /'
  echo "      Commit first, or pass --allow-dirty deliberately."
  exit 5
fi
if [ -n "$(printf '%s' "$DIRTY_OTHER" | tr -d '[:space:]')" ]; then
  echo "    NOTE: changes in paths that do not affect the run (recorded, not blocking):"
  printf '%s\n' "$DIRTY_OTHER" | sed '/^[[:space:]]*$/d; s/^/         /'
fi

# --- Machine-wide single-run lock -----------------------------------------
# Overlapping runs: (a) kill_stale_ros.sh kills the other live run, (b) CPU/disk
# contention biases the measurement. check_live_run.sh checks processes; the
# lock covers intent, incl. gaps between processes (eval, bag check, repeats).
# --dry-run takes no lock (runs nothing).
if [ "$DRY" -eq 0 ]; then
  bash "$WS/scripts/run_lock.sh" acquire "$KEY" | sed 's/^/    /' || exit 6
fi

DATE="$(date +%Y-%m-%d)"
FAILED=""
echo "=== $KEY  ($M_GROUP / $M_DATASET / $M_RUNNER)  x$REPEATS  commit ${COMMIT:0:7}$([ -n "$DIRTY" ] && echo ' +DIRTY')"
echo "    bag:    $M_BAG   rate: $M_RATE"
echo "    launch: $M_LAUNCH"

if [ "$DRY" -eq 1 ]; then
  for i in $(seq 1 "$REPEATS"); do
    if [ -n "$ONLY" ] && [ "$i" != "$ONLY" ]; then continue; fi
    exp="EXP-$DATE-$KEY"; [ "$REPEATS" -gt 1 ] && exp="$exp/r$i"
    echo "    [dry-run] -> /runs/$exp"
  done
  exit 0
fi

docker start "$M_CONTAINER" >/dev/null 2>&1 || true

# RViz runner: virtual display + VNC must be up, otherwise rviz starts but
# draws nothing. start_gui.sh is a no-op if already running.
case "$M_RUNNER" in
  rviz)
    RUNNER_SCRIPT=/ws/scripts/run_esvio_rviz.sh
    echo "--- preparing GUI (Xvfb + VNC)"
    docker exec "$M_CONTAINER" bash /ws/scripts/start_gui.sh 2>&1 | tail -3 | sed 's/^/    /'
    ;;
  headless|"")
    RUNNER_SCRIPT=/ws/scripts/run_esvio.sh
    ;;
  *)
    echo "ERROR: unknown runner '$M_RUNNER' (headless|rviz)" >&2; exit 2
    ;;
esac

if [ "$CHECK_BAG" -eq 1 ]; then
  echo "--- topic name check (check_bag.py)"
  docker exec "$M_CONTAINER" bash -c \
    "source /opt/ros/noetic/setup.bash && python3 /ws/scripts/check_bag.py '$M_BAG'" | sed 's/^/    /'
fi

for i in $(seq 1 "$REPEATS"); do
  if [ -n "$ONLY" ] && [ "$i" != "$ONLY" ]; then continue; fi
  EXP="EXP-$DATE-$KEY"; [ "$REPEATS" -gt 1 ] && EXP="$EXP/r$i"
  HOSTDIR="$RUNS_HOST/$EXP"
  echo
  echo "--- [$i/$REPEATS] $EXP"
  if [ -e "$HOSTDIR" ]; then echo "    SKIPPED: $HOSTDIR exists (existing experiment is not overwritten)"; continue; fi

  # Do not create the run folder here: run_esvio.sh refuses an existing folder.
  # It creates the folder; meta files are written into it after the run.
  LOG="$(mktemp)"
  set +e
  {
    echo "\$ $RUNNER_SCRIPT $M_BAG $M_RATE $M_LAUNCH $EXP"
    docker exec "$M_CONTAINER" bash -c \
      "ESVIO_COMMIT='$COMMIT' ESVIO_IMAGE='$IMAGE_ID' ESVIO_IMAGE_CREATED='$IMAGE_CREATED' bash $RUNNER_SCRIPT '$M_BAG' '$M_RATE' '$M_LAUNCH' '$EXP'"
  } 2>&1 | tee "$LOG"
  RC=${PIPESTATUS[0]}
  set -e

  if [ ! -d "$HOSTDIR" ]; then
    echo "    ERROR: run_esvio.sh exit code $RC and $HOSTDIR not created -- skipping run."
    tail -5 "$LOG" | sed 's/^/      /'
    rm -f "$LOG"; FAILED="$FAILED $EXP"; continue
  fi
  cp "$LOG" "$HOSTDIR/rerun.log"; rm -f "$LOG"
  [ "$RC" -ne 0 ] && echo "    WARNING: run_esvio.sh exit code $RC -- output may be incomplete"

  printf '%s' "$M_ENTRY" > "$HOSTDIR/manifest-entry.yaml"
  { echo "commit:       $COMMIT"
    echo "dirty_run:    $([ -n "$DIRTY" ] && echo yes || echo no)   # $RUN_PATHS"
    echo "dirty_other:  $([ -n "$(printf '%s' "$DIRTY_OTHER" | tr -d '[:space:]')" ] && echo yes || echo no)"
    echo "date:         $(date -u +%Y-%m-%dT%H:%M:%SZ)"
    echo "--- git status --porcelain (whole repo) ---"; echo "$DIRTY_ALL"; } \
    > "$HOSTDIR/commit.txt"
  [ -s "$PATCH_AT_START" ] && cp "$PATCH_AT_START" "$HOSTDIR/uncommitted.patch" || true

  docker exec "$M_CONTAINER" bash /ws/scripts/health_check.sh "/runs/$EXP" \
    > "$HOSTDIR/health.txt" 2>&1 || true
  echo "    health.txt written"

  # --- Convert to TUM (in container: needs rosbag + numpy) ----------------
  EVDIR="/runs/$EXP/eval"
  docker exec "$M_CONTAINER" bash -c "source /opt/ros/noetic/setup.bash && \
    python3 /ws/experiments/campaigns/to_tum.py --est '/runs/$EXP/esvio_result_no_loop.csv' --out '$EVDIR/est.tum'" \
    2>&1 | tee -a "$HOSTDIR/rerun.log"
  if [ -n "$M_GT_BAG" ]; then
    docker exec "$M_CONTAINER" bash -c "source /opt/ros/noetic/setup.bash && \
      python3 /ws/experiments/campaigns/to_tum.py --gt-bag '$M_GT_BAG' --out '$EVDIR/gt.tum'" \
      2>&1 | tee -a "$HOSTDIR/rerun.log"
  else
    docker exec "$M_CONTAINER" bash -c "source /opt/ros/noetic/setup.bash && \
      python3 /ws/experiments/campaigns/to_tum.py --gt-pose '$M_GT_POSE' --gt-times '$M_GT_TIMES' \
      --epoch '$M_EPOCH' --out '$EVDIR/gt.tum'" 2>&1 | tee -a "$HOSTDIR/rerun.log"
  fi

  if [ "$DO_EVAL" -eq 1 ]; then
    bash "$WS/experiments/campaigns/eval_run.sh" "$EXP" "$RUNS_HOST" 2>&1 | tee -a "$HOSTDIR/rerun.log" || \
      echo "    WARNING: evo evaluation failed -- see eval/evo.txt"
  fi
  echo "    done: $HOSTDIR"
done

if [ -n "$FAILED" ]; then echo; echo ">>> INCOMPLETE run(s):$FAILED"; exit 1; fi
