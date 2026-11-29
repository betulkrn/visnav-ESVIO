#!/usr/bin/env python3
"""ATE/RPE of ESVIO runs against ground truth (same metric definitions as ate_numpy.py).

TartanGround / TartanAir V2 (GT = pose file + frame timestamps):

    python3 scripts/ate.py EXP-2026-09-28-02/r1 \
        --gt-pose /data/10-interim/tartanground/downtown-p2000/pose_lcam_front.txt \
        --gt-times /data/10-interim/tartanground/downtown-p2000/imu/cam_time.npy

MVSEC (GT = separate rosbag; needs the rosbag module, run inside the container):

    python3 scripts/ate.py EXP-0007-mvsec-flying1-phd-layout \
        --gt-bag /data/30-external/mvsec/indoor_flying1_gt.bag

Several runs (repeats) in one call:

    python3 scripts/ate.py EXP-.../r1 EXP-.../r2 EXP-.../r3 --gt-pose ... --gt-times ...

Notes:
* --epoch is the offset used when the bag was built (tartanair_to_bag.py default
  1735689600.0); GT times are shifted by it. MVSEC GT times are absolute, no offset.
* RPE here is not evo's definition; confirm with evo before reporting.
"""
import argparse
import os
import sys

import numpy as np

EPOCH_DEFAULT = 1735689600.0   # tartanair_to_bag.py default
MATCH_TOL_S = 0.02             # estimate-GT match tolerance (as in ate_numpy.py)


def umeyama(X, Y, scale):
    """(s, R, t) aligning X to Y; identical to ate_numpy.py."""
    mx, my = X.mean(0), Y.mean(0)
    Xc, Yc = X - mx, Y - my
    S = Yc.T @ Xc / len(X)
    U, D, Vt = np.linalg.svd(S)
    W = np.eye(3)
    if np.linalg.det(U) * np.linalg.det(Vt) < 0:
        W[2, 2] = -1
    R = U @ W @ Vt
    s = (D * np.diag(W)).sum() / Xc.var(0).sum() if scale else 1.0
    t = my - s * R @ mx
    return s, R, t


def load_estimate(run_dir):
    """esvio_result_no_loop.csv -> (t [s], P [N,3]); time column in ns."""
    csv = os.path.join(run_dir, "esvio_result_no_loop.csv")
    if not os.path.exists(csv):
        raise FileNotFoundError(csv)
    e = np.genfromtxt(csv, delimiter=",", skip_header=1)
    if e.ndim != 2 or e.shape[1] < 4:
        raise ValueError("%s: expected at least 4 columns (time,x,y,z), got %s" % (csv, e.shape))
    return e[:, 0] * 1e-9, e[:, 1:4]


def load_gt_pose_file(pose_path, times_path, epoch):
    """TartanAir V2 / TartanGround: pose_<cam>.txt + imu/cam_time.npy."""
    g = np.loadtxt(pose_path)
    t = np.load(times_path).astype(float) + epoch
    if len(g) != len(t):
        raise ValueError("pose rows %d and timestamps %d differ: %s vs %s"
                         % (len(g), len(t), pose_path, times_path))
    return t, g[:, :3]


def load_gt_bag(bag_path):
    """MVSEC: Odometry or PoseStamped from *_gt.bag; needs rosbag."""
    import rosbag
    bag = rosbag.Bag(bag_path)
    info = bag.get_type_and_topic_info().topics
    odom = [k for k, v in info.items() if v.msg_type == "nav_msgs/Odometry"]
    pose = [k for k, v in info.items() if v.msg_type == "geometry_msgs/PoseStamped"]
    topic = (odom or pose or [None])[0]
    if topic is None:
        raise ValueError("no Odometry or PoseStamped topic in %s" % bag_path)
    t, p = [], []
    for _, msg, _ in bag.read_messages(topics=[topic]):
        pos = msg.pose.pose.position if topic in odom else msg.pose.position
        t.append(msg.header.stamp.to_sec())
        p.append([pos.x, pos.y, pos.z])
    bag.close()
    sys.stderr.write("   GT topic: %s (%d poses)\n" % (topic, len(t)))
    return np.asarray(t), np.asarray(p)


def match(est_t, est_p, gt_t, gt_p, tol=MATCH_TOL_S):
    """Match each estimate pose to the nearest GT pose; drop those beyond tol."""
    order = np.argsort(gt_t)
    gt_t, gt_p = gt_t[order], gt_p[order]
    j = np.searchsorted(gt_t, est_t)
    j = np.clip(j, 1, len(gt_t) - 1)
    left, right = gt_t[j - 1], gt_t[j]
    idx = np.where(np.abs(est_t - left) <= np.abs(right - est_t), j - 1, j)
    ok = np.abs(gt_t[idx] - est_t) < tol
    return est_t[ok], est_p[ok], gt_p[idx[ok]], ok


