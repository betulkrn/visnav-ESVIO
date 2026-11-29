#!/usr/bin/env python3
"""Decode a TartanAir V2 1000 Hz mp4 into frames + timestamps for frames_to_events.py.

The mp4 modality holds the 1000 Hz 640x640 frames from which TartanAir V2 generated its
own events with ESIM (lcam_front only). Limitation: the mp4 is lossy; codec noise
remains in any comparison with the native events.

Usage:
    python3 mp4_to_frames.py <input.mp4> <out_dir> [--fps 1000] [--limit N]

Output:
    <out_dir>/000000.png ...      grayscale frames (esim_py and ESVIO use mono)
    <out_dir>/frame_time.npy      timestamps [s], starting at 0
"""
import argparse
import os
import sys

import numpy as np


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mp4", help="input mp4 file")
    ap.add_argument("out_dir", help="output frame directory")
    ap.add_argument("--fps", type=float, default=1000.0,
                    help="frame rate [Hz] (default 1000, TartanAir mp4 convention). "
                         "Warns if the mp4 header differs.")
    ap.add_argument("--limit", type=int, default=0, help="only the first N frames (0 = all)")
    ap.add_argument("--start", type=int, default=0, help="first frame index")
    args = ap.parse_args()

    import cv2

    cap = cv2.VideoCapture(args.mp4)
    if not cap.isOpened():
        sys.exit("Cannot open mp4: " + args.mp4)

    n_total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps_hdr = cap.get(cv2.CAP_PROP_FPS)
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    print("mp4              : %s" % args.mp4)
    print("Frames           : %d   resolution: %dx%d" % (n_total, w, h))
    print("Header fps       : %.3f   used fps: %.3f" % (fps_hdr, args.fps))
    if fps_hdr > 0 and abs(fps_hdr - args.fps) / args.fps > 0.01:
        print("WARNING: mp4 header fps (%.3f) does not match --fps (%.3f). "
              "TartanAir mp4 files hold 1000 Hz samples but the container rate "
              "may differ; the time base is taken from --fps." % (fps_hdr, args.fps))
    if (w, h) != (640, 640):
        print("WARNING: resolution is not 640x640 (%dx%d). Event files are 640x640; "
              "comparison would be invalid." % (w, h))

    os.makedirs(args.out_dir, exist_ok=True)
    if args.start:
        cap.set(cv2.CAP_PROP_POS_FRAMES, args.start)

    i = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        cv2.imwrite(os.path.join(args.out_dir, "%06d.png" % i), gray)
        i += 1
        if args.limit and i >= args.limit:
            break
        if i % 1000 == 0:
            print("  ... %d frames" % i, flush=True)
    cap.release()

    if i == 0:
        sys.exit("No frames decoded.")

    ts = np.arange(i, dtype=np.float64) / args.fps
    np.save(os.path.join(args.out_dir, "frame_time.npy"), ts)

    print("\n--- result ---")
    print("Frames written   : %d" % i)
    print("Duration         : %.3f s" % (ts[-1] - ts[0]))
    print("Directory        : %s" % args.out_dir)
    print("Timestamps       : %s/frame_time.npy" % args.out_dir)


if __name__ == "__main__":
    main()
