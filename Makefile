# visnav WP1 -- ESVIO delivery package
#
#   make build                 build the image
#   make save / make load      write / read esvio-wp1-image.tar.gz
#   make smoke                 smoke test, no data needed (< 5 min)
#   make shell                 interactive shell with /ws, /data, /runs mounted
#   make mvsec-f1 | mvsec-f2 | tartanair | tartanground | tartanground-ct050
#                              one experiment end to end
#   make eval RUN=<dir>        evaluate a finished run (dir relative to RUNS_ROOT)
#   make campaign CAMPAIGN=threshold [N=5]
#                              interleaved repeats (experiments/campaigns/matched-runs.sh)
#
# Variables: DATA_ROOT (datasets, required for data targets), RUNS_ROOT (default ./runs),
# RATE (bag playback rate, default 0.3), IMAGE, PLATFORM, CAMPAIGN, N.
#
# The image holds the ESVIO binaries; the package root is mounted read-only at /ws,
# so scripts, launch files and configs always come from this folder.

PLATFORM  ?= linux/amd64
IMAGE     ?= esvio-wp1:latest
IMAGE_TAR ?= esvio-wp1-image.tar.gz
RUNS_ROOT ?= $(CURDIR)/runs
RATE      ?= 0.3
RUN       ?=
CAMPAIGN  ?=
N         ?=
SHA256    := $(shell command -v sha256sum 2>/dev/null || echo "shasum -a 256")
TTY       := $(shell [ -t 0 ] && echo -it || echo -i)

# Image identity is written to every run's meta.json (a container cannot read its own image ID).
# Recursive (=) so docker is only queried by targets that start a container.
# `docker images -q` is used first: `docker image inspect <short tag>` was seen to fail
# intermittently on Docker Desktop 29 (containerd image store).
IMAGE_ID      = $(shell (docker images -q --no-trunc $(IMAGE); docker image inspect -f '{{.Id}}' $(IMAGE)) 2>/dev/null | head -1)
IMAGE_CREATED = $(shell docker image inspect -f '{{.Created}}' $(IMAGE_ID) 2>/dev/null)
IMAGE_ENV = -e ESVIO_IMAGE="$(IMAGE_ID)" -e ESVIO_IMAGE_TAG="$(IMAGE)" -e ESVIO_IMAGE_CREATED="$(IMAGE_CREATED)"

MOUNTS = -v "$(CURDIR)":/ws:ro \
         -v "$(DATA_ROOT)":/data:ro \
         -v "$(DATA_ROOT)/10-interim":/data/10-interim \
         -v "$(DATA_ROOT)/20-processed":/data/20-processed \
         -v "$(RUNS_ROOT)":/runs
DOCKER_RUN = docker run --rm $(TTY) --platform $(PLATFORM) $(IMAGE_ENV) $(MOUNTS) $(IMAGE)

.PHONY: build save load smoke shell mvsec-f1 mvsec-f2 tartanair tartanground tartanground-ct050 \
        eval campaign dirs

build:
	docker build --platform $(PLATFORM) \
		-t $(IMAGE) -f docker/Dockerfile docker

save:
	docker save $(IMAGE) | gzip > $(IMAGE_TAR)
	$(SHA256) $(IMAGE_TAR) > $(IMAGE_TAR).sha256

load:
	$(SHA256) -c $(IMAGE_TAR).sha256
	gunzip -c $(IMAGE_TAR) | docker load

smoke:
	docker run --rm --platform $(PLATFORM) \
		-v "$(CURDIR)":/ws:ro $(IMAGE) bash /ws/tests/smoke/run-smoke.sh

dirs:
	@test -n "$(DATA_ROOT)" || { echo "set DATA_ROOT (see README, Datasets)"; exit 2; }
	@test -n "$(IMAGE_ID)" || { echo "image $(IMAGE) not found: make load (or make build)"; exit 2; }
	mkdir -p "$(DATA_ROOT)/10-interim/tartanair" "$(DATA_ROOT)/10-interim/tartanground" \
	         "$(DATA_ROOT)/20-processed/tartanair" "$(DATA_ROOT)/20-processed/tartanground" \
	         "$(DATA_ROOT)/30-external/mvsec" "$(RUNS_ROOT)"

shell: dirs
	$(DOCKER_RUN) bash

mvsec-f1 mvsec-f2 tartanair tartanground tartanground-ct050: dirs
	$(DOCKER_RUN) bash /ws/scripts/run-experiment.sh $@ $(RATE)

eval: dirs
	@test -n "$(RUN)" || { echo "usage: make eval RUN=<run dir under RUNS_ROOT>"; exit 2; }
	$(DOCKER_RUN) bash /ws/scripts/eval-run.sh $(RUN)

campaign:
	@test -n "$(CAMPAIGN)" || { echo "usage: make campaign CAMPAIGN=threshold [N=5] DATA_ROOT=..."; exit 2; }
	@test -n "$(DATA_ROOT)" || { echo "set DATA_ROOT (see README, Datasets)"; exit 2; }
	DATA_ROOT="$(DATA_ROOT)" RUNS_ROOT="$(RUNS_ROOT)" RATE="$(RATE)" PLATFORM="$(PLATFORM)" \
	IMAGE="$(IMAGE)" bash experiments/campaigns/matched-runs.sh $(CAMPAIGN) $(N)
