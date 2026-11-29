#!/bin/bash
# Run ESVIO headless, record outputs, plot the trajectory.
#
# Usage (inside the container):
#   bash /ws/scripts/run_esvio.sh <bag> [rate] [launch] [EXP-ID]
# Example:
#   bash /ws/scripts/run_esvio.sh /data/30-external/mvsec/indoor_flying1_data.bag \
#        0.5 /ws/launch/esvio_mvsec_headless.launch EXP-0007-mvsec-flying1
#
# Container layout (see docker/run.sh):
#   /ws    -> package root (code, writable)
#   /data  -> DATA_ROOT  (data, read-only)
#   /runs  -> RUNS_ROOT  (run outputs, writable)
#
# Convention: one experiment = one EXP-ID = one run folder + one git commit.
# Without an EXP-ID a temporary name is generated and a warning is printed.
set -e
source /opt/ros/noetic/setup.bash
source /catkin_ws_dvs/devel/setup.bash

WS=/ws
INPUT_BAG="$1"
RATE="${2:-1.0}"                                          # lower (0.5 / 0.3) if emulation lags
LAUNCH="${3:-$WS/launch/esvio_headless.launch}"
EXP="${4:-}"

if [ ! -f "$INPUT_BAG" ]; then echo "Bag not found: $INPUT_BAG"; exit 1; fi
if [ ! -f "$LAUNCH" ]; then echo "Launch file not found: $LAUNCH"; exit 1; fi

# --- Another live run? (checked BEFORE cleanup) ------------------------------
# kill_stale_ros.sh treats every ROS process as stale and kills it, including a
# live run started from another shell on the same container.
if ! bash "$WS/scripts/check_live_run.sh" --quiet; then
  echo "ERROR: another live ESVIO run is active -- this run was NOT started."
  bash "$WS/scripts/check_live_run.sh" | sed 's/^/      /'
  echo "      Continuing would let the stale-process cleanup below KILL that run."
  echo "      Wait for it to finish. To proceed anyway: ESVIO_FORCE=1 (NOT recommended)."
  if [ "${ESVIO_FORCE:-0}" != "1" ]; then exit 4; fi
  echo "      ESVIO_FORCE=1 set, continuing."
fi


if [ -z "$EXP" ]; then
  slug=$(basename "$INPUT_BAG" .bag | tr '_' '-' | tr -cd 'a-zA-Z0-9-')
  EXP="EXP-$(date +%Y%m%d-%H%M%S)-$slug"
  echo "WARNING: no EXP-ID given. Using temporary name: $EXP"
  echo "         By convention, use the same name as the experiment note."
fi

OUT="/runs/$EXP"
RESULT_BAG="$OUT/esvio_result.bag"
if [ -e "$OUT" ]; then echo "ERROR: $OUT already exists -- do not overwrite an existing run."; exit 1; fi
mkdir -p "$OUT"
echo "Experiment: $EXP  ->  $OUT"

# --- Redirect ESVIO output_path into this run -------------------------------
# The config DIRECTORY is copied into the run, the COPY is patched and passed to roslaunch:
#   * repo config (e.g. /ws/config/...) is never modified -> git stays clean
#   * the exact config used is stored with the run -> provenance
# Two launch forms are supported:
#   a) absolute    : default = "/ws/config/esvio_tartanground/esvio.yaml"
#   b) ESVIO-local : default = "$(find feature_tracker)/../config/esvio_mvsec_flying/esvio.yaml"
CFG_RAW=$(grep -m1 -oE 'default *= *"[^"]*\.yaml"' "$LAUNCH" | sed -E 's/.*"(.*)"/\1/' || true)
case "$CFG_RAW" in
  /*) CFG_SRC="$CFG_RAW" ;;
  *)  CFG_SRC="/catkin_ws_dvs/src/ESVIO/$(printf '%s' "$CFG_RAW" | grep -oE 'config/.*' || true)" ;;
esac

LAUNCH_ARGS=""
CFG_USED=""
CFG_MODE="unresolved"
if [ -n "$CFG_RAW" ] && [ -f "$CFG_SRC" ]; then
  mkdir -p "$OUT/config"
  cp "$(dirname "$CFG_SRC")"/*.yaml "$OUT/config/"     # esvio.yaml + cam*/event* calibrations
  CFG_USED="$OUT/config/$(basename "$CFG_SRC")"
  sed -i "s|^output_path:.*|output_path: \"$OUT\"|" "$CFG_USED"
  if grep -q 'name="config_path"' "$LAUNCH" && grep -q 'name="esvio_path"' "$LAUNCH"; then
    LAUNCH_ARGS="config_path:=$CFG_USED esvio_path:=$OUT/config/"
    CFG_MODE="copy"
    echo "      config: $CFG_SRC -> copy $CFG_USED (output_path=$OUT)"
  else
    sed -i "s|^output_path:.*|output_path: \"$OUT\"|" "$CFG_SRC"
    CFG_USED="$CFG_SRC"
    CFG_MODE="patched-in-place"
    echo "      config: $CFG_SRC patched in place (launch has no config_path/esvio_path arg)"
  fi
