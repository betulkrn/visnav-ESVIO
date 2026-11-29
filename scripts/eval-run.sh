#!/bin/bash
# Evaluate one finished ESVIO run: estimate/GT -> TUM, then evo (APE SE3/Sim3, RPE 1 s/10 m).
#
#   bash /ws/scripts/eval-run.sh <run dir>      # absolute, or relative to /runs
#
# GT source, first match wins:
#   <run>/gt-source.txt        written by run-experiment.sh (to_tum.py arguments, one per line)
#   <run>/manifest-entry.yaml  written by experiments/campaigns/rerun.sh (gt_bag | gt_pose + gt_times)
#   <run>/meta.json            dataset bag path: MVSEC *_data.bag -> *_gt.bag;
#                              20-processed/<set>/<seq>.bag -> 10-interim/<set>/<seq>/pose_lcam_front.txt
set -euo pipefail

RUN="${1:?usage: eval-run.sh <run dir>}"
[ -d "$RUN" ] || RUN="/runs/$RUN"
[ -d "$RUN" ] || { echo "ERROR: no run folder $1" >&2; exit 2; }
RUN="$(cd "$RUN" && pwd)"
[ -s "$RUN/esvio_result_no_loop.csv" ] || { echo "ERROR: $RUN/esvio_result_no_loop.csv missing" >&2; exit 2; }

mapfile -t GT < <(python3 - "$RUN" <<'PY'
import json, os, sys
run = sys.argv[1]
epoch = "1735689600"
src = os.path.join(run, "gt-source.txt")
if os.path.exists(src):
    print(open(src).read().strip()); sys.exit()
ent = os.path.join(run, "manifest-entry.yaml")
if os.path.exists(ent):
    import yaml
    e = yaml.safe_load(open(ent))
    if e.get("gt_bag"):
        print("--gt-bag\n" + e["gt_bag"])
    else:
        print("\n".join(["--gt-pose", e["gt_pose"], "--gt-times", e["gt_times"],
                         "--epoch", str(e.get("epoch", epoch))]))
    sys.exit()
bag = json.load(open(os.path.join(run, "meta.json")))["dataset"]["bag"]
if bag.endswith("_data.bag"):
    print("--gt-bag\n" + bag[:-len("_data.bag")] + "_gt.bag")
else:
    s = bag.replace("/20-processed/", "/10-interim/")[:-len(".bag")]
    for suffix in ("", "-ct050", "-esim"):
        d = s[:-len(suffix)] if suffix and s.endswith(suffix) else s
        if os.path.isdir(d):
            break
    print("\n".join(["--gt-pose", d + "/pose_lcam_front.txt",
                     "--gt-times", d + "/imu/cam_time.npy", "--epoch", epoch]))
PY
)

mkdir -p "$RUN/eval"
python3 /ws/experiments/campaigns/to_tum.py --est "$RUN/esvio_result_no_loop.csv" --out "$RUN/eval/est.tum"
python3 /ws/experiments/campaigns/to_tum.py "${GT[@]}" --out "$RUN/eval/gt.tum"
# eval_run.sh exits non-zero if any evo metric fails; stop here instead of
# printing a summary from incomplete outputs.
bash /ws/experiments/campaigns/eval_run.sh "$(basename "$RUN")" "$(dirname "$RUN")" > "$RUN/eval/eval.log" 2>&1 \
  || { rc=$?; tail -20 "$RUN/eval/eval.log"; echo "ERROR: evaluation failed (exit $rc), see $RUN/eval/evo.txt" >&2; exit "$rc"; }

# Summary to stdout and eval/summary.txt (read by experiments/campaigns/matched-runs.sh).
python3 - "$RUN" <<'PY' | tee "$RUN/eval/summary.txt"
import json, math, os, sys, zipfile
run = sys.argv[1]
def rmse(name):
    p = os.path.join(run, "eval", name)
    with zipfile.ZipFile(p) as z:
        name = next(n for n in z.namelist() if n.endswith("stats.json"))
        return json.loads(z.read(name))["rmse"]
def length(path):
    pts = [tuple(map(float, l.split()[1:4])) for l in open(path) if l.strip()]
    return sum(math.dist(a, b) for a, b in zip(pts, pts[1:])), len(pts)
L, n_gt = length(os.path.join(run, "eval", "gt.tum"))
_, n_est = length(os.path.join(run, "eval", "est.tum"))
se3 = rmse("ape_se3.zip")
print("run           : %s" % run)
print("poses (est/gt): %d / %d" % (n_est, n_gt))
print("GT path length: %.2f m" % L)
print("ATE SE3 RMSE  : %.3f m  (%.2f %% of path)" % (se3, 100 * se3 / L))
print("ATE Sim3 RMSE : %.3f m" % rmse("ape_sim3.zip"))
print("RPE 1 s / 10 m: %.3f / %.3f m" % (rmse("rpe_1s.zip"), rmse("rpe_10m.zip")))
PY
