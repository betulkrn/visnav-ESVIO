#!/usr/bin/env python3
"""Event sweep test on h5 files: does intra-frame motion survive in each event set?

Same algorithm as tools/tartanground/measure_event_sweep.py (rosbag input), for several
h5 arms in one table. Within each window, x-histograms of the first and last quartile
(in time) of events in a row band are cross-correlated; the peak lag is the sweep.
  real / high-frame-rate synthesis -> lag != 0 (edges sweep)
  linear interpolation from 10 Hz   -> lag == 0 (ESIM ramps each pixel linearly in time)
Reference: TartanAir gothic native events -7 / -19 / +5 px; TartanGround 10 Hz synthesis 0.
Window = comparison frame interval (--frame-ms, default 100 ms = 10 Hz), same for all arms.

Usage:
    python3 sweep_h5.py --arm "native:/data/.../events_lcam_front.h5" \\
                        --arm "1000 Hz:/runs/_scratch/ev_1000hz.h5" \\
                        --arm "10 Hz:/runs/_scratch/ev_10hz.h5" \\
                        --starts 2.0,4.0,6.0,8.0,10.0
"""
import argparse
import json
import os
import sys

import numpy as np


def load_window(f, ms_to_idx, t0_ns, t1_ns, row, half, n_total):
    """(x, dt) of events in [t0_ns, t1_ns) with |y - row| <= half."""
    a_ms, b_ms = int(t0_ns // 1_000_000), int(t1_ns // 1_000_000) + 1
    if ms_to_idx is not None:
        m = len(ms_to_idx)
        a = int(ms_to_idx[a_ms]) if a_ms < m else n_total
        b = int(ms_to_idx[b_ms]) if b_ms < m else n_total
    else:
        t = f["events/t"]
        a = int(np.searchsorted(t[:], t0_ns, "left"))
        b = int(np.searchsorted(t[:], t1_ns, "left"))
    if b <= a:
        return np.array([]), np.array([])
    t = f["events/t"][a:b]
    x = f["events/x"][a:b]
    y = f["events/y"][a:b]
    m = (t >= t0_ns) & (t < t1_ns) & (np.abs(y.astype(np.int32) - row) <= half)
    return x[m].astype(np.float64), (t[m] - t0_ns) / 1e9


def sweep_one(path, label, starts_s, frame_ms, row, half, width):
    import h5py
    try:
        import hdf5plugin  # noqa: F401
    except ImportError:
        pass
    out = []
    with h5py.File(path, "r") as f:
        n = int(f["events/t"].shape[0])
        ms_to_idx = f["ms_to_idx"][:] if "ms_to_idx" in f else None
        for s in starts_s:
            t0 = int(round(s * 1e9))
            t1 = t0 + frame_ms * 1_000_000
            xs, ts = load_window(f, ms_to_idx, t0, t1, row, half, n)
            if len(xs) < 500:
                out.append({"start_s": s, "n": int(len(xs)), "lag_px": None,
                            "flow_px_s": None})
                continue
            lo, hi = np.percentile(ts, 25), np.percentile(ts, 75)

            def hist(mask):
                return np.histogram(xs[mask], bins=np.arange(width + 1))[0].astype(float)

            a, b = hist(ts < lo), hist(ts > hi)
            a -= a.mean()
            b -= b.mean()
            c = np.correlate(b, a, mode="full")
            lag = int(np.arange(-width + 1, width)[np.argmax(c)])
            dtc = ts[ts > hi].mean() - ts[ts < lo].mean()
            out.append({"start_s": s, "n": int(len(xs)), "lag_px": lag,
                        "flow_px_s": float(lag / dtc) if dtc > 0 else None})
    return {"label": label, "path": path, "windows": out}


def verdict(res):
    lags = [w["lag_px"] for w in res["windows"] if w["lag_px"] is not None]
    if not lags:
        return "too few events (increase --half)"
    if max(abs(l) for l in lags) == 0:
        return "NO SWEEP - intra-frame motion not preserved"
    return "sweep present - lag %s px" % "/".join(str(l) for l in lags)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--arm", action="append", default=[], help="'label:path.h5'")
    ap.add_argument("--starts", default="2,4,6,8,10",
                    help="window start times [s], comma-separated")
    ap.add_argument("--frame-ms", type=int, default=100,
                    help="window length [ms] (default 100 = 10 Hz frame interval)")
    ap.add_argument("--row", type=int, default=320, help="image row to analyse")
    ap.add_argument("--half", type=int, default=8, help="band half-width [px]")
    ap.add_argument("--width", type=int, default=640)
    ap.add_argument("--json-out", default="")
    args = ap.parse_args()

    if not args.arm:
        sys.exit("Give at least one --arm ('label:path.h5').")
    starts = [float(s) for s in args.starts.split(",")]

    results = []
    for spec in args.arm:
        if ":" not in spec:
            sys.exit("--arm must be 'label:path.h5': " + spec)
        label, path = spec.split(":", 1)
        print("=== %s" % label)
        r = sweep_one(path, label, starts, args.frame_ms, args.row, args.half, args.width)
        r["verdict"] = verdict(r)
        results.append(r)
        print("  %8s %9s %11s %12s" % ("t[s]", "events", "lag[px]", "flow[px/s]"))
        for w in r["windows"]:
            print("  %8.2f %9d %11s %12s" % (
                w["start_s"], w["n"],
                w["lag_px"] if w["lag_px"] is not None else "too few",
                "%.0f" % w["flow_px_s"] if w["flow_px_s"] else "-"))
        print("  VERDICT: %s\n" % r["verdict"])

    print("=== SUMMARY ===")
    for r in results:
        print("  %-14s %s" % (r["label"], r["verdict"]))

    if args.json_out:
        os.makedirs(os.path.dirname(os.path.abspath(args.json_out)) or ".", exist_ok=True)
        with open(args.json_out, "w") as fh:
            json.dump({"frame_ms": args.frame_ms, "row": args.row, "half": args.half,
                       "arms": results}, fh, indent=2)
        print("\nJSON: %s" % args.json_out)


if __name__ == "__main__":
    main()
