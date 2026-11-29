# ESVIO evaluation package (visnav WP1)

Evaluation of ESVIO (event-based stereo visual-inertial odometry; Chen, Guan and Lu, RA-L 2023;
code `arclab-hku/ESVIO`) on MVSEC indoor flying, TartanAir V2 and TartanGround. Where a dataset
has no events, they are synthesized with ESIM (`esim_py` from `uzh-rpg/rpg_vid2e`). The package
holds a reproducible container, the conversion and evaluation scripts, the run configurations
and the results. Datasets are not included.

Accuracy numbers of the campaign runs come from one table, `results/results.md` (52 evaluated runs,
generated from the evo archives by `scripts/results_table.py`; the runs are listed in
`results/reported-runs.txt`). The check runs made with this package are listed in this README; other
values cite their source file. The executive summary and the presentation use the same sources.

```
README.md  LICENSE  third-party.md  Makefile
executive-summary.pdf         one-page executive summary
esvio-wp1-presentation.pptx   results presentation (METU template, 4:3); .pdf: the same slides as PDF
esvio-wp1-image.tar.gz        main container image (GitHub release asset, see Quick start) + .sha256
docker/                       Dockerfile, requirements*.txt, smoke.sh, run.sh, patches/ (config diff of the run container vs upstream)
docker/images/run-environments/   second archive (release asset): the original run container (historical runs only)
config/                       ESVIO configs (esvio_mvsec, esvio_tartanair, esvio_tartanground), runs.yaml
launch/                       headless and RViz launch files
scripts/                      run_esvio.sh, run-experiment.sh, eval-run.sh, health_check.sh, results_table.py, ...
tools/tartanair/              TartanAir V2 download and bag conversion
tools/tartanground/           flow and sweep measurements, event synthesis entry point
tools/esim/                   ESIM event synthesis (frames_to_events.py) and validation tools
tools/12km/                   12 km scenario: sensor budget, trajectory acceptance tests, IMU tests
tools/eval/                   evo settings
experiments/campaigns/        matched-runs.sh (repeat campaigns from this package) and the historical drivers
experiments/interpolation/    linear frame interpolation test
results/                      results.md (the results table), esim-validation.md, interpolation.md, contrast-threshold.md, figures/
docs/                         TartanAir V2 event format and bag conversion (tartanair-event-format.md)
data/datasets.md              dataset sources, sizes, licenses
tests/smoke/                  1.7 MB sample and the smoke test
```

## What runs where

- **Main image** (`esvio-wp1-image.tar.gz`, tag `esvio-wp1:latest`) holds the ESVIO binaries, Ceres,
  ROS Noetic, esim_py, evo and the JSBSim Python environment. It does not hold the project scripts.
- **Project scripts, launch files and configs come from this folder.** Every `make` target mounts the
  package root read-only at `/ws` (`-v $(pwd):/ws:ro`), so `/ws/scripts/...`, `/ws/config/...` and
  `/ws/launch/...` inside the container are the files you see here. Editing a config here changes
  the next run; the image does not need to be rebuilt.
- **Data and outputs** are mounted from the host: `DATA_ROOT` at `/data` (read-only except
  `10-interim/` and `20-processed/`), `RUNS_ROOT` at `/runs` (default `./runs`).
- **Second archive** (`docker/images/run-environments/esvio-wp1-baseline-image.tar.gz`, tag
  `esvio-wp1:baseline`) contains the container in which the historical runs of `results/results.md`
  were made, frozen with `docker commit`. It is only needed to re-run a
  historical result in exactly its original environment. New runs use the main image.

## Requirements

- Docker. x86_64 Linux is recommended.
- Apple Silicon works through x86 emulation (`linux/amd64`); use a bag playback rate of 0.2-0.3 so
  ESVIO keeps up. All reported runs used 0.3 and kept up on an Apple M2 (the run log prints the
  duration against nominal; above 1.1x the run fell behind and is not comparable).
- Disk: main image about 7 GB after loading (2 GB archive). Datasets, per sequence:

| Dataset | Download | Intermediate | Bag |
|---|---|---|---|
| MVSEC indoor_flying1 / 2 (data + GT) | 3.8 GB / 4.7 GB | -- | (the download is the bag) |
| TartanAir V2 GothicIsland P007 | 3.2 GB | 3.4 GB | 6.4 GB |
| TartanGround Downtown P2000, C = 1.03 | 1.5 GB (4 zips) | 4 GB (frames + events) | 7.7 GB |
| TartanGround Downtown P2000, C = 0.50 (threshold experiment) | -- | + 5.9 GB (events) | 18.5 GB |

