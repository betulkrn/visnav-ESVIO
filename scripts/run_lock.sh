#!/bin/bash
# Machine-wide single-run lock. rerun.sh acquires it and releases it on exit.
#
# Overlapping runs on the shared container either kill each other (kill_stale_ros.sh)
# or contend for CPU/disk and corrupt the timing. check_live_run.sh looks at processes
# (is a run up?); this lock covers intent (has a run started?), including gaps between
# processes (evaluation, bag checks, between repeats).
#
# Atomicity: `mkdir` is atomic in POSIX, file creation is not, so the lock is a
# directory and the info is written inside it.
#
# Stale lock: if the owner pid is dead the lock is removed automatically and reported.
# Manual removal: `run_lock.sh force-release`.
#
# Usage:
#   bash run_lock.sh acquire <label>    # returns 1 with the reason if not acquired
#   bash run_lock.sh release            # releases only its OWN lock
#   bash run_lock.sh status             # who holds it
#   bash run_lock.sh force-release      # remove regardless of owner

set -uo pipefail
WS="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
RUNS_ROOT="${ESVIO_RUNS_ROOT:-${RUNS_ROOT:?RUNS_ROOT is not set: host folder for run outputs}}"
LOCKDIR="$RUNS_ROOT/.esvio-run.lock.d"
INFO="$LOCKDIR/info"

ACTION="${1:-status}"
LABEL="${2:-?}"

# The lock OWNER is the caller, not this script: run_lock.sh exits right away, so
# writing $$ would make the lock look stale immediately.
OWNER="${ESVIO_LOCK_PID:-$PPID}"

read_info() { [ -f "$INFO" ] && cat "$INFO" || true; }
owner_pid() { sed -n 's/^pid: *//p' "$INFO" 2>/dev/null | head -1; }

case "$ACTION" in
  acquire)
    for _try in 1 2; do
      if mkdir "$LOCKDIR" 2>/dev/null; then
        { echo "pid: $OWNER"
          echo "label: $LABEL"
          echo "host: $(hostname)"
          echo "started: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
        } > "$INFO"
        echo "lock acquired: $LABEL (owner pid $OWNER)"
        exit 0
      fi
      # not acquired -- stale?
      OP="$(owner_pid)"
      if [ -n "$OP" ] && ! kill -0 "$OP" 2>/dev/null; then
        echo "WARNING: stale lock found (owner pid $OP is dead), removing:"
        read_info | sed 's/^/      /'
        rm -rf "$LOCKDIR"
        continue
      fi
      echo "ERROR: another run holds the lock -- this run was NOT started."
      read_info | sed 's/^/      /'
      echo "      Two concurrent runs mean ROS conflicts + contaminated measurements."
      echo "      Wait for it to finish. If the owner is known to be dead:"
      echo "        bash $WS/scripts/run_lock.sh force-release"
      exit 1
    done
    echo "ERROR: could not acquire lock (lost the race)."
    exit 1
    ;;
  release)
    OP="$(owner_pid)"
    if [ -z "$OP" ]; then exit 0; fi
    if [ "$OP" = "$OWNER" ]; then
      rm -rf "$LOCKDIR"; echo "lock released"
    else
      # when called from rerun.sh's trap, PPID is rerun.sh; leave other owners' locks alone
      echo "NOTE: lock belongs to another owner (pid $OP), left untouched"
    fi
    exit 0
    ;;
  status)
    if [ -d "$LOCKDIR" ]; then
      OP="$(owner_pid)"
      if [ -n "$OP" ] && kill -0 "$OP" 2>/dev/null; then echo "LOCKED (live):"; else echo "LOCKED (STALE -- owner is dead):"; fi
      read_info | sed 's/^/  /'
      exit 1
    fi
    echo "no lock"
    exit 0
    ;;
  force-release)
    rm -rf "$LOCKDIR"; echo "lock force-removed"
    exit 0
    ;;
  *)
    echo "usage: run_lock.sh {acquire <label>|release|status|force-release}" >&2
    exit 2
    ;;
esac
