# Contrast threshold (C) — literature and real cameras

> Purpose: choose the C value for TartanGround event synthesis from a **sourced**
> range, and show where the existing `C = 1.03` result falls.
> Related: [esim-validation.md](esim-validation.md) · [results.md](results.md)

## 0. Unit warning — percent and log are not the same thing

ESIM (and `esim_py`) define the threshold on the **log intensity** difference: an event
is generated when `|log I(t) - log I_ref| >= C`. Manufacturer datasheets instead give
a **relative brightness change** in percent (`dI/I`). Conversion:

    C = ln(1 + dI/I)          dI/I = exp(C) - 1

For small values the two are nearly identical (15% -> 0.140); for large values they
diverge (C = 1.0 -> 172%). The table below is reduced to a single unit using this conversion.

## 1. Datasheet values of real cameras

| Sensor | Manufacturer value | C in log units |
|---|---|---|
| iniVation **DAVIS346** | 14.3% (ON) / 22.5% (OFF), with 50% of pixels responding | **0.134 / 0.203** |
| Prophesee/Sony **IMX636** (EVK4 HD) | nominal contrast threshold 25% | **0.223** |

Both lie in the ~0.13-0.22 band. This is the **nominal** value; on both cameras it can
be changed via bias settings, and the threshold varies from pixel to pixel.

## 2. Simulation literature

