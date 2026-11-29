# Rerun results

> **GENERATED FILE** -- do not edit by hand.
> Regenerate with: `python3 scripts/results_table.py`
>
> Numbers are read from `stats.json` in evo's `--save_results` zips.
> Alignment: **SE3** = rigid Umeyama (no scale correction, primary number);
> **Sim3** = Umeyama with scale. The difference between them is the scale error.
> RPE: `--pose_relation trans_part`, delta 1 s and delta 10 m.
> Run format and conversion: [docs/tartanair-event-format.md](../docs/tartanair-event-format.md)

## Results

| Run | mode | commit | rate | event C | ATE SE3 RMSE [m] | %path | ATE Sim3 RMSE [m] | RPE 1 s RMSE [m] | RPE 10 m RMSE [m] | path ratio | poses |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `EXP-2026-09-28-02/r1` | headless | 381aca8 **DIRTY** | 0.30 | 1.03 | 1.216 | 0.85 % | 1.085 | 0.170 | 1.042 | 1.018 | 1241 |
| `EXP-2026-09-28-02/r2` | headless | 381aca8 **DIRTY** | 0.30 | 1.03 | 2.810 | 1.97 % | 0.862 | 0.239 | 1.283 | 1.092 | 1247 |
| `EXP-2026-09-28-02/r3` | headless | 381aca8 **DIRTY** | 0.30 | 1.03 | 8.329 | 5.83 % | 2.362 | 0.666 | 3.242 | 1.299 | 1247 |
| `EXP-2026-09-30-mvsec-f1-esio/r1` | headless | 67a7e65 | 0.30 | real | 2.514 | 9.41 % | 1.325 | 0.465 | 3.292 | 1.547 | 904 |
| `EXP-2026-09-30-mvsec-f1-esio/r2` | headless | 67a7e65 | 0.30 | real | 2.408 | 9.01 % | 1.301 | 0.424 | 3.517 | 1.490 | 904 |
| `EXP-2026-09-30-mvsec-f1-esio/r3` | headless | 67a7e65 | 0.30 | real | 2.477 | 9.27 % | 1.326 | 0.473 | 3.213 | 1.526 | 904 |
| `EXP-2026-09-30-mvsec-f1-esio-upstream/r1` | headless | 67a7e65 | 0.30 | real | 939.429 | 3516.22 % | 1.587 | 77.384 | 14.102 | 134.638 | 904 |
| `EXP-2026-09-30-mvsec-f1-esio-upstream/r2` | headless | 67a7e65 | 0.30 | real | 1.120 | 4.19 % | 0.799 | 0.476 | 2.905 | 1.585 | 904 |
| `EXP-2026-09-30-mvsec-f1-esio-upstream/r3` | headless | 67a7e65 | 0.30 | real | 39.821 | 149.05 % | 1.520 | 4.649 | 8.735 | 9.696 | 904 |
| `EXP-2026-09-30-mvsec-f1-esvio/r1` | headless | 67a7e65 | 0.30 | real | 0.454 | 1.70 % | 0.452 | 0.110 | 0.535 | 0.943 | 980 |
| `EXP-2026-09-30-mvsec-f1-esvio/r2` | headless | 67a7e65 | 0.30 | real | 0.435 | 1.63 % | 0.434 | 0.120 | 0.665 | 0.942 | 980 |
| `EXP-2026-09-30-mvsec-f1-esvio/r3` | headless | 67a7e65 | 0.30 | real | 0.551 | 2.06 % | 0.551 | 0.119 | 0.894 | 0.937 | 980 |
| `EXP-2026-09-30-mvsec-f1-longsolver/r1` | headless | 008ea33 | 0.30 | real | 0.514 | 1.93 % | 0.513 | 0.109 | 0.862 | 0.918 | 980 |
| `EXP-2026-09-30-mvsec-f1-longsolver/r2` | headless | 008ea33 | 0.30 | real | 0.429 | 1.61 % | 0.429 | 0.102 | 0.459 | 0.960 | 982 |
| `EXP-2026-09-30-mvsec-f1-rate005/r1` | headless | 67a7e65 | 0.05 | real | 0.549 | 2.05 % | 0.549 | 0.120 | 0.868 | 0.941 | 980 |
| `EXP-2026-09-30-mvsec-f1-rate005/r2` | headless | 67a7e65 | 0.05 | real | 0.537 | 2.01 % | 0.537 | 0.118 | 0.883 | 0.931 | 980 |
| `EXP-2026-09-30-mvsec-f1-rviz` | rviz | 67a7e65 | 0.30 | real | 0.545 | 2.04 % | 0.545 | 0.118 | 0.891 | 0.935 | 980 |
| `EXP-2026-09-30-mvsec-f2-esvio/r1` | headless | 67a7e65 | 0.30 | real | 0.880 | 2.39 % | 0.880 | 0.177 | 0.901 | 0.819 | 1129 |
| `EXP-2026-09-30-mvsec-f2-esvio/r2` | headless | 67a7e65 | 0.30 | real | 0.862 | 2.34 % | 0.862 | 0.177 | 0.423 | 0.817 | 1129 |
| `EXP-2026-09-30-mvsec-f2-esvio/r3` | headless | 67a7e65 | 0.30 | real | 0.720 | 1.96 % | 0.715 | 0.178 | 0.821 | 0.838 | 1129 |
| `EXP-2026-09-30-mvsec-f2-rviz` | rviz | 67a7e65 | 0.30 | real | 0.720 | 1.96 % | 0.719 | 0.179 | 0.748 | 0.857 | 1129 |
| `EXP-2026-09-30-ta-gothic-p007/r1` | headless | 67a7e65 | 0.30 | native | 0.259 | 0.11 % | 0.252 | 0.036 | 0.104 | 0.982 | 1058 |
| `EXP-2026-09-30-ta-gothic-p007/r2` | headless | 67a7e65 | 0.30 | native | 0.256 | 0.10 % | 0.249 | 0.036 | 0.105 | 0.982 | 1058 |
| `EXP-2026-09-30-ta-gothic-p007/r3` | headless | 67a7e65 | 0.30 | native | 0.260 | 0.11 % | 0.253 | 0.037 | 0.112 | 0.982 | 1058 |
| `EXP-2026-09-30-ta-gothic-rviz` | rviz | 67a7e65 | 0.30 | native | 0.255 | 0.10 % | 0.248 | 0.036 | 0.105 | 0.982 | 1058 |
| `EXP-2026-10-01-mvsec-f1-esvio/r1` | headless | e5db5b3 | 0.30 | real | 0.533 | 2.00 % | 0.533 | 0.109 | 0.891 | 0.933 | 980 |
| `EXP-2026-10-01-mvsec-f1-esvio/r2` | headless | e5db5b3 | 0.30 | real | 0.537 | 2.01 % | 0.537 | 0.114 | 0.888 | 0.935 | 980 |
| `EXP-2026-10-01-mvsec-f1-esvio/r3` | headless | e5db5b3 | 0.30 | real | 0.553 | 2.07 % | 0.553 | 0.118 | 0.879 | 0.941 | 980 |
| `EXP-2026-10-01-mvsec-f1-nomc/r1` | headless | 2bb9220 | 0.30 | real | 0.458 | 1.71 % | 0.457 | 0.109 | 0.588 | 0.939 | 980 |
| `EXP-2026-10-01-mvsec-f1-nomc/r2` | headless | 2bb9220 | 0.30 | real | 0.482 | 1.81 % | 0.482 | 0.119 | 0.523 | 0.965 | 980 |
| `EXP-2026-10-01-mvsec-f1-nomc/r3` | headless | 2bb9220 | 0.30 | real | 0.523 | 1.96 % | 0.523 | 0.108 | 0.886 | 0.929 | 980 |
| `EXP-2026-10-01-mvsec-f1-rate001/r1` | headless | e5db5b3 | 0.01 | real | 0.557 | 2.08 % | 0.557 | 0.122 | 0.893 | 0.942 | 980 |
| `EXP-2026-10-01-mvsec-f1-rate001/r2` | headless | e5db5b3 | 0.01 | real | 0.547 | 2.05 % | 0.547 | 0.119 | 0.888 | 0.936 | 980 |
| `EXP-2026-10-01-ta-gothic-p007-esim/r1` | headless | b954f69 **DIRTY** | 0.30 | 0.8922 | 0.259 | 0.11 % | 0.252 | 0.036 | 0.106 | 0.982 | 1058 |
| `EXP-2026-10-01-ta-gothic-p007-esim/r2` | headless | b954f69 **DIRTY** | 0.30 | 0.8922 | 0.267 | 0.11 % | 0.261 | 0.039 | 0.121 | 0.983 | 1058 |
| `EXP-2026-10-01-ta-gothic-p007-esim/r3` | headless | b954f69 **DIRTY** | 0.30 | 0.8922 | 0.258 | 0.11 % | 0.250 | 0.036 | 0.105 | 0.982 | 1058 |
| `EXP-2026-10-01-tg-esvio-ct050-r03/r1` | headless | f1042ab | 0.30 | 0.5 | 12.001 | 8.40 % | 7.437 | 1.435 | 5.515 | 1.500 | 1247 |
| `EXP-2026-10-01-tg-esvio-ct050-r03/r2` | headless | f1042ab | 0.30 | 0.5 | 1.674 | 1.17 % | 1.011 | 0.161 | 1.014 | 1.041 | 1247 |
| `EXP-2026-10-01-tg-esvio-ct050-r03/r3` | headless | f1042ab | 0.30 | 0.5 | 0.956 | 0.67 % | 0.796 | 0.128 | 0.737 | 1.015 | 1247 |
| `EXP-2026-10-01-tg-esvio-ct050-r03/r4` | headless | f1042ab | 0.30 | 0.5 | 2.742 | 1.92 % | 1.620 | 0.228 | 1.400 | 0.970 | 1244 |
| `EXP-2026-10-01-tg-esvio-ct050-r03/r5` | headless | f1042ab | 0.30 | 0.5 | 2.321 | 1.63 % | 1.064 | 0.144 | 0.926 | 1.045 | 1247 |
| `EXP-2026-10-01-tg-esvio-r03/r1` | headless | a50ef27 | 0.30 | 1.03 | 1.554 | 1.09 % | 0.906 | 0.151 | 0.884 | 1.037 | 1247 |
| `EXP-2026-10-01-tg-esvio-r03/r2` | headless | a50ef27 | 0.30 | 1.03 | 1.070 | 0.75 % | 0.503 | 0.110 | 0.434 | 1.025 | 1244 |
| `EXP-2026-10-01-tg-esvio-r03/r3` | headless | a50ef27 | 0.30 | 1.03 | 1.399 | 0.98 % | 0.915 | 0.162 | 0.964 | 1.034 | 1247 |
| `EXP-2026-10-01-tg-esvio-r03b/r1` | headless | 553fe17 **DIRTY** | 0.30 | 1.03 | 12.822 | 8.98 % | 2.606 | 0.920 | 3.651 | 1.461 | 1247 |
| `EXP-2026-10-01-tg-esvio-r03b/r2` | headless | 553fe17 **DIRTY** | 0.30 | 1.03 | 5.501 | 3.85 % | 2.823 | 0.536 | 2.918 | 1.193 | 1247 |
| `EXP-2026-10-01-tg-esvio-r03b/r3` | headless | 553fe17 **DIRTY** | 0.30 | 1.03 | 2.808 | 1.97 % | 1.482 | 0.214 | 1.142 | 0.985 | 1247 |
| `EXP-2026-10-01-tg-esvio-r03d/r1` | headless | f1042ab | 0.30 | 1.03 | 2.901 | 2.03 % | 1.444 | 0.518 | 2.403 | 1.139 | 1247 |
| `EXP-2026-10-01-tg-esvio-r03d/r2` | headless | f1042ab | 0.30 | 1.03 | 1.914 | 1.34 % | 0.791 | 0.179 | 0.903 | 1.058 | 1247 |
| `EXP-2026-10-01-tg-esvio-r03d/r3` | headless | f1042ab | 0.30 | 1.03 | 3.199 | 2.24 % | 2.256 | 0.256 | 1.616 | 1.072 | 1247 |
| `EXP-2026-10-01-tg-esvio-r03d/r4` | headless | f1042ab | 0.30 | 1.03 | 1.846 | 1.29 % | 0.832 | 0.188 | 1.011 | 1.053 | 1247 |
| `EXP-2026-10-01-tg-esvio-r03d/r5` | headless | f1042ab | 0.30 | 1.03 | 6.282 | 4.40 % | 2.769 | 0.770 | 2.962 | 1.246 | 1247 |

