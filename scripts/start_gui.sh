#!/bin/bash
# Start a virtual display in the container with two access paths:
#   1) Browser (recommended): http://localhost:6080/vnc.html   -> noVNC, no install needed
#   2) Screen Sharing:        vnc://localhost:5900             -> password required
#
# Usage (inside the container):
#   bash /ws/scripts/start_gui.sh [RESOLUTION] [PASSWORD]
#   e.g. bash /ws/scripts/start_gui.sh 1680x1050 esvio
#
# Processes are started with setsid+nohup; otherwise they die from SIGHUP when the
# `docker exec` session closes ("caught signal: 1").
export DISPLAY=:99
export LIBGL_ALWAYS_SOFTWARE=1        # llvmpipe software OpenGL (no GPU)
export DISABLE_ROS1_EOL_WARNINGS=1    # suppress RViz EOL warning dialog
RES="${1:-1920x1080}"                 # ESVIO.rviz window: X=72 + width=1848 => needs 1920 px
                                      # (1680x1050 crops 240 px on the right)
VNCPASS="${2:-esvio}"

listening(){ (exec 3<>/dev/tcp/127.0.0.1/$1) 2>/dev/null; }

# ---------- virtual display ----------
if pgrep -f "Xvfb :99" > /dev/null; then
  echo "[gui] Xvfb :99 already running"
else
  setsid nohup Xvfb :99 -screen 0 ${RES}x24 </dev/null > /tmp/xvfb.log 2>&1 &
  sleep 3; echo "[gui] Xvfb :99 started (${RES})"
fi

# ---------- window manager ----------
if pgrep -x fluxbox > /dev/null; then
  echo "[gui] fluxbox already running"
else
  setsid nohup fluxbox </dev/null > /tmp/fluxbox.log 2>&1 &
  sleep 2; echo "[gui] fluxbox started"
fi

# ---------- VNC server (5900) ----------
if listening 5900; then
  echo "[gui] x11vnc already listening on port 5900"
else
  pkill -x x11vnc 2>/dev/null; sleep 1
  mkdir -p /root/.vnc
  x11vnc -storepasswd "$VNCPASS" /root/.vnc/passwd >/dev/null 2>&1
  setsid nohup x11vnc -display :99 -forever -shared -rfbport 5900 \
      -rfbauth /root/.vnc/passwd -noxdamage \
      </dev/null > /tmp/x11vnc.log 2>&1 &
  sleep 3
  listening 5900 && echo "[gui] x11vnc listening on port 5900" \
                 || echo "[gui] WARNING: x11vnc did not start -- /tmp/x11vnc.log"
fi

# ---------- noVNC / websockify (6080) ----------
if listening 6080; then
  echo "[gui] noVNC already listening on port 6080"
else
  pkill -f websockify 2>/dev/null; sleep 1
  setsid nohup websockify --web=/usr/share/novnc 6080 localhost:5900 \
      </dev/null > /tmp/novnc.log 2>&1 &
  sleep 3
  listening 6080 && echo "[gui] noVNC listening on port 6080" \
                 || echo "[gui] WARNING: noVNC did not start -- /tmp/novnc.log"
fi

cat <<EOF

  GUI ready.

  >> OPEN IN A BROWSER (recommended). Paste this address into Safari/Chrome;
     no password prompt, scales to the window:

       http://localhost:6080/vnc.html?resize=scale&autoconnect=1&password=$VNCPASS

     (to enter the password manually: http://localhost:6080/vnc.html )

  >  Alternative -- macOS Screen Sharing (Finder > Cmd-K):
       vnc://localhost:5900     password: $VNCPASS
     macOS Screen Sharing can be unreliable with this server;
     the browser path is more robust.

EOF
