#!/usr/bin/env python3
"""Plot ESVIO estimated trajectory (+ ground truth if present) from a recorded bag.
Usage: python3 plot_traj.py <recorded_output.bag> [out.png]
Headless: writes a PNG, no display needed."""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import rosbag

bag_path = sys.argv[1]
out_png = sys.argv[2] if len(sys.argv) > 2 else "trajectory.png"

bag = rosbag.Bag(bag_path)
types_topics = bag.get_type_and_topic_info().topics

# pick estimate: a nav_msgs/Odometry topic (prefer one ending in 'odometry', not imu_propagate)
odom_topics = [t for t, i in types_topics.items() if i.msg_type == "nav_msgs/Odometry"]
def odom_rank(t):
    tl = t.lower()
    return (0 if tl.endswith("odometry") else 1, 0 if "propagate" not in tl else 1, len(t))
odom_topics.sort(key=odom_rank)

# pick ground truth: a PoseStamped topic containing 'gt'
pose_topics = [t for t, i in types_topics.items() if i.msg_type == "geometry_msgs/PoseStamped"]
gt_topics = [t for t in pose_topics if "gt" in t.lower()]

est_topic = odom_topics[0] if odom_topics else None
gt_topic = gt_topics[0] if gt_topics else None
print("Estimate topic:", est_topic)
print("Ground-truth topic:", gt_topic)
if est_topic is None:
    print("No nav_msgs/Odometry topic found. Topics in bag:")
    for t, i in types_topics.items():
        print("  %-40s %s (%d msgs)" % (t, i.msg_type, i.message_count))
    sys.exit(1)

def read_xyz(topic, is_odom):
    xs, ys, zs = [], [], []
    for _, msg, _ in bag.read_messages(topics=[topic]):
        p = msg.pose.pose.position if is_odom else msg.pose.position
        xs.append(p.x); ys.append(p.y); zs.append(p.z)
    return xs, ys, zs

ex, ey, ez = read_xyz(est_topic, True)
print("Estimate samples:", len(ex))

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.5))
ax1.plot(ex, ey, "-", color="#1f77b4", lw=1.4, label="ESVIO estimate")
if gt_topic:
    gx, gy, gz = read_xyz(gt_topic, False)
    print("Ground-truth samples:", len(gx))
    ax1.plot(gx, gy, "-", color="#d62728", lw=1.2, alpha=0.8, label="ground truth")
if ex:
    ax1.plot(ex[0], ey[0], "go", ms=9, label="start")
    ax1.plot(ex[-1], ey[-1], "ks", ms=8, label="end")
ax1.set_xlabel("x [m]"); ax1.set_ylabel("y [m]")
ax1.set_title("Top-down trajectory (XY)")
ax1.axis("equal"); ax1.grid(True, alpha=0.3); ax1.legend()

ax2.plot(range(len(ez)), ez, "-", color="#1f77b4", lw=1.2, label="ESVIO z")
ax2.set_xlabel("sample"); ax2.set_ylabel("z [m]")
ax2.set_title("Height (z) over time"); ax2.grid(True, alpha=0.3); ax2.legend()

fig.suptitle("ESVIO trajectory -- %s" % bag_path.split("/")[-1])
fig.tight_layout()
fig.savefig(out_png, dpi=130)
print("Saved:", out_png)
bag.close()
