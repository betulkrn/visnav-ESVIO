#!/usr/bin/env bash
# Create/start the ESVIO container with the package, data and runs mounted.
#
# Usage:
#   ./run.sh              # create the container (if missing) and open a shell
#   ./run.sh --recreate   # recreate from the image (no data loss: everything
#                         # lives in the mounted host folders)
#   ./run.sh --exec CMD   # run one command in the running container
#
# Mounts:
#   <package root>  -> /ws     code, writable
#   $DATA_ROOT      -> /data   data, read-only (00-raw must stay untouched)
#     10-interim and 20-processed are nested writable mounts: tartanair_to_bag.py
#     needs ROS (the container) and writes bags to 20-processed.
#     00-raw and 30-external stay read-only.
#   $RUNS_ROOT      -> /runs   run outputs, writable
#
# Ports:
#   6080  noVNC (browser) -> http://localhost:6080/vnc.html?resize=scale&autoconnect=1&password=esvio
#   5900  VNC (macOS Screen Sharing, password: esvio; switch to "Control" mode)
#
# The container is persistent (no --rm): installed packages and builds are kept.
# If Docker Desktop quits, the container shows "Exited (255)";
# `docker start esvio` restores it.
set -euo pipefail

IMAGE_TAG="${IMAGE_TAG:-esvio-wp1:latest}"
NAME="${NAME:-esvio}"

# Package root = parent of docker/
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WS_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
DATA_ROOT="${DATA_ROOT:?DATA_ROOT not set: data root folder (30-data layout)}"
RUNS_ROOT="${RUNS_ROOT:?RUNS_ROOT not set: run outputs folder}"

for d in "${WS_DIR}" "${DATA_ROOT}" "${RUNS_ROOT}"; do
    [[ -d "$d" ]] || { echo "Error: folder missing: $d"; exit 1; }
done

ARCH_FLAG=""
if [[ "$(uname -m)" == "arm64" || "$(uname -m)" == "aarch64" ]]; then
    ARCH_FLAG="--platform=linux/amd64"   # no arm64 ROS Noetic images
fi

create() {
    echo ">>> Creating container: ${NAME}  (image: ${IMAGE_TAG})"
    echo "    /ws   <- ${WS_DIR}"
    echo "    /data <- ${DATA_ROOT}   (read-only; 10-interim + 20-processed writable)"
    echo "    /runs <- ${RUNS_ROOT}"
    # Image identity for meta.json (scripts/run_esvio.sh). If you `docker commit`
    # this container, recreate it from the new image so the ID stays correct.
    local image_id image_created
    image_id="$({ docker images -q --no-trunc "${IMAGE_TAG}"; docker image inspect -f '{{.Id}}' "${IMAGE_TAG}"; } 2>/dev/null | grep -m1 .)"
    image_created="$(docker image inspect -f '{{.Created}}' "${image_id}")"
    docker run -dit ${ARCH_FLAG} \
        --name "${NAME}" \
        -e ESVIO_IMAGE="${image_id}" -e ESVIO_IMAGE_TAG="${IMAGE_TAG}" \
        -e ESVIO_IMAGE_CREATED="${image_created}" \
        -p 5900:5900 -p 6080:6080 \
        -v "${WS_DIR}:/ws" \
        -v "${DATA_ROOT}:/data:ro" \
        -v "${DATA_ROOT}/10-interim:/data/10-interim" \
        -v "${DATA_ROOT}/20-processed:/data/20-processed" \
        -v "${RUNS_ROOT}:/runs" \
        "${IMAGE_TAG}" >/dev/null
}

case "${1:-}" in
  --recreate)
      docker rm -f "${NAME}" >/dev/null 2>&1 || true
      create
      echo ">>> Ready. Enter: docker exec -it ${NAME} bash"
      ;;
  --exec)
      shift
      docker start "${NAME}" >/dev/null 2>&1 || true
      docker exec -it "${NAME}" bash -lc "$*"
      ;;
  *)
      if ! docker inspect "${NAME}" >/dev/null 2>&1; then
          create
      else
          docker start "${NAME}" >/dev/null 2>&1 || true
      fi
      echo ">>> Container ready. Example run:"
      echo "    docker exec -it ${NAME} bash -c 'bash /ws/scripts/run_esvio.sh \\"
      echo "        /data/30-external/mvsec/indoor_flying1_data.bag 0.5 \\"
      echo "        /ws/launch/esvio_mvsec_headless.launch EXP-00XX-description'"
      docker exec -it "${NAME}" bash
      ;;
esac
