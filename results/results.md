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


## Interpretation -- 2026-09-30

All numbers are `rate 0.3`, headless (unless stated otherwise), commit `67a7e65`, clean tree.
Alignment SE3 = rigid Umeyama without scale. Spread = worst / best.

### 1. Comparison with previous results

| Run              | New (n=3)                    | Previous          | Assessment                                                              |
| ---------------- | ---------------------------- | ----------------- | ----------------------------------------------------------------------- |
| `ta-gothic-p007` | 0.256 - 0.260 m (0.11%)      | 0.2563 / 0.2583 m | **Reproduced exactly**                                                  |
| `mvsec-f2-esvio` | 0.720 - 0.880 m (1.96 to 2.39%) | 0.940 m           | Previous value just above the range; with 1129 poses **coverage is identical too** |
| `mvsec-f1-esvio` | 0.435 - 0.551 m (1.63 to 2.06%) | 0.390 m           | Previous value **outside and below** the range                          |

The gap on `mvsec-f1` does not close in any of the three repeats, so it is not
noise. The possible causes cannot be separated with the available data: (a) the
old run used a different `rate` that was not recorded -- the `meta.json` of
`EXP-0007` says `playback_rate: 0.5`, the current runs use 0.3; (b) the old number
was produced with `compare_gt.py`, the current one with `evo` -- both use
scale-free Umeyama and give the same result on gothic, so a metric difference is
unlikely but not impossible; (c) the old run carries `git_hash: null`, i.e. it is
unknown which code ran.

**Recommendation:** the 0.390 m value should not be reported, since it is not
traceable. The number to report for `mvsec-f1` is **0.49 +/- 0.06 m (n = 3, range 0.435 to 0.551)**.

### 2. Run-to-run spread (same bag, same config, same commit)

| Dataset | n | Spread |
|---|---|---|
| TartanAir gothic | 3 | **1.016x** |
| MVSEC flying2 | 3 | 1.22x |
| MVSEC flying1 | 3 | 1.27x |
| TartanGround downtown (28 September) | 3 | **6.8x** |

TartanGround's 6.8x is the exception; on real sensor data (MVSEC) the spread is
27%, on fully calibrated synthetic data (TartanAir) almost zero. The ordering
points to the quality of the events synthesized with ESIM from
10 Hz -- the only thing that sets TartanGround apart.

One mechanism was tested and did not explain the spread:

* `max_solver_time` (wall-clock budget given to Ceres): raised 0.04 -> 10.0; the
  spread did not decrease (1.20x, n = 2, vs 1.27x in the 30 Sep campaign), and the pose count
  changed (980 vs 982).

Untested candidate, the Hessian block layout in the marginalization:

  > `marginalization_factor.cpp:160` and `:170-172` iterate over
  > `parameter_block_idx` -- an `unordered_map<long,int>` keyed by
  > `reinterpret_cast<long>(addr)`, i.e. the raw **memory address** -- and assign
  > an increasing `pos` to each block. In the container
  > `randomize_va_space = 2` (verified), so ASLR shifts the addresses on every
  > run; the hash order changes; the blocks land in different places in the
  > Hessian, and the summation grouping differs from run to run.
  > `keep_block_idx` at `:256` is produced from the same container.
  >
  > This candidate is **timing-independent** -- and therefore consistent with all
  > the timing measurements in this document: slowdown is unrelated to ATE (A2),
  > the worst run was on the idlest machine (A2), slowing down does not bring
  > bit-equality and the first pose already differs, turning off
  > `Do_motion_correction` does not resolve the spread (A2a).
  > All of them say "not resource timing"; the ASLR hypothesis explains all of
  > them at once.
  >
  > **Not tested in this package.** `setarch -R` does not work in the emulation layer; the
  > remaining route is to change `unordered_map` to `map` and rebuild.
  >
  > **Prediction of the test (the first formulation was wrong):**
  > It was initially argued that "`map` is also address-ordered, so ASLR would
  > still break it"; it would not. `map` orders by **comparison**,
  > `unordered_map` by **modulo**
  > (`bucket = hash(key) % bucket_count`, with hash being the identity on integers).
  > If all keys shift by the same `delta`, then `a < b => a+delta < b+delta`,
  > so **the `map` order does not change**; but the relation between
  > `(a+delta) % B` and `(b+delta) % B` changes with `delta`, so the
  > `unordered_map` order **does change**.
  >
  > It was verified that all keys shift by the same `delta`: `para_Pose`,
  > `para_SpeedBias`, `para_Feature`, `para_EventFeature`, `para_Ex_Pose`,
  > `para_Retrive_Pose`, `para_Td`, `para_Tr` -- all eight are, in `estimator.h:152-160`,
  > **fixed-size member arrays** (not pointers), and `Estimator estimator;`
  > is a file-scope **global** in `stereo_estimator_node.cpp:16`.
  > Every block passed to `addResidualBlockInfo` is an internal address of this
  > object (`estimator.cpp:2078-2182`). ASLR shifts the whole object by a single
  > `delta`; the internal offsets are fixed.
  >
  > Hence there is a clear two-sided prediction:
  > **if the output becomes bit-equal**, this was the source and it is solved;
  > **if not**, there is yet another source, but this candidate can then be kept
  > as *ruled out*. Escape route: if one of the keys came from a different memory
  > region (heap vs data segment), the relative offset of those two would
  > change -- no such block was seen in the code (the `new double[size]` copies
  > in `parameter_block_data` are on the heap, but they are **values**, not keys).
  >
  > The finding and the `map` analysis come from a separate reproducibility-regression
  > review; the code locations, `randomize_va_space`, and the member-array/global
  > status were verified independently here.

