#!/bin/bash
# Run ESVIO with RViz (virtual display + VNC).
# Usage (inside the container):
#   bash /ws/scripts/run_esvio_rviz.sh <bag> [rate] [launch] [EXP-ID]
# Example:
#   bash /ws/scripts/run_esvio_rviz.sh \
#        /data/30-external/mvsec/indoor_flying1_data.bag 0.3 \
#        /ws/launch/esvio_mvsec_rviz.launch EXP-0008-mvsec-flying1-rviz
#
# Container layout:  /ws=code  /data=data (read-only)  /runs=outputs
set -e
source /opt/ros/noetic/setup.bash
source /catkin_ws_dvs/devel/setup.bash

INPUT_BAG="$1"
RATE="${2:-0.3}"     # emulation is slower with RViz open; low default
LAUNCH="${3:-/ws/launch/esvio_mvsec_rviz.launch}"
EXP="${4:-}"

if [ ! -f "$INPUT_BAG" ]; then echo "Bag not found: $INPUT_BAG"; exit 1; fi
if [ ! -f "$LAUNCH" ]; then echo "Launch file not found: $LAUNCH"; exit 1; fi

if [ -z "$EXP" ]; then
  slug=$(basename "$INPUT_BAG" .bag | tr '_' '-' | tr -cd 'a-zA-Z0-9-')
  EXP="EXP-$(date +%Y%m%d-%H%M%S)-$slug-rviz"
  echo "WARNING: no EXP-ID given. Temporary name: $EXP"
fi
OUT="/runs/$EXP"
if [ -e "$OUT" ]; then echo "ERROR: $OUT already exists -- do not overwrite an existing run."; exit 1; fi
mkdir -p "$OUT"
echo "Experiment: $EXP  ->  $OUT"

# Redirect ESVIO output_path into this run (same logic as run_esvio.sh: the config
# DIRECTORY is copied into the run and the COPY is patched).
# Two launch forms: absolute (/ws/config/...) and ESVIO-local ($(find ...)/../config/...).
CFG_RAW=$(grep -m1 -oE 'default *= *"[^"]*\.yaml"' "$LAUNCH" | sed -E 's/.*"(.*)"/\1/' || true)
case "$CFG_RAW" in
  /*) CFG_SRC="$CFG_RAW" ;;
  *)  CFG_SRC="/catkin_ws_dvs/src/ESVIO/$(printf '%s' "$CFG_RAW" | grep -oE 'config/.*' || true)" ;;
esac

LAUNCH_ARGS=""
if [ -n "$CFG_RAW" ] && [ -f "$CFG_SRC" ]; then
  mkdir -p "$OUT/config"
  cp "$(dirname "$CFG_SRC")"/*.yaml "$OUT/config/"
  CFG_USED="$OUT/config/$(basename "$CFG_SRC")"
  sed -i "s|^output_path:.*|output_path: \"$OUT\"|" "$CFG_USED"
  if grep -q 'name="config_path"' "$LAUNCH" && grep -q 'name="esvio_path"' "$LAUNCH"; then
    LAUNCH_ARGS="config_path:=$CFG_USED esvio_path:=$OUT/config/"
    echo "      config: $CFG_SRC -> copy $CFG_USED (output_path=$OUT)"
  else
    sed -i "s|^output_path:.*|output_path: \"$OUT\"|" "$CFG_SRC"
    echo "      config: $CFG_SRC patched in place"
  fi
else
  echo "WARNING: could not resolve config from launch (CFG_RAW='$CFG_RAW'); output_path NOT changed."
fi

# Clean slate before the run (see kill_stale_ros.sh). This script intentionally leaves
# RViz open, so leftover processes are the rule here, not the exception.
echo "[0/3] checking for leftover ROS processes..."
bash /ws/scripts/kill_stale_ros.sh | sed 's/^/      /'

# make sure virtual display + VNC are up
bash /ws/scripts/start_gui.sh > /tmp/gui_start.log 2>&1 || true
export DISPLAY=:99
export LIBGL_ALWAYS_SOFTWARE=1
export DISABLE_ROS1_EOL_WARNINGS=1
grep -q "GUI ready" /tmp/gui_start.log && echo "[1/3] virtual display + VNC ready (vnc://localhost:5900)"

echo "[2/3] starting ESVIO + RViz..."
roslaunch "$LAUNCH" $LAUNCH_ARGS > "$OUT/launch_rviz.log" 2>&1 &
LAUNCH_PID=$!
for i in $(seq 1 40); do
  sleep 1
  if rostopic list 2>/dev/null | grep -qiE "odometry"; then break; fi
done
sleep 8   # time for RViz to open its window (software rendering is slow)

# Fit the RViz window to the screen (ESVIO.rviz stored geometry 1848x1016+72+27
# needs 1920x1043; it overflows smaller screens).
# wmctrl does not work with fluxbox (no _NET_CLIENT_LIST), hence xdotool.
if command -v xdotool >/dev/null 2>&1; then
  read -r SW SH <<< "$(xdotool getdisplaygeometry 2>/dev/null)"
  WID=$(xdotool search --name "RViz" 2>/dev/null | tail -1)
  if [ -n "$WID" ] && [ -n "$SW" ]; then
    xdotool windowmove "$WID" 0 0 windowsize "$WID" "$SW" "$((SH-28))" 2>/dev/null \
      && echo "      RViz window fitted to screen (${SW}x$((SH-28)))"
  fi
fi
echo "      nodes up; RViz window should be visible"

echo "[3/3] playing bag (rate $RATE) -- watch live in RViz"
rosbag play -d 3 -r "$RATE" "$INPUT_BAG"

echo ""
echo "Playback done. Output: $OUT  (host: \$RUNS_ROOT/$EXP/)"
echo "RViz stays open for inspection."
echo "To close:  pkill -f roslaunch ; pkill -f rviz"
