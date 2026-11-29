#!/usr/bin/env bash
# HISTORICAL: drives rerun.sh in the original git workspace (persistent containers,
# host-side evo). From the delivery package use experiments/campaigns/matched-runs.sh
# (make campaign ...), which repeats the same arms interleaved.
# Run the C=0.50 and C=1.03 arms interleaved:
#   ct050/r1, r03d/r1, ct050/r2, r03d/r2, ... (n=5 pairs)
#
# Why interleave: block-wise runs fold machine drift between the two halves of
# the window into the arm difference (MVSEC: same config, two campaigns 13%
# apart in mean; enough to flip the sign of a comparison). Interleaving spreads
# drift evenly over both arms.
#
# A failed repeat does not stop the rest; a summary is printed at the end.
set -uo pipefail
W="$(cd "$(dirname "$0")" && pwd)"
WS="${ESVIO_WS:-$(cd "$(dirname "$0")/../.." && pwd)}"
N="${N:-5}"
say(){ printf '%s  %s\n' "$(date -u +%FT%TZ)" "$*" | tee -a "$W/matched.log"; }

say "=== MATCHED CAMPAIGN started (n=$N pairs, interleaved) ==="
FAIL=""
for i in $(seq 1 "$N"); do
  for key in tg-esvio-ct050-r03 tg-esvio-r03d; do
    mark="$W/.done-$key-r$i"
    if [ -f "$mark" ]; then say "SKIP $key r$i"; continue; fi
    say "START $key --only $i"
    if bash "$WS/experiments/campaigns/rerun.sh" "$key" --only "$i" >> "$W/matched-$key.log" 2>&1; then
      date -u +%FT%TZ > "$mark"; say "DONE $key r$i"
    else
      say "FAIL  $key r$i -- see $W/matched-$key.log"; FAIL="$FAIL $key/r$i"
    fi
  done
done
[ -n "$FAIL" ] && say "FAILED:$FAIL"

# --- Bit-identity baseline -------------------------------------------------
# MVSEC: three runs with the same image gave three different CSV md5s (same
# row count). Same check for TartanGround: baseline for the determinism test
# (unordered_map -> map). Takes seconds; no reruns needed.
say "--- CSV md5 (bit-identity baseline) ---"
for key in tg-esvio-ct050-r03 tg-esvio-r03d; do
  for d in "${RUNS_ROOT:?RUNS_ROOT not set: host folder for run outputs}/EXP-$(date -u +%Y-%m-%d)-$key"/r*; do
    [ -f "$d/esvio_result_no_loop.csv" ] || continue
    say "$(md5 -q "$d/esvio_result_no_loop.csv" 2>/dev/null || md5sum "$d/esvio_result_no_loop.csv" | cut -d" " -f1)  $(wc -l < "$d/esvio_result_no_loop.csv") rows  ${d#$RUNS_ROOT/}"
  done
done

say "=== MATCHED CAMPAIGN finished ==="