## Quick start

The two container images are too large for git; they are attached to the GitHub release
(https://github.com/betulkrn/visnav-ESVIO/releases/tag/v1.0) in parts of 450 MB. Download the parts
of the main image into the repository root and join them (the `.sha256` files are already in the
repository; `make load` checks the joined file):

```bash
gh release download v1.0 --repo betulkrn/visnav-ESVIO --pattern 'esvio-wp1-image.tar.gz.part-*'
cat esvio-wp1-image.tar.gz.part-* > esvio-wp1-image.tar.gz && rm esvio-wp1-image.tar.gz.part-*
```

The original run environment (optional) goes next to its checksum file:

```bash
cd docker/images/run-environments
gh release download v1.0 --repo betulkrn/visnav-ESVIO --pattern 'esvio-wp1-baseline-image.tar.gz.part-*'
cat esvio-wp1-baseline-image.tar.gz.part-* > esvio-wp1-baseline-image.tar.gz && rm esvio-wp1-baseline-image.tar.gz.part-*
cd -
```

Without `gh`, download the parts from the release page in a browser, place them at the same paths
and join them with the same `cat` command.

```bash
make load        # checks the SHA-256 of esvio-wp1-image.tar.gz, then docker load
make smoke       # no data needed, < 5 min
```

`make build` builds the same image from `docker/Dockerfile` instead (about 20-25 min under
emulation on an Apple M2 with a fast network; 52 min with slow package downloads). A test
rebuild gave byte-identical ESVIO executables and `libceres.a` (md5) and passed `make smoke`.

`make smoke` checks the environment, converts the sample in `tests/smoke/` to a rosbag, checks the
bag against the ESVIO config, and runs the evaluation chain (TUM conversion + evo) on a **recorded**
ESVIO estimate of the same 1 s window (`tests/smoke/sample-gothic-p007/est.csv`), comparing the ATE
with `tests/smoke/expected-ate.txt`. It does not run ESVIO itself; `make mvsec-f1` (below) is the
end-to-end check. It also tests the 12 km tools and ends with `SMOKE: PASS`.

The ESVIO nodes and `libceres.a` built by `docker/Dockerfile` are byte-identical (md5) to those in
the containers of the second archive.

## Datasets

Datasets live under one root, mounted at `/data` in the container:

```
$DATA_ROOT/30-external/mvsec/              MVSEC bags as downloaded
$DATA_ROOT/10-interim/<set>/<sequence>/    frames, events (h5), imu, poses
$DATA_ROOT/20-processed/<set>/<sequence>.bag
```

`make shell DATA_ROOT=...` creates the folders above (including `10-interim/{tartanair,tartanground}`
and `20-processed/{tartanair,tartanground}`) and opens a shell with `/data` read-only except
`10-interim/` and `20-processed/`, and `/runs` writable. Sources and licenses: `data/datasets.md`.

**MVSEC** (Zhu et al., RA-L 2018; https://visiondata.cis.upenn.edu/mvsec/indoor_flying/), on the host:

```bash
mkdir -p "$DATA_ROOT/30-external/mvsec"
for f in indoor_flying1_data indoor_flying1_gt indoor_flying2_data indoor_flying2_gt; do
  curl -fL -C - -o "$DATA_ROOT/30-external/mvsec/$f.bag" \
      https://visiondata.cis.upenn.edu/mvsec/indoor_flying/$f.bag
done
```

**TartanAir V2** (Hugging Face `theairlabcmu/tartanair2`; events ship with the dataset), in `make shell`:

```bash
mkdir -p /data/10-interim/tartanair /data/20-processed/tartanair
python3 /ws/tools/tartanair/tartanair_fetch_trajectory.py GothicIsland P007 --difficulty easy \
    --out /data/10-interim/tartanair/gothicisland-p007
python3 /ws/tools/tartanair/tartanair_to_bag.py /data/10-interim/tartanair/gothicisland-p007 \
    /data/20-processed/tartanair/gothicisland-p007.bag
```

**TartanGround** (https://huggingface.co/datasets/theairlabcmu/TartanGround; no events, synthesized
with ESIM at contrast threshold C = 1.03), in `make shell`:

```bash
Z=Downtown/Data_anymal/P2000
D=/data/10-interim/tartanground/downtown-p2000
mkdir -p "$D" /data/10-interim/tartanground/raw /data/20-processed/tartanground
hf download theairlabcmu/TartanGround --repo-type dataset --local-dir /data/10-interim/tartanground/raw \
    --include "$Z/image_lcam_front.zip" "$Z/image_rcam_front.zip" "$Z/imu.zip" "$Z/metadata.zip"
for z in image_lcam_front image_rcam_front imu metadata; do
  unzip -q -o /data/10-interim/tartanground/raw/$Z/$z.zip -d "$D"; done
for cam in lcam rcam; do
  python3 /ws/tools/esim/frames_to_events.py $D/image_${cam}_front $D/imu/cam_time.npy \
      $D/events_${cam}_front.h5 --cp 1.03 --cn 1.03
done
python3 /ws/tools/tartanair/tartanair_to_bag.py "$D" /data/20-processed/tartanground/downtown-p2000.bag
```

Bag conversion writes one ROS message per event and is slow (Apple M2, emulation): 77 min for
TartanAir P007; for TartanGround P2000 the event synthesis takes 3.5 min and the bag 61 min. Both
chains above reproduce the bags used for the reported results byte for byte.

## Pipeline

One command per step, inside `make shell`, shown for TartanGround:

| Step                          | Command                                                                                           |
| ----------------------------- | ------------------------------------------------------------------------------------------------- |
| data -> intermediate (events) | `python3 /ws/tools/esim/frames_to_events.py <frames> <cam_time.npy> <out.h5> --cp 1.03 --cn 1.03` |
| intermediate -> bag           | `python3 /ws/tools/tartanair/tartanair_to_bag.py <sequence dir> <out.bag>`                        |
| bag check                     | `python3 /ws/scripts/check_bag.py <bag> esvio_tartanground`                                       |
| ESVIO                         | `bash /ws/scripts/run_esvio.sh <bag> 0.3 /ws/launch/esvio_tartanground_headless.launch <EXP-ID>`  |
| health check                  | `bash /ws/scripts/health_check.sh /runs/<EXP-ID>`                                                 |
| evaluation                    | `bash /ws/scripts/eval-run.sh <EXP-ID>`                                                           |

`make mvsec-f1 | mvsec-f2 | tartanair | tartanground | tartanground-ct050` run the last three steps in
one go and print ATE SE3 RMSE, its share of the GT path length, ATE Sim3 and RPE (also written to
`<run>/eval/summary.txt`). `make eval RUN=<EXP-ID>` re-runs the evaluation of an existing run.
Evaluation uses evo with SE3 Umeyama alignment (no scale correction), 20 ms association tolerance;
`% of path` = ATE RMSE / GT path length.

**Run metadata.** Every run folder has a `meta.json` with the image ID and tag the run used
(`env.image_id`, `env.image_tag`; passed in by `make`, `matched-runs.sh` and `docker/run.sh`, since
a container cannot read its own image ID), the launch file, the config named by the launch file and
the config ESVIO actually read (`config.source`, `config.used`, `config.used_sha256`), the playback
rate, and the wall-clock duration against nominal. `code.git_hash` is the commit of the package
(a clone of this repository) at the start of the run, or `null` outside a git checkout.

**Evaluation failures.** `eval-run.sh` stops with a non-zero exit code if any evo metric (APE SE3,
APE Sim3, RPE 1 s, RPE 10 m) fails or does not write its zip. Outputs of an earlier evaluation of the
same run are moved to `eval/_previous-<UTC time>/` first, so a failed evaluation never leaves older
zips in place that look like new results.

## Reproducing the results

```bash
make mvsec-f1     DATA_ROOT=... RATE=0.3
make mvsec-f2     DATA_ROOT=... RATE=0.3
make tartanair    DATA_ROOT=... RATE=0.3
make tartanground DATA_ROOT=... RATE=0.3
```

ESVIO runs are not bit-reproducible: the same bag, config and image give a different trajectory on every run
(see Known issues). The table below lists the **historical observations** from `results/results.md`.
They describe what earlier runs gave; they are not acceptance bounds, and a single new run can fall
outside them.

| Experiment | Historical observations (ATE SE3 RMSE) | Runs in `results/results.md` |
|---|---|---|
| MVSEC indoor_flying1 | 0.435-0.553 m (1.63-2.07 % of path); campaign means 0.480 m and 0.541 m | `EXP-2026-09-30-mvsec-f1-esvio` (0.454 / 0.435 / 0.551), `EXP-2026-10-01-mvsec-f1-esvio` (0.533 / 0.537 / 0.553) |
| MVSEC indoor_flying2 | 0.720-0.880 m (1.96-2.39 %) | `EXP-2026-09-30-mvsec-f2-esvio`, n = 3 |
| TartanAir V2 GothicIsland P007 | 0.256-0.260 m (0.10-0.11 %) | `EXP-2026-09-30-ta-gothic-p007`, n = 3 |
| TartanGround Downtown P2000, C = 1.03 | 0.75-8.98 % of path, median 1.97 % | four campaigns, n = 14: `EXP-2026-09-28-02`, `EXP-2026-10-01-tg-esvio-{r03,r03b,r03d}` |

Check runs with this package, made in two sessions before delivery (Apple M2, emulation, `RATE=0.3`,
all runs kept up: duration 1.00-1.01x nominal). These are not part of the 52-run table:

| Check | Experiment | `esvio-wp1:latest` (main image) | original run environment |
|---|---|---|---|
| first | MVSEC indoor_flying1 | 0.467 m (1.75 %), 0.536 m (2.01 %) | 0.533 m (1.99 %) |
| first | MVSEC indoor_flying2 | 0.716 m (1.95 %) | -- |
| first | TartanAir V2 GothicIsland P007 | 0.256 m (0.11 %) | -- |
| first | TartanGround Downtown P2000 | 28.5 m (19.95 %, diverged), 1.56 m (1.09 %) | 4.22 m (2.95 %) |
| second | MVSEC indoor_flying1 (`make mvsec-f1`, 980 poses) | **0.596 m (2.23 %)**, above the historical range | -- |
| second | MVSEC indoor_flying1 (`make mvsec-f1`, 980 poses, repeat) | 0.531 m (1.99 %) | -- |
| second | TartanGround Downtown P2000, C = 1.03 (`make campaign CAMPAIGN=threshold N=1`) | 1.194 m (0.84 %), 1.008x nominal | -- |
| second | MVSEC indoor_flying2 (`make mvsec-f2`) | **0.976 m (2.66 %)**, above the historical range | -- |
| second | TartanAir V2 GothicIsland P007 (`make tartanair`) | **0.272 m (0.11 %)**, above the historical range | -- |
| second | TartanGround Downtown P2000 (`make tartanground`) | 1.839 m (1.29 %) | -- |

In the second check, three of the six runs were above the historical range: MVSEC indoor_flying1
0.596 m (0.043 m above), indoor_flying2 0.976 m (0.096 m above) and TartanAir P007 0.272 m (0.012 m
above); all kept up with playback (1.00-1.01x). The historical ranges come from three runs per
campaign and do not bound new runs. The first TartanGround run of
the first check diverged (2.16 m jump between consecutive poses, flagged by `health_check.sh`); the repeat
was in range. Judge a setup on several runs, especially on TartanGround.

**Literature comparison.** Chen et al. (RA-L 2023, Table II) report the **MPE** (mean position error /
path length, SE3 alignment) on MVSEC: 0.94 % (indoor_flying1) and 1.00 % (indoor_flying2). Computed
here as ATE mean / GT path (the paper does not define the normalization), this setup gives 1.45-1.87 %
(indoor_flying1, n = 6) and 1.77-2.11 % (indoor_flying2, n = 3); per-run values are in
`results/results.md` (Notes, "MVSEC: comparison with the published MPE").
The `% of path` columns in this README and in `results/results.md` use **ATE RMSE / GT path length**,
which is larger than MPE for the same run (indoor_flying1: 1.63-2.07 %). Do not compare one with the
other.

## Threshold experiment

The contrast-threshold experiment is repeated from this folder with `make campaign`
(`experiments/campaigns/matched-runs.sh`). Arms are interleaved (arm 1 / r1, arm 2 / r1, arm 1 / r2,
...) so that machine drift is spread over all arms; each repeat is a fresh `docker run --rm`; outputs
go to `$RUNS_ROOT/EXP-<date>-<key>/r<i>/`, where `<key>` is the manifest key of the historical arm in
`config/runs.yaml`. Existing run folders are never overwritten (a second campaign on the same day
skips arms that already exist).

**1. Build the C = 0.50 TartanGround bag** (after the C = 1.03 chain above; in `make shell`; events
about 8 min, bag about 4 h under emulation):

```bash
D=/data/10-interim/tartanground/downtown-p2000
E=/data/10-interim/tartanground/downtown-p2000-ct050
mkdir -p "$E" /data/20-processed/tartanground
for n in image_lcam_front image_rcam_front imu pose_lcam_front.txt; do ln -sfn "$D/$n" "$E/$n"; done
for cam in lcam rcam; do
  python3 /ws/tools/esim/frames_to_events.py $D/image_${cam}_front $D/imu/cam_time.npy \
      $E/events_${cam}_front.h5 --cp 0.50 --cn 0.50 --chunk 48
done
python3 /ws/tools/tartanair/tartanair_to_bag.py "$E" /data/20-processed/tartanground/downtown-p2000-ct050.bag
```

`--chunk 48` is the chunk size used for the reported C = 0.50 events (it keeps esim_py within the
container's memory at this event density).

**2. Threshold experiment** (C = 0.50 vs C = 1.03, main image, n = 5 + 5, about 1.5 h):

```bash
make campaign CAMPAIGN=threshold N=5 DATA_ROOT=...
```

**Note (second check, one repeat of each arm with the main image):** the C = 1.03 run kept up
(1.008x nominal, 0.84 % of path, inside the historical range). The C = 0.50 run shows 9.98x nominal
because the host (an Apple M2 laptop) went to sleep with the lid closed for about 69 minutes during the
run; played alone, the same bag kept up (1.04x). That run is not counted. Check `timing.slowdown_ratio`
in each run's `meta.json`, exclude runs above 1.1x, and keep the host awake during campaigns.

The campaign prints a summary and writes
`$RUNS_ROOT/matched-runs-<date>-<campaign>.log`; `python3 scripts/results_table.py --runs-root $RUNS_ROOT
--out <file>` tabulates the new runs in the same format as `results/results.md`.

`experiments/campaigns/rerun.sh`, `rerun_all.sh` and `matched_campaign*.sh` are the historical
drivers. They need the original git workspace and its persistent container; without them,
`rerun.sh --dry-run` prints the plan and a real run stops with a pointer to `make campaign`.

## Calibration notes

- **Frames.** TartanAir V2 and TartanGround poses and IMU are in a NED-style body frame (x forward,
  y right, z down); images are in the optical frame (x right, y down, z forward):
  `x_opt = y_body, y_opt = z_body, z_opt = x_body`. The IMU frame coincides with the left camera
  (translation 0), the right camera is 0.25 m along optical x (`Trl = [-0.25, 0, 0]`).
- **R_body_cam.** With `T_camera_imu: 1`, ESVIO inverts `extrinsicRotation`, so that matrix holds
  R_cam_body `[[0,1,0],[0,0,1],[1,0,0]]`, while `body_T_cam1` holds R_body_cam (not inverted); the
  two are transposes on purpose. The permutation was found by testing all 24 axis permutations
  against essential-matrix motion (2.9 deg residual vs 19.9 deg for the runner-up,
  `tools/tartanair/find_cam_body_rotation.py`). The wrong direction initializes at a negative
  scale; identity extrinsics diverged to 31 km on P007.
- **estimate_extrinsic.** TartanAir: 0 (exact). TartanGround: 1, because the IMU orientation file
  disagrees with the camera by 1.5-2.6 deg. MVSEC: 1 (upstream config). In both cases the
  `extrinsic_parameter.csv` written by ESVIO is the transpose of the initial guess (differences
  below 1e-10), so the extrinsics are effectively fixed.
- **IMU noise.** TartanAir / TartanGround IMU is noise-free ground truth. The noise values are
  optimizer weights and stay at the MVSEC values: `acc_n 0.1, gyr_n 0.025, acc_w 0.001,
  gyr_w 2.0e-5`. Near-true values (0.01 / 0.001 / 1e-4 / 1e-6) made initialization converge at
  scale 0.48 with gravity 15 deg off.
- **Time.** TartanAir pose files have no timestamps: row i belongs to `imu/cam_time.npy[i]`; bag
  time = 1735689600 s + t (`tartanair_to_bag.py`). MVSEC uses `estimate_td: 1`, the synthetic sets 0.

## Known issues

- **Run-to-run variability.** ESVIO is not bit-reproducible: the same bag and config give different
  trajectories. In one MVSEC indoor_flying1 pair at rate 0.01 the first pose timestamp was the same,
  but the first pose already differed by 1.34 mm in x, so the difference appears at initialization
  rather than accumulating. Spread within a campaign is 1.04-1.27x on MVSEC indoor_flying1 and
  1.45-6.85x on TartanGround with C = 1.03 (12.6x in the C = 0.50 arm). Timing, message loss, solver
  budget and machine load were tested (n = 2-3 per arm); none explained the spread. The root cause
  is open. One untested candidate is the marginalization: `parameter_block_idx` is an
  `unordered_map` keyed by memory address, so with ASLR the Hessian block order can change per run.
  Report ranges, not single runs.
- **Contrast threshold on TartanGround.** C = 0.50 gave a lower median than C = 1.03 (1.63 vs 2.03 %
  of path, a difference of 0.40 percentage points, n = 5 per arm), but the ranges overlap completely
  (0.67-8.40 % and 1.29-4.40 %; exact Mann-Whitney p = 0.548). These runs do not show an advantage of
  either threshold.
- **ESIM from 10 Hz frames.** Events synthesized from 10 Hz images carry no motion inside a frame
  interval (sweep test: 0 px vs 248 px for the dataset's own events from 1000 Hz frames). Event
  counts and edges are preserved, and ESVIO's ATE on P007 with synthesized events stays within the
  run-to-run spread of the dataset events (median ATE ratio 1.002, n = 3 per arm), but P007 does not
  stress ESVIO. Details: `results/esim-validation.md`. Linear frame interpolation does not help
  (identical event sets for k = 1/2/4; `results/interpolation.md`).
- **Pilot values.** Single pilot runs from September 2026 (MVSEC 0.390 m and 0.940 m, GothicIsland
  0.251 m, TartanGround 1.95 %) are superseded by the repeated runs in `results/results.md`.
- **12 km chain incomplete.** `tools/12km/` has the sensor budget (`sensor_budget.py`,
  `scenarios-12km.yaml`), IMU behaviour tests on JSBSim (`ek-imu-testleri/`) and the acceptance
  tests for a JSBSim trajectory in aerialsynth CSV layout (`r1_kabul_testleri.py`). The trajectory
  generator and the renderer are not part of this package: aerialsynth is an external dependency
  (not included), and there is no 12 km dataset and no ESVIO result at this altitude yet.

  ```bash
  make shell DATA_ROOT=...
  python3 /ws/tools/12km/sensor_budget.py                     # default: tools/12km/scenarios-12km.yaml
  python-12km /ws/tools/12km/ek-imu-testleri/t1_yerde_duran_imu.py
  python-12km /ws/tools/12km/ek-imu-testleri/t3_anlik_vs_aralik_ortalamasi.py
  python-12km /ws/tools/12km/r1_kabul_testleri.py --help     # needs a trajectory CSV from the external chain
  ```
  `python-12km` is the image's Python 3.12 with jsbsim 1.3.3 (ROS Noetic ships Python 3.8).

## License and third-party code

The package is GPL-3.0 (`LICENSE`), as a derivative of ESVIO. ESVIO itself, Ceres, esim_py and the
Python packages are not vendored: the Dockerfile fetches them at fixed versions
(`third-party.md`, `docker/requirements*.txt`). aerialsynth is external and not included.

## References

- P. Chen, W. Guan, P. Lu, "ESVIO: Event-based Stereo Visual Inertial Odometry," IEEE Robotics and
  Automation Letters, 2023. Code: https://github.com/arclab-hku/ESVIO
- A. Z. Zhu et al., "The Multivehicle Stereo Event Camera Dataset: An Event Camera Dataset for 3D
  Perception," IEEE Robotics and Automation Letters, 2018 (MVSEC).
- W. Wang et al., "TartanAir: A Dataset to Push the Limits of Visual SLAM," IROS 2020; TartanAir V2:
  https://huggingface.co/datasets/theairlabcmu/tartanair2
- TartanGround (AirLab, Carnegie Mellon University, 2025): https://huggingface.co/datasets/theairlabcmu/TartanGround
- H. Rebecq, D. Gehrig, D. Scaramuzza, "ESIM: an Open Event Camera Simulator," CoRL 2018;
  D. Gehrig et al., "Video to Events: Recycling Video Datasets for Event Cameras," CVPR 2020
  (`esim_py`, https://github.com/uzh-rpg/rpg_vid2e).
- M. Grupp, evo: Python package for the evaluation of odometry and SLAM, https://github.com/MichaelGrupp/evo
- JSBSim flight dynamics model, https://github.com/JSBSim-Team/jsbsim
