#!/bin/bash
# Pre-run cleanup: kill leftover ROS processes. Called by both run scripts.
#
# A leftover roslaunch keeps rosmaster and the node names; a new run then hits
# "new node registered with same name", the estimator never starts and the run
# still exits 0 with an EMPTY result.
#
# Patterns match executable paths, not arguments: a loose pattern like "rviz" would
# match the caller's own "..._rviz.launch" argument and kill it (exit 143). Own PID,
# parent and direct children are always excluded.
#
# Xvfb / x11vnc / websockify / fluxbox are intentionally NOT killed: the GUI stack
# stays up between runs.

PATTERN='bin/roslaunch|bin/rosmaster|/devel/lib/(feature_tracker|esvio_estimator|pose_graph)/|bin/rviz|bin/rosbag'

self=$$
keep="$self $PPID"

victims=""
for pid in $(pgrep -f "$PATTERN" 2>/dev/null); do
  skip=0
  for k in $keep; do [ "$pid" = "$k" ] && skip=1; done
  # also skip processes started by this script
  ppid_of=$(ps -o ppid= -p "$pid" 2>/dev/null | tr -d ' ')
  [ "$ppid_of" = "$self" ] && skip=1
  [ "$skip" = "0" ] && victims="$victims $pid"
done

victims=$(echo $victims)
if [ -z "$victims" ]; then
  exit 0
fi

echo "WARNING: leftover ROS processes found, killing before start:"
for pid in $victims; do
  ps -o pid=,etime=,cmd= -p "$pid" 2>/dev/null | sed 's/^/      /'
done

kill -TERM $victims 2>/dev/null
sleep 3
# escalate for any survivors
still=""
for pid in $victims; do kill -0 "$pid" 2>/dev/null && still="$still $pid"; done
if [ -n "$still" ]; then
  echo "      (SIGKILL for survivors:$still)"
  kill -KILL $still 2>/dev/null
  sleep 1
fi
exit 0
