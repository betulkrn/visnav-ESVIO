#!/bin/bash
# Is another ESVIO run live? Exit 1 if yes, 0 if no.
#
# run_esvio.sh calls kill_stale_ros.sh, which kills every ROS process, so a second run
# would silently kill a live one. A live run always has a living run_esvio*.sh shell;
# stale leftovers have ROS processes with no owner. Process age is not a criterion.
#
# Self-match pitfall: `pgrep -f 'pat'` / `ps | grep 'pat'` can count a process whose own
# command line carries the pattern (e.g. `bash -c "pgrep -f 'x' >/dev/null"` matches
# itself). Here `ps` output is captured first and filtered with a bash `case`, so no
# command line carries the pattern. Verify with a pattern that matches nothing
# (`--self-test`, must return 0).
#
# Usage:
#   bash check_live_run.sh              # 1 if a live run exists, else 0
#   bash check_live_run.sh --quiet      # no output, exit code only
#   bash check_live_run.sh --self-test  # self-match test (must return 0)

QUIET=0
PATTERNS=("run_esvio.sh" "run_esvio_rviz.sh")

case "${1:-}" in
  --quiet) QUIET=1 ;;
  --self-test) PATTERNS=("zzz_no_such_process_zzz") ;;
esac

# Own ancestry: if run_esvio.sh called this script, its command line carries the pattern.
# pgrep excludes only its own pid, not its parents, so the chain is collected here.
ANCESTORS=" $$ "
_p=$PPID
_n=0
while [ -n "$_p" ] && [ "$_p" != "0" ] && [ "$_p" != "1" ] && [ $_n -lt 12 ]; do
  ANCESTORS="$ANCESTORS$_p "
  _p=$(ps -o ppid= -p "$_p" 2>/dev/null | tr -d ' ')
  _n=$((_n + 1))
done

# capture ps output first (no pattern on this command line)
PSOUT="$(ps -eo pid=,args= 2>/dev/null)"

LIVE=""
while read -r pid rest; do
  [ -n "$pid" ] || continue
  case "$ANCESTORS" in *" $pid "*) continue ;; esac
  for pat in "${PATTERNS[@]}"; do
    case "$rest" in
      *"$pat"*) LIVE="$LIVE $pid"; break ;;
    esac
  done
done <<EOF
$PSOUT
EOF

LIVE="${LIVE# }"

if [ -z "$LIVE" ]; then
  [ "$QUIET" -eq 1 ] || echo "no other live ESVIO run"
  exit 0
fi

if [ "$QUIET" -eq 0 ]; then
  echo "another live ESVIO run IS active (pid: $LIVE):"
  for p in $LIVE; do
    ps -o pid=,etime=,args= -p "$p" 2>/dev/null | sed 's/^/    /'
  done
fi
exit 1
