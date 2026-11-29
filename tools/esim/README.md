# tools/esim — ESIM event synthesis and validation

1. **Generation:** synthesize events from an image sequence with `esim_py`
   (TartanGround has no event modality).
2. **Validation:** measure the synthesis against a sequence that **has native events**
   (TartanAir V2) — see `results/esim-validation.md`.

The scripts run **inside the esvio container** (`esim_py`, `h5py`, `hdf5plugin`, `cv2`,
`matplotlib` are installed there), not on the host. Exception: `fetch_mp4.py` runs on the
host with the tartanair venv (`tools/tartanair/.venv`).

```bash
docker exec esvio python3 /ws/tools/esim/<script>.py ...
```

## Scripts

| Script | Purpose |
|---|---|
| `frames_to_events.py` | Image sequence -> event h5 (TartanAir V2 layout). `--stride` decimates the source frame rate, `--count-only` only counts. |
| `mp4_to_frames.py` | Decode the TartanAir V2 1000 Hz `mp4` modality into frames + timestamps. |
| `fetch_mp4.py` | Download the `mp4` modality (whole environment, airlab source). |
| `fit_threshold.py` | Fit the contrast threshold C to a target event count by bisection. |
| `compare_events.py` | Compare reference and arms: count, rate profile, polarity, spatial distribution, event images. |
| `sweep_h5.py` | Sweep test: is intra-frame motion preserved in the events? |
| `flow_compare.py` | Compare inter-frame pixel displacement across sequences on one scale. |

`tools/tartanground/tartanground_to_events.py` is a shim that forwards to
`frames_to_events.py`. `tools/tartanground/measure_event_sweep.py` is the rosbag version of
`sweep_h5.py`; both give -7 / -19 / +5 px on TartanAir gothic native events.

## Output format

Same layout as TartanAir V2:

```
events/t   int64   ns from sequence start
events/x   uint16
events/y   uint16
events/p   uint8   0 = negative, 1 = positive
ms_to_idx  uint64  ms bucket -> first index into events/*
```

`tools/tartanair/tartanair_to_bag.py` reads these files unchanged. `esim_py` outputs
polarity as ±1; `frames_to_events.py` maps it to 0/1 with `p = (pol > 0)`.

**Telling files apart:** generated files store their parameters as h5 attributes
(`contrast_threshold_pos/neg`, `refractory_period`, `log_eps`, `use_log`, `stride`,
`source_fps`). TartanAir's own files have **no attributes**. Compression also differs:
TartanAir uses Blosc (`hdf5plugin` required), generated files use gzip.

## Known limitations

* **ESIM assumption:** inter-frame pixel displacement must be "a few pixels". A 10 Hz source
  violates this (TartanGround downtown: median 5.5 px, p95 25 px). Measured by
  `flow_compare.py`.
* **Intra-frame motion is not preserved.** ESIM interpolates each pixel's intensity linearly
  between two frames and has no notion of motion (`sweep_h5.py`). The threshold cannot fix
  this; only a higher source frame rate can.
* **Calibrate the threshold on the full sequence.** A threshold fitted on the first 50 frames
  deviated by 62% on the full TartanGround sequence.