## Comparison with previous results

| Run (manifest) | Group | Repeats | event C | Status | Previous result and source |
|---|---|---|---|---|---|
| `mvsec-f1-esvio` | mvsec | 3 | real | **done** | APE RMSE 0.390 m (~1.59% of path) -- only in an earlier written note; no ATE output in the run folder |
| `mvsec-f2-esvio` | mvsec | 3 | real | **done** | APE RMSE 0.940 m, 1129 poses, 29.3 m path (2026-08-28) -- run folder DOES NOT EXIST, only in an earlier written note |
| `mvsec-f1-esio` | mvsec | 3 | real | **done** | none -- ablation run for the first time (EXP-2026-09-28-04 arm 3a) |
| `ta-gothic-p007` | tartanair | 3 | native | **done** | SE3 ATE RMSE 0.26 m (0.11% of path), path ratio 0.999 -- recomputed with scripts/ate.py on 2026-09-30 |
| `mvsec-f1-esio-upstream` | mvsec | 3 | real | **done** | none -- mvsec-f1-esio failed to initialize with the ESVIO settings (global SFM failed, 13 inliers); this arm asks the same question with the upstream esio.yaml settings |
| `mvsec-f1-rviz` | rviz | 1 | real | **done** | compare: mvsec-f1-esvio (headless, same rate, n=3 range) |
| `mvsec-f2-rviz` | rviz | 1 | real | **done** | compare: mvsec-f2-esvio (headless, same rate, n=3 range) |
| `ta-gothic-rviz` | rviz | 1 | native | **done** | compare: ta-gothic-p007 (headless, same rate, n=3 range) |
| `mvsec-f1-longsolver` | determinism | 2 | real | **done** | compare: mvsec-f1-esvio 30 Sep campaign (max_solver_time 0.04, same rate) -> 0.454 / 0.435 / 0.551 m, spread 1.27x |
| `mvsec-f1-nomc` | determinism | 3 | real | **done** | comparison arm mvsec-f1-esvio (Do_motion_correction 1, same bag/rate, n=3) -> SE3 0.4543 / 0.4354 / 0.5512 m, spread 1.27x, 980/980/980 poses |
| `mvsec-f1-rate005` | determinism | 2 | real | **done** | compare: mvsec-f1-esvio rate 0.3 (30 Sep) -> 0.454/0.435/0.551 m (1.27x); mvsec-f1-longsolver rate 0.3 -> 0.514/0.429 m (1.20x) |
| `ta-gothic-p007-esim` | tartanair | 3 | 0.8922 | **done** | native arm SE3 0.259/0.256/0.260 m (0.11% of path, n=3) -- baseline for comparison |
| `tg-esvio-r03` | tartanground | 3 | 1.03 | **done** | 2026-09-28 (n=3): SE3 0.85% / 1.97% / 5.83%, spread 6.85x -- recomputed on 2026-10-01 with the SAME evo pipeline, identical output; so the difference does not come from the measurement pipeline |
| `tg-esvio-r01` | tartanground | 3 | 1.03 | not run | none -- tests whether the spread comes from the emulation falling behind |
| `tg-esvio-r03b` | tartanground | 3 | 1.03 | **done** | loaded machine, same day: SE3 1.09% / 0.75% / 0.98% (spread 1.45x); 2026-09-28: 0.85% / 1.97% / 5.83% (6.85x) |
| `tg-esvio-ct050-r03` | tartanground | 5 | 0.5 | **done** | none -- matched baseline tg-esvio-r03d (SAME window, C = 1.03) |
| `tg-esvio-r03d` | tartanground | 5 | 1.03 | **done** | pooled n=9: 0.75-8.98%, median 1.97% (three separate campaigns, medians 0.98/1.97/3.85) |
| `tg-esio-r03` | tartanground | 3 | 1.03 | not run | none -- ablation (EXP-2026-09-28-04 arm 3b) |
| `mvsec-f1-rate001` | determinism | 2 | real | **done** | MPE ladder (same config, same metric): rate 0.3 -> 1.50%/1.45%/1.87% (mean 1.61%, band 1.45-1.87); rate 0.05 -> 1.86%/1.83% (mean 1.84%, INSIDE the band, i.e. no improvement DETECTED); published (Chen 2023 Table II, indoor_flying1) 0.94% |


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

_(Notes section comes from `results/results-notes.md`; edit it there.)_
