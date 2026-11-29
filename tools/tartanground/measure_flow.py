#!/usr/bin/env python3
"""Measure pixel displacement (optical flow) between consecutive frames.

ESIM requires inter-frame displacement of at most a few pixels; this checks it.
Farneback dense flow on N evenly spaced frame pairs; per pair: median, p95, max of |flow|.
p95 is the relevant figure: events come from edges and near objects (the fast minority),
while sky / flat walls / far background pull the median down.

Usage:
    python3 measure_flow.py <image_dir> [--pairs 80] [--plot out.png]
Example:
    python3 measure_flow.py \\
        /data/30-external/tartanground/Downtown/Data_anymal/P2000/image_lcam_front \\
        --pairs 80 --plot /runs/_scratch/flow.png
"""
import argparse
import glob
import os
import sys

import cv2
import numpy as np


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("image_dir", help="frame directory")
    ap.add_argument("--pairs", type=int, default=80,
                    help="number of frame pairs sampled over the sequence (default 80)")
    ap.add_argument("--fps", type=float, default=10.0, help="frame rate [Hz] (plot time axis)")
    ap.add_argument("--target", type=float, default=3.0,
                    help="ESIM target displacement [px] (default 3)")
    ap.add_argument("--plot", default="", help="plot file (empty = no plot)")
    args = ap.parse_args()

    files = sorted(glob.glob(os.path.join(args.image_dir, "*.png")))
    if len(files) < 2:
        sys.exit("at least 2 frames required: " + args.image_dir)

    idx = np.linspace(0, len(files) - 2, args.pairs).astype(int)
    med, p95, mx = [], [], []

    for k, i in enumerate(idx):
        a = cv2.imread(files[i], cv2.IMREAD_GRAYSCALE)
        b = cv2.imread(files[i + 1], cv2.IMREAD_GRAYSCALE)
        # Farneback: (dx, dy) per pixel
        flow = cv2.calcOpticalFlowFarneback(a, b, None,
                                            0.5,   # pyr_scale
                                            4,     # levels
                                            25,    # winsize
                                            3,     # iterations
                                            7,     # poly_n
                                            1.5,   # poly_sigma
                                            0)
        m = np.linalg.norm(flow, axis=2)   # HxW displacement magnitude [px]
        med.append(np.median(m))
        p95.append(np.percentile(m, 95))
        mx.append(m.max())
        if (k + 1) % 20 == 0:
            print("  ... %d/%d pairs" % (k + 1, len(idx)))

    med, p95, mx = np.array(med), np.array(p95), np.array(mx)

    print("\n=== INTER-FRAME PIXEL DISPLACEMENT ===")
    print("  %d pairs sampled out of %d frames" % (len(idx), len(files)))
    print()
    print("  %-22s mean %6.2f  min %5.2f  max %6.2f" % ("median (typical px)", med.mean(), med.min(), med.max()))
    print("  %-22s mean %6.2f  min %5.2f  max %6.2f" % ("p95 (edges)", p95.mean(), p95.min(), p95.max()))
    print("  %-22s mean %6.2f              max %6.2f" % ("peak", mx.mean(), mx.max()))
    print()
    print("=== vs. ESIM target (~%.0f px) ===" % args.target)
    for th in (2, 3, 5, 10):
        print("  pairs with median < %2d px    : %5.1f%%" % (th, 100 * (med < th).mean()))
    print("  pairs with p95 > 25 px        : %5.1f%%" % (100 * (p95 > 25).mean()))
    print()
    print("  Required upsampling (p95 down to %.1f px): ~%.0fx"
          % (args.target, p95.mean() / args.target))

    if args.plot:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        t = idx / args.fps
        fig, ax = plt.subplots(figsize=(11, 4.2))
        ax.plot(t, p95, color="#d62728", lw=1.3, label="p95 (edges, event source)")
        ax.plot(t, med, color="#1f77b4", lw=1.5, label="median (typical px)")
        ax.axhspan(0, args.target, color="#2ca02c", alpha=.15)
        ax.axhline(args.target, color="#2ca02c", ls="--", lw=1,
                   label="ESIM target ~%.0f px" % args.target)
        ax.set_xlabel("sequence time [s]")
        ax.set_ylabel("inter-frame displacement [px]")
        ax.set_yscale("log")
        ax.grid(alpha=.3)
        ax.legend(fontsize=8)
        fig.tight_layout()
        fig.savefig(args.plot, dpi=130)
        print("\n  plot: %s" % args.plot)


if __name__ == "__main__":
    main()
