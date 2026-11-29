#!/usr/bin/env python3
"""Fit the contrast threshold C to a target event count by bisection.

TartanAir V2 does not record its C (docs: "0.2 to 1.0"; h5 files have no attributes),
so the C that reproduces the reference event count from the same frames is the estimate.
Assumes the event count decreases monotonically with C.
Calibrate on the full sequence: a short prefix is misleading (TartanGround: C=0.70 gave
5.21 events/px/s on the first 50 frames, 8.44 on the full sequence). --limit marks the
result as provisional.

Usage:
    python3 fit_threshold.py <image_dir> <timestamps> --target-events N [options]
    python3 fit_threshold.py <image_dir> <timestamps> --target-h5 <reference.h5> [options]

Example (arm A: 1000 Hz frames, fit to the archviz native count):
    python3 fit_threshold.py /runs/_scratch/archviz-1000hz fps:1000 \\
        --target-h5 /data/10-interim/tartanair/archviz-p000/events_lcam_front.h5 \\
        --json-out /runs/_scratch/fit_archviz_1000hz.json
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
GEN = os.path.join(HERE, "frames_to_events.py")


def count_events(image_dir, timestamps, c, extra):
    """Run frames_to_events.py --count-only and return its JSON summary.

    Separate process so the GB-scale esim_py output is freed after each trial.
    """
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as fh:
        jpath = fh.name
    cmd = [sys.executable, GEN, image_dir, timestamps, "/dev/null",
           "--cp", "%.6f" % c, "--cn", "%.6f" % c,
           "--count-only", "--quiet", "--json-out", jpath] + extra
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write(r.stdout + r.stderr)
        raise SystemExit("frames_to_events.py failed (C=%.4f)" % c)
    with open(jpath) as f:
        summary = json.load(f)
    os.unlink(jpath)
    return summary


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("image_dir")
    ap.add_argument("timestamps", help=".npy file [s] or 'fps:<value>'")
    ap.add_argument("--target-events", type=int, default=0, help="target event count")
    ap.add_argument("--target-h5", default="",
                    help="read the target count from this reference h5 (len(events/t))")
    ap.add_argument("--lo", type=float, default=0.05, help="lower search bound")
    ap.add_argument("--hi", type=float, default=2.50, help="upper search bound")
    ap.add_argument("--tol", type=float, default=0.02,
                    help="accepted relative count error (default 2%%)")
    ap.add_argument("--max-iter", type=int, default=12)
    ap.add_argument("--stride", type=int, default=1, help="frames_to_events.py --stride")
    ap.add_argument("--limit", type=int, default=0,
                    help="CAUTION: calibration on a short prefix is misleading")
    ap.add_argument("--chunk", type=int, default=200)
    ap.add_argument("--json-out", default="")
    args = ap.parse_args()

    target = args.target_events
    if args.target_h5:
        import h5py
        try:
            import hdf5plugin  # noqa: F401  (TartanAir h5 uses Blosc; import registers it)
        except ImportError:
            pass
        with h5py.File(args.target_h5, "r") as f:
            target = int(f["events/t"].shape[0])
    if not target:
        sys.exit("Give --target-events or --target-h5.")

    extra = ["--stride", str(args.stride), "--chunk", str(args.chunk)]
    if args.limit:
        extra += ["--limit", str(args.limit)]
        print("!!! WARNING: --limit %d given. A threshold calibrated on a short prefix\n"
              "    deviated by up to 60%% on the full sequence (TartanGround).\n"
              "    Result is PROVISIONAL; run without --limit for the final value.\n" % args.limit)

    print("Target events     : {:,}".format(target))
    print("Search range      : [%.3f, %.3f]   tol: %.1f%%" % (args.lo, args.hi, 100 * args.tol))
    print()

    lo, hi = args.lo, args.hi
    trials = []
    best = None

    for it in range(1, args.max_iter + 1):
        c = (lo + hi) / 2.0
        s = count_events(args.image_dir, args.timestamps, c, extra)
        n = s["num_events"]
        rel = (n - target) / target
        trials.append({"iter": it, "c": c, "num_events": n, "rel_err": rel,
                       "events_per_px_per_s": s["events_per_px_per_s"],
                       "positive_fraction": s["positive_fraction"]})
        print("  %2d  C=%.4f  ->  %14s  (%+.2f%%)  %.3f ev/px/s"
              % (it, c, "{:,}".format(n), 100 * rel, s["events_per_px_per_s"]),
              flush=True)

        if best is None or abs(rel) < abs(best["rel_err"]):
            best = trials[-1]
        if abs(rel) <= args.tol:
            print("\n  tolerance met.")
            break
        # count decreases with C: too many events -> raise threshold
        if n > target:
            lo = c
        else:
            hi = c
        if hi - lo < 1e-4:
            print("\n  interval closed (C may be at a bound; widen --lo/--hi).")
            break

    print("\n--- result ---")
    print("Best C           : %.4f" % best["c"])
    print("Events           : {:,}  (target {:,}, error {:+.2%})".format(
        best["num_events"], target, best["rel_err"]))
    print("Density          : %.3f events/px/s" % best["events_per_px_per_s"])
    print("Positive fraction: %.4f" % best["positive_fraction"])
    if abs(best["rel_err"]) > args.tol:
        print("WARNING: tolerance not met. C may be outside "
              "(--lo/--hi), or the target is unreachable at this frame rate.")

    out = {"image_dir": args.image_dir, "timestamps": args.timestamps,
           "stride": args.stride, "limit": args.limit,
           "target_events": target, "best": best, "trials": trials,
           "provisional": bool(args.limit)}
    if args.json_out:
        os.makedirs(os.path.dirname(os.path.abspath(args.json_out)) or ".", exist_ok=True)
        with open(args.json_out, "w") as fh:
            json.dump(out, fh, indent=2)
        print("JSON             : %s" % args.json_out)


if __name__ == "__main__":
    main()
