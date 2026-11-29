#!/usr/bin/env python3
"""Compare inter-frame pixel displacement across sequences on one scale.

ESIM assumes at most a few pixels of motion between consecutive frames, so synthesis
quality depends on displacement per frame, not on frame rate itself. Same statistic as
tools/tartanground/measure_flow.py (Farneback dense flow: median / p95 / peak), for several
sequences and effective frame rates (--stride). p95 is the relevant figure: events come
from edges, while the median is pulled down by sky / flat walls.

Usage:
    python3 flow_compare.py --out-dir <dir> \\
        --set "archviz 1000Hz:/runs/_scratch/archviz-1000hz:1000:1" \\
        --set "archviz 10Hz:/data/10-interim/tartanair/archviz-p000/image_lcam_front:10:1" \\
        --set "gothic 10Hz:/data/10-interim/tartanair/gothicisland-p007/image_lcam_front:10:1" \\
        --set "downtown 10Hz:/data/10-interim/tartanground/downtown-p2000/image_lcam_front:10:1"

  --set format: "label:dir:fps[:stride]"; effective rate = fps/stride
  (stride=100 measures a 1000 Hz source at 10 Hz).
"""
import argparse
import glob
import json
import os
import sys

import numpy as np


def measure(image_dir, pairs, stride):
    import cv2
    files = sorted(glob.glob(os.path.join(image_dir, "*.png")))
    if len(files) < stride + 1:
        sys.exit("Not enough frames (%d) : %s" % (len(files), image_dir))
    idx = np.linspace(0, len(files) - 1 - stride, pairs).astype(int)
    med, p95, mx = [], [], []
    for k, i in enumerate(idx):
        a = cv2.imread(files[i], cv2.IMREAD_GRAYSCALE)
        b = cv2.imread(files[i + stride], cv2.IMREAD_GRAYSCALE)
        if a is None or b is None:
            continue
        flow = cv2.calcOpticalFlowFarneback(a, b, None, 0.5, 4, 25, 3, 7, 1.5, 0)
        m = np.linalg.norm(flow, axis=2)
        med.append(float(np.median(m)))
        p95.append(float(np.percentile(m, 95)))
        mx.append(float(m.max()))
        if (k + 1) % 20 == 0:
            print("    ... %d/%d pairs" % (k + 1, len(idx)), flush=True)
    return np.array(med), np.array(p95), np.array(mx), len(files)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--set", action="append", default=[], dest="sets",
                    help="'label:dir:fps[:stride]'")
    ap.add_argument("--pairs", type=int, default=60, help="frame pairs sampled per sequence")
    ap.add_argument("--target", type=float, default=3.0, help="ESIM target shift per frame [px]")
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()

    if not args.sets:
        sys.exit("Give at least one --set.")
    os.makedirs(args.out_dir, exist_ok=True)

    results = []
    for spec in args.sets:
        parts = spec.split(":")
        if len(parts) < 3:
            sys.exit("--set must be 'label:dir:fps[:stride]': " + spec)
        label, path, fps = parts[0], parts[1], float(parts[2])
        stride = int(parts[3]) if len(parts) > 3 else 1
        print("=== %s  (stride %d, effective %.1f Hz)" % (label, stride, fps / stride))
        med, p95, mx, nfiles = measure(path, args.pairs, stride)
        results.append({
            "label": label, "dir": path, "fps": fps, "stride": stride,
            "effective_fps": fps / stride, "num_frames": nfiles,
            "median_mean": float(med.mean()), "median_max": float(med.max()),
            "p95_mean": float(p95.mean()), "p95_max": float(p95.max()),
            "peak_mean": float(mx.mean()), "peak_max": float(mx.max()),
            "frac_median_lt_3px": float((med < 3).mean()),
            "frac_p95_gt_25px": float((p95 > 25).mean()),
            "upsampling_needed": float(p95.mean() / args.target),
            "_med": med.tolist(), "_p95": p95.tolist(),
        })

    print("\n=== INTER-FRAME PIXEL DISPLACEMENT ===")
    hdr = "%-22s %8s %9s %9s %9s %9s" % ("seq", "eff.Hz", "median", "p95", "peak", "needed_ups")
    print(hdr); print("-" * len(hdr))
    for r in results:
        print("%-22s %8.1f %9.2f %9.2f %9.1f %8.0fx" % (
            r["label"], r["effective_fps"], r["median_mean"], r["p95_mean"],
            r["peak_mean"], r["upsampling_needed"]))
    print("\n  'needed_ups' = upsampling factor needed to bring mean p95 down to the "
          "ESIM target of %.0f px." % args.target)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(max(7, 1.6 * len(results)), 5))
    pos = np.arange(len(results))
    ax.boxplot([r["_p95"] for r in results], positions=pos, widths=.55,
               showfliers=False)
    ax.scatter(pos, [r["median_mean"] for r in results], color="#1f77b4",
               zorder=5, label="median (typical pixel)")
    ax.axhspan(0, args.target, color="#2ca02c", alpha=.15)
    ax.axhline(args.target, color="#2ca02c", ls="--", lw=1,
               label="ESIM target ~%.0f px" % args.target)
    ax.set_xticks(pos)
    ax.set_xticklabels([r["label"] for r in results], fontsize=8)
    ax.set_ylabel("inter-frame pixel displacement")
    ax.set_yscale("log")
    ax.set_title("Box = p95 distribution (edges, where events originate)")
    ax.grid(alpha=.3, axis="y")
    ax.legend(fontsize=8)
    fig.tight_layout()
    png = os.path.join(args.out_dir, "flow_compare.png")
    fig.savefig(png, dpi=130)
    plt.close(fig)

    jp = os.path.join(args.out_dir, "flow_compare.json")
    with open(jp, "w") as fh:
        json.dump({"target_px": args.target, "pairs": args.pairs, "sets": results}, fh, indent=2)

    print("\nWritten:\n  %s\n  %s" % (png, jp))


if __name__ == "__main__":
    main()
