# Linear frame interpolation before ESIM (TartanGround Downtown P2000)

Question: does inserting linearly interpolated frames between the 10 Hz TartanGround frames change
the events that ESIM produces?

Method: 200 source frames (about 20 s of the sequence) were up-sampled by k = 2 and k = 4 with
`experiments/interpolation/lerp_upsample.py` (I = (1 - a) A + a B); the k = 1 control arm was passed
through the same script. Events were generated with the unchanged `tools/esim/frames_to_events.py`,
C = 0.50 (cp = cn), refractory period 0.

| k | Frames | Events | Events / px / s | Positive fraction | Duration [s] |
|---|---|---|---|---|---|
| 1 | 200 | 112 167 436 | 13.7662 | 0.49842695878 | 19.89263 |
| 2 | 399 | 112 167 436 | 13.7640 | 0.49842695878 | 19.89590 |
| 4 | 797 | 112 167 436 | 13.7627 | 0.49842695878 | 19.89768 |

Result: the event count and the positive fraction are identical in all three arms. The small change
in events / px / s comes from the slightly longer duration (the timestamps of the inserted frames).

Reason: ESIM already interpolates each pixel's log intensity linearly between two frames; a linearly
interpolated intermediate frame only splits that ramp and adds no new motion. Methods that estimate
the motion between frames (e.g. v2e with SuperSloMo) or rendering at a higher rate would be needed.

Source data: `events_k{1,2,4}.json` written by `frames_to_events.py --json-out` (run folder
`40-runs/_scratch/interp/`, not part of this package).