else
  echo "WARNING: could not resolve config from launch (CFG_RAW='$CFG_RAW'); output_path NOT changed."
  echo "         ESVIO writes to the config's output_path -- the EXP folder may have no CSV."
fi

# --- Measurement condition: nominal duration and machine load ---------------
# Wall-clock duration is recorded so it can be compared with the nominal
# duration (bag duration / rate + 2 s for `rosbag play -d 2`). A slowed-down
# run is not under the same measurement condition as nominal-speed repeats.
# git_hash is captured at run START (reading it at the end races with concurrent
# commits). rerun.sh passes ESVIO_COMMIT read on the host; direct calls fall back
# to git here.
COMMIT_AT_START="${ESVIO_COMMIT:-$(git -C /ws rev-parse HEAD 2>/dev/null || true)}"
# The binary comes from the image, so the image ID identifies the code that ran.
# A container cannot read its own image ID; the caller passes it (Makefile,
# experiments/campaigns/matched-runs.sh, docker/run.sh, rerun.sh).
if [ -z "${ESVIO_IMAGE:-}" ]; then
  echo "WARNING: ESVIO_IMAGE not set -- meta.json will have no image ID."
  echo "         Start runs through make (make mvsec-f1, make shell, ...) or pass"
  echo "         -e ESVIO_IMAGE=\$(docker image inspect -f '{{.Id}}' <image>)."
fi
BAG_DUR=$(rosbag info -y -k duration "$INPUT_BAG" 2>/dev/null || true)
LOAD_START=$(cut -d' ' -f1-3 /proc/loadavg 2>/dev/null || true)

# --- Pre-cleanup: stale ROS processes ----------------------------------------
echo "[0/5] checking for stale ROS processes..."
bash "$WS/scripts/kill_stale_ros.sh" | sed 's/^/      /'

echo "[1/5] starting ESVIO headless ($LAUNCH)..."
roslaunch -p 11311 "$LAUNCH" $LAUNCH_ARGS > "$OUT/launch.log" 2>&1 &
LAUNCH_PID=$!

echo "[2/5] waiting for estimator..."
for i in $(seq 1 30); do
  sleep 1
  if rostopic list 2>/dev/null | grep -qiE "odometry"; then break; fi
done
rostopic list 2>/dev/null > "$OUT/topics.txt" || true

# record output topics only, never raw sensor streams
REC=$(grep -iE "odometry|/path$|/path_|base_path|pose_graph_path|keyframe_pose|camera_pose|gt_pose|esvio_pose|imu_propagate" "$OUT/topics.txt" | sort -u | tr '\n' ' ')
echo "      recording: ${REC:-<none yet>}"

echo "[3/5] recording outputs -> $RESULT_BAG"
rosbag record -O "$RESULT_BAG" $REC __name:=esvio_rec > "$OUT/record.log" 2>&1 &

echo "[4/5] playing bag (rate $RATE) ..."
T_PLAY0=$(date +%s)
rosbag play -d 2 -r "$RATE" "$INPUT_BAG"
T_PLAY1=$(date +%s)
LOAD_END=$(cut -d' ' -f1-3 /proc/loadavg 2>/dev/null || true)

echo "      playback done; flushing..."
sleep 3
rosnode kill /esvio_rec 2>/dev/null || true
sleep 2
kill $LAUNCH_PID 2>/dev/null || true
pkill -f stereo_esvio_estimator 2>/dev/null || true
pkill -f roslaunch 2>/dev/null || true
sleep 1

