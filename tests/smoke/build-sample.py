#!/usr/bin/env python3
"""Build the small smoke-test sample from TartanAir V2 GothicIsland P007 (window 20.0-21.0 s).

Not needed to run the smoke test (the sample is committed); kept for provenance.
Usage: python3 build-sample.py <traj_dir> <esvio_result_no_loop.csv> <out_dir>
Needs numpy, h5py, hdf5plugin, opencv. Events are subsampled (every STRIDE-th event):
format-valid for the bag converter, not physically meaningful.
"""
import os
import sys

import cv2
import h5py
import hdf5plugin  # noqa: F401
import numpy as np

T0, T1 = 20.0, 21.0          # window [s], relative to sequence start
STRIDE = 80                  # keep every 80th event (~20k events per camera)
LEVELS = 16                  # grey levels kept in the PNGs (size only)
EPOCH = 1735689600.0         # epoch offset used by tartanair_to_bag.py

src, est_csv, out = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(os.path.join(out, "imu"), exist_ok=True)

cam_t = np.load(os.path.join(src, "imu", "cam_time.npy"))
sel = np.where((cam_t >= T0 - 1e-9) & (cam_t < T1 - 1e-9))[0]
np.save(os.path.join(out, "imu", "cam_time.npy"), cam_t[sel])

pose = np.loadtxt(os.path.join(src, "pose_lcam_front.txt"))
np.savetxt(os.path.join(out, "pose_lcam_front.txt"), pose[sel], fmt="%.9f")

imu_t = np.load(os.path.join(src, "imu", "imu_time.npy"))
isel = np.where((imu_t >= T0 - 1e-9) & (imu_t < T1 - 1e-9))[0]
for name in ("imu_time", "acc", "gyro"):
    a = np.load(os.path.join(src, "imu", name + ".npy"))
    np.save(os.path.join(out, "imu", name + ".npy"), a[isel])

step = 256 // LEVELS
for cam in ("lcam_front", "rcam_front"):
    d = os.path.join(out, "image_" + cam)
    os.makedirs(d, exist_ok=True)
    for i in sel:
        img = cv2.imread(os.path.join(src, "image_" + cam, "%06d_%s.png" % (i, cam)), cv2.IMREAD_GRAYSCALE)
        img = (img // step) * step + step // 2
        cv2.imwrite(os.path.join(d, "%06d_%s.png" % (i, cam)), img, [cv2.IMWRITE_PNG_COMPRESSION, 9])

    with h5py.File(os.path.join(src, "events_%s.h5" % cam), "r") as f:
        m = f["ms_to_idx"]
        lo, hi = int(m[int(T0 * 1000)]), int(m[int(T1 * 1000)])
        keep = np.arange(lo, hi, STRIDE)
        ev = {k: f["events/" + k][lo:hi][keep - lo] for k in ("t", "x", "y", "p")}
    # ms_to_idx over [0, T1] ms; bins before T0 are empty (index 0)
    n_ms = int(T1 * 1000) + 1
    bins = np.minimum((ev["t"] // 1_000_000).astype(np.int64), n_ms - 1)
    ms_to_idx = np.searchsorted(bins, np.arange(n_ms), side="left").astype(np.uint64)
    with h5py.File(os.path.join(out, "events_%s.h5" % cam), "w") as g:
        for k, v in ev.items():
            g.create_dataset("events/" + k, data=v, compression="gzip", compression_opts=9)
        g.create_dataset("ms_to_idx", data=ms_to_idx, compression="gzip", compression_opts=9)

# ESVIO estimate in the same window (bag time = EPOCH + cam_time)
lo_ns, hi_ns = int((EPOCH + T0) * 1e9), int((EPOCH + T1) * 1e9)
with open(est_csv) as f, open(os.path.join(out, "est.csv"), "w") as g:
    g.write(f.readline())
    for line in f:
        t = int(line.split(",")[0])
        if lo_ns <= t < hi_ns:
            g.write(line)
print("sample written to", out)
