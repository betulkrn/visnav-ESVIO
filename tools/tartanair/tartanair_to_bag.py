#!/usr/bin/env python3
"""Convert one TartanAir V2 trajectory (stereo image/events, IMU, pose) to an ESVIO rosbag.

Runs inside the esvio container (rospy, rosbag, cv_bridge, dvs_msgs).
Usage: python3 tartanair_to_bag.py <traj_dir> <out.bag> [<epoch_offset_s>]
<traj_dir> layout (see tartanair_fetch_trajectory.py):
    image_lcam_front/*.png
    image_rcam_front/*.png
    events_lcam_front.h5
    events_rcam_front.h5
    imu/{acc.npy, gyro.npy, imu_time.npy, cam_time.npy}
    pose_lcam_front.txt
"""
import os
import sys
import glob

import numpy as np
import cv2
import h5py
import hdf5plugin  # noqa: F401  (registers the HDF5 filter plugins TartanAir's h5 events use)

import rospy
import rosbag
from sensor_msgs.msg import Image, Imu
from geometry_msgs.msg import PoseStamped
from cv_bridge import CvBridge
from dvs_msgs.msg import Event, EventArray

IMAGE_TOPIC_L = "/tartanair/left/image_raw"
IMAGE_TOPIC_R = "/tartanair/right/image_raw"
EVENT_TOPIC_L = "/tartanair/left/events"
EVENT_TOPIC_R = "/tartanair/right/events"
IMU_TOPIC = "/tartanair/imu"
GT_POSE_TOPIC = "/tartanair/left/pose"

WIDTH = HEIGHT = 640


def to_ros_time(t_sec, epoch_offset):
    return rospy.Time.from_sec(epoch_offset + float(t_sec))


def write_images(bag, img_dir, cam_times, topic, epoch_offset, bridge):
    files = sorted(glob.glob(os.path.join(img_dir, "*.png")))
    assert len(files) == len(cam_times), (
        f"{img_dir}: {len(files)} images but {len(cam_times)} timestamps"
    )
    for f, t in zip(files, cam_times):
        img = cv2.imread(f, cv2.IMREAD_COLOR)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        stamp = to_ros_time(t, epoch_offset)
        msg = bridge.cv2_to_imgmsg(gray, encoding="mono8")
        msg.header.stamp = stamp
        msg.header.frame_id = "cam"
        bag.write(topic, msg, stamp)


def write_events(bag, h5_path, topic, epoch_offset):
    with h5py.File(h5_path, "r") as f:
        t = f["events/t"][:]       # int64 nanoseconds
        x = f["events/x"][:]       # uint16
        y = f["events/y"][:]       # uint16
        p = f["events/p"][:]       # uint8, 0/1
        ms_to_idx = f["ms_to_idx"][:]

    n_ms = len(ms_to_idx) - 1
    for i in range(n_ms):
        lo, hi = ms_to_idx[i], ms_to_idx[i + 1]
        if hi <= lo:
            continue
        stamp = to_ros_time(i / 1000.0, epoch_offset)
        msg = EventArray()
        msg.header.stamp = stamp
        msg.header.frame_id = "cam"
        msg.height = HEIGHT
        msg.width = WIDTH
        events = []
        xs, ys, ts, ps = x[lo:hi], y[lo:hi], t[lo:hi], p[lo:hi]
        for xi, yi, ti, pi in zip(xs, ys, ts, ps):
            e = Event()
            e.x = int(xi)
            e.y = int(yi)
            e.ts = to_ros_time(ti / 1e9, epoch_offset)
            e.polarity = bool(pi)
            events.append(e)
        msg.events = events
        bag.write(topic, msg, stamp)


def write_imu(bag, imu_dir, epoch_offset):
    # acc.npy: body-frame specific force incl. gravity (checked against ori_global +
    # acc_nograv_body). acc_nograv*.npy have gravity removed; unusable as IMU input.
    acc = np.load(os.path.join(imu_dir, "acc.npy"))
    gyro = np.load(os.path.join(imu_dir, "gyro.npy"))
    imu_time = np.load(os.path.join(imu_dir, "imu_time.npy"))
    for a, g, t in zip(acc, gyro, imu_time):
        stamp = to_ros_time(t, epoch_offset)
        msg = Imu()
        msg.header.stamp = stamp
        msg.header.frame_id = "imu"
        msg.linear_acceleration.x, msg.linear_acceleration.y, msg.linear_acceleration.z = a.tolist()
        msg.angular_velocity.x, msg.angular_velocity.y, msg.angular_velocity.z = g.tolist()
        bag.write(IMU_TOPIC, msg, stamp)


def write_gt_pose(bag, pose_txt, cam_times, epoch_offset):
    pose = np.loadtxt(pose_txt)
    assert len(pose) == len(cam_times)
    for row, t in zip(pose, cam_times):
        x, y, z, qx, qy, qz, qw = row
        stamp = to_ros_time(t, epoch_offset)
        msg = PoseStamped()
        msg.header.stamp = stamp
        msg.header.frame_id = "world"
        msg.pose.position.x, msg.pose.position.y, msg.pose.position.z = x, y, z
        msg.pose.orientation.x = qx
        msg.pose.orientation.y = qy
        msg.pose.orientation.z = qz
        msg.pose.orientation.w = qw
        bag.write(GT_POSE_TOPIC, msg, stamp)


def main():
    traj_dir, out_bag = sys.argv[1], sys.argv[2]
    epoch_offset = float(sys.argv[3]) if len(sys.argv) > 3 else 1735689600.0

    bridge = CvBridge()
    cam_times = np.load(os.path.join(traj_dir, "imu", "cam_time.npy"))

    with rosbag.Bag(out_bag, "w") as bag:
        print("writing left images...")
        write_images(bag, os.path.join(traj_dir, "image_lcam_front"), cam_times, IMAGE_TOPIC_L, epoch_offset, bridge)
        print("writing right images...")
        write_images(bag, os.path.join(traj_dir, "image_rcam_front"), cam_times, IMAGE_TOPIC_R, epoch_offset, bridge)
        print("writing left events...")
        write_events(bag, os.path.join(traj_dir, "events_lcam_front.h5"), EVENT_TOPIC_L, epoch_offset)
        print("writing right events...")
        write_events(bag, os.path.join(traj_dir, "events_rcam_front.h5"), EVENT_TOPIC_R, epoch_offset)
        print("writing imu...")
        write_imu(bag, os.path.join(traj_dir, "imu"), epoch_offset)
        print("writing ground-truth pose...")
        write_gt_pose(bag, os.path.join(traj_dir, "pose_lcam_front.txt"), cam_times, epoch_offset)

    print("DONE:", out_bag)


if __name__ == "__main__":
    main()
