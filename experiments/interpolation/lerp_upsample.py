#!/usr/bin/env python3
"""Insert linear intermediate frames (cross-fade) into an image sequence for ESIM tests.

Writes frames only; events are generated with the unchanged tools/esim/frames_to_events.py.
For each consecutive pair (A, B) and j = 0..k-1, alpha = j/k:
    I = (1-alpha)*A + alpha*B                    (default, pixel domain)
    L = (1-alpha)*ln(A+eps) + alpha*ln(B+eps)    (--log-blend)
plus the last frame -> (N-1)*k + 1 frames; timestamps interpolated with the same alpha
(out_dir/cam_time.npy), parameters in out_dir/meta.json.
Frames are read and written as 8-bit grayscale, as ESIM reads them (esim.cpp:77
IMREAD_GRAYSCALE); run the k=1 control arm through this script too. Quantization
<= 0.5/255 (~0.4% of a C=0.50 log threshold).
Expected (and measured) result: no-op for event count and polarity, since each half-interval
stays monotonic and ESIM crosses the same set of levels (esim.cpp:183-209).

Usage:
    python3 lerp_upsample.py <image_dir> <timestamps> <out_dir> --k K [options]

  <timestamps>: .npy (seconds, one row per frame) or "fps:<value>".

Example (in the container):
    python3 /ws/experiments/interpolation/lerp_upsample.py \\
        /data/10-interim/tartanground/downtown-p2000/image_lcam_front \\
        /data/10-interim/tartanground/downtown-p2000/imu/cam_time.npy \\
        /runs/_scratch/interp/k2 --k 2 --limit 200
"""
import argparse
import glob
import json
import os
import sys
import time

import numpy as np


