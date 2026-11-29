#!/bin/bash
# Smoke test, no data download, < 5 min. Runs inside the container (make smoke).
#   1. environment (packages, ESVIO binaries, esim_py, GUI stack)       docker/smoke.sh
#   2. bag conversion of the committed sample (tartanair_to_bag.py)
#   3. topic/config check of that bag (check_bag.py, expects esvio_tartanair 5/5)
#   4. ATE of the sample's ESVIO estimate vs. its GT (to_tum.py + evo), against expected-ate.txt
#   5. 12 km tools (sensor_budget unit tests, jsbsim 1.3.3)
# Sample: TartanAir V2 GothicIsland P007, 20.0-21.0 s (tests/smoke/build-sample.py).
set -uo pipefail
T0=$(date +%s)
SAMPLE=/ws/tests/smoke/sample-gothic-p007
W=$(mktemp -d)
FAIL=0
step() { echo; echo "== $1"; }
check() { if "$@"; then echo "  PASS"; else echo "  FAIL"; FAIL=1; fi; }

step "1. environment"
bash /ws/docker/smoke.sh | grep -E "FAIL|SMOKE:" ; [ "${PIPESTATUS[0]}" -eq 0 ] || FAIL=1

step "2. bag conversion (sample -> rosbag)"
python3 /ws/tools/tartanair/tartanair_to_bag.py "$SAMPLE" "$W/sample.bag" > "$W/convert.log" 2>&1
tail -1 "$W/convert.log"
rosbag info -y -k topics "$W/sample.bag" > "$W/topics.yaml"
check python3 - "$W/topics.yaml" <<'PY'
import sys, yaml
t = {e["topic"]: e["messages"] for e in yaml.safe_load(open(sys.argv[1]))}
want = {"/tartanair/left/image_raw": 10, "/tartanair/right/image_raw": 10,
        "/tartanair/imu": 100, "/tartanair/left/pose": 10}
ok = all(t.get(k) == v for k, v in want.items()) and t.get("/tartanair/left/events", 0) > 0 \
     and t.get("/tartanair/right/events", 0) > 0
for k in sorted(t):
    print("  %-28s %6d" % (k, t[k]))
sys.exit(0 if ok else 1)
PY

step "3. check_bag (expects esvio_tartanair 5/5)"
python3 /ws/scripts/check_bag.py "$W/sample.bag" esvio_tartanair > "$W/check_bag.txt" 2>&1
grep -E "RESULT" "$W/check_bag.txt"
check grep -q "FULL MATCH" "$W/check_bag.txt"

step "4. ATE (sample estimate vs GT)"
python3 /ws/experiments/campaigns/to_tum.py --est "$SAMPLE/est.csv" --out "$W/est.tum" > /dev/null
python3 /ws/experiments/campaigns/to_tum.py --gt-pose "$SAMPLE/pose_lcam_front.txt" \
    --gt-times "$SAMPLE/imu/cam_time.npy" --epoch 1735689600 --out "$W/gt.tum" > /dev/null
evo_ape tum "$W/gt.tum" "$W/est.tum" --align --t_max_diff 0.02 --no_warnings \
    --save_results "$W/ape.zip" > "$W/ape.txt" 2>&1
check python3 - "$W/ape.zip" /ws/tests/smoke/expected-ate.txt <<'PY'
import json, sys, zipfile
z = zipfile.ZipFile(sys.argv[1])
s = json.loads(z.read(next(n for n in z.namelist() if n.endswith("stats.json"))))
exp = float(open(sys.argv[2]).read().split()[0])
print("  ATE SE3 RMSE %.6f m (expected %.6f m)" % (s["rmse"], exp))
sys.exit(0 if abs(s["rmse"] - exp) < 1e-4 else 1)
PY

step "5. 12 km tools"
check python3 /ws/tools/12km/test_sensor_budget.py
check python-12km -c "import jsbsim; print('  jsbsim', jsbsim.__version__); assert jsbsim.__version__ == '1.3.3'"

echo
echo "elapsed: $(( $(date +%s) - T0 )) s"
[ "$FAIL" -eq 0 ] && echo "SMOKE: PASS" || echo "SMOKE: FAIL"
exit "$FAIL"
