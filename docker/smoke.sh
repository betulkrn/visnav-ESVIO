#!/usr/bin/env bash
# Smoke test, no data needed. Runs inside the container:
#   make smoke [IMAGE=esvio-wp1:latest|esvio-wp1:baseline]
# Package root is mounted read-only at /ws. Each check prints PASS/FAIL;
# exit code 1 if any check fails.
#
set -uo pipefail
source /opt/ros/noetic/setup.bash
source /catkin_ws_dvs/devel/setup.bash
FAIL=0
ok(){ printf '  PASS   %s\n' "$1"; }
no(){ printf '  FAIL   %s\n' "$1"; FAIL=1; }
chk(){ local d="$1"; shift; if "$@" >/dev/null 2>&1; then ok "$d"; else no "$d"; fi; }

echo "== 1. catkin packages"
for p in camera_model esvio_estimator feature_tracker pose_graph dvs_msgs; do
  chk "rospack find $p" rospack find "$p"
done

echo "== 2. ESVIO binaries"
N=$(find /catkin_ws_dvs/devel/lib -maxdepth 2 -type f -perm -u+x \
      \( -path '*esvio_estimator*' -o -path '*feature_tracker*' -o -path '*pose_graph*' \) | wc -l)
[ "$N" -ge 3 ] && ok "executable nodes: $N" || no "no executable nodes found ($N)"
chk "Ceres 1.14 installed" bash -c 'ls /usr/local/lib/libceres* /usr/local/include/ceres/ceres.h'
chk "brief_k10L6.bin present" test -s /catkin_ws_dvs/src/ESVIO/pose_graph/support_files/brief_k10L6.bin

echo "== 3. Python modules"
python3 - <<'PY' || FAIL=1
import importlib, sys
bad = 0
for m in ["rospy", "rosbag", "cv_bridge", "dvs_msgs.msg", "h5py", "hdf5plugin",
          "esim_py", "cv2", "numpy", "matplotlib", "yaml"]:
    try:
        mod = importlib.import_module(m)
        v = getattr(mod, "__version__", getattr(mod, "version", ""))
        print("  PASS   import %-13s %s" % (m, v))
    except Exception as e:
        print("  FAIL   import %-13s %s" % (m, e)); bad = 1
from dvs_msgs.msg import EventArray, Event  # noqa: F401
sys.exit(bad)
PY

echo "== 4. esim_py functional (two synthetic frames)"
python3 - <<'PY' || FAIL=1
import os, tempfile, numpy as np, cv2, esim_py
d = tempfile.mkdtemp()
a = np.full((32, 32), 60, np.uint8); b = a.copy(); b[8:24, 8:24] = 200
pa, pb = os.path.join(d, "0.png"), os.path.join(d, "1.png")
cv2.imwrite(pa, a); cv2.imwrite(pb, b)
sim = esim_py.EventSimulator(0.5, 0.5, 0.0, 1e-3, True)
ev = sim.generateFromStampedImageSequence([pa, pb], np.array([0.0, 0.1]))
print("  %s  esim_py event count: %d" % ("PASS " if len(ev) > 0 else "FAIL ", len(ev)))
raise SystemExit(0 if len(ev) > 0 else 1)
PY

echo "== 5. h5 + Blosc filter"
python3 - <<'PY' || FAIL=1
import h5py, hdf5plugin, numpy as np, tempfile, os
p = os.path.join(tempfile.mkdtemp(), "t.h5")
with h5py.File(p, "w") as f:
    f.create_dataset("x", data=np.arange(1000, dtype=np.uint16), **hdf5plugin.Blosc())
with h5py.File(p, "r") as f:
    ok = int(f["x"][-1]) == 999
print("  %s  Blosc-compressed h5 write/read" % ("PASS " if ok else "FAIL "))
raise SystemExit(0 if ok else 1)
PY

echo "== 6. GUI stack"
for x in Xvfb x11vnc websockify fluxbox; do chk "$x installed" command -v "$x"; done

echo "== 6b. evaluation and 12 km tool environments"
chk "evo_ape installed" command -v evo_ape
chk "huggingface_hub + fsspec HTTP (dataset download)" python3 -c "import huggingface_hub, fsspec; fsspec.filesystem('http')"
chk "python-12km: jsbsim 1.3.3, numpy, pandas" python-12km -c \
    "import jsbsim, numpy, pandas; assert jsbsim.__version__ == '1.3.3'"

echo "== 7. Package launch files resolve (roslaunch --nodes)"
if [ -d /ws/launch ]; then
  for l in esvio_mvsec_headless esvio_tartanair_headless esvio_tartanground_headless; do
    chk "$l.launch" roslaunch --nodes "/ws/launch/$l.launch"
  done
else
  no "/ws not mounted (make smoke mounts the package root at /ws)"
fi

echo "== 8. ESVIO marginalization source is upstream"
H=/catkin_ws_dvs/src/ESVIO/esvio_estimator/src/factor/marginalization_factor.h
NU=$(grep -c 'std::unordered_map<long' "$H"); NM=$(grep -c 'std::map<long' "$H")
# upstream b9e5aee: six address-keyed std::unordered_map<long, ...>, no std::map<long, ...>
[ "$NM" -eq 0 ] && [ "$NU" -eq 6 ] && ok "upstream marginalization_factor.h (6 unordered_map)" \
  || no "marginalization_factor.h differs from upstream (unordered_map<long: $NU, map<long: $NM)"

echo
[ "$FAIL" -eq 0 ] && echo "SMOKE: PASS" || echo "SMOKE: FAIL"
exit "$FAIL"
