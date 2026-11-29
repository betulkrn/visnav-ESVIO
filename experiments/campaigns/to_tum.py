#!/usr/bin/env python3
"""Convert ESVIO output and ground truth to TUM format for evo.

TUM line: `t x y z qx qy qz qw` (t in s, space-separated).
* esvio_result_no_loop.csv header `time,x,y,z,qw,qx,qy,qz,vx,vy,vz,`: time in ns, quaternion
  w,x,y,z (TUM wants x,y,z,w; a plain copy gives silently wrong rotations).
* TartanAir V2 / TartanGround pose_<cam>.txt has no timestamps: row i <-> imu/cam_time.npy[i],
  plus the epoch offset added by tartanair_to_bag.py.
* MVSEC ground truth is a separate rosbag.

Run inside the container (rosbag, numpy):
    python3 /ws/experiments/campaigns/to_tum.py --est /runs/<EXP>/esvio_result_no_loop.csv \
                                                --out /runs/<EXP>/eval/est.tum
    python3 /ws/experiments/campaigns/to_tum.py --gt-pose <pose.txt> --gt-times <cam_time.npy> \
                                                --out /runs/<EXP>/eval/gt.tum
    python3 /ws/experiments/campaigns/to_tum.py --gt-bag <gt.bag> --out /runs/<EXP>/eval/gt.tum
"""
import argparse
import os
import sys

import numpy as np

EPOCH_DEFAULT = 1735689600.0


def write_tum(path, t, p, q):
    """q: [N,4] xyzw."""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w") as f:
        for i in range(len(t)):
            f.write("%.9f %.9f %.9f %.9f %.9f %.9f %.9f %.9f\n"
                    % (t[i], p[i, 0], p[i, 1], p[i, 2], q[i, 0], q[i, 1], q[i, 2], q[i, 3]))
    print("%s  %d poses  %.1f s" % (path, len(t), (t[-1] - t[0]) if len(t) > 1 else 0.0))


def from_estimate(csv_path):
    head = open(csv_path).readline().strip().strip(",").split(",")
    e = np.genfromtxt(csv_path, delimiter=",", skip_header=1)
    if e.ndim != 2:
        raise ValueError("%s: cannot read table (fewer than 2 rows?)" % csv_path)
    need = ["time", "x", "y", "z", "qw", "qx", "qy", "qz"]
    missing = [c for c in need if c not in head]
    if missing:
        raise ValueError("%s: missing columns %s (header: %s)" % (csv_path, missing, head))
    col = {c: i for i, c in enumerate(head)}
    t = e[:, col["time"]] * 1e-9                      # ns -> s
    p = e[:, [col["x"], col["y"], col["z"]]]
    q = e[:, [col["qx"], col["qy"], col["qz"], col["qw"]]]   # w,x,y,z -> x,y,z,w
    return t, p, q


def from_pose_file(pose_path, times_path, epoch):
    g = np.loadtxt(pose_path)
    t = np.load(times_path).astype(np.float64) + float(epoch)
    if g.ndim != 2 or g.shape[1] < 7:
        raise ValueError("%s: expected 7 columns (x y z qx qy qz qw), got %s" % (pose_path, g.shape))
    if len(g) != len(t):
        raise ValueError("pose rows %d and timestamps %d differ" % (len(g), len(t)))
    return t, g[:, 0:3], g[:, 3:7]


def pick_gt_topic(info):
    """Pick the GT topic: names ending in /pose first, then most messages.

    MVSEC gt bags hold two PoseStamped topics: /davis/left/odometry (20 Hz, not Odometry
    despite the name) and /davis/left/pose (90 Hz, the actual ground truth).
    """
    cand = [(k, v) for k, v in info.items()
            if v.msg_type in ("nav_msgs/Odometry", "geometry_msgs/PoseStamped")]
    if not cand:
        return None
    cand.sort(key=lambda kv: (kv[0].endswith("/pose"), kv[1].message_count), reverse=True)
    return cand[0][0]


def from_gt_bag(bag_path, topic=None):
    import rosbag
    bag = rosbag.Bag(bag_path)
    info = bag.get_type_and_topic_info().topics
    odom = [k for k, v in info.items() if v.msg_type == "nav_msgs/Odometry"]
    topic = topic or pick_gt_topic(info)
    if topic is None:
        raise ValueError("%s: no Odometry or PoseStamped topic" % bag_path)
    if topic not in info:
        raise ValueError("%s: topic %s not in bag" % (bag_path, topic))
    t, p, q = [], [], []
    for _, msg, _ in bag.read_messages(topics=[topic]):
        ps = msg.pose.pose if topic in odom else msg.pose
        t.append(msg.header.stamp.to_sec())
        p.append([ps.position.x, ps.position.y, ps.position.z])
        q.append([ps.orientation.x, ps.orientation.y, ps.orientation.z, ps.orientation.w])
    bag.close()
    print("   GT topic: %s (%d messages)" % (topic, info[topic].message_count))
    return np.asarray(t), np.asarray(p), np.asarray(q)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--est", help="esvio_result_no_loop.csv")
    g.add_argument("--gt-pose", help="TartanAir/TartanGround pose_<cam>.txt")
    g.add_argument("--gt-bag", help="MVSEC *_gt.bag")
    ap.add_argument("--gt-times", help="with --gt-pose: imu/cam_time.npy")
    ap.add_argument("--gt-topic", help="with --gt-bag: GT topic (default: prefer /pose, then most messages)")
    ap.add_argument("--epoch", type=float, default=EPOCH_DEFAULT)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    if a.est:
        t, p, q = from_estimate(a.est)
    elif a.gt_pose:
        if not a.gt_times:
            ap.error("--gt-pose requires --gt-times")
        t, p, q = from_pose_file(a.gt_pose, a.gt_times, a.epoch)
    else:
        t, p, q = from_gt_bag(a.gt_bag, a.gt_topic)

    if len(t) == 0:
        print("ERROR: no poses -> %s not written" % a.out, file=sys.stderr)
        return 2
    write_tum(a.out, t, p, q)
    return 0


if __name__ == "__main__":
    sys.exit(main())
