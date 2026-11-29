#!/usr/bin/env bash
# Freeze the original run environment as an image and save it to a tar.gz.
# Host side, maintainer only. Recipients do not run this; they use `make load`.
#
#   bash docker/export-images.sh audit     # report only (default)
#   bash docker/export-images.sh clean     # delete reported personal files from containers
#   bash docker/export-images.sh commit    # esvio -> esvio-wp1:baseline
#   bash docker/export-images.sh save      # -> docker/images/run-environments/esvio-wp1-baseline-image.tar.gz
#   bash docker/export-images.sh history   # parent/layer report -> docker/images/run-environments/image-history.txt
#
# Order: audit -> (if needed) clean -> audit -> commit -> history -> save.
# Source containers are not modified, except by `clean` (deletes only files
# matching SENSITIVE_RE below, listing them first).
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT="$ROOT/docker/images/run-environments"; mkdir -p "$OUT"
BASE_CT="${BASE_CT:-esvio}"
BASE_TAG=esvio-wp1:baseline
TAR="$OUT/esvio-wp1-baseline-image.tar.gz"

# Paths in the container layer that may hold personal data / credentials.
# /root/.vnc/passwd is left out on purpose: localhost VNC password "esvio" is in the README.
SENSITIVE_RE='^/(root|home/[^/]+)/(\.bash_history|\.python_history|\.zsh_history|\.lesshst|\.viminfo|\.wget-hsts|\.netrc|\.git-credentials|\.gitconfig|\.ssh(/.*)?|\.gnupg(/.*)?|\.docker(/.*)?|\.aws(/.*)?|\.config/gh(/.*)?|\.cache/huggingface/token|\.huggingface/token)$'

# Personal traces in text content. Pass a name/e-mail pattern from outside:
#   AUDIT_EXTRA_RE='firstname|lastname' bash docker/export-images.sh audit
PERSONAL_RE='/Users/|@gmail\.com|hf_[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|BEGIN [A-Z ]*PRIVATE KEY'"${AUDIT_EXTRA_RE:+|$AUDIT_EXTRA_RE}"

live_run(){ docker exec "$1" sh -c "ps -eo args | grep -E '[r]oslaunch|[r]osbag play|[r]un_esvio' " 2>/dev/null | head -3; }

audit_one(){
  local ct="$1" rep="$OUT/audit-$1.txt"
  echo ">>> audit: $ct  (image $(docker inspect -f '{{.Image}}' "$ct"))"
  {
    echo "# container: $ct   image: $(docker inspect -f '{{.Image}}' "$ct")   date: $(date -u +%FT%TZ)"
    echo "## docker diff (A=added C=changed D=deleted), $(docker diff "$ct" | wc -l) lines"
    docker diff "$ct" | awk '{print $2}' | awk -F/ 'NF>3{print "/"$2"/"$3"/"$4; next}{print}' | sort | uniq -c | sort -rn | head -60
    echo "## potentially sensitive paths"
    docker diff "$ct" | awk '{print $2}' | grep -E "$SENSITIVE_RE" || echo "(none)"
    echo "## personal traces in text files under /root and /home (name, /Users/, e-mail, token pattern)"
    local tmp; tmp=$(mktemp -d)
    for d in /root /home /tmp; do docker cp "$ct:$d" - 2>/dev/null | tar -x -C "$tmp" 2>/dev/null || true; done
    docker diff "$ct" | awk '$1!="D"{print $2}' | grep -E '^/(root|home|tmp)/' | while read -r p; do
      [ -f "$tmp$p" ] && LC_ALL=C grep -a -l -E "$PERSONAL_RE" "$tmp$p" >/dev/null 2>&1 && echo "$p"
    done || true
    echo "## size: /root=$(du -sh "$tmp/root" 2>/dev/null | cut -f1)  /tmp=$(du -sh "$tmp/tmp" 2>/dev/null | cut -f1)"
    rm -rf "$tmp"
  } | tee "$rep"
  echo ">>> report: $rep"
}

clean_one(){
  local ct="$1"
  local L; L=$(docker diff "$ct" | awk '$1!="D"{print $2}' | grep -E "$SENSITIVE_RE" || true)
  [ -z "$L" ] && { echo ">>> $ct: no sensitive files to delete"; return; }
  echo ">>> $ct: to delete:"; echo "$L" | sed 's/^/      /'
  docker start "$ct" >/dev/null
  [ -n "$(live_run "$ct")" ] && { echo "ERROR: live run in $ct, left untouched"; exit 1; }
  echo "$L" | while read -r p; do docker exec "$ct" rm -rf -- "$p"; done
  echo ">>> $ct cleaned"
}

commit_one(){
  local ct="$1" tag="$2"
  docker inspect "$tag" >/dev/null 2>&1 && { echo "ERROR: $tag exists, not overwritten"; exit 1; }
  if [ "$(docker inspect -f '{{.State.Running}}' "$ct")" = true ] && [ -n "$(live_run "$ct")" ]; then
    echo "ERROR: live run in $ct; commit pauses the container and breaks the run"; exit 1
  fi
  docker commit -m "visnav WP1 ESVIO delivery: frozen state of container $ct" "$ct" "$tag"
  echo ">>> $ct -> $tag  $(docker inspect -f '{{.Id}}' "$tag")"
}

history_one(){
  local tag="$1" ct="$2"
  echo "######## $tag  (source container: $ct)"
  echo "Id:              $(docker inspect -f '{{.Id}}' "$tag")"
  echo "Created:         $(docker inspect -f '{{.Created}}' "$tag")"
  echo "Parent (inspect): $(docker inspect -f '{{.Parent}}' "$tag")"
  echo "Container image:   $(docker inspect -f '{{.Image}}' "$ct")"
  echo "Image tags:        $(docker image inspect -f '{{join .RepoTags ", "}}' "$(docker inspect -f '{{.Image}}' "$ct")" 2>/dev/null)"
  echo "-- docker history (top 12 layers)"
  docker history --no-trunc --format '{{.ID}}  {{.CreatedAt}}  {{.Size}}  {{.CreatedBy}}' "$tag" | cut -c1-220 | head -12
  echo
}

case "${1:-audit}" in
  audit)   audit_one "$BASE_CT" ;;
  clean)   clean_one "$BASE_CT" ;;
  commit)  commit_one "$BASE_CT" "$BASE_TAG" ;;
  history) { history_one "$BASE_TAG" "$BASE_CT"
             echo "######## known tags"
             docker images --no-trunc --format '{{.Repository}}:{{.Tag}}  {{.ID}}  {{.CreatedAt}}' | grep -E 'esvio' ; } \
           | tee "$OUT/image-history.txt" ;;
  save)    [ -e "$TAR" ] && { echo "ERROR: $TAR exists"; exit 1; }
           echo ">>> saving: $TAR"
           docker save "$BASE_TAG" | gzip -1 > "$TAR.part" && mv "$TAR.part" "$TAR"
           ls -lh "$TAR"; (cd "$OUT" && shasum -a 256 "$(basename "$TAR")" | tee "$(basename "$TAR").sha256") ;;
  *) echo "usage: $0 audit|clean|commit|history|save" >&2; exit 2 ;;
esac
