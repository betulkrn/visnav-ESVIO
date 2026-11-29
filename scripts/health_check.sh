#!/bin/bash
# Health check of an ESVIO run: processes, data flow, initialization, outputs, trajectory.
# Usage (inside the container):  bash /ws/scripts/health_check.sh [RUN_DIR]
#   Without RUN_DIR the newest experiment under /runs is checked.
# Works both DURING and AFTER a run.
source /opt/ros/noetic/setup.bash 2>/dev/null
source /catkin_ws_dvs/devel/setup.bash 2>/dev/null
OUT="${1:-$(ls -dt /runs/EXP-* 2>/dev/null | head -1)}"
[ -z "$OUT" ] && OUT=/runs/_none
ROSLOG=/root/.ros/log/latest/rosout.log

ok(){ printf "  \033[32m[PASS]\033[0m %s\n" "$1"; }
no(){ printf "  \033[31m[FAIL]\033[0m %s\n" "$1"; }
inf(){ printf "  \033[33m[INFO]\033[0m %s\n" "$1"; }

echo "==========================================================="
echo " ESVIO HEALTH CHECK"
echo "==========================================================="

# ---------- 1. Is a run active? ----------
echo
echo "1) PROCESSES"
RUNNING=0
if pgrep -f stereo_esvio_estimator >/dev/null 2>&1; then
  RUNNING=1; ok "estimator (stereo_esvio_estimator) running"
else
  inf "estimator not running -- inspecting a finished run"
fi
for n in stereo_event_tracker stereo_image_tracker pose_graph; do
  pgrep -f "$n" >/dev/null 2>&1 && ok "$n running"
done
pgrep -f "rosbag play" >/dev/null 2>&1 && ok "bag playing" || \
  { [ $RUNNING -eq 1 ] && no "estimator up but bag NOT playing (no input data)"; }

# ---------- 2. Data flow (live runs only) ----------
echo
echo "2) DATA FLOW"
if [ $RUNNING -eq 1 ]; then
  for t in /davis/left/events /davis/left/imu /stereo_esvio_estimator/odometry; do
    HZ=$(timeout 6 rostopic hz "$t" 2>/dev/null | grep -m1 "average rate" | awk '{print $3}')
    if [ -n "$HZ" ]; then ok "$t  ~${HZ} Hz"
    else no "$t  NO DATA"; fi
  done
else
  inf "no active run -- live rates cannot be measured (see step 4)"
fi

# ---------- 3. Initialization ----------
echo
echo "3) INITIALIZATION (most critical check)"
if [ -f "$ROSLOG" ]; then
  FIN=$(grep -c "Initialization finish" "$ROSLOG" 2>/dev/null)
  NOF=$(grep -c "Not enough features or parallax" "$ROSLOG" 2>/dev/null)
  IMU=$(grep -c "IMU excitation not enough" "$ROSLOG" 2>/dev/null)
  if [ "${FIN:-0}" -gt 0 ]; then ok "'Initialization finish' x$FIN -> VIO locked on"
  else no "no 'Initialization finish' -> VIO never initialized"; fi
  [ "${NOF:-0}" -gt 30 ] && inf "'Not enough features/parallax' x$NOF (very high: hard sequence)" \
                         || inf "'Not enough features/parallax' x${NOF:-0} (normal range)"
  [ "${IMU:-0}" -gt 30 ] && inf "'IMU excitation not enough' x$IMU (little motion)" \
                         || inf "'IMU excitation not enough' x${IMU:-0}"
  ERR=$(grep -ciE "\[ERROR\]|terminate|Segmentation|Illegal instruction" "$ROSLOG" 2>/dev/null)
  [ "${ERR:-0}" -gt 0 ] && no "$ERR error/crash lines in log -- inspect" || ok "no crash/error lines"
else
  no "rosout.log not found ($ROSLOG) -- no run may have been made"
fi

# ---------- 4. Outputs ----------
echo
echo "4) OUTPUT FILES"
CSV=$OUT/esvio_result_no_loop.csv
if [ -f "$CSV" ]; then
  N=$(( $(wc -l < "$CSV") - 1 ))
  ok "trajectory CSV present -- $N poses"
  [ "$N" -lt 50 ] && no "very few poses (<50): VIO barely tracked"
  inf "last modified: $(date -r "$CSV" '+%H:%M:%S')"
else
  no "esvio_result_no_loop.csv MISSING -> estimator produced no poses"