Slowing the measurement rate down 6 times (`rate 0.05`) reduces the **spread** from
1.27x to **1.02x**. In accuracy, however, **no improvement was detected** -- but
"it got worse" is not supported by the data either, because both runs stay
inside the spread band of `rate 0.3` (mean-based MPE, GT path 26.72 m):

| rate | runs | mean | band |
|---|---|---|---|
| 0.3 (n=3) | 1.50% / 1.45% / 1.87% | 1.61% | [1.45, 1.87] |
| 0.05 (n=2) | 1.86% / 1.83% | 1.84% | **both inside the band above** |

The 14% difference between the means is smaller than the spread within
`rate 0.3` itself (29%); with the current data there is **no resolvable accuracy
difference** between the two rates. The only gain is repeatability, at a cost of 25 min
per run (6x). **Not recommended as the standard protocol.**

> The first version of this paragraph said "slightly degrades accuracy"; that
> statement confused RMSE with the mean-based percentage and was written before
> the band analysis. Corrected on 2026-10-01.

The strongest remaining candidate is the subscription through which
`stereo_event_tracker` receives feedback from the estimator odometry
(`stereo_event_tracker_node.cpp:359`), and `Do_motion_correction: 1`, which uses
it. Measurable with a single-switch config test; not done.

### 3. RViz vs headless: no difference

This time both were run at **the same rate** (0.3); the earlier TartanGround
comparison was 0.3 vs 0.2 and therefore invalid.

| Sequence | RViz | Headless range (n=3) | Result |
|---|---|---|---|
| MVSEC f1 | 0.545 m | 0.435 - 0.551 | within range |
| MVSEC f2 | 0.720 m | 0.720 - 0.880 | within range (at the lower bound) |
| TartanAir gothic | 0.255 m | 0.256 - 0.260 | within range |

In all three, the RViz result falls inside the headless range. **Visualization
does not degrade the estimate.** The earlier "A vs B, two-fold difference"
observation came not from the data but from the rate difference and the run-to-run spread.

### 4. Event ablation (EXP-2026-09-28-04, arm 3a): answered

Single-variable arm: `system_mode: 0` + `loop_closure: 0`, every other setting
identical to the ESVIO arm.

| Arm | ATE SE3 (n=3) | %path | Path ratio | Poses |
|---|---|---|---|---|
| ESVIO (event + image + IMU) | 0.435 - 0.551 m | 1.63 - 2.06% | 0.94 | 980 |
| **ESIO (event + IMU)** | **2.408 - 2.514 m** | **9.01 - 9.41%** | 1.53 | 904 |

**ESIO works, but is five times worse.** Initialization succeeds, it produces 904
poses and does not diverge -- so the event stream carries real structural
information, it is not decorative. But it overestimates the path length by 53%
(ESVIO underestimates it by 6%), and the position error grows by an order of
magnitude. The difference (5.2x) is **far outside** the run-to-run spread (1.27x),
so it is statistically robust.

Note: this arm had previously **failed to initialize at all** at `rate 0.5`
(`global SFM failed`, 23 points / 13 inliers). At 0.3 it initializes. So the
initial impression that "the events are insufficient" was an artifact of the
measurement rate.

### 5. Upstream ESIO settings perform worse

The second arm used upstream's own `esio.yaml` settings (4 threads,
motion correction off, IMU noise doubled).

| r1 | r2 | r3 |
|---|---|---|
| 939.4 m | 1.12 m | 39.8 m |

Two of the three runs **diverge**; path ratios 134.6 / 1.59 / 9.70. So it was not a
tuning problem: the 2.47 m that the ESIO arm gives with the ESVIO settings really
is ESIO's performance on this data, and upstream's own settings are unstable on
MVSEC. The ablation result is **strengthened** by this arm, not weakened.

### 6. Numbers in reportable form

* MVSEC flying1, ESVIO: **0.49 +/- 0.06 m** (1.8%, n = 3)
* MVSEC flying2, ESVIO: **0.82 +/- 0.09 m** (2.2%, n = 3)
* TartanAir gothicisland, ESVIO: **0.258 +/- 0.002 m** (0.11%, n = 3)
* MVSEC flying1, ESIO: **2.47 +/- 0.05 m** (9.2%, n = 3)

Per project decision #14, all are given as ranges; no single number is reported.

### 7. Comparison with the literature

