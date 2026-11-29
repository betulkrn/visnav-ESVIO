#!/bin/bash
# Run one predefined experiment end to end inside the container:
# ESVIO (headless) -> health check -> evaluation (TUM conversion + evo).
#
#   bash /ws/scripts/run-experiment.sh <name> [rate] [EXP-ID]
#
#   name: mvsec-f1 | mvsec-f2 | tartanair | tartanground (C = 1.03) | tartanground-ct050 (C = 0.50)
#
# Inputs under /data (DATA_ROOT layout, see data/datasets.md); output in /runs/<EXP-ID>/.
# EXP-ID may contain one sub-folder level (EXP-.../r1), as used by
# experiments/campaigns/matched-runs.sh.
set -euo pipefail

NAME="${1:?usage: run-experiment.sh <mvsec-f1|mvsec-f2|tartanair|tartanground|tartanground-ct050> [rate] [EXP-ID]}"
RATE="${2:-0.3}"
EXP="${3:-EXP-$(date -u +%Y%m%d-%H%M%S)-$NAME}"

EPOCH=1735689600        # epoch offset written by tools/tartanair/tartanair_to_bag.py
case "$NAME" in
  mvsec-f1|mvsec-f2)
    n="${NAME#mvsec-f}"
    BAG="/data/30-external/mvsec/indoor_flying${n}_data.bag"
    LAUNCH=/ws/launch/esvio_mvsec_headless.launch
    GT=(--gt-bag "/data/30-external/mvsec/indoor_flying${n}_gt.bag") ;;
  tartanair)
    BAG=/data/20-processed/tartanair/gothicisland-p007.bag
    LAUNCH=/ws/launch/esvio_tartanair_headless.launch
    D=/data/10-interim/tartanair/gothicisland-p007
    GT=(--gt-pose "$D/pose_lcam_front.txt" --gt-times "$D/imu/cam_time.npy" --epoch "$EPOCH") ;;
  tartanground|tartanground-ct050)
    BAG=/data/20-processed/tartanground/downtown-p2000.bag
    [ "$NAME" = tartanground-ct050 ] && BAG=/data/20-processed/tartanground/downtown-p2000-ct050.bag
    LAUNCH=/ws/launch/esvio_tartanground_headless.launch
    D=/data/10-interim/tartanground/downtown-p2000
    GT=(--gt-pose "$D/pose_lcam_front.txt" --gt-times "$D/imu/cam_time.npy" --epoch "$EPOCH") ;;
  *) echo "unknown experiment: $NAME" >&2; exit 2 ;;
esac

[ -f "$BAG" ] || { echo "ERROR: missing input $BAG (see README, Datasets)" >&2; exit 2; }

bash /ws/scripts/run_esvio.sh "$BAG" "$RATE" "$LAUNCH" "$EXP"
printf '%s\n' "${GT[@]}" > "/runs/$EXP/gt-source.txt"
bash /ws/scripts/health_check.sh "/runs/$EXP" > "/runs/$EXP/health.txt" 2>&1 || true
bash /ws/scripts/eval-run.sh "/runs/$EXP"
