# Original run environment (optional)

`esvio-wp1-baseline-image.tar.gz` holds the container in which the reported runs of
`results/results.md` were made, frozen with `docker commit` (not built from the Dockerfile):

| Tag | Source | Used for |
|---|---|---|
| `esvio-wp1:baseline` | `esvio` container, parent `esvio:noetic-gui` | all runs in `results/results.md` |

The delivery image is `../../../esvio-wp1-image.tar.gz`, built from `docker/Dockerfile`. Its ESVIO
source files are byte-identical to this container; this image is kept only to re-run a result in
exactly the original environment.

```bash
sha256sum -c esvio-wp1-baseline-image.tar.gz.sha256 && gunzip -c esvio-wp1-baseline-image.tar.gz | docker load
docker run --rm --platform linux/amd64 -v "$PWD/../../..":/ws:ro esvio-wp1:baseline bash /ws/docker/smoke.sh
```

Reports: `audit-esvio.txt` and `layer-scan-baseline-image.txt` (no personal files or credentials in
the layer), `image-history*.txt` (parents and layers), `smoke-baseline.txt` (`docker/smoke.sh` in this
image: all ROS, ESVIO, esim_py, h5, GUI and launch-file checks pass; the three checks in
section 6b fail because evo, huggingface_hub and the 12 km Python environment exist only in the
delivery image). Use the delivery image for `make smoke` and for new runs.