Source: P. Chen, W. Guan, P. Lu, **"ESVIO: Event-based Stereo Visual Inertial
Odometry"**, IEEE RA-L 2023 (with IROS 2023 presentation option).
arXiv: [2212.13184](https://arxiv.org/abs/2212.13184) /
IEEE: [10107754](https://ieeexplore.ieee.org/document/10107754)

The authors' evaluation tool is **evo** (M. Grupp) -- the same as here -- with
SE3 alignment. Their metrics are **MPE** (mean position error, %) and MRE (deg/m).
Since the `%path` column of the table above is ATE **RMSE**/path, the **mean**-based
MPE was computed separately for comparison (`ATE mean / GT path x 100`).

> **Assumption:** MPE is interpreted as "mean position error / ground-truth path
> length". The publication does not give the exact definition of the
> normalization; if a different denominator (e.g. the path of the aligned
> estimate) was used, the percentages shift by a few points.

#### 7a. MVSEC -- ESVIO, published vs this work

| Sequence | Published (Table II) | This work (MPE per run) | Ratio of means |
|---|---|---|---|
| indoor_flying1 | **0.94%** | n = 6: 30 Sep 1.50 / 1.45 / 1.87 %, 1 Oct 1.82 / 1.83 / 1.87 % (range 1.45-1.87 %, mean 1.72 %) | ~1.8x |
| indoor_flying2 | **1.00%** | n = 3: 2.11 / 2.09 / 1.77 % (mean 1.99 %) | ~2.0x |

(MPE per run = ATE mean / GT path from the `ape_se3.zip` archives; see the assumption above.)

Same data, same tool, the authors' own config (unmodified upstream). Available
explanations for the ~2x gap: (a) the runs here are offline under x86 emulation
at `rate 0.3`, while the authors ran in real time on real hardware; (b) the
run-to-run spread is 27%, so part of the gap lies within the measurement band;
(c) the publication does not state whether it reports a single run or an
average. **The order of magnitude matches**, which is independent evidence that
this setup works correctly.

#### 7b. Ablation -- the publication did its own ablation on HKU data

The publication gives **no ESIO result** on MVSEC; ESIO and ESVIO appear side by side
only on its own HKU datasets (Table I, mean of 9 sequences):

| Variant | Published, HKU mean MPE |
|---|---|
| ESIO (stereo EIO, NO motion compensation) | 0.89% |
| ESIO+ (with motion compensation) | 0.66% |
| ESVIO (event + image) | 0.14% |

**Contribution of images, in the publication: 0.66% -> 0.14%, i.e. 4.7x.**
**Here, on MVSEC: 7.61% -> 1.61%, i.e. 4.7x.**

Part of this numerical closeness is luck (different datasets), but what really
matters is the structural correspondence:

* The ESIO arm here carries `Do_motion_correction: 1` (inherited unchanged from
  the ESVIO arm) -- so it corresponds to the publication's **ESIO+**, not plain ESIO.
  The ratio must therefore also be compared with ESIO+: 0.66/0.14 = 4.71, here 4.73.
* The second arm, run with the upstream settings, had `Do_motion_correction: 0` --
  i.e. plain **ESIO**. On MVSEC, out of 3 runs, that arm diverged in 2. The
  publication also reports plain ESIO as worse (0.89% vs 0.66%); the observation
  here points the same way, but is much harsher on MVSEC.

So two independent sources agree that image aiding gives roughly a
**5x** improvement over event-inertial. The ablation here shows this **on
MVSEC** -- a measurement the publication did not make.

#### 7c. Use in the thesis

* The claim "the ESVIO setup works correctly" is now cross-validated against the
  publication (7a).
* The finding "events are not decorative, but images dominate" is of the same
  order as the publication's own ablation (7b) -- so it is not an artifact
  produced by the synthetic/emulated setup.
* In the 12 km regime the problem will be treated as **monocular event-inertial**
  (decision #16). In a world where image aiding is worth 5x, this decision means
  that this 5x loss must be compensated -- with direct consequences for dataset design.

---

## Appendix -- 2026-10-01: TartanGround contrast threshold study

This section answers two questions: (1) is the result obtained with the current
TartanGround events reliable, (2) what should a more realistic contrast threshold be.
Threshold discussion and sources: [results/contrast-threshold.md](contrast-threshold.md).

### A1. The spread is real and larger than 6.85x (n = 9)

> **This section corrects the version written on the morning of 2026-10-01.** At
> that time n=6 was available and the text said "6.85x not reproduced, median
> 0.98%". **That was wrong** -- it rested on a single lucky triplet. When the
> third triplet arrived, the picture reversed.

`downtown-p2000`, C = 1.03, rate 0.3. Same bag, same config, same Docker image
(not rebuilt since 2026-09-10); `src/` and the tartanground config unchanged
between the two dates. Three separate triplets:

| set | conditions | values | spread | median |
|---|---|---|---|---|
| 2026-09-28 | single job | 0.85 / 1.97 / 5.83% | 6.8x | 1.97 |
| 2026-10-01 loaded | concurrent 6.4 GB bag conversion, load 9 to 13 | 1.09 / 0.75 / 0.98% | 1.5x | 0.98 |
| 2026-10-01 idle | machine idle, load 0.67 | 8.98 / 3.85 / 1.97% | 4.6x | 3.85 |

**Combined n = 9:** 0.75 / 0.85 / 0.98 / 1.09 / 1.97 / 1.97 / 3.85 / 5.83 / 8.98
**median 1.97% / mean 2.92% / spread 12.0x / 3/9 runs above 2%**

**Number to report: median 1.97%, range 0.75 to 8.98% (n = 9).** If a single number
is needed, use the median; the mean is affected by the jumps.

**The 28 September estimate of "2.89% +/- 2.62" was correct** (combined mean 2.92%).
The number given that day should not be retracted; the morning retraction was wrong.

**Lesson: on this sequence n = 3 is not enough to judge the spread.** The
medians of the three triplets are 0.98 / 1.97 / 3.85 -- the choice of triplet alone moves it by 4x.

Coverage and initialization are robust in all nine runs: `Initialization finish` 9/9,
1241 to 1247 poses (of 1293 frames, 96%). Path ratio 0.985 to 1.461.

### A2. Resource starvation does not explain the spread: three observations

The open diagnostic question left from 28 September was "does the spread come
from the emulation falling behind?". **The answer is no**, and three separate
measurements point the same way:

**1. Slowdown ratio and ATE are unrelated.** The ratio of six runs was computed
from file timestamps (`topics.txt` -> `esvio_result_no_loop.csv`; nominal =
129.2/0.3 + 2 = 432.7 s). Details: `*/timing-retro.txt`.

| run | duration | ratio | ATE |
|---|---|---|---|
| 28-09 r1 | 889 s | **2.06x, fell behind** | **0.85%** <- best of the day |
| 28-09 r2 / r3 | 437 / 435 s | 1.01x | 1.97% / **5.83%** <- the worst |
| 01-10 loaded r1-r3 | 436 to 438 s | 1.01x | 1.09% / 0.75% / 0.98% |

The only run that fell behind gave the best result; the worst run kept exactly to schedule.

**2. The worst of the series came on the IDLEST machine.** Idle-machine arm r1: ATE 8.98%,
`slowdown_ratio 1.008`, `load_avg_start 0.67`. The loaded set, by contrast, is the best triplet.
So not only is there no relationship; the observed pattern points the opposite way.

> **Why** this reversed pattern occurs cannot be stated: n = 3 vs 3, and as A1
> showed, the choice of triplet alone moves the median by 4x. What can be said is
> that resource starvation does not explain the spread.

**3. No message loss either.** The same calculation applied to the seven MVSEC
runs: all 1.00 to 1.01x, **and the pose count is the same at rate 0.3 and 0.05 (980)**.

**Limit:** this criterion measures schedule adherence AT THE BAG LEVEL; it does
not see queuing at the node level. Section 2's `rate 0.05` observation (spread 1.27x -> 1.02x)
therefore remains meaningful.

### A2a. Remaining candidate in the code (untested)

`feature_tracker/src/stereo_event_tracker_node.cpp:208`: the event tracker takes
the velocity needed for motion correction from the back end (estimator odometry)
and does the matching **not by timestamp but by "whatever is in the queue"**
(`if(!odom_buffer_.empty())`). Whether the queue is filled is a wall-clock race
between two nodes -- exactly a source of nondeterminism that is sensitive to
environmental conditions yet independent of the bag schedule. This is the code
counterpart of what Section 2 called the "strongest remaining candidate".

**Tested -- and it does NOT explain the spread.** `mvsec-f1-nomc`
(`Do_motion_correction: 1 -> 0`, single switch), MVSEC indoor_flying1, n=3:

| arm | ATE SE3 [m] | worst/best | poses |
|---|---|---|---|
| `Do_motion_correction: 1` (baseline, 30 September) | 0.454 / 0.435 / 0.551 | 1.266x | 980 x3 |
| `Do_motion_correction: 0` (nomc, 1 October) | 0.458 / 0.482 / 0.523 | 1.142x | 980 x3 |

**The spread did not collapse.** All three repeats converged, and accuracy did
not change either (mean 0.480 -> 0.488). In the code, the `Do_motion_correction == 0`
branch disables not only the `odom_buffer_` race but also the "whatever is in the
queue" read of `imu_buf` in the same block -- so **all timing paths in the event
tracker node were cut**, and the spread is still 1.14x.

The narrowing 1.266 -> 1.142 was not read as a "partial contribution": in a world
where the same config has given 6.85x / 1.45x / 4.57x, comparing the ratios of two
triplets at n=3 is not decisive (A1). Moreover, the baseline is from the
30 September campaign and nomc from the day of writing -- an unmatched comparison.
A matched baseline is queued.

The remaining source is **in another node**: the estimator's own measurement
matching, the image tracker, or pose_graph.

> Side evidence on machine load: the container loads of those
> three runs were 1.87 / 4.48 / 3.38, the ATE ordering 0.458 / 0.482 / 0.523 -- they do not match.

Note: even if it had been confirmed, it would not have been a fix; turning off
motion correction lowers accuracy (Section 5: the upstream ESIO arm, out of 3 runs, had
diverged in 2). **Trying `Do_motion_correction` as a variable on TartanGround is
not worthwhile** -- on MVSEC it neither resolved the spread nor affected accuracy.

### A2y. Bit-equality baseline -- 9/9 different, but not due to coverage

With the current image (`sha256:d374985...`, 2026-09-10), the md5 values of
`esvio_result_no_loop.csv` for the nine TartanGround runs:

| run | lines | md5 (first 12) | ATE |
|---|---|---|---|
| 28-09 r1 / r2 / r3 | **1242** / 1248 / 1248 | 441ff074... / 05edcc33... / 37e6378a... | 0.85% / 1.97% / 5.83% |
| 01-10 loaded r1 / r2 / r3 | 1248 / **1245** / 1248 | b81c5295... / f3226ff7... / a08d94c1... | 1.09% / 0.75% / 0.98% |
| 01-10 idle r1 / r2 / r3 | 1248 / 1248 / 1248 | 3cc21b98... / ed31e3f0... / 10b615da... | **8.98%** / 3.85% / 1.97% |

**9/9 md5 different -- no bit-equality.** Line count in 7/9 runs is 1248; two runs
are missing 3 to 6 poses.

Two inferences:
* **The worst run of the series (8.98%) has full coverage (1248).** The error does
  not come from lost poses but from the **numerical path**.
* The two runs with pose loss are two of the **best** in the series (0.85%, 0.75%) --
  there is no relationship between coverage and accuracy either.

The same measurement was taken on MVSEC (separate check): the md5 values of the three runs
differ, the line counts, 981 x3, are **identical**. So in both datasets *there is no
bit-equality and the difference comes from the numerical path, not coverage*;
on TartanGround there is additionally an occasional loss of a few poses -- a
separate, small mechanism.

This is the **baseline** for the ASLR candidate in A2a: if the `unordered_map -> map`
test makes these md5 values equal, the source has been found.

### A2z. Comparison -- the difference is in the data, not in the estimator

Same estimator, same rate, same machine, same image:

| sequence | events | n | spread |
|---|---|---|---|
| TartanAir gothicisland | the dataset's own ESIM | 3 | **+/- 0.8%** |
| TartanGround downtown | synthesized with esim_py from 10 Hz | 9 | **0.75 to 8.98% (12x)** |

This also sharpens the question of the threshold study: if the C = 0.50 arm
changes this spread, the cause lies in the event stream itself; if not, in the scene.

### A2b. `health_check.sh` step 5 had been failing silently since 21 September

The embedded Python block had an extra quote (`..."")`), which raised a
`SyntaxError`. Because `rerun.sh` wraps the call in `|| true`, the run does not
stop, and the check **was silently lost**. The bug was introduced with `f53bad0`
(2026-09-21 22:17) and fixed with `97d4521`.

**Number of affected `health.txt` files: 32** -- *all* runs after 21 September,
including the entire 30 September MVSEC/TartanAir set. Of the 33 `health.txt`
files under `$RUNS_ROOT`, only one is clean: `EXP-2026-10-01-ta-gothic-p007-esim/r1`
(it ran after the fix, since `/ws` is a live mount).

> This number was first written as **29**; the `*/health.txt` and `*/*/health.txt`
> globs skipped runs three levels deep. The correct form is
> `find . -name health.txt | xargs grep -l`. Two independent counts also found
> 32; a recount gave 32.

The lost check: the largest jump between consecutive poses (divergence
detection) and the start-end difference / path ratio. **ATE/RPE numbers are not
affected** -- `evo` computes them directly from the CSV, not from `health_check.sh`.

The runs do not need to be repeated; the fixed script can be re-run on the same
`esvio_result_no_loop.csv`. It was produced for this run
(`EXP-2026-10-01-tg-esvio-r03/r*/health-step5.txt`, without overwriting the
original `health.txt`):

| | r1 | r2 | r3 | GT |
|---|---|---|---|---|
| max consecutive step | 0.371 m | 0.169 m | 0.195 m | -- |
| start-end / path | 88% | 87% | 88% | 87% |
| estimated path | 148.1 m | 146.4 m | 147.7 m | 142.8 m |

In all three, "no sudden jump", and the ratio equals the GT's own ratio -- no
divergence. The check can be recovered the same way for the other 26 runs.

### A2c. `git_hash` in `meta.json` is misleading -- `commit.txt` is the correct source

`run_esvio.sh` writes `meta.json` at the **end** of the run and reads
`git rev-parse HEAD` at that moment, from inside the container (line 170, after
`[5/5]`). So the field means "what HEAD was when the run finished", **not "which
code was run".** As long as no commits are made during a run the two coincide;
when commits are made concurrently they diverge.

This bit twice:

| run | `commit.txt` (host, at start) | `meta.json` (container, at end) |
|---|---|---|
| `tg-esvio-r03/r3` (30 September) | `a50ef27` | **`null`** -- git in the container got stuck on `index.lock` while a commit was being made on the host |
| `tg-esvio-r03b/r1` (1 October) | `553fe17` | `074346b` -- two commits were made during the run |

**In both cases `commit.txt` is correct**, because `rerun.sh` captures it on the
host before the run starts. `r03b/r1` actually ran with `553fe17`.
`results_table.py` at the time used `commit.txt` only as a fallback for a null
`git_hash` (11b191a), so the table still showed `074346b` for `r03b/r1` and `97d4521`
for `ta-gothic-p007-esim/r1` (whose `commit.txt` names `b954f69`). The delivery version
of `results_table.py` takes the commit from `commit.txt` whenever it exists; this
changed exactly those two rows.

Fix in the delivery version of `run_esvio.sh`: `git_hash` is read **at the start**,
like `BAG_DUR` and `LOAD_START` (or taken from `ESVIO_COMMIT` passed by `rerun.sh`).

### A2e. `git_hash` describes the source, not the running binary

`rerun.sh` writes a `git_hash` for every run, but **the ESVIO binary comes from
the image** -- `esvio:noetic-gui`, `sha256:d374985...`, **built on 2026-09-10 and
not rebuilt since.** So committing a change under `src/`, without even rebuilding
the image, makes `meta.json` misleading: the hash changes, the running code does not.

This is a gap **separate from** and broader than the problem in A2c (`git_hash`
read at the end of the run). In A2c, *when* it was read was wrong; here, *what it
describes* is wrong.

The practical rule: a code change that tests the ASLR hypothesis must not be
applied to the image of record. If a rebuild is done, **the existing image must not
be overwritten**; a separately tagged image and a separate container should be used.
That way `esvio:noetic-gui` remains the provenance baseline of all past runs, and a
determinism test stays single-variable: "same bag, same config, different binary".

Proposed fix: also write `image_id` and `image_created` to `meta.json`;
`git_hash` alone does not identify the running system. (Applied; `.Image`
returns the full sha256 digest rather than the tag, so it is immune to tag drift.)

**Third member of the same family -- the `docker commit` trap.** `docker inspect -f
'{{.Image}}'` reports the image the container was **created** from. Had a
container been patched in place and `docker commit` run, the container would have
kept reporting the **old** sha: the patched arm's `meta.json` would carry an
`image_id` identical to the baseline, and the two arms would **appear** to have
run with the same binary -- again without producing any contradiction. Defense:
after `docker commit`, **recreate** the container from the new image and verify
all three (patch in place, binary in place, `.Image` is the new sha). Finding
from the separate reproducibility-regression review.

### A2d. The script version changed within `tg-esvio-r03b`

r1 ran with the old `run_esvio.sh`, r2-r3 with the new one (commits were made at
04:09 and 04:11 UTC; r1 had started earlier). The only addition is a gate that runs before
`kill_stale_ros.sh` (`check_live_run.sh`): a single `ps -eo pid,args` call that
returns without doing anything if no other live run exists. Because the repeats
ran sequentially, the gate never fired; ESVIO's config, launch, topics and
playback did not change.

The measured difference is expected to be zero, but because this arm measures
exactly "same code, n=3 repeatability", it is **recorded**: "should be" and
"documentable" are not the same thing. To prevent a third version from entering r3,
`scripts/` was frozen.

### A3. Contrast threshold -- where the current 1.03 comes from, and why it changes

C = 1.03 was found by fitting the density of the TartanGround synthesis to the
**gothicisland** sequence of TartanAir V2 (5.22 ev/px/s). Two weaknesses:

1. **The reference itself has a 3.3x spread.** The archviz sequence of the same
   dataset gives 17.27 ev/px/s. Depending on which TartanAir sequence had been
   chosen, a C differing by 3.3x would have resulted.
2. **Density matching is a weak validation test.** results/esim-validation.md Section 6.4:
   this test passes even when the intra-interval motion structure is completely absent (sweep 0 px).

On the other hand, there is a defense of C = 1.03 that should be recorded:
Stoffregen et al. (ECCV 2020) measure **the effective threshold of MVSEC as ~1.0**.
So the current arm is in the same regime as this project's comparison dataset.
It is not arbitrary -- but it is not "a typical event camera" either: datasheets say 0.13 to 0.22.

### A4. Threshold and density are not the same thing -- choice C = 0.50

The first proposal was C = 0.20 (the value closest to hardware). The cost
calculation refuted it. The scaling is `events ~ C^-1.247`; the exponent was
derived from the 10 Hz measurement of archviz (C 1.2484 -> 0.1792, 6.97x decrease,
events 11.25x increase):

| C | events/camera | ev/px/s | bag | conversion |
|---|---|---|---|---|
| 1.03 (current) | 275 M | **5.20** | 8.3 GB | ~50 min |
| **0.50 (chosen)** | **678 M** | **12.8** | **20 GB** | **~2.1 h** |
| 0.20 | 2.13 G | **40.2** | 64 GB | ~6.4 h |

Comparison: real DAVIS346 (MVSEC) **2.18**, TartanAir gothic **5.22**,
TartanAir archviz **17.27** ev/px/s.

**On this sequence C = 0.20 gives, relative to a real DAVIS346, 18 times the density.** The reason
is conceptual: **the threshold is a property of the sensor, whereas density is
sensor x scene x motion.** TartanGround is 10 Hz and the inter-frame
displacement is large (median 5.86 px, p95 28.11 px); ESIM turns all of this
motion into events by linear interpolation. A real camera with the same
threshold would not produce this many events in this scene.

So **matching the hardware threshold and matching a realistic density cannot be
done simultaneously on this sequence.** The current C = 1.03 chose the latter;
C = 0.20 would choose the former. **C = 0.50** (project decision) satisfies both
reasonably: it is Stoffregen's DAVIS240C calibration, the upper end of the IJRR
effective range, and its density lies **between** TartanAir's *own* two sequences
(5.22 and 17.27) -- it does not leave the reference dataset's own spread.
It differs from 1.03 by 2.1x, i.e. a measurable difference.

> The estimates will be verified with a count sweep (C = 0.50 and 0.35, full
> sequence); the table will be updated when the measurement arrives.

### A5. Matched result: the effect of C could not be measured (below the run-to-run spread)

The conversion was completed and the comparison was run. Design: the two arms **in
the same window, alternating** (`ct050/r1, r03d/r1, ct050/r2, ...`), n=5+5, same
machine, same image, slowdown 1.008 to 1.017 (all kept to schedule).

| | sorted values [% path] | median | mean | spread |
|---|---|---|---|---|
| **C = 0.50** (668 M events, 12.6 ev/px/s) | 0.67 / 1.17 / 1.63 / 1.92 / **8.40** | **1.63** | 2.76 | 12.6x |
| **C = 1.03** (275 M events, 5.20 ev/px/s) | 1.29 / 1.34 / 2.03 / 2.24 / **4.40** | **2.03** | 2.26 | 3.4x |

**The ranges overlap completely. The two arms cannot be distinguished.** The
median difference is 0.40 points (table values), in favor of C=0.50 -- but the within-arm spread
of each arm is 3 to 20 times this difference. The means point the opposite way
(2.76 vs 2.26), because each arm has one jump and that jump determines the mean.

**Sentence to report:** *On downtown-p2000, the effect on ESVIO accuracy of
lowering the contrast threshold from 1.03 to 0.50 is not measurable with an
n=5+5 matched design.* NOT "no effect" -- **could not be measured**; if an effect
exists, it lies below the run-to-run spread.

Side observations:
* Pose count: in 9/10 runs 1248, in one 1245 -- coverage is full in both arms.
* **CSV md5 values differ in 10/10** (same as the baseline in A2y).
  (The "lines" column in A2y counts CSV lines; subtract the header for the pose count.)
* RPE 1 s median: C=0.50 -> 0.161, C=1.03 -> 0.256 -- same direction, but again
  with overlapping ranges.
* Path ratio: C=0.50 0.970 to 1.500, C=1.03 1.053 to 1.246.

**Why it could not be measured.** The obstacle is not an ineffective threshold but
**run-to-run nondeterminism**: the within-arm spread is 3 to 20 times the median
difference. Until that spread is reduced, n = 5 per arm cannot separate the two thresholds.

#### The C question: direction observed, magnitude not measurable

Exact (permutation) Mann-Whitney test, two-sided, n = 5 + 5:

| C=0.50 median | C=1.03 median | difference | p |
|---|---|---|---|
| 1.63 | 2.03 | -0.40 | **0.548** |

**Sentence to report:** *C = 0.50 gave the lower median (1.63 vs 2.03 % of path, a
difference of 0.40 percentage points), but the ranges overlap completely (p = 0.548).
With n = 5 + 5 this does not establish an advantage of either threshold.*

**The main finding is not the threshold:** on this sequence ESVIO's run-to-run spread is
larger than any effect of the threshold. To measure the threshold effect, the spread must
be resolved first -- the next step is RNG seeding in `feature_tracker.cpp:935` +
`solve_5pts.cpp:222,260`.

**The conversion itself is clean, and the estimation chain held from start to finish:**

| stage | estimate | result | deviation |
|---|---|---|---|
| count sweep | 678 M / 12.8 ev/px/s | 667,965,000 / 12.62 | 1.5% |
| h5 (lcam / rcam) | 668 M | 667,510,026 / 669,677,065 | 0.07% |
| bag | 18.3 GB | **18.48 GB** | 1.0% |

The scaling `events ~ C^-1.247` had been derived from archviz and was verified on downtown.
`check_bag.py` verified all six topics, 5/5 exact match with `esvio_tartanground`.
Duration 129.2 s, identical to the original sequence.

**Memory limit -- why C = 0.20 could not be measured.** `tartanair_to_bag.py:62-66`
loads **all** events of a camera into RAM (12.9 B/event). At C = 0.50 the peak
RSS is **8.45 GB** against a container limit of 9.7 GB -- 87%. C = 0.20, with 2.13 G events,
would need **~27.5 GB**, i.e. it is **impossible** on this machine. The morning
statement "0.20 is expensive but feasible, ~6.4 hours" was incomplete: it is not
only slow, it cannot be done with the current tool. The fix is to switch
`write_events` to chunked reading (`ms_to_idx` already exists; the same pattern as
`_build_ms_to_idx` in `frames_to_events.py`) -- then peak memory becomes
independent of the event count.

## Appendix -- 2026-10-01: `rate 0.01` literature gate (negative result)

Question (from Section 7a): does lowering the measurement rate bring the MPE closer to the published 0.94%?
Run: `mvsec-f1-rate001`, indoor_flying1, rate 0.01, n=2, commit `e5db5b3`.

### B1. The decision rule was pre-registered

Fixed before the data were seen (recorded in the manifest entry and in the
commit message):

* metric = `evo ape_se3` -> `stats.json` **mean** / GT path (26.72 m) x 100
* statistic = **mean** of the two runs
* threshold = **1.45%** -- the best single run seen with the standard config
* if passed, extend to flying2 + n=3; if not, negative result

The threshold is an **extreme statistic** (min-of-3) compared against a mean-of-2;
a deliberately hard bar. During the run, revising the threshold was proposed twice
and rejected: moving a pre-registered threshold in light of new evidence would make
it no longer pre-registered.

### B2. Result: gate closed

| | r1 | r2 | mean |
|---|---|---|---|
| ATE SE3 RMSE | 0.5568 m | 0.5467 m | 0.5518 m |
| **MPE** | **1.88%** | **1.85%** | **1.87%** |
| poses | 980 | 980 | -- |
| duration / nominal | 7037/7034 = **1.00** | **1.00** | -- |

Mean 1.87%, threshold 1.45%. **No extension was done.**

MPE ladder, same sequence and same config:

| rate | MPE mean | spread (worst/best) |
|---|---|---|
| 0.3 | 1.61% | 1.266x |
| 0.05 | 1.84% | 1.022x |
| **0.01** | **1.87%** | **1.018x** |
| published | 0.94% | -- |

Slowing down does **not improve** accuracy; all three rates stay near the band of
0.3, and there is no approach to the literature value. The spread narrows but
**saturates**: there is no difference between 0.05 and
0.01 (1.022 -> 1.018), so slowing down 5 times further buys nothing.

### B3. Main finding: in this pair the difference appears at initialization

Determinism axis (without extending the run, from the same files):

* bit equality: **NONE** -- md5 `b98c203c...` vs `857e5d08...`
* first pose timestamp: **IDENTICAL** (1504645181845680128)
* pose count: **980 / 980**, line count 981 / 981
* **first differing line: 1 -- i.e. the first pose.** x: -0.02421 vs -0.02287 m (1.34 mm)

30-fold slowdown, exact schedule adherence (ratio 1.00), same coverage, same first
timestamp -- and **the very first pose produced already differs**. Extending the
timing cannot fix something that already differs in the very first output. The
difference does **not accumulate** in the pipeline; it **originates** in initialization.

The identical first timestamp shows that it is the **solution**, not the input
selection, that diverges. The next suspects are on the initialization side: the
RANSAC seed in global SfM, Ceres's multi-threaded solve, and iteration over a
container without guaranteed order.

### B4. Mechanisms tested

| candidate | status | evidence |
|---|---|---|
| falling behind the bag schedule | did not explain it | MVSEC at 0.3: ratio 1.00 to 1.01 (7 runs) |
| message / data loss | did not explain it | 980 poses, identical at all three rates |
| solver budget | did not explain it | `max_solver_time` 0.04 -> 10.0 did not improve |
| resource starvation | did not explain it | spread dropped on the loaded machine |
| tracker <-> estimator feedback | did not explain it | `mvsec-f1-nomc`: 1.266x -> 1.142x, not discriminative |
| **global inter-node timing** | **did not explain it** | **this run: 30x slowdown does not fix the first pose** |

### B5. Limit: the comparison is unmatched

The baseline (rate 0.3) is from the 30 September campaign, this run from 1 October.
Inter-campaign instability was measured on TartanGround but not tested for MVSEC.
Therefore the statement "1.87% > 1.45%" is **conditional until a matched baseline
arrives**. However, the conclusion "slowing down does not help" is independent of
this: all three rates lie within the same band, and the first-pose finding in B3
comes from within a single pair of runs.

### B6. Use in the thesis

* In Section 7a, the ~2x literature gap is **not due to the measurement rate**. The rate axis is closed.
* The statement "the emulated setup is not repeatable" would be **wrong**: the
  runs keep exactly to schedule and coverage is full. The correct statement: the
  remaining nondeterminism is **algorithmic and originates in initialization**.
* When reporting the spread, slowing down should not be presented as a fix -- it
  suppresses the magnitude but does not remove the effect, and it costs 4 hours per run.

### B7. Matched baseline: the gate closed, but not because of the rate

The condition in B5 is lifted. `EXP-2026-10-01-mvsec-f1-esvio` (same config, same
bag, rate 0.3, n=3, commit `e5db5b3`, ratio 1.007) was run. All values use the
pre-registered metric (ATE SE3 **mean** / 26.72 m):

| arm | rate | day | MPE | spread |
|---|---|---|---|---|
| baseline | 0.3 | 30 September | **1.61%** | 1.266x |
| baseline | 0.3 | **1 October** | **1.84%** | 1.037x |
| nomc (DMC 0) | 0.3 | 1 October | 1.64% | 1.142x |
| **rate 0.01** | **0.01** | 1 October | **1.87%** | 1.018x |

**Correction -- the reading in B2 was incomplete.** There, rate 0.01, at 1.87%, was
described as rising above the 0.3 band; that band belonged to the 30 September
campaign. The same config gives 1.84% **on the same day**. So the difference
between rate 0.01 and rate 0.3 is **0.03 points** -- far below the within-campaign
spread. **The rate has no measurable effect.**

The gate closed not because of the rate but because of **campaign drift**: the
1.45% threshold was derived from the best run of the 30 September campaign (1.61%);
the 1 October campaign sits at ~1.85% independently of the config. The
inter-campaign difference is **0.23 points**, seven times the rate effect (**0.03 points**).

This does **not weaken but strengthens** the B2 conclusion that "slowing down does
not help": the rate axis does not merely fail to improve, it does nothing.

### B8. MVSEC is not stable across campaigns either: methodological conclusion

What was known for TartanGround also holds for MVSEC. The clearest demonstration
is that **the sign of the `nomc` arm flips depending on the baseline**:

* Relative to the 30 September baseline: 1.142x < 1.266x -> "narrowed the spread"
* Relative to the 1 October baseline: 1.142x > 1.037x -> "widened the spread"

Same data, two opposite sentences. The correct sentence: **indistinguishable at n=3.**

Moreover, even "the same day" is not enough: `nomc` ran at 07:34 and the baseline
at 11:46, 4 hours apart, and an 11% difference appeared. **Arms must be run
alternating, in a single window**; campaign identity is a confounder at least as
large as the measured effects.

One unexplained observation remains and is recorded here: the three 1 October runs are
very tight (0.533 to 0.553 m), the 30 September ones wide (0.435 to 0.551 m). Independent
per-run randomness does not produce this clustering; something persistent at the
campaign level is at work.

_(Notes section comes from `results/results-notes.md`; edit it there.)_
