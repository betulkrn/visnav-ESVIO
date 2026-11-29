#!/usr/bin/env bash
# Convert a TartanGround/TartanAir sequence to events with a given contrast
# threshold and pack it into a rosbag. Runs on the host, work runs in the container.
#
#   bash experiments/campaigns/convert_ct.sh <src_traj> <out_traj> <out_bag> <C> [options]
#
#   <src_traj>  container path, folder with frames/imu/pose
#               (e.g. /data/10-interim/tartanground/downtown-p2000)
#   <out_traj>  container path, output folder (frames/imu/pose are symlinks,
#               only events_*.h5 are real files)
#   <out_bag>   container path, output .bag
#   <C>         contrast threshold (cp = cn)
#
# Options:
#   --chunk N     frames_to_events chunk size (default 200). Low thresholds blow
#                 up events per chunk; reduce to fit the container's ~9.7 GB RAM
#                 (see CHUNK SIZE / RAM below).
#   --workdir D   host path for logs and stage markers (default
#                 $RUNS_ROOT/_scratch/convert-ct-<C>)
#   --retries N   retries per failed stage (default 3)
#   --skip-bag    write h5 only, no bag
#
# RESUMABILITY
#   * Each finished stage writes <workdir>/.done-<stage>; a rerun skips done stages.
#   * h5 generation uses frames_to_events.py --resume: an interruption redoes at
#     most one chunk. Chunks are independent, so a resumed run gives a file
#     identical to an uninterrupted one.
#   * The bag stage cannot resume (rosbag is streamed); a partial bag stays as
#     <out_bag>.part and is renamed only on success.
#   * Progress is appended line by line to <workdir>/STATUS.
#
# CHUNK SIZE / RAM
#   Events per chunk ~ (total events) * (chunk / frame count).
#   esim_py returns an N x 4 float64 array = 32 B/event, plus copies.
#   ~40 M events/chunk (~1.3 GB raw + copies) is safe.
set -uo pipefail

SRC="${1:?usage: convert_ct.sh <src_traj> <out_traj> <out_bag> <C> [options]}"
OUT_TRAJ="${2:?out_traj required}"
OUT_BAG="${3:?out_bag required}"
CT="${4:?C (contrast threshold) required}"
shift 4

CHUNK=200; RETRIES=3; SKIP_BAG=0
WORKDIR="${RUNS_ROOT:?RUNS_ROOT not set: host folder for run outputs}/_scratch/convert-ct-$CT"
while [ $# -gt 0 ]; do
  case "$1" in
    --chunk)   CHUNK="$2"; shift 2 ;;
    --workdir) WORKDIR="$2"; shift 2 ;;
    --retries) RETRIES="$2"; shift 2 ;;
    --skip-bag) SKIP_BAG=1; shift ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
done

CONTAINER=esvio
EPOCH=1735689600.0
mkdir -p "$WORKDIR"
STATUS="$WORKDIR/STATUS"

# WORKDIR is a host path; $RUNS_ROOT is mounted as /runs in the container.
# Map it so JSON summaries are written where the container can see them.
RUNS_HOST="${RUNS_ROOT:?RUNS_ROOT not set: host folder for run outputs}"
case "$WORKDIR" in
  "$RUNS_HOST"/*) WORKDIR_C="/runs/${WORKDIR#$RUNS_HOST/}" ;;
  *)              WORKDIR_C="" ;;   # outside RUNS_ROOT: no JSON summary
esac

say() { printf '%s  %s\n' "$(date -u '+%Y-%m-%dT%H:%M:%SZ')" "$*" | tee -a "$STATUS"; }

# Run one stage with a done-marker and retries.
stage() {
  local name="$1"; shift
  local mark="$WORKDIR/.done-$name"
  if [ -f "$mark" ]; then say "SKIP   $name (already done: $mark)"; return 0; fi
  local try=1
  while [ "$try" -le "$RETRIES" ]; do
    say "START  $name (attempt $try/$RETRIES)"
    if "$@" >>"$WORKDIR/$name.log" 2>&1; then
      date -u '+%Y-%m-%dT%H:%M:%SZ' > "$mark"
      say "DONE   $name"
      return 0
    fi
    say "FAIL   $name (attempt $try/$RETRIES) -- see $WORKDIR/$name.log"
    try=$((try + 1))
    sleep 20
  done
  say "GIVEUP $name -- failed in all $RETRIES attempts"
  return 1
}

dex() { docker exec "$CONTAINER" "$@"; }

prepare() {
  dex bash -c "
    set -e
    mkdir -p '$OUT_TRAJ'
    for n in image_lcam_front image_rcam_front imu pose_lcam_front.txt; do
      [ -e '$OUT_TRAJ'/\$n ] || ln -s '$SRC'/\$n '$OUT_TRAJ'/\$n
    done
    ls -la '$OUT_TRAJ'
  "
}

events() {                       # $1 = lcam | rcam
  local cam="$1"
  local jsonarg=()
  [ -n "$WORKDIR_C" ] && jsonarg=(--json-out "$WORKDIR_C/gen_${cam}_ct${CT}.json")
  dex python3 /ws/tools/esim/frames_to_events.py \
      "$SRC/image_${cam}_front" "$SRC/imu/cam_time.npy" \
      "$OUT_TRAJ/events_${cam}_front.h5" \
      --cp "$CT" --cn "$CT" --chunk "$CHUNK" --resume ${jsonarg[@]+"${jsonarg[@]}"}
}

makebag() {
  # Source both setup files: /opt/ros/noetic -> rospy/rosbag,
  # /catkin_ws_dvs/devel -> dvs_msgs. Missing either fails at the first import.
  dex bash -c "
    set -e
    source /opt/ros/noetic/setup.bash
    source /catkin_ws_dvs/devel/setup.bash
    rm -f '$OUT_BAG.part'
    python3 /ws/tools/tartanair/tartanair_to_bag.py '$OUT_TRAJ' '$OUT_BAG.part' $EPOCH
    mv '$OUT_BAG.part' '$OUT_BAG'
    ls -la '$OUT_BAG'
  "
}

checkbag() {
  dex bash -c "source /opt/ros/noetic/setup.bash && python3 /ws/scripts/check_bag.py '$OUT_BAG'"
}

say "=== convert_ct.sh  C=$CT  chunk=$CHUNK ==="
say "src=$SRC  out_traj=$OUT_TRAJ  out_bag=$OUT_BAG"
say "workdir=$WORKDIR"

stage prepare     prepare      || exit 1
stage events-lcam events lcam  || exit 1
stage events-rcam events rcam  || exit 1
if [ "$SKIP_BAG" -eq 0 ]; then
  stage bag       makebag      || exit 1
  stage checkbag  checkbag     || exit 1
fi
say "=== ALL DONE  C=$CT ==="
