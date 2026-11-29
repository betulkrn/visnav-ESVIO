#!/usr/bin/env bash
# HISTORICAL: drives rerun.sh in the original git workspace (persistent containers,
# host-side evo). From the delivery package use experiments/campaigns/matched-runs.sh
# (make campaign ...), which repeats the same arms interleaved.
# Run all manifest entries of a group in sequence.
#
#   bash experiments/campaigns/rerun_all.sh <group> [rerun.sh options]
#   group: mvsec | tartanair | tartanground | all
#
# Examples:
#   bash experiments/campaigns/rerun_all.sh mvsec           # the 3 MVSEC runs
#   bash experiments/campaigns/rerun_all.sh all --dry-run   # show what would run
#
# A failed run does not stop the rest; a summary is printed at the end.
set -uo pipefail
WS="${ESVIO_WS:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)}"
GROUP="${1:?usage: rerun_all.sh <mvsec|tartanair|tartanground|all> [options]}"; shift || true

KEYS="$(python3 - "$WS/config/runs.yaml" "$GROUP" <<'PY'
import sys, yaml
d = yaml.safe_load(open(sys.argv[1])); g = sys.argv[2]
keys = [r["key"] for r in d["runs"] if g == "all" or r["group"] == g]
if not keys:
    sys.stderr.write("group empty or unknown: %s\n" % g); sys.exit(1)
print(" ".join(keys))
PY
)" || exit 1

echo ">>> group '$GROUP': $KEYS"
FAIL=""
for k in $KEYS; do
  echo; echo "========================================================== $k"
  bash "$WS/experiments/campaigns/rerun.sh" "$k" "$@" || FAIL="$FAIL $k"
done
echo
echo "=========================================================="
if [ -n "$FAIL" ]; then echo ">>> FAILED runs:$FAIL"; exit 1; fi
echo ">>> all done: $KEYS"