Stoffregen et al., *Reducing the Sim-to-Real Gap for Event Cameras*, ECCV 2020
([arXiv:2003.09078](https://arxiv.org/abs/2003.09078)) is the study that measures this
question directly. Findings:

| Context | C |
|---|---|
| **Established practice** when generating training data with ESIM | `N(mu = 0.18, sigma = 0.03)` |
| The authors' own DAVIS240C, calibrated against the simulator | **~0.5** |
| Effective threshold matching the **IJRR / ECD** dataset | **0.2 - 0.5** |
| Effective threshold matching the **MVSEC** dataset | **~1.0** |
| The authors' training-data sweep | 0.1 - 1.5 |

Two points matter:

1. **Nominal and effective thresholds differ.** The same DAVIS family behaves like
   0.2-0.5 in IJRR and ~1.0 in MVSEC — scene illumination, bias settings and the noise
   floor enlarge the effective threshold. A "realistic C" is therefore not a single number.
2. Low C means **more events**; the authors note that training with low C narrows the
   dynamic range.

The TartanAir V2 documentation ([tartanair.org/modalities.html](https://tartanair.org/modalities.html))
states that its events were generated with thresholds varying between **0.2 - 1.0** —
a deliberately wide range, chosen to generalize across different event cameras.

## 3. Resulting recommendation

| Candidate C | Rationale | Where it falls |
|---|---|---|
| **0.20** | DAVIS346 OFF threshold (0.203), IMX636 (0.223), the `N(0.18, 0.03)` convention (within 1 sigma), lower end of the TartanAir range | **Hardware-realistic** end |
| **0.50** | Stoffregen's own DAVIS240C calibration; upper end of the IJRR effective range | **Middle**, recording-realistic |
| 1.03 (current) | Matches the MVSEC effective threshold (~1.0); was found by fitting to the event DENSITY of TartanAir gothic (5.22 ev/px/s) | **Upper** end of the range |

**The current 1.03 is not arbitrary** — it coincides with the MVSEC effective threshold
and sits exactly at the upper limit of TartanAir V2's documented 0.2-1.0 range. But it
is not the value meant by "a typical event camera": datasheets say 0.13-0.22.

## 3b. Threshold is not the same as DENSITY — and this decided the choice

The first recommendation was C = 0.20 (closest to hardware). The cost estimate exposed
the problem:

| C | events/camera | ev/px/s | bag | conversion |
|---|---|---|---|---|
| 1.03 (current) | 275 250 198 **(measured)** | **5.20** | 8.3 GB | ~50 min |
| 0.75 | 409 M (estimate) | 7.7 | 12 GB | ~1.2 h |
| **0.50 (selected)** | **667 965 000 (measured)** | **12.62** | **~20 GB** | **~2.2 h** |
| 0.35 | 1 001 630 279 **(measured)** | 18.93 | ~30 GB | ~3.0 h |
| 0.20 | 2.13 G (estimate) | **40.2** | 64 GB | ~6.4 h |

**Measurement (2026-10-01, downtown-p2000 lcam, full sequence, 1293 frames):** the
estimates were made with `events ~ C^-1.247`, an exponent derived from the 10 Hz
archviz measurement (C 1.2484 -> 0.1792, a 6.97x decrease, an 11.25x increase in
events). The count sweep confirmed them:

| | estimate | measured | deviation |
|---|---|---|---|
| C = 0.50 | 678 M · 12.8 | **668 M · 12.62** | 1.5% |
| C = 0.35 | 1.058 G · 20.0 | **1.002 G · 18.93** | 5.3% |

Exponent from downtown's own data: between 1.03->0.50 **k = 1.227**, between
0.50->0.35 **k = 1.136**. The exponent drops slightly as the threshold decreases
(saturation) — so the C = 0.20 estimate (2.13 G) is probably an upper bound, with the
true value somewhat lower. The synthesis itself is cheap (count pass 106 s / 150 s);
the entire cost is bag writing.

Reference points: real DAVIS346 (MVSEC) **2.18**, TartanAir gothic **5.22**, TartanAir
archviz **17.27** ev/px/s.

**C = 0.20 gives 40.2 ev/px/s on this sequence — relative to the real DAVIS346, 18 times higher.**
The reason for the contradiction is conceptual: **the threshold is a property of the
SENSOR, whereas density is sensor x scene x motion.** TartanGround is 10 Hz and the
inter-frame displacement is large (median 5.86 px, p95 28.11 px); ESIM converts all of
this motion into events by linear interpolation. A real camera with the same threshold
would not produce that many events in this scene. So **matching the hardware threshold
and matching a realistic density cannot be done at the same time on this sequence** —
the current C = 1.03 chose the latter, C = 0.20 would choose the former.

**Choice: C = 0.50** (author's decision, 2026-10-01). It reasonably satisfies both:
Stoffregen's own DAVIS240C calibration, upper end of the IJRR effective range, inside
TartanAir's documented range, and a density between TartanAir's OWN two sequences
(5.22 and 17.27) — i.e. it does not leave the spread of the reference dataset itself.
It differs from the current 1.03 by 2.1x, i.e. a measurable difference.

## 4. Cost warning

The event count grows roughly as `1/C`, but because pixels that never trigger at a high
threshold become active, it is in practice **super-linear**: in archviz,
C 1.2484 -> 0.1792 (a 7x decrease) increased the event count **11.3x**
([esim-validation.md](esim-validation.md), arms B and B').

On TartanGround downtown-p2000, C = 1.03 -> 275 M events/camera, 1.22 GB h5,
8.26 GB bag. **C = 0.20 was never measured:** no C = 0.20 conversion was run, and the
C = 0.20 row in section 3b (event count, density, bag size, conversion time) is an
[ESTIMATE] extrapolated from `events ~ C^-1.247`. The measured points are C = 1.03,
0.50 and 0.35 (section 3b). With the current tooling a C = 0.20 bag is also not
feasible on this machine: `tartanair_to_bag.py` loads all events of one camera into
RAM, which would exceed the container memory limit (see the memory-limit note in
[results.md](results.md)).

## References

- iniVation DAVIS346 documentation — <https://docs.inivation.com/hardware/current-products/davis346.html>
- Prophesee EVK4 HD (IMX636) product page — <https://www.prophesee.ai/event-camera-evk4/>
- T. Stoffregen, C. Scheerlinck, D. Scaramuzza, T. Drummond, N. Barnes, L. Kleeman,
  R. Mahony, *Reducing the Sim-to-Real Gap for Event Cameras*, ECCV 2020 —
  <https://arxiv.org/abs/2003.09078>
- H. Rebecq, D. Gehrig, D. Scaramuzza, *ESIM: an Open Event Camera Simulator*,
  CoRL 2018 — <https://proceedings.mlr.press/v87/rebecq18a/rebecq18a.pdf>
- TartanAir V2 modality documentation — <https://tartanair.org/modalities.html>