fi
[ -f "$OUT/esvio_result_loop.txt" ] && ok "loop-closed trajectory present" || inf "no loop-closure output"

# ---------- 4b. Measurement condition: did the run keep up? ----------
# Slowed-down runs are not comparable with nominal-speed repeats; flag at run time.
echo
echo "4b) MEASUREMENT CONDITION (wall clock)"
if [ -f "$OUT/meta.json" ]; then
python3 - "$OUT/meta.json" <<'PY'
import json, sys
t = (json.load(open(sys.argv[1])).get("timing") or {})
r, d, n = t.get("slowdown_ratio"), t.get("duration_s"), t.get("nominal_s")
if r is None:
    print("  \033[33m[INFO]\033[0m no timing record -- meta.json written by an older version")
elif r > 1.1:
    print("  \033[31m[FAIL]\033[0m run took %.2fx nominal (%.0f s / %.0f s)" % (r, d, n))
    print("          machine fell behind. This run is NOT under the same measurement")
    print("          condition as nominal-speed repeats -- do not average them together.")
else:
    print("  \033[32m[PASS]\033[0m duration %.2fx nominal (%.0f s / %.0f s)" % (r, d, n))
for k in ("load_avg_start", "load_avg_end"):
    if t.get(k): print("  \033[33m[INFO]\033[0m %s: %s" % (k, t[k]))
PY
else
  inf "no meta.json -- measurement condition cannot be assessed"
fi

# ---------- 5. Trajectory sanity ----------
echo
echo "5) TRAJECTORY SANITY CHECK"
if [ -f "$CSV" ]; then
python3 - "$CSV" <<'PY'
import sys, csv, math
xs=ys=zs=None; X=[];Y=[];Z=[];T=[]
with open(sys.argv[1]) as f:
    for r in csv.DictReader(f):
        try:
            X.append(float(r["x"])); Y.append(float(r["y"])); Z.append(float(r["z"]))
            T.append(float(r["time"])/1e9)
        except (ValueError,KeyError): pass
if len(X) < 5:
    print("  \033[31m[FAIL]\033[0m not enough poses"); sys.exit()
L=sum(math.dist((X[i],Y[i],Z[i]),(X[i-1],Y[i-1],Z[i-1])) for i in range(1,len(X)))
gap=math.dist((X[0],Y[0],Z[0]),(X[-1],Y[-1],Z[-1]))
dur=T[-1]-T[0] if len(T)>1 else 0
jump=max((math.dist((X[i],Y[i],Z[i]),(X[i-1],Y[i-1],Z[i-1])) for i in range(1,len(X))), default=0)
span=lambda v: max(v)-min(v)
def ok(m):  print("  \033[32m[PASS]\033[0m",m)
def no(m):  print("  \033[31m[FAIL]\033[0m",m)
def inf(m): print("  \033[33m[INFO]\033[0m",m)
inf("duration %.1f s, path %.1f m, start-end gap %.2f m" % (dur,L,gap))
inf("height range: %.2f .. %.2f m" % (min(Z),max(Z)))
inf("x span %.1f m, y span %.1f m" % (span(X),span(Y)))
if L < 0.5: no("path length ~0: estimator stuck in place")
else: ok("meaningful motion")
if jump > 1.0: no("largest step between consecutive poses %.2f m -- possible divergence/jump" % jump)
else: ok("no sudden jumps (max step %.3f m)" % jump)
if L > 0:
    inf("start-end gap / path = %.0f%%" % (100*gap/L))
    inf("  NOTE: this alone is NOT drift. If the trajectory is not a loop")
    inf("  (robot does not return to start) it is naturally high.")
    inf("  E.g. TartanGround Downtown P2000: ground truth itself 87%,")
    inf("  estimate 84% -- fine. For real drift use compare_gt.py.")
if max(abs(v) for v in X+Y+Z) > 500: no("coordinates physically implausible (>500 m)")
PY
else
  no "no CSV, trajectory cannot be checked"
fi

# ---------- 6. Summary ----------
echo
echo "==========================================================="
echo " WHAT TO LOOK FOR:"
echo "   - step 3: 'Initialization finish' must PASS -- most important"
echo "   - step 4: pose count should match the sequence (70 s ~ 900-1000 poses)"
echo "   - step 5: no jumps; gap/path ratio is meaningful only for a LOOP"
echo " To measure accuracy (if ground truth exists):"
echo "   python3 /ws/scripts/compare_gt.py $CSV <gt.bag>"
echo "==========================================================="