def load_timestamps(spec, n_paths):
    """Timestamps [s] from a .npy file or 'fps:<value>' (same rule as frames_to_events.py)."""
    if spec.startswith("fps:"):
        fps = float(spec[4:])
        if fps <= 0:
            sys.exit("fps must be positive: " + spec)
        return np.arange(n_paths, dtype=np.float64) / fps
    return np.load(spec).astype(np.float64)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("image_dir", help="source frames (*.png)")
    ap.add_argument("timestamps", help=".npy [s] or 'fps:<value>'")
    ap.add_argument("out_dir", help="output frame directory")
    ap.add_argument("--k", type=int, default=2,
                    help="upsampling factor. 1 = grayscale copy only (control arm), "
                         "2 = 1 intermediate frame per pair, 4 = 3 intermediate frames.")
    ap.add_argument("--start", type=int, default=0, help="first frame index")
    ap.add_argument("--limit", type=int, default=0,
                    help="number of source frames to process (0 = all)")
    ap.add_argument("--log-blend", action="store_true",
                    help="blend in the ln(I+eps) domain, matching ESIM's internal "
                         "model; tests the no-op expectation up to quantization.")
    ap.add_argument("--log-eps", type=float, default=1e-3,
                    help="eps for --log-blend "
                         "(same default as frames_to_events.py)")
    ap.add_argument("--png-level", type=int, default=3,
                    help="PNG compression level 0-9 (low = fast, larger files)")
    ap.add_argument("--force", action="store_true",
                    help="delete existing .png files in out_dir and continue")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()

    if args.k < 1:
        sys.exit("--k must be >= 1.")

    import cv2

    paths = sorted(glob.glob(os.path.join(args.image_dir, "*.png")))
    if not paths:
        sys.exit("No .png files in: " + args.image_dir)

    ts = load_timestamps(args.timestamps, len(paths))
    n_avail = min(len(ts), len(paths))
    paths, ts = paths[:n_avail], ts[:n_avail]

    a0 = args.start
    a1 = n_avail if not args.limit else min(n_avail, a0 + args.limit)
    paths, ts = paths[a0:a1], ts[a0:a1]
    n = len(paths)
    if n < 2:
        sys.exit("At least 2 frames required (%d in the selected range)." % n)

    # ---- output directory ----
    # Must be empty: frames_to_events.py globs *.png, stale frames would corrupt the sequence.
    os.makedirs(args.out_dir, exist_ok=True)
    stale = glob.glob(os.path.join(args.out_dir, "*.png"))
    if stale:
        if not args.force:
            sys.exit("%s contains %d .png files. Use --force or delete the directory."
                     % (args.out_dir, len(stale)))
        for p in stale:
            os.remove(p)

    n_out = (n - 1) * args.k + 1
    if not args.quiet:
        print("Source frames   : %d  (index %d-%d)" % (n, a0, a1 - 1))
        print("Factor (k)      : %d   -> output frames: %d" % (args.k, n_out))
        print("Duration        : %.3f s  (%.2f Hz -> %.2f Hz)"
              % (ts[-1] - ts[0], (n - 1) / (ts[-1] - ts[0]),
                 (n_out - 1) / (ts[-1] - ts[0])))
        print("Blend domain    : %s" % ("ln(I+%.1e)" % args.log_eps
                                        if args.log_blend else "pixel (I)"))

    png_opt = [cv2.IMWRITE_PNG_COMPRESSION, args.png_level]
    ts_out = np.empty(n_out, dtype=np.float64)
    t0 = time.time()
    idx = 0

    # Each frame is read once: B of this pair becomes A of the next.
    A = cv2.imread(paths[0], cv2.IMREAD_GRAYSCALE)
    if A is None:
        sys.exit("Cannot read: " + paths[0])
    h, w = A.shape
    Af = A.astype(np.float32)
    if args.log_blend:
        Af = np.log(Af / 255.0 + args.log_eps)

    for i in range(n - 1):
        B = cv2.imread(paths[i + 1], cv2.IMREAD_GRAYSCALE)
        if B is None:
            sys.exit("Cannot read: " + paths[i + 1])
        if B.shape != (h, w):
            sys.exit("Frame size changed: %s %s != %s"
                     % (paths[i + 1], B.shape, (h, w)))
        Bf = B.astype(np.float32)
        if args.log_blend:
            Bf = np.log(Bf / 255.0 + args.log_eps)

        for j in range(args.k):
            alpha = j / float(args.k)
            if j == 0:
                out = A                      # endpoint: source frame unchanged
            else:
                m = (1.0 - alpha) * Af + alpha * Bf
                if args.log_blend:
                    m = (np.exp(m) - args.log_eps) * 255.0
                out = np.clip(np.rint(m), 0, 255).astype(np.uint8)
            cv2.imwrite(os.path.join(args.out_dir, "%06d.png" % idx), out, png_opt)
            ts_out[idx] = ts[i] + (ts[i + 1] - ts[i]) * alpha
            idx += 1

        A, Af = B, Bf
        if not args.quiet and (i + 1) % 50 == 0:
            print("  ... %d/%d pairs  [%.0f s]" % (i + 1, n - 1, time.time() - t0),
                  flush=True)

    # last frame (endpoint)
    cv2.imwrite(os.path.join(args.out_dir, "%06d.png" % idx), A, png_opt)
    ts_out[idx] = ts[-1]
    idx += 1
    assert idx == n_out, (idx, n_out)

    np.save(os.path.join(args.out_dir, "cam_time.npy"), ts_out)

    meta = {
        "source_image_dir": os.path.abspath(args.image_dir),
        "source_timestamps": args.timestamps,
        "start": a0, "limit": args.limit,
        "num_source_frames": n,
        "k": args.k,
        "num_output_frames": n_out,
        "log_blend": args.log_blend,
        "log_eps": args.log_eps if args.log_blend else None,
        "duration_s": float(ts[-1] - ts[0]),
        "effective_fps": float((n_out - 1) / (ts[-1] - ts[0])),
        "width": w, "height": h,
        "elapsed_s": time.time() - t0,
    }
    with open(os.path.join(args.out_dir, "meta.json"), "w") as fh:
        json.dump(meta, fh, indent=2)

    if not args.quiet:
        mb = sum(os.path.getsize(p) for p in
                 glob.glob(os.path.join(args.out_dir, "*.png"))) / 1e6
        print("\n--- result ---")
        print("Written         : %d frames, %.1f MB -> %s" % (n_out, mb, args.out_dir))
        print("Timestamps      : %s/cam_time.npy" % args.out_dir)
        print("Elapsed         : %.1f s" % (time.time() - t0))
        print("\nNext step (event generation, no h5 written):")
        print("  python3 %s/frames_to_events.py \\"
              % os.path.dirname(os.path.abspath(__file__)))
        print("      %s %s/cam_time.npy /dev/null \\" % (args.out_dir, args.out_dir))
        print("      --cp 0.50 --cn 0.50 --chunk %d --count-only --json-out <...>.json"
              % (50 * args.k + 1))


if __name__ == "__main__":
    main()
