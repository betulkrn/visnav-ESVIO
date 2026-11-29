#!/usr/bin/env bash
# Evaluate one run with evo. Called by scripts/eval-run.sh inside the container
# (make eval, make mvsec-f1, ...) and by the historical rerun.sh on the host.
#
#   bash experiments/campaigns/eval_run.sh <EXP-ID> [runs_root]
#
# Requires <run>/eval/gt.tum and <run>/eval/est.tum
# (written by scripts/eval-run.sh or rerun.sh via experiments/campaigns/to_tum.py).
#
# Exit codes: 0 all four metrics written by THIS call; 3 evo or its settings
# missing; 4 gt.tum / est.tum missing; 5 an evo metric command failed or did not
# write its zip. Outputs of an earlier evaluation are moved to
# eval/_previous-<UTC time>/ before evo starts, so a failed call can never leave
# stale zips behind that look like fresh results.
#
# Outputs (<run>/eval/):
#   evo.txt              text of all evo outputs
#   ape_se3.zip          evo_ape, SE3 alignment (no scale correction)
#   ape_sim3.zip         evo_ape, Sim3 alignment (scale corrected)
#   rpe_1s.zip           evo_rpe, delta ~ 1 s (in frames; evo has no seconds unit)
#   rpe_10m.zip          evo_rpe, delta = 10 m, trans_part
#   trajectory_evo_*.png evo_traj, estimate + GT overlaid (xy)
#   ape_se3_plot_*.png   error vs time (raw) + error on map (map)
#
# Alignment: SE3 = rigid Umeyama (scale 1.0), Sim3 = Umeyama with scale. Both
# are reported; for a non-monocular system SE3 is the primary number, the Sim3
# gap shows the scale error.
set -euo pipefail

EXP="${1:?usage: eval_run.sh <EXP-ID> [runs_root]}"
RUNS_ROOT="${2:-${RUNS_ROOT:?RUNS_ROOT not set: host folder for run outputs}}"
RUN="$RUNS_ROOT/$EXP"
EV="$RUN/eval"

# Separate venv for evo (see tools/eval/README.md)
WS="${ESVIO_WS:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)}"
EVO_BIN="$WS/tools/eval/.venv/bin"
[ -d "$EVO_BIN" ] && PATH="$EVO_BIN:$PATH"

# evo defaults to the TkAgg backend; without _tkinter (e.g. Homebrew Python) it
# crashes while plotting and --save_results (written after plotting) is lost.
# tools/eval/evo_settings.json sets plot_backend to Agg (headless).
EVO_CFG="$WS/tools/eval/evo_settings.json"
[ -f "$EVO_CFG" ] || { echo "ERROR: $EVO_CFG missing" >&2; exit 3; }
if ! command -v evo_ape >/dev/null; then
  echo "ERROR: evo not found. Install: see tools/eval/README.md" >&2
  exit 3
fi

for f in gt.tum est.tum; do
  [ -s "$EV/$f" ] || { echo "ERROR: $EV/$f missing or empty" >&2; exit 4; }
done

TMAX=0.02        # association tolerance (s); GT 10-90 Hz, estimate ~14 Hz
cd "$EV"

# evo delta units are only {f,d,r,m} (no seconds). "RPE 1 s" is converted to
# frames from the estimate's median sample rate (k = round(1/dt), as in ate.py).
NFRAMES_1S="$(python3 -c "import statistics;t=[float(l.split()[0]) for l in open('est.tum') if l.strip()];d=[b-a for a,b in zip(t,t[1:]) if b>a];print(max(1,round(1.0/statistics.median(d))) if d else 1)")"
echo "    RPE 1 s = $NFRAMES_1S frames (from est.tum sample rate)"

# Move the outputs of an earlier evaluation aside (never delete, never reuse).
OLD=()
for f in evo.txt ape_se3.zip ape_sim3.zip rpe_1s.zip rpe_10m.zip ape_se3_plot*.png trajectory_evo*.png; do
  [ -e "$f" ] && OLD+=("$f")
done
if [ "${#OLD[@]}" -gt 0 ]; then
  PREV="_previous-$(date -u +%Y%m%dT%H%M%SZ)"
  mkdir -p "$PREV"
  mv -- "${OLD[@]}" "$PREV/"
  echo "    earlier evaluation outputs moved to eval/$PREV/"
fi

: > evo.txt
FAILED=""
# run <required|optional> <expected output or -> <command...>
run() {
  local need="$1" want="$2"; shift 2
  echo -e "\n\$ $*" >> evo.txt
  if ! "$@" >> evo.txt 2>&1; then
    echo "(command above returned an error)" >> evo.txt
    [ "$need" = required ] && FAILED="$FAILED $1${want:+ ($want)}"
    return 0
  fi
  if [ "$want" != "-" ] && [ ! -s "$want" ]; then
    echo "(command above wrote no $want)" >> evo.txt
    [ "$need" = required ] && FAILED="$FAILED $1 ($want missing)"
  fi
}

echo ">>> $EXP -- evo evaluation"
run required ape_se3.zip  evo_ape tum gt.tum est.tum -c "$EVO_CFG" --align            --t_max_diff $TMAX \
    --save_results ape_se3.zip  --plot_mode xy --save_plot ape_se3_plot --no_warnings
run required ape_sim3.zip evo_ape tum gt.tum est.tum -c "$EVO_CFG" --align --correct_scale --t_max_diff $TMAX \
    --save_results ape_sim3.zip --no_warnings
run required rpe_1s.zip   evo_rpe tum gt.tum est.tum -c "$EVO_CFG" --align --t_max_diff $TMAX \
    --pose_relation trans_part --delta "$NFRAMES_1S" --delta_unit f --save_results rpe_1s.zip --no_warnings
run required rpe_10m.zip  evo_rpe tum gt.tum est.tum -c "$EVO_CFG" --align --t_max_diff $TMAX \
    --pose_relation trans_part --delta 10 --delta_unit m --save_results rpe_10m.zip --no_warnings
# Plot only; a failure is logged in evo.txt but does not invalidate the metrics.
run optional - evo_traj tum est.tum --ref gt.tum -c "$EVO_CFG" --align --t_max_diff $TMAX \
    --plot_mode xy --save_plot trajectory_evo --no_warnings

if [ -n "$FAILED" ]; then
  echo "ERROR: evo failed for:$FAILED -- see $EV/evo.txt" >&2
  exit 5
fi
echo ">>> done: $EV/evo.txt"
grep -E "rmse|mean|max|std" evo.txt | head -20 || true