def report(label, est_t, est_p, gt_t, gt_p, n_total):
    T, P, G = est_t, est_p, gt_p
    if len(P) < 10:
        print("\n## %s  TOO FEW MATCHED POSES (%d/%d) -- not evaluated" % (label, len(P), n_total))
        return
    seg = np.linalg.norm(np.diff(G, axis=0), axis=1)
    L = seg.sum()
    print("\n## %s matched %d / %d duration %.1f s GT path length %.1f m"
          % (label, len(P), n_total, T[-1] - T[0], L))

    dt = float(np.median(np.diff(T)))
    k = max(int(round(1.0 / dt)), 1)          # 1 s window from sample rate
    cum = np.concatenate([[0], np.cumsum(seg)])

    for use_scale in (False, True):
        s, R, t = umeyama(P, G, use_scale)
        A = (s * (R @ P.T)).T + t
        err = np.linalg.norm(A - G, axis=1)
        rmse = np.sqrt((err ** 2).mean())
        print(("Sim3" if use_scale else "SE3 ") +
              " align: scale=%.3f  ATE RMSE=%.2f m  mean=%.2f  max=%.2f  final=%.2f m  RMSE/path=%.2f %%"
              % (s, rmse, err.mean(), err.max(), err[-1], 100 * rmse / L))
        # RPE trans over 10 m path segments
        d = 10.0
        r = []
        for i in range(len(G)):
            j = np.searchsorted(cum, cum[i] + d)
            if j >= len(G):
                break
            r.append(np.linalg.norm((A[j] - A[i]) - (G[j] - G[i])) / (cum[j] - cum[i]))
        if r:
            r = np.asarray(r)
            print("     RPE trans (%d m segment): mean=%.2f %%  RMSE=%.2f %%  n=%d"
                  % (d, 100 * r.mean(), 100 * np.sqrt((r ** 2).mean()), len(r)))
        if len(A) > k:
            dd = np.linalg.norm((A[k:] - A[:-k]) - (G[k:] - G[:-k]), axis=1)
            print("     RPE trans (1 s): RMSE=%.3f m" % np.sqrt((dd ** 2).mean()))

    Le = np.linalg.norm(np.diff(P, axis=0), axis=1).sum()
    print("   ESVIO path length %.1f m  -> ratio %.3f" % (Le, Le / L))
    s, R, t = umeyama(P, G, False)
    A = (R @ P.T).T + t
    err = np.linalg.norm(A - G, axis=1)
    q = len(err) // 4
    print("   SE3 error mean per quarter:",
          " ".join("%.2f" % err[i * q:(i + 1) * q].mean() for i in range(4)))


def default_base():
    return os.environ.get("RUNS_ROOT", "/runs")


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("runs", nargs="+", help="run directory (EXP-ID) or full path")
    ap.add_argument("--base", default=default_base(),
                    help="root for resolving EXP-IDs (default: $RUNS_ROOT, else /runs)")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--gt-pose", help="TartanAir/TartanGround pose_<cam>.txt")
    g.add_argument("--gt-bag", help="MVSEC *_gt.bag")
    ap.add_argument("--gt-times", help="with --gt-pose: imu/cam_time.npy")
    ap.add_argument("--epoch", type=float, default=EPOCH_DEFAULT,
                    help="epoch offset used when building the bag (default %.1f)" % EPOCH_DEFAULT)
    a = ap.parse_args()

    if a.gt_pose:
        if not a.gt_times:
            ap.error("--gt-pose requires --gt-times")
        gt_t, gt_p = load_gt_pose_file(a.gt_pose, a.gt_times, a.epoch)
        src = "%s (+%s, epoch %.1f)" % (a.gt_pose, os.path.basename(a.gt_times), a.epoch)
    else:
        gt_t, gt_p = load_gt_bag(a.gt_bag)
        src = a.gt_bag
    print("# GT: %s  (%d poses, %.1f s)" % (src, len(gt_t), gt_t[-1] - gt_t[0]))

    fail = 0
    for run in a.runs:
        run_dir = run if os.path.isabs(run) else os.path.join(a.base, run)
        try:
            est_t, est_p = load_estimate(run_dir)
            mt, mp, mg, ok = match(est_t, est_p, gt_t, gt_p)
            report(run, mt, mp, gt_t, mg, len(est_t))
        except Exception as e:                       # noqa: BLE001 - one failed run must not stop the rest
            fail += 1
            print("\n## %s  ERROR: %s: %s" % (run, type(e).__name__, e))
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())
