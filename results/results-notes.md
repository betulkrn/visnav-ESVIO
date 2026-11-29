## Notes

Spread is the ratio of the worst to the best ATE SE3 RMSE within one campaign. The commit
column refers to the development repository, which is not published; `DIRTY` marks runs that
were started with uncommitted changes in that tree.

### Arms in the table

| Manifest key | Difference from the reference arm | Purpose |
|---|---|---|
| `mvsec-f1-esvio`, `mvsec-f2-esvio` | none (upstream MVSEC config, output path only) | reference |
| `mvsec-f1-esio` | `system_mode: 0`, `loop_closure: 0` (events + IMU, no images) | ablation |
| `mvsec-f1-esio-upstream` | ESIO arm with the upstream `esio.yaml` values (motion correction off, IMU noise doubled) | ablation |
| `mvsec-f1-longsolver` | `max_solver_time` 0.04 -> 10.0 | spread diagnosis |
| `mvsec-f1-nomc` | `Do_motion_correction: 0` | spread diagnosis |
| `mvsec-f1-rate005`, `mvsec-f1-rate001` | playback rate 0.05 / 0.01 | spread diagnosis |
| `*-rviz` | RViz instead of headless | visualization check |
| `ta-gothic-p007`, `ta-gothic-p007-esim` | dataset events / events synthesized with `esim_py` (C = 0.8922) | ESIM validation |
| `EXP-2026-09-28-02`, `tg-esvio-r03`, `r03b`, `r03d` | none (C = 1.03) | TartanGround repeats |
| `tg-esvio-ct050-r03` | events synthesized with C = 0.50; run interleaved with `r03d` | contrast threshold |

### MVSEC: comparison with the published MPE

Chen et al. (RA-L 2023, Table II) report the mean position error (MPE) on MVSEC with evo and
SE3 alignment. The normalization is not defined in the paper; here MPE is taken as
ATE mean / GT path length (26.72 m for indoor_flying1, 36.76 m for indoor_flying2).

| Sequence | Published | This work, per run | Ratio of means |
|---|---|---|---|
| indoor_flying1 | 0.94 % | 30 Sep: 1.50 / 1.45 / 1.87 %; 1 Oct: 1.82 / 1.83 / 1.87 % (mean 1.72 %) | ~1.8x |
| indoor_flying2 | 1.00 % | 2.11 / 2.09 / 1.77 % (mean 1.99 %) | ~2.0x |

The values are of the same order as the published ones. Possible reasons for the remaining
gap are the emulated x86 setup at playback rate 0.3, the run-to-run spread, and the fact that
the paper does not state whether a single run or an average is reported.

### ESIO ablation (MVSEC indoor_flying1)

Without images (ESIO), ATE SE3 RMSE was 2.408-2.514 m (9.01-9.41 % of path, path ratio 1.53),
against 0.435-0.551 m for ESVIO in the same campaign, about five times larger. All three ESIO
runs initialized. With the upstream `esio.yaml` values, two of three runs diverged
(939.4 m, 1.12 m and 39.8 m).

### RViz and headless runs

The three RViz runs (MVSEC f1 0.545 m, f2 0.720 m, TartanAir P007 0.255 m) lie within or within
0.001 m of the headless ranges of the same campaign. No effect of visualization was observed.

### Run-to-run spread

| Data | Campaign | n | Spread |
|---|---|---|---|
| MVSEC indoor_flying1 | 30 Sep / 1 Oct | 3 / 3 | 1.27x / 1.04x |
| MVSEC indoor_flying2 | 30 Sep | 3 | 1.22x |
| TartanAir P007 | dataset events / `esim_py` events | 3 / 3 | 1.02x / 1.04x |
| TartanGround P2000, C = 1.03 | 28 Sep / r03 / r03b / r03d | 3 / 3 / 3 / 5 | 6.85x / 1.45x / 4.57x / 3.40x |
| TartanGround P2000, C = 0.50 | ct050-r03 | 5 | 12.6x |

The estimator output was never bit-identical between runs (the md5 of
`esvio_result_no_loop.csv` differed in every pair checked). In the two `rate001` runs the first
pose timestamp was identical (1504645181845680128), but the first pose already differed by
1.34 mm in x (-0.02421 vs -0.02287 m). The difference is therefore present at initialization
rather than accumulated along the trajectory.

The following mechanisms were tested (n = 2-3 per arm) and did not explain the spread:

| Mechanism | Observation |
|---|---|
| Playback timing | spread 1.27x / 1.02x / 1.02x at rate 0.3 / 0.05 / 0.01; MPE mean 1.84 % at rate 0.3 and 1.87 % at rate 0.01 on the same day |
| Message loss | 980 poses at all three rates |
| Solver time budget | `max_solver_time` 10.0: 1.20x |
| Tracker-estimator feedback | `Do_motion_correction: 0`: 1.14x, mean 0.488 m vs 0.480 m |
| Machine load | TartanGround under concurrent load 1.45x, on an idle machine 4.57x; the only run that fell behind playback (2.06x nominal) gave the lowest ATE of its campaign |

Campaign means also drift: MVSEC indoor_flying1 gave 0.480 m on 30 Sep and 0.541 m on 1 Oct with
the same bag, config and image. Arms are therefore compared only when run interleaved in one
session (`make campaign`).

Untested candidates are the address-keyed `unordered_map` (`parameter_block_idx`) in the
marginalization, whose iteration order can change from run to run under ASLR, and unseeded
random number generators in the feature tracker and in the five-point solver. Replacing the
map with `std::map` and rebuilding would test the first one.

### Contrast threshold (TartanGround P2000)

The two arms were run interleaved in one session (n = 5 + 5, slowdown 1.008-1.017 of nominal).

| Arm | Events (lcam) | ATE RMSE / GT path, sorted | Median | Mean |
|---|---|---|---|---|
| C = 0.50 | 668 M (12.6 ev/px/s) | 0.67 / 1.17 / 1.63 / 1.92 / 8.40 % | 1.63 % | 2.76 % |
| C = 1.03 | 275 M (5.20 ev/px/s) | 1.29 / 1.34 / 2.03 / 2.24 / 4.40 % | 2.03 % | 2.26 % |

Exact two-sided Mann-Whitney test: p = 0.548. C = 0.50 gave the lower median, but the ranges
overlap completely; with n = 5 + 5 no advantage of either threshold is shown. The within-arm
spread is larger than the difference between the arms.

### Memory limit of the bag converter

`tools/tartanair/tartanair_to_bag.py` loads all events of one camera into memory (about
12.9 bytes per event). At C = 0.50 the peak resident memory was 8.45 GB against a container limit
of 9.7 GB. C = 0.20 (about 2.1 G events per camera, estimated) would need about 27.5 GB and was
not converted. Reading the events in chunks through `ms_to_idx` would remove this limit.
