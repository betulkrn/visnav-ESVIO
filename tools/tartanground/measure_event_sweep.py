#!/usr/bin/env python3
"""Measure whether events carry spatial sweep within a frame interval.

If the scene moves between two frames, events in that interval should shift along x over time:
cross-correlate the x histograms of the first and last quartile (in time) of a row band.
  real event camera / high-rate synthesis       -> lag != 0 (edge sweeps)
  synthesis from 10 Hz by linear interpolation  -> lag == 0
ESIM interpolates each pixel's brightness linearly over [t0, t1]; motion within the interval
is lost (event count/location correct, no intra-interval sweep). Known limit of a 10 Hz source;
upsampling (frame interpolation or depth+pose warp) addresses it.

Usage:
    python3 measure_event_sweep.py <bag> [--events TOPIC] [--images TOPIC]
                                   [--row R] [--half H] [--width W]
                                   [--frames K1,K2,...]
Example (synthesized):
    python3 measure_event_sweep.py /data/20-processed/tartanground/downtown-p2000.bag
Example (control, native TartanAir events):
    python3 measure_event_sweep.py /data/20-processed/tartanair/gothicisland-p007.bag
"""
import argparse
import sys

import numpy as np
import rosbag
import rospy


def sweep(bag_path, ev_topic, im_topic, row, half, width, frames):
    bag = rosbag.Bag(bag_path)
    im_t = np.array([m.header.stamp.to_sec()
                     for _, m, _ in bag.read_messages(topics=[im_topic])])
    if len(im_t) < 2:
        sys.exit("image topic missing/empty: " + im_topic)
    out = []
    for K in frames:
        if K + 1 >= len(im_t):
            continue
        t0, t1 = im_t[K], im_t[K + 1]
        xs, ts = [], []
        for _, msg, _ in bag.read_messages(topics=[ev_topic],
                                           start_time=rospy.Time.from_sec(t0),
                                           end_time=rospy.Time.from_sec(t1)):
            for e in msg.events:
                te = e.ts.to_sec()
                if t0 <= te < t1 and abs(e.y - row) <= half:
                    xs.append(e.x)
                    ts.append(te - t0)
        xs = np.array(xs)
        ts = np.array(ts)
        if len(xs) < 500:
            out.append((K, len(xs), (t1 - t0) * 1e3, None, None))
            continue
        lo, hi = np.percentile(ts, 25), np.percentile(ts, 75)
        hist = lambda m: np.histogram(xs[m], bins=np.arange(width + 1))[0].astype(float)
        a, b = hist(ts < lo), hist(ts > hi)
        a -= a.mean()
        b -= b.mean()
        c = np.correlate(b, a, mode="full")
        lag = int(np.arange(-width + 1, width)[np.argmax(c)])
        dtc = ts[ts > hi].mean() - ts[ts < lo].mean()   # time between the two slice centers [s]
        out.append((K, len(xs), (t1 - t0) * 1e3, lag, lag / dtc if dtc > 0 else None))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("bag")
    ap.add_argument("--events", default="/tartanair/left/events")
    ap.add_argument("--images", default="/tartanair/left/image_raw")
    ap.add_argument("--row", type=int, default=320, help="image row to analyze")
    ap.add_argument("--half", type=int, default=8, help="band half-width [px]")
    ap.add_argument("--width", type=int, default=640, help="image width [px]")
    ap.add_argument("--frames", default="200,400,600,800,1000")
    a = ap.parse_args()
    frames = [int(x) for x in a.frames.split(",")]

    print("bag: %s" % a.bag)
    print("  %6s %9s %9s %11s %12s" % ("frame", "event", "dt[ms]", "lag[px]", "flow[px/s]"))
    lags = []
    for K, n, dt, lag, flow in sweep(a.bag, a.events, a.images, a.row, a.half, a.width, frames):
        print("  %6d %9d %9.1f %11s %12s"
              % (K, n, dt, lag if lag is not None else "too few",
                 "%.0f" % flow if flow else "-"))
        if lag is not None:
            lags.append(abs(lag))
    print()
    if not lags:
        print("  VERDICT: not enough events -- increase --half.")
    elif max(lags) == 0:
        print("  VERDICT: NO LAG. Events carry no spatial sweep within the frame")
        print("         interval, as expected for a 10 Hz source + linear interpolation.")
        print("         Event count/location correct, no intra-interval motion.")
        print("         Requires upsampling (not fixed by the contrast threshold).")
    else:
        print("  VERDICT: lag PRESENT (max %d px) -- events carry intra-interval" % max(lags))
        print("         motion.")


if __name__ == "__main__":
    main()
