#!/usr/bin/env python3
"""Measure R_cam_body: rotation between a dataset's pose/IMU body frame and the camera frame.

TartanAir poses are NED body (x fwd, y right, z down); images are optical (x right, y down,
z fwd). Confusing the two lets ESVIO initialize without error and then diverge.
Method: relative motion of frame pairs from the essential matrix (camera frame) vs. from the
pose file (body frame); all 24 right-handed axis permutations M are scored on
M @ R_body @ M.T vs R_cam and M @ t_body vs t_cam.

Usage (host, venv):
    source tools/tartanair/.venv/bin/activate
    python3 find_cam_body_rotation.py \
        --images $DATA_ROOT/10-interim/tartanair/gothicisland-p007/image_lcam_front \
        --pose   $DATA_ROOT/10-interim/tartanair/gothicisland-p007/pose_lcam_front.txt \
        --fx 320 --fy 320 --cx 320 --cy 320

Pose file: "x y z qx qy qz qw" per line, one line per image, same order.
Reliable if best residual < ~5 deg and >= 3x better than the runner-up; otherwise increase
--pairs or use a section with more motion.
"""
import argparse
import glob
import itertools
import os
import sys

import cv2
import numpy as np
from scipy.spatial.transform import Rotation as Rot


def right_handed_permutations():
    """The 24 signed axis permutation matrices with det=+1."""
    out = []
    for perm in itertools.permutations(range(3)):
        for signs in itertools.product([1, -1], repeat=3):
            M = np.zeros((3, 3))
            for row, col in enumerate(perm):
                M[row, col] = signs[row]
            if abs(np.linalg.det(M) - 1.0) < 1e-9:
                out.append(M)
    return out


def observe(img_a, img_b, K, min_matches):
    """Relative camera motion between two frames from images (optical frame)."""
    a = cv2.imread(img_a, cv2.IMREAD_GRAYSCALE)
    b = cv2.imread(img_b, cv2.IMREAD_GRAYSCALE)
    if a is None or b is None:
        return None
    sift = cv2.SIFT_create(3000)
    k1, d1 = sift.detectAndCompute(a, None)
    k2, d2 = sift.detectAndCompute(b, None)
    if d1 is None or d2 is None:
        return None
    good = [m for m, n in cv2.BFMatcher().knnMatch(d1, d2, k=2) if m.distance < 0.75 * n.distance]
    if len(good) < min_matches:
        return None
    p1 = np.float32([k1[m.queryIdx].pt for m in good])
    p2 = np.float32([k2[m.trainIdx].pt for m in good])
    # keyword args required: positional order changed in OpenCV 5 (prob assert otherwise)
    E, mask = cv2.findEssentialMat(p1, p2, cameraMatrix=K, method=cv2.RANSAC,
                                   prob=0.999, threshold=1.0)
    if E is None or E.shape != (3, 3):
        return None
    _, R_cam, t_cam, _ = cv2.recoverPose(E, p1, p2, K, mask=mask)
    return R_cam, t_cam.ravel() / (np.linalg.norm(t_cam) + 1e-12), len(good)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--images', required=True, help='frame directory (sorted *.png)')
    ap.add_argument('--pose', required=True, help='pose file: x y z qx qy qz qw')
    ap.add_argument('--fx', type=float, required=True)
    ap.add_argument('--fy', type=float, required=True)
    ap.add_argument('--cx', type=float, required=True)
    ap.add_argument('--cy', type=float, required=True)
    ap.add_argument('--pairs', type=int, default=7, help='number of frame pairs')
    ap.add_argument('--gap', type=int, default=8, help='frame gap within a pair')
    ap.add_argument('--min-matches', type=int, default=40)
    args = ap.parse_args()

    files = sorted(glob.glob(os.path.join(os.path.expanduser(args.images), '*.png')))
    pose = np.loadtxt(os.path.expanduser(args.pose))
    if len(files) == 0:
        sys.exit('no images found: %s' % args.images)
    if len(pose) != len(files):
        print('WARNING: %d images but %d pose rows -- using common prefix'
              % (len(files), len(pose)))
    n = min(len(files), len(pose))
    R_wb = Rot.from_quat(pose[:, 3:]).as_matrix()
    t_w = pose[:, :3]
    K = np.array([[args.fx, 0, args.cx], [0, args.fy, args.cy], [0, 0, 1]])

    # Spread frame pairs over the sequence; use pairs with enough displacement.
    starts = np.linspace(0, n - args.gap - 1, args.pairs * 3).astype(int)
    obs = []
    for i in starts:
        j = i + args.gap
        if j >= n:
            continue
        disp = np.linalg.norm(t_w[j] - t_w[i])
        if disp < 1e-3:                       # static pair carries no information
            continue
        got = observe(files[i], files[j], K, args.min_matches)
        if got is None:
            continue
        R_cam, t_cam, nm = got
        # p_c2 = R_CB R_wb2^T R_wb1 R_CB^T p_c1 + R_CB R_wb2^T (t_w1 - t_w2)
        R_body = R_wb[j].T @ R_wb[i]
        t_body = (R_wb[j].T @ (t_w[i] - t_w[j])) / disp
        obs.append((R_cam, t_cam, R_body, t_body))
        print('  frames %5d-%-5d  %4d matches  displacement %.2f m' % (i, j, nm, disp))
        if len(obs) >= args.pairs:
            break

    if len(obs) < 3:
        sys.exit('not enough usable frame pairs (%d) -- increase --gap or --pairs' % len(obs))

    scored = []
    for M in right_handed_permutations():
        rot_err, tr_err = [], []
        for R_cam, t_cam, R_body, t_body in obs:
            R_pred = M @ R_body @ M.T
            cos = (np.trace(R_pred.T @ R_cam) - 1) / 2
            rot_err.append(np.degrees(np.arccos(np.clip(cos, -1, 1))))
            # abs(): recoverPose translation sign is ambiguous
            tr_err.append(np.degrees(np.arccos(np.clip(abs((M @ t_body) @ t_cam), -1, 1))))
        scored.append((np.mean(rot_err) + np.mean(tr_err), np.mean(rot_err), np.mean(tr_err), M))
    scored.sort(key=lambda s: s[0])

    print('\n%d observations, 24 candidates\n' % len(obs))
    print('  %-8s %-9s  %s' % ('rot', 'trans', 'R_cam_body'))
    for total, re_, te, M in scored[:4]:
        print('  %6.2f deg %6.2f deg  %s' % (re_, te, M.astype(int).tolist()))

    best, second = scored[0], scored[1]
    print('\nBEST R_cam_body = %s' % best[3].astype(int).tolist())
    print('  R_body_cam (transpose) = %s' % best[3].T.astype(int).tolist())
    ratio = second[0] / max(best[0], 1e-9)
    if best[1] < 5.0 and ratio > 3.0:
        print('  RELIABLE: residual %.2f deg, %.1fx better than runner-up.' % (best[1], ratio))
    else:
        print('  CAUTION: weak separation (residual %.2f deg, ratio %.1f); too little motion?'
              % (best[1], ratio))
        print('  increase --pairs / --gap or pick a section with more motion.')
    print('\nESVIO config entries:')
    print('  extrinsicRotation (T_camera_imu, inverted by ESVIO)    -> R_cam_body  = %s'
          % best[3].astype(int).tolist())
    print('  body_T_cam1 (not inverted)                             -> R_body_cam = %s'
          % best[3].T.astype(int).tolist())


if __name__ == '__main__':
    main()
