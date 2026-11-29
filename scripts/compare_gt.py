#!/usr/bin/env python3
"""Compare ESVIO estimate vs MVSEC ground truth: Umeyama-align, then APE.
Usage: python3 compare_gt.py <estimate_no_loop.csv> <gt.bag> [out.png]"""
import sys, csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import rosbag

est_csv = sys.argv[1]
gt_bag  = sys.argv[2]
out_png = sys.argv[3] if len(sys.argv) > 3 else "comparison.png"

# --- load estimate (time in ns) ---
et, ex, ey, ez = [], [], [], []
with open(est_csv) as f:
    for row in csv.DictReader(f):
        try:
            et.append(float(row["time"]) / 1e9)
            ex.append(float(row["x"])); ey.append(float(row["y"])); ez.append(float(row["z"]))
        except (ValueError, KeyError):
            continue
est_t = np.array(et); est_p = np.array([ex, ey, ez]).T
print("Estimate poses:", len(est_t))

# --- load ground truth: auto-detect odometry / pose topic ---
bag = rosbag.Bag(gt_bag)
info = bag.get_type_and_topic_info().topics
odom = [t for t, i in info.items() if i.msg_type == "nav_msgs/Odometry"]
pose = [t for t, i in info.items() if i.msg_type == "geometry_msgs/PoseStamped"]
cands = odom + pose
# prefer the densest ground-truth track
gt_topic = max(cands, key=lambda t: info[t].message_count)
is_odom = gt_topic in odom
print("GT topic:", gt_topic, "(", info[gt_topic].msg_type, ",", info[gt_topic].message_count, "msgs )")

gt_t, gx, gy, gz = [], [], [], []
for _, msg, tb in bag.read_messages(topics=[gt_topic]):
    p = (msg.pose.pose.position if is_odom else msg.pose.position)
    h = msg.header.stamp.to_sec()
    if h == 0:  # fall back to bag time if header unstamped
        h = tb.to_sec()
    gt_t.append(h); gx.append(p.x); gy.append(p.y); gz.append(p.z)
bag.close()
gt_t = np.array(gt_t); gt_p = np.array([gx, gy, gz]).T
print("GT poses:", len(gt_t))

# --- associate estimate->gt by nearest timestamp (<=20ms) ---
pairs_e, pairs_g, pairs_t = [], [], []
gi = 0
for k in range(len(est_t)):
    j = np.argmin(np.abs(gt_t - est_t[k]))
    if abs(gt_t[j] - est_t[k]) <= 0.02:
        pairs_e.append(est_p[k]); pairs_g.append(gt_p[j]); pairs_t.append(gt_t[j])
E = np.array(pairs_e); G = np.array(pairs_g); T = np.array(pairs_t)
print("Associated pairs (<=20ms):", len(E))
# Under emulation the estimator can lag the bag and stop early; report the covered span so a
# low RMSE over a short prefix is not read as whole-trajectory accuracy.
if len(T):
    cov = (T.max() - T.min()) / max(gt_t.max() - gt_t.min(), 1e-9)
    print("Coverage: estimate spans %.1fs of the %.1fs sequence (%.0f%%), gt time %.1f-%.1fs"
          % (T.max() - T.min(), gt_t.max() - gt_t.min(), 100 * cov,
             T.min() - gt_t.min(), T.max() - gt_t.min()))
if len(E) < 10:
    print("Too few matches -- timestamp bases differ; cannot align."); sys.exit(1)

# --- Umeyama alignment E -> G (rotation + translation, no scale) ---
def umeyama(src, dst, with_scale=False):
    mu_s = src.mean(0); mu_d = dst.mean(0)
    s = src - mu_s; d = dst - mu_d
    C = d.T @ s / len(src)
    U, D, Vt = np.linalg.svd(C)
    S = np.eye(3)
    if np.linalg.det(U) * np.linalg.det(Vt) < 0:
        S[2, 2] = -1
    R = U @ S @ Vt
    c = (D * np.diag(S)).sum() / (s.var(0).sum()) if with_scale else 1.0
    t = mu_d - c * R @ mu_s
    return c, R, t

c, R, t = umeyama(E, G, with_scale=False)
E_al = (c * (R @ E.T).T + t)
full_al = (c * (R @ est_p.T).T + t)   # aligned full estimate for plotting

err = np.linalg.norm(E_al - G, axis=1)
rmse = np.sqrt((err**2).mean())
print("=== APE (position) over %d pairs ===" % len(err))
print("  RMSE   : %.3f m" % rmse)
print("  mean   : %.3f m" % err.mean())
print("  median : %.3f m" % np.median(err))
print("  max    : %.3f m" % err.max())
print("  std    : %.3f m" % err.std())

# --- plot ---
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.5))
# full GT for context, so a partial estimate is visibly partial rather than looking complete
ax1.plot(gt_p[:, 0], gt_p[:, 1], "-", color="#d62728", lw=1.0, alpha=0.35,
         label="ground truth (full)")
ax1.plot(G[:, 0], G[:, 1], "-", color="#d62728", lw=1.6, label="ground truth (covered)")
ax1.plot(full_al[:, 0], full_al[:, 1], "-", color="#1f77b4", lw=1.2, label="ESVIO (aligned)")
ax1.plot(G[0, 0], G[0, 1], "go", ms=9, label="start")
ax1.set_xlabel("x [m]"); ax1.set_ylabel("y [m]")
ax1.set_title("Aligned trajectories (XY)")
ax1.axis("equal"); ax1.grid(True, alpha=0.3); ax1.legend()

# Real per-sample times, not linspace over the sequence: the estimate may cover only part of it.
te = T - gt_t.min()
ax2.set_xlim(0, gt_t.max() - gt_t.min())
ax2.plot(te, err, "-", color="#9467bd", lw=1.0)
ax2.axhline(rmse, color="k", ls="--", lw=1, label="RMSE %.3f m" % rmse)
ax2.set_xlabel("time [s]"); ax2.set_ylabel("position error [m]")
ax2.set_title("Absolute Position Error over time")
ax2.grid(True, alpha=0.3); ax2.legend()

seq = sys.argv[4] if len(sys.argv) > 4 else "MVSEC indoor_flying"
fig.suptitle("ESVIO vs ground truth -- %s  |  APE RMSE = %.3f m" % (seq, rmse))
fig.tight_layout()
fig.savefig(out_png, dpi=130)
print("Saved:", out_png)
