# esim-validation — validation of the esim_py conversion

> Date: 2026-09-30 / 2026-10-01 · Run folders:
> `$RUNS_ROOT/EXP-2026-09-30-esim-val/` (event level),
> `$RUNS_ROOT/EXP-2026-10-01-ta-gothic-p007-esim/` (ESVIO)
> Tools: `tools/esim/` · Code: `43bd7a4`, runs `b954f69`
> **Status: ALL STAGES COMPLETE** (stage 4 was run 2026-10-01 03:36-03:57 UTC).

## 0. Summary

**Question:** are the events synthesized with `esim_py` from 10 Hz frames correct?

**Three-sentence answer:**

1. **The call is functionally correct.** Given the input the authors used (1000 Hz
   frames), the event count is off by −0.8%, polarity by 0.8 points, there is no time
   offset, and the intra-interval motion structure is reproduced exactly (sweep 247 px vs
   native 248 px — closer even than the second real camera's 224 px).
2. **The cost of a 10 Hz source is large and was measured.** At the same threshold, 10 Hz
   produces, relative to 1000 Hz, only **8.8%** of the events; matching the count requires
   lowering the threshold 7-fold, and this does **not restore** the intra-interval motion
   structure (sweep 0 px).
3. **But ESVIO does not see this difference.** On the same sequence, ATE SE3 is
   0.2590 m with native events and **0.2594 m** with synthesized events (ratio 1.002);
   RPE, pose count (1058) and path ratio are also the same. All success criteria passed.
   **Qualification:** on gothic ESVIO never approaches its decision boundary (the
   "insufficient" counters are zero in both arms), so this verdict was measured **in a
   regime with ample margin** (section 8.3).

**Therefore the verdict to report is NOT "the esim_py conversion is correct":**

> The features ESVIO uses (edge positions, event density, coarse temporal profile) are
> preserved, and this was measured; the feature it does not use (intra-interval sweep
> structure) is not preserved, and that was measured too. The same result is also a
> measurement about ESVIO: **on this sequence it essentially operates at frame rate.**

**Practical:** 10 Hz synthesis is sufficient for feeding TartanGround **to ESVIO**.
It is not sufficient for methods that use intra-interval structure (event-based optical
flow, event-only odometry) — there, the sweep test is a gate that must be passed.

**Most important methodological warning:** "matching the event density" is a **weak**
validation test — it passes even when the intra-interval structure is completely lost
(section 6).

## 1. Question

TartanGround has no event modality; events are synthesized from 10 Hz frames with
`esim_py`. **How can one know this synthesis works correctly?** TartanGround has no
reference to compare against. Validation was therefore performed on a sequence **that has
native event data**: TartanAir V2.

Two separate claims are tested, and their transferability differs:

| # | Claim | How it was tested | Transfers to TartanGround? |
|---|---|---|---|
| 1 | esim_py is **called correctly** | The same input the authors used (1000 Hz frames) was supplied and the reference was regenerated (**Arm A**) | **Yes** — a property of the code, not of the data |
| 2 | Events generated **from a 10 Hz source** are usable | The 10 Hz frames of the same sequence (**Arm B / B'**) were measured against the same reference | **Limited** — see section 7 |

## 2. How TartanAir V2 generated its own events

From the official documentation ([tartanair.org/modalities.html](https://tartanair.org/modalities.html)),
verbatim:

> "We use the ESIM as that is one of the fastest event camera simulators available...
> We sample the 640 x 640 RGB images at 1000 Hz and then generate the events using the simulator."
>
> "To improve the generalization across various event cameras we used a wide range of
> contrast thresholds between 0.2 to 1.0."

| Parameter | TartanAir V2 | Our TartanGround synthesis |
|---|---|---|
| Simulator | ESIM | esim_py — **same core**, ROS-free Python binding |
| Source frame rate | **1000 Hz** | **10 Hz** |
| Contrast threshold | between 0.2-1.0, **varies from sequence to sequence** | 1.03 (fixed) |
| Resolution | 640x640 | 640x640 |
| Refractory period | **undocumented** | 0.0 |
| Threshold noise | **undocumented** | none |
| `log_eps` / `use_log` | **undocumented** | 1e-3 / on |

**Not found, explicitly:** the per-sequence contrast threshold, refractory period,
threshold noise, log parameters. They are neither in the documentation nor in the h5
attributes (verified: `attrs` is empty in the TartanAir h5 files).

**But one thing compensates:** the toolkit's `mp4` modality, *"1000 Hz sampled RGB
images of the left front camera"* — i.e. **the very input from which the events were
generated** can be downloaded. This turns the experiment from "imitation" into a
**reproduction** test: if run with the same input, the remaining difference is purely a
parameter difference.

`mp4` is **not** on the Hugging Face mirror, only on the airlab source
(`ArchVizTinyHouseDay/Data_easy/mp4_lcam_front.zip`, 2.05 GB; 33.6 GB for GothicIsland).
The downloaded file was verified: **11 500 frames · 1000.0 fps · 640x640 · 11.500 s**,
matching the duration of the native event file (11.499 s).

## 3. Method

### Sequences

| Sequence | Duration | 10 Hz frames | Native events (lcam) | ev/px/s | Role |
|---|---|---|---|---|---|
| `archviz-p000` | 11.50 s | 116 | 81 349 729 | 17.272 | **Event level** (too short for ATE) |
| `gothicisland-p007` | 107.10 s | 1072 | 229 145 397 | 5.22 | **ESVIO ATE/RPE** (stage 4) |

### Arms

| Arm | Input | C | What it measures |
|---|---|---|---|
| **A** | decoded from the mp4: **11 500 frames @ 1000 Hz** | 1.2484 (fitted) | Whether the call **can reproduce** the reference |
| **B** | **116 frames @ 10 Hz** | 1.2484 (**same as A**) | The cost of the **frame rate** alone |
| **B'** | **116 frames @ 10 Hz** | 0.1792 (re-fitted at 10 Hz) | **The recipe actually applied to TartanGround** |

`mp4` exists only for `lcam_front`; **Arm A is monocular**, and the stereo ESVIO
comparison runs on the 10 Hz arms.

### How the threshold was found

Since the authors' C is unknown, the C that yields **the same event count** from the same
frame sequence was searched for (`tools/esim/fit_threshold.py`, bisection, tolerance 2%).
Calibration was done on the **full sequence** — a threshold calibrated on a short initial
segment had previously given a 62% deviation (2026-09-21, TartanGround).

| | Search range | Iterations | C found | Deviation | Density |
|---|---|---|---|---|---|
| Arm A (1000 Hz) | [0.10, 5.00] | 6 | **1.2484** | +1.93% | 17.605 ev/px/s |
| Arm B' (10 Hz) | [0.05, 2.50] | 9 | **0.1792** | −0.71% | 17.151 ev/px/s |

**C\* = 1.2484 lies above the documented 0.2-1.0 range.** Two possible explanations are
given in section 9.

### Tools

`tools/esim/` — `mp4_to_frames.py`, `frames_to_events.py`, `fit_threshold.py`,
`compare_events.py`, `sweep_h5.py`, `flow_compare.py`, `fetch_mp4.py`.
All run in the esvio container. The generated h5 format is deliberately identical to
TartanAir V2 (`events/{t,x,y,p}` + `ms_to_idx`), so `tools/tartanair/tartanair_to_bag.py`
can read it unchanged. All parameters are written as h5 attributes.

## 4. Success criteria and where they come from

The thresholds were not chosen arbitrarily; **how far two real event streams diverge
from each other** was measured and taken as the baseline. archviz's stereo pair (same
scene, same instant, two cameras 0.25 m apart, **both reference data**):

| native-R vs native-L | value |
|---|---|
| Event count difference | **−2.5%** |
| Temporal profile r (raw) | 0.946 |
| **Temporal profile r (log)** | **0.972** |
| Temporal profile r (rank) | 0.969 |
| **Spatial block r** | **0.925** |
| **Spatial shape L1** | **0.048** |
| Polarity profile MAD | **0.018** |

> This baseline was re-measured with **the same metric definitions** as the arms (the first
> measurement gave only raw Pearson; log/rank/L1 were added later and the baseline was
> re-run so as not to compare apples with oranges).

Gate criteria derived from it:

| # | Criterion | Rationale |
|---|---|---|
| G1 | Count deviation ≤ 3% | The stereo pair gives −2.5% |
| G2 | Polarity difference ≤ 5 points | Polarity is independent of C; a deviation means a systematic error |
| G3 | Temporal profile **r_zlog ≥ 0.97** | The value reached by two real streams |
| G4 | Spatial block r ≥ 0.92 **and** shape L1 ≤ 0.05 | Same |
| G5 | Sweep shift ≠ 0 and of the same order as native | Whether intra-interval motion structure is carried |

**Asking for more would mean asking for a closeness that not even two real cameras
achieve.**

**The noise of the sweep test itself was also measured** (same stereo pair):

| window | 1.5 s | 3.5 | 5.5 | 7.5 | 9.5 |
|---|---|---|---|---|---|
| native-L | 248 | 12 | −26 | −14 | 359 |
| native-R | 224 | 22 | −44 | −6 | −65 |

In the first window the two real streams agree within 10%; in later windows **even the
sign changes** (359 vs −65). So G5 is discriminative only **in windows with high event
density**; values in low-event windows are noise.

## 5. Results

### 5.1 Aggregate statistics

![event rate and polarity](figures/rate-and-polarity.png)

| arm | events | ev/px/s | pos. ratio | count | r_zam | **r_zlog** | r_sira | r_uzay | spatial L1 | pol. MAD |
|---|---|---|---|---|---|---|---|---|---|---|
| **native** | 81 349 729 | 17.272 | 0.4985 | (ref) | — | — | — | — | — | — |
| **A 1000 Hz** | 80 673 930 | 17.129 | 0.4908 | **−0.8%** | 0.808 | **0.847** | 0.859 | 0.764 | 0.240 | **0.028** |
| **B 10 Hz, C\*** | 7 172 547 | 1.525 | 0.5019 | **−91.2%** | 0.693 | 0.784 | 0.772 | 0.760 | 0.225 | 0.087 |
| **B' 10 Hz matched** | 80 763 776 | 17.150 | 0.5046 | **−0.7%** | 0.772 | **0.850** | 0.820 | 0.800 | 0.174 | 0.057 |

*r_zam* = Pearson on raw counts (dominated by a few large peaks), *r_zlog* = Pearson on
`log10(1+count)` (the right metric for profile tracking), *r_sira* = rank correlation,
*r_uzay* = spatial block correlation, *spatial L1* = shape difference between
total-normalized density maps (0 = identical).

**Gate criteria:**

| | G1 count ≤3% | G2 polarity ≤5 points | G3 r_zlog ≥0.97 | G4 r_uzay ≥0.92 / L1 ≤0.05 | G5 sweep |
|---|---|---|---|---|---|
| **baseline** (native-R) | −2.5% | 0.02 points | 0.972 | 0.925 / 0.048 | 224 px |
| A 1000 Hz | **pass** (−0.8%) | **pass** (0.8 points) | **FAIL** (0.847) | **FAIL** (0.764 / 0.240) | **pass** (247 px) |
| B 10 Hz C\* | fail (−91%) | pass (3.4 points) | FAIL (0.784) | FAIL (0.760 / 0.225) | **FAIL** (2 px) |
| B' matched | **pass** (−0.7%) | **pass** (0.6 points) | **FAIL** (0.850) | **FAIL** (0.800 / 0.174) | **FAIL** (0 px) |

Arm A's sweep value (247 px) is closer to native-L **than the value of the second real
camera (224 px)**.

### 5.2 The cost of frame rate

With the same C = 1.2484:

| source frame rate | event count | percent of native |
|---|---|---|
| 1000 Hz | 80 673 930 | 99.2% |
| 10 Hz | 7 172 547 | **8.8%** |

Same scene, same parameters, only the frame rate differs: **one order of magnitude.**
Matching the count at 10 Hz requires lowering the threshold **7-fold** (1.2484 → 0.1792).

### 5.3 Sweep test — the real discriminator

In a 100 ms window, within a horizontal band, the cross-correlation shift between the
x-histograms of the first quarter and the last quarter. If there is motion, the edge
sweeps and the shift is ≠ 0.

| arm | t=1.5 s | 3.5 | 5.5 | 7.5 | 9.5 | verdict |
|---|---|---|---|---|---|---|
| **native** | **248** | 12 | −26 | −14 | 359 | sweep PRESENT |
| **A 1000 Hz** | **247** | — | −17 | −12 | 60 | **sweep PRESENT** |
| B 10 Hz C\* | — | — | — | — | 2 | negligible |
| **B' matched** | **0** | −1 | **0** | **0** | **0** | **sweep ABSENT** |

At t=1.5 s native gives 248 px, Arm A 247 px. **The intra-interval motion structure is
reproduced exactly at 1000 Hz.** At 10 Hz it is zero.

Mechanism: ESIM linearly interpolates each pixel's brightness from t0→t1 and distributes
that pixel's events along the ramp; **it does not know about motion**. If an edge moves
from x=100 to x=110, every pixel in between receives the same temporal distribution.
Correct count, correct location, **no intra-interval motion structure**. This finding had
previously been measured only on TartanGround; here it was confirmed against a native
reference.

### 5.4 Event images

![event images](figures/event-frames.png)

Event counts per window (20 ms accumulation): native 266k / 26k / 73k / 232k,
Arm A 284k / 24k / 84k / 219k — **within 15%**. The structure looks identical.

In the B' panels edges appear as **thick blocks**: all events of the 100 ms interval pile
up on the same pixels because there is no sweep. In native and Arm A the same edges are
**thin lines**.

### 5.5 Spatial distribution

![spatial density](figures/spatial-density.png)

Unexpected result: **native events are spread much more uniformly over the image**; the
generated ones (both A and B') concentrate in the lower-left region. The events native
produces in textureless regions are absent in ours.

### 5.6 Temporal alignment — no problem

Cross-correlation at ms resolution: for Arm A the best shift is **−6 ms**, peak/center
ratio **1.057**. There is **no** systematic time offset; the shortfall in correlation does
not come from misalignment. (At ms bins r_log = 0.544 — the coarse profile is tracked, the
fine intra-ms structure is not.)

## 6. Interpretation — what was proven, what was not

**Proven:**

1. **The call is functionally correct.** Event count (−0.8%), density, polarity ratio
   (0.8 points), time offset (none), coarse rate profile and — most importantly — the
   **intra-interval motion structure** (sweep 247 vs 248 px) agree with the reference.
   Format, polarity rule, time base, `ms_to_idx`, chunk boundaries: no breaking error in
   any of them.
2. **The cost of frame rate was measured.** At the same threshold, 10 Hz produces, relative
   to 1000 Hz, 8.8% of the events; matching the count requires lowering the threshold 7-fold,
   and this **does not restore the sweep** (shift 0).

**Not proven — and this is the most important part of the result:**

3. **No arm reached the stereo baseline.** While two real event streams give
   r_zlog 0.972 / r_uzay 0.925 / shape L1 0.048, Arm A stays at 0.847 / 0.764 / 0.240 —
   **5 times** further away in spatial shape. **The important point: Arm B' is in the
   same place** (0.850 / 0.800 / 0.174), even slightly better spatially. The difference
   does not come from the frame rate; there is **a parameter difference common to all arms**.
4. **Aggregate statistics CANNOT distinguish Arm A from Arm B.** Count, density, polarity,
   rate profile, spatial distribution — the two are equivalent in all of them. The only
   metric that separates them is the **sweep test** (247 px vs 0 px).

5. **ESVIO does NOT see this difference** (stage 4, section 8.3). Two event sets that the
   sweep separates decisively are indistinguishable in ATE, with a ratio of 1.002. So the
   event-level deficiency, at least on this sequence and with this estimator, **is not
   reflected in trajectory accuracy**.

> **Direct consequence: "matching the event density" is a weak validation test.**
> It passes even when the intra-interval motion structure is entirely absent. The
> C = 1.03 calibration on TartanGround (fitting the density to gothic's 5.22 ev/px/s) is
> exactly this weak test. It is not wrong — but it is **not sufficient**, and on its own it
> does not permit saying "the synthesis is correct".

**Open hypothesis (not tested):** the authors may have run ESIM with a **lower C + refractory
period** (and/or threshold noise). Refractory limits busy pixels, low C wakes up quiet
regions — together they give both the total count and the flat spatial distribution. Here
refractory is 0, so matching the total count was only possible by raising C (C\* = 1.25,
above the documented upper limit), and this silenced the quiet regions. **Suggested next
experiment:** a (C, refractory) grid search with an objective of not only count but
**count + spatial shape (L1)**; ~1 hour.

## 7. Transfer to TartanGround

TartanGround has no native reference, so direct validation is impossible. The variable that
bridges the gap is **the inter-frame pixel displacement** — ESIM's own requirement is that it
be "a few pixels".

![inter-frame displacement](figures/flow-compare.png)

| sequence (10 Hz) | median [px] | p95 [px] | interpolation needed for the ESIM target (3 px) |
|---|---|---|---|
| archviz | 3.38 | 35.27 | 12x |
| gothic | 11.43 | 35.83 | 12x |
| **downtown (TartanGround)** | **5.86** | **28.11** | **9x** |

**TartanGround is the mildest of the three sequences** (clearly so at p95), so the 10 Hz cost
measured on TartanAir is an **upper bound** for TartanGround — a conservative bound, not an
optimistic extrapolation.

**The strongest statement that can be made for TartanGround:**

> The esim_py call reproduces the reference ESIM output in terms of total count, polarity,
> time base and intra-interval motion structure (direct evidence, Arm A); the cost of the
> 10 Hz source was measured against a native reference on the same scene and expressed as a
> function of the inter-frame pixel displacement; TartanGround lies inside this measured
> range, indeed at its easy end.

**The statement that cannot be made:** *"The TartanGround events are correct."* There is no
reference there; what exists is a **bounded transfer**, and Arm A itself did not reach the
stereo baseline (section 6.3).

## 8. Stage 4 — ESVIO ATE/RPE

**Native arm** (`EXP-2026-09-30-ta-gothic-p007`, gothic-p007, rate 0.3, n=3):

| repetition | ATE SE3 RMSE [m] | % of path | ATE Sim3 | RPE 1 s | RPE 10 m | path ratio | poses |
|---|---|---|---|---|---|---|---|
| r1 | 0.259 | 0.11% | 0.252 | 0.036 | 0.104 | 0.982 | 1058 |
| r2 | 0.256 | 0.10% | 0.249 | 0.036 | 0.105 | 0.982 | 1058 |
| r3 | 0.260 | 0.11% | 0.253 | 0.037 | 0.112 | 0.982 | 1058 |

**Spread ±0.8%** — the same pose count in all three runs. gothic is practically deterministic.

This changes the criterion from the start: the [0.5x, 2.0x] band had been chosen for
TartanGround's 6.8x spread; here the native arm's own spread is not even 1.5%. **New criterion:**

| # | Criterion | Value |
|---|---|---|
| S1 | ATE SE3 ratio (esim / native, median of 3 repetitions) | [0.5, 2.0] = "same accuracy class" |
| S2 | Discriminating power | **every difference greater than 5% is real** (not noise) |
| S3 | RPE 10 m ratio | [0.7, 1.43] |
| S4 | `Initialization finish` 3/3 **and** coverage ≥ 90% | qualitative, mandatory |
| S5 | Path length / GT ratio | [0.9, 1.1] (native: 0.982) |

What is actually reported is not pass/fail but the **effect size**: how many times the
native ATE the esim arm's ATE is.

### 8.1 Generating the esim arm

gothic-p007's 10 Hz frames, with the Arm B' recipe (threshold fitted to the native event
COUNT), **one threshold for both cameras** (same sensor model):

| | native | esim (C = 0.8922) | difference |
|---|---|---|---|
| lcam events | 229 145 397 | 227 910 088 | **−0.54%** |
| rcam events | 228 938 299 | 224 841 304 | −1.79% |
| lcam density | 5.22 ev/px/s | 5.196 | −0.5% |

> C = 0.8922 lies **inside the documented 0.2-1.0 range** — unlike archviz's 1000 Hz arm
> with C\* = 1.2484. This strengthens the suspicion in section 9.1 ("lossy mp4 compression"):
> the anomalously high threshold appeared only in the mp4-sourced arm.

**The ONLY difference between the bags is the event data.** Image, IMU and pose files were
taken from the native folder via **relative symbolic links**, not copied. `check_bag.py`
confirmed the same message counts in both bags: 1072 images/camera, 107 025
`EventArray`/camera, 10 710 IMU, 107.1 s.

### 8.2 Results (n=3 + n=3)

| metric | native: median [min–max] | esim: median [min–max] | ratio |
|---|---|---|---|
| **ATE SE3 RMSE [m]** | 0.2590 [0.2560–0.2600] | 0.2594 [0.2577–0.2669] | **1.002** |
| ATE Sim3 RMSE [m] | 0.2520 [0.2490–0.2530] | 0.2521 [0.2505–0.2611] | 1.001 |
| RPE 1 s RMSE [m] | 0.0360 [0.0360–0.0370] | 0.0363 [0.0361–0.0385] | 1.008 |
| RPE 10 m RMSE [m] | 0.1050 [0.1040–0.1120] | 0.1056 [0.1047–0.1209] | 1.006 |

| criterion | result |
|---|---|
| **S1** ATE ratio ∈ [0.5, 2.0] | **PASS** — 1.002 |
| **S2** \|mean diff.\| ≤ 2·σ_pooled | **PASS** — 0.00303 vs 0.00752 m |
| **S3** RPE 10 m ratio ∈ [0.7, 1.43] | **PASS** — 1.006 |
| **S4** `Initialization finish` 3/3, coverage ≥ 90% | **PASS** — 3/3; 1058 poses, 105.7/107.1 s = 98.7% |
| **S5** path / GT ratio ∈ [0.9, 1.1] | **PASS** — native 0.982, esim 0.982-0.983 |

**The pose count is 1058 in both arms** — exactly the same.

The only difference is in repeatability: native spread 1.5% (max/min 1.016), esim 3.5%
(1.036). The esim arm is **2.3 times less repeatable**, but both are negligible next to the
6.8x spread measured on TartanGround.

### 8.3 Finding: the two arms diverge at the event level, not at the ESVIO level

| | native | esim (10 Hz) | distinguishable? |
|---|---|---|---|
| Sweep shift (t=1.5 s) | 248 px | **0 px** | **YES, decisively** |
| ATE SE3 | 0.2590 m | 0.2594 m | **NO** |
| RPE 10 m | 0.1050 m | 0.1056 m | **NO** |

This is not a contradiction; it is **the measurement itself**. The information ESVIO uses
lies in the part **common** to both sets: edge positions, event density, coarse temporal
profile. The intra-interval sweep structure — the only feature on which the two sets
decisively diverge — does not enter the estimate.

> **This result is therefore as much about ESVIO as it is about ESIM:**
> on this sequence and in this configuration ESVIO **essentially operates at frame rate**.
> The fact that the 1058 poses come out exactly the same in both arms further supports
> this — the estimator is locked to the frame rhythm, not to the fine structure of the
> event stream.

**IMPORTANT QUALIFICATION — gothic never approaches the decision boundary.** ESVIO's
"insufficient" counters (`launch.log`) are **zero** in both arms:

| sequence / arm | `Not enough features/parallax` | `IMU excitation not enough` |
|---|---|---|
| **gothic native** r1-r3 | **0** | **0** |
| **gothic esim** r1-r3 | **0** | **0** |
| TartanGround downtown (r03b/r1) | 39 | 17 |
| MVSEC indoor_flying1 (r1) | 45 | 19 |
| MVSEC indoor_flying2 (r1) | 114 | 56 |

> **Source: `health.txt`, i.e. the ROS node log (`$ROSLOG`).** The first measurement was
> made on `launch.log`; that **undercounts** — for the same run launch.log gives 16, ROSLOG
> 39, because part of the node output never reaches roslaunch's stdout. gothic's zeros are
> zero in both sources, so the verdict did not change; but cross-sequence comparison is
> meaningful only with ROSLOG. The source discrepancy was caught by a separate
> reproducibility-degradation survey.

This has **two** consequences, pointing in opposite directions:

1. **Positive:** the synthesized events do **not push** ESVIO towards the decision boundary.
   What is preserved is not only ATE but also feature/parallax health — i.e. the synthesis
   does not narrow the estimator's operating margin.
2. **Limiting:** this measurement was made **in a regime with ample margin**. On a sequence
   operating close to the decision boundary (MVSEC f1 45/19, f2 114/56; TartanGround 39/17)
   the absence of intra-interval structure **may matter**; this experiment does not test that.

> So the verdict "ESVIO does not use intra-interval structure" is correct but **conditional**:
> on gothic it does not use it, because it does not need to.

(The counter data are a finding of the separate reproducibility-degradation survey; the two
gothic arms were verified independently for this document.)

**The practical consequence cuts both ways:**
- **For feeding ESVIO**, synthesis from 10 Hz is sufficient (positive for TartanGround).
- **For methods that use intra-interval structure** (event-based optical flow, high-speed
  tracking, event-only odometry) it is NOT sufficient; there, the sweep test is a gate that
  must be passed.

### 8.4 Run provenance

Both arms were run **under single-job conditions** — this is deliberate; the whole
comparison depends on it:

| arm | time (UTC) | what else was on the machine |
|---|---|---|
| native r1-r3 | 2026-09-30 17:45–17:58 | queue ran one run at a time; no other computation |
| esim r1-r3 | 2026-10-01 03:36–03:57 | nothing (verified by a gate check) |

The esim arm was run on `b954f69` + a **dirty tree** (`--allow-dirty`): concurrent work on
the same machine had uncommitted changes to `config/runs.yaml`, `scripts/results_table.py`,
`scripts/health_check.sh`, `tools/esim/frames_to_events.py`. **The executing pipeline was
not affected** — the paths `src`, `launch`, `config/esvio_tartanair`, `run_esvio.sh`,
`to_tum.py`, `eval_run.sh`, `docker` were all verified clean. The changes were saved to each
run folder as `uncommitted.patch`.

## 9. Limitations

1. **The mp4 is lossy.** Arm A's input was re-encoded with H.264; the authors used raw frames.
   One explanation for C\* landing above the documented upper limit (1.0) could be codec
   flicker — at 1000 Hz the threshold might be crossed on every frame. The other is that the
   authors really used a high threshold on this sequence. **Not disambiguated.**
2. **The mp4 exists only for `lcam_front`.** Arm A is monocular and event-level; the stereo
   ESVIO comparison rests on the 10 Hz arms.
3. **Per-sequence C is undocumented.** C\* is an estimate recovered by count matching, not the
   authors' value. Refractory and threshold noise are entirely unknown.
4. **TartanAir's own warning:** *"the event data is collected separately from other
   modalities, some frames are inconsistent with other modalities in dynamic scenes"* —
   the 10 Hz PNGs may not be identical to the frames from which the events were generated.
5. **Event level on a single sequence (archviz).** TartanAir itself shows a 3.3x density
   spread (archviz 17.27, gothic 5.22 ev/px/s). The results are specific to a single scene.
6. **The ESVIO comparison is one sequence, one estimator, one configuration — and a regime
   with AMPLE margin.** The verdict in section 8.3 that "ESVIO does not use intra-interval
   structure" was measured for gothic-p007 + ESVIO (stereo, rate 0.3). On gothic the
   "insufficient" counters are **zero** in both arms (MVSEC f1: 45/19, f2: 114/56,
   TartanGround: 39/17), i.e. the estimator never approaches the decision boundary. On a sequence
   operating near the boundary the absence of intra-interval structure **may** matter; this
   experiment does not test that. In particular, it was **not tested on real sensor data such
   as MVSEC**.

7. **Step 5 (trajectory health check) asymmetry — resolved.** `health_check.sh` had carried a
   syntax error since `f53bad0` (2026-09-21); in the 32 affected `health.txt` files step 5
   had silently not run (the run did not stop because `rerun.sh` wrapped the call in
   `|| true`). The native arm was affected by this, the esim arm was not (since `/ws` is a
   live mount, it used the fixed working-tree version). The native arm's step 5 was
   regenerated, **without re-running**, on the same `esvio_result_no_loop.csv` with the fixed
   script and written as `health-step5.txt` (the original `health.txt` was not overwritten).
   Fix: `97d4521`.
8. **No upsampling arm.** vid2e Super-SloMo / esim_torch require CUDA; this machine has no
   NVIDIA GPU. Arm A already provides "what if it were 1000 Hz" **by measurement** — that is
   the upper bound of upsampling.
9. **Alternative validation path not tried:** on TartanGround it is possible to generate a
   local high-rate frame sequence by geometric warping with depth + 400 Hz poses; no ready
   tool exists, a separate task.

## 10. Reproduction

Data: `$DATA_ROOT/10-interim/tartanair/archviz-p000-1000hz/` (11 500 frames, 1.8 GB) ·
`archviz-p000-esim/{armA_1000hz,armB_10hz_sameC,armBp_10hz_matched}.h5` (802 MB) ·
outputs `$RUNS_ROOT/EXP-2026-09-30-esim-val/`.

```bash
# 1. 1000 Hz frames (mp4 from airlab; not on the HF mirror)
python3 tools/esim/fetch_mp4.py ArchVizTinyHouseDay --root $DATA_ROOT/30-external/tartanair --yes
docker exec esvio python3 /ws/tools/esim/mp4_to_frames.py <mp4> \
    /data/10-interim/tartanair/archviz-p000-1000hz --fps 1000

# 2. Thresholds
docker exec esvio python3 /ws/tools/esim/fit_threshold.py \
    /data/10-interim/tartanair/archviz-p000-1000hz fps:1000 \
    --target-h5 /data/10-interim/tartanair/archviz-p000/events_lcam_front.h5 \
    --lo 0.10 --hi 5.00 --json-out <out>/fit_archviz_1000hz.json

# 3. Arms (C* = 1.2484, C10 = 0.1792)
docker exec esvio python3 /ws/tools/esim/frames_to_events.py <dir> <ts> <out.h5> --cp <C>

# 4. Comparison + sweep
docker exec esvio python3 /ws/tools/esim/compare_events.py --ref <native.h5> \
    --arm "A 1000Hz:<armA>" --arm "B 10Hz C*:<armB>" --arm "Bp 10Hz matched:<armBp>" \
    --out-dir <out>/compare
docker exec esvio python3 /ws/tools/esim/sweep_h5.py --arm ... --starts 1.5,3.5,5.5,7.5,9.5
```

All numbers are in `<out>/*.json`; `compare/compare_events_arrays.npz` holds the raw bin and
block arrays, so if a metric definition changes there is no need to rescan the h5 files.

## References

- [TartanAir Modalities](https://tartanair.org/modalities.html) — 1000 Hz sampling, ESIM, 0.2-1.0 threshold range
- [castacks/tartanairpy](https://github.com/castacks/tartanairpy) — `mp4` modality
- [ESIM: an Open Event Camera Simulator](https://proceedings.mlr.press/v87/rebecq18a/rebecq18a.pdf) — algorithm and the "a few pixels" requirement
