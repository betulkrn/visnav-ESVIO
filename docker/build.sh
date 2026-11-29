#!/usr/bin/env bash
# Build the ESVIO Docker image.
# Usage: ./build.sh [image-tag]   (default tag: esvio-wp1:src)

set -euo pipefail

IMAGE_TAG="${1:-esvio-wp1:latest}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo ">>> Building Docker image: ${IMAGE_TAG}"
echo ">>> Build context: ${SCRIPT_DIR}"
echo ">>> This will take a while (Ceres + a full catkin build of ESVIO)."

# --progress=plain shows full build output (helpful if catkin fails).
# Add --platform=linux/amd64 on Apple Silicon to force the x86_64 ROS image
# (the noetic images are not published natively for arm64).
ARCH_FLAG=""
if [[ "$(uname -m)" == "arm64" || "$(uname -m)" == "aarch64" ]]; then
    echo ">>> Detected ARM host. Forcing --platform=linux/amd64 (will use emulation; slower)."
    ARCH_FLAG="--platform=linux/amd64"
fi

docker build ${ARCH_FLAG} --progress=plain -t "${IMAGE_TAG}" "${SCRIPT_DIR}"

echo ""
echo ">>> Done. Run with:"
echo "    IMAGE_TAG=${IMAGE_TAG} ./run.sh"