echo "[5/5] plotting trajectory..."
python3 "$WS/scripts/plot_csv.py" "$OUT" "$OUT/trajectory.png" "$(basename "$INPUT_BAG" .bag)" \
  || python3 "$WS/scripts/plot_traj.py" "$RESULT_BAG" "$OUT/trajectory.png" || true

# --- meta.json: git hash + config + environment + data, per run ---------------
python3 - "$OUT" "$EXP" "$INPUT_BAG" "$LAUNCH" "$RATE" \
         "$((T_PLAY1 - T_PLAY0))" "${BAG_DUR:-}" "${LOAD_START:-}" "${LOAD_END:-}" \
         "${COMMIT_AT_START:-}" "${CFG_SRC:-}" "${CFG_USED:-}" "$CFG_MODE" <<'PY'
import sys, os, json, subprocess, csv, hashlib
out, exp, bag, launch, rate = sys.argv[1:6]
dur_s, bag_dur, load_start, load_end = sys.argv[6:10]
commit_at_start, cfg_src, cfg_used, cfg_mode = (sys.argv[10:14] + [""] * 4)[:4]
def sha256(p):
    if not p or not os.path.isfile(p): return None
    return hashlib.sha256(open(p, "rb").read()).hexdigest()
def sh(c):
    try: return subprocess.check_output(c, shell=True, stderr=subprocess.DEVNULL).decode().strip()
    except Exception: return None
poses = None
csvf = os.path.join(out, "esvio_result_no_loop.csv")
if os.path.exists(csvf):
    with open(csvf) as f: poses = max(sum(1 for _ in f) - 1, 0)

# Measurement condition: wall clock / nominal. ~1.0 = machine kept up.
def _f(v):
    try: return float(v)
    except (TypeError, ValueError): return None
dur, bdur, r = _f(dur_s), _f(bag_dur), _f(rate)
nominal = (bdur / r + 2.0) if (bdur and r) else None     # +2 s = rosbag play -d 2
ratio = round(dur / nominal, 3) if (dur and nominal) else None

meta = {
  "id": exp,
  "date": sh("date -u +%Y-%m-%dT%H:%M:%SZ"),
  "dataset": {"bag": bag, "size_bytes": os.path.getsize(bag) if os.path.exists(bag) else None},
  "code": {"repo": "/ws",
           "git_hash": commit_at_start or sh("git -C /ws rev-parse HEAD"),
           # null when /ws is not a git checkout (the delivery package)
           "git_dirty": (bool(sh("git -C /ws status --porcelain"))
                         if sh("git -C /ws rev-parse --git-dir") else None)},
  "config": {"launch": launch,
             "source": cfg_src or None,          # config named by the launch file
             "used": cfg_used or None,           # file ESVIO actually read
             "mode": cfg_mode,                   # copy | patched-in-place | unresolved
             "used_sha256": sha256(cfg_used)},
  "params": {"playback_rate": float(rate)},
  "env": {"ros_distro": os.environ.get("ROS_DISTRO"),
          "arch": sh("uname -m"), "container": sh("hostname"),
          "image_id": os.environ.get("ESVIO_IMAGE") or None,
          "image_tag": os.environ.get("ESVIO_IMAGE_TAG") or None,
          "image_created": os.environ.get("ESVIO_IMAGE_CREATED") or None},
  "timing": {"duration_s": dur, "bag_duration_s": bdur,
             "nominal_s": round(nominal, 1) if nominal else None,
             "slowdown_ratio": ratio,
             "load_avg_start": load_start or None, "load_avg_end": load_end or None,
             "note": "nominal = bag duration / rate + 2 s (rosbag play -d 2). "
                     "ratio > 1.1 means the run fell behind: its measurement "
                     "condition differs from nominal-speed repeats, do not "
                     "average them together."},
  "metrics": {"vio_poses": poses},
}
json.dump(meta, open(os.path.join(out, "meta.json"), "w"), indent=2)
print("      meta.json written (poses: %s, image: %s, config: %s)"
      % (poses, (meta["env"]["image_id"] or "none")[:19], cfg_used or "none"))
if ratio is not None:
    print("      duration %.0f s / nominal %.0f s = %.2fx%s"
          % (dur, nominal, ratio, "   *** WARNING: machine fell behind ***"
             if ratio > 1.1 else ""))
else:
    print("      WARNING: nominal duration unavailable (rosbag info -k duration returned empty)")
PY

echo "DONE. Output: $OUT"
echo "      host: \$RUNS_ROOT/$EXP/"
