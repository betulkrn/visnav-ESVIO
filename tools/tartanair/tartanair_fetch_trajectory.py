#!/usr/bin/env python3
"""Download one TartanAir V2 trajectory, laid out for tartanair_to_bag.py.

The toolkit's ta.download() has no trajectory filter (one env ~98 GB vs ~3.2 GB per trajectory);
this extracts only the requested trajectory's members via HTTP range requests.
Runs in the container (make shell) or on a host venv:
    source tools/tartanair/.venv/bin/activate
    python3 tartanair_fetch_trajectory.py GothicIsland P007 --difficulty easy

Output (default $DATA_ROOT/10-interim/tartanair/<env>-<traj>, lowercased):
    image_lcam_front/*.png   image_rcam_front/*.png
    events_lcam_front.h5     events_rcam_front.h5
    imu/*.npy                pose_lcam_front.txt

Pitfall: pose_lcam_front.txt exists in both the image zip (~10 Hz) and the event zip (1000 Hz).
The image-rate one is used; tartanair_to_bag.py indexes it one row per frame (imu/cam_time.npy).
"""
import argparse
import os
import time
import zipfile

import fsspec
from huggingface_hub import hf_hub_url

REPO = "theairlabcmu/tartanair2"


def extract(remote_zip, prefix, out_dir, keep):
    """Extract members of one remote zip whose path (relative to `prefix`) satisfies keep()."""
    url = hf_hub_url(REPO, remote_zip, repo_type="dataset")
    t0, n, total = time.time(), 0, 0
    with fsspec.open(url, "rb") as fh:
        zf = zipfile.ZipFile(fh)
        for info in zf.infolist():
            # skip zip directory entries, otherwise written as empty files
            if info.is_dir() or not info.filename.startswith(prefix):
                continue
            rel = info.filename[len(prefix):]
            if not rel or not keep(rel):
                continue
            dest = os.path.join(out_dir, rel)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            data = zf.read(info.filename)
            with open(dest, "wb") as out:
                out.write(data)
            n += 1
            total += len(data)
    print("  %-46s %5d files  %8.1f MB  %6.1fs"
          % (remote_zip.split("/")[-1], n, total / 1e6, time.time() - t0), flush=True)
    return n


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("env", help="environment name, e.g. GothicIsland")
    ap.add_argument("traj", help="trajectory id, e.g. P007")
    ap.add_argument("--difficulty", default="easy", choices=["easy", "hard"])
    ap.add_argument("--out", help="output dir; default $DATA_ROOT/10-interim/tartanair/<env>-<traj>")
    ap.add_argument("--no-events", action="store_true",
                    help="skip the event streams (~2.6 GB); images+imu+pose only")
    args = ap.parse_args()

    if args.out:
        out_dir = args.out
    elif os.environ.get("DATA_ROOT"):
        out_dir = os.path.join(os.environ["DATA_ROOT"], "10-interim", "tartanair",
                               "%s-%s" % (args.env.lower(), args.traj.lower()))
    else:
        ap.error("set DATA_ROOT or pass --out")
    prefix = "%s/Data_%s/%s/" % (args.env, args.difficulty, args.traj)
    base = "%s/Data_%s/" % (args.env, args.difficulty)
    os.makedirs(out_dir, exist_ok=True)
    print("%s/%s/%s -> %s" % (args.env, args.difficulty, args.traj, out_dir))

    jobs = [
        # pose from the image zip on purpose (image rate, see module docstring)
        (base + "image_lcam_front.zip",
         lambda r: r.startswith("image_lcam_front/") or r == "pose_lcam_front.txt"),
        (base + "image_rcam_front.zip", lambda r: r.startswith("image_rcam_front/")),
    ]
    if not args.no_events:
        jobs += [
            (base + "events_lcam_front.zip", lambda r: r == "events_lcam_front.h5"),
            (base + "events_rcam_front.zip", lambda r: r == "events_rcam_front.h5"),
        ]
    jobs.append((base + "imu.zip", lambda r: r.startswith("imu/") and r.endswith(".npy")))

    for remote_zip, keep in jobs:
        if extract(remote_zip, prefix, out_dir, keep) == 0:
            print("  WARNING: nothing extracted from %s -- does %s exist at this difficulty?"
                  % (remote_zip, args.traj))

    print("\ndone. next: convert it to a rosbag in the container (make shell), e.g.")
    print("  python3 /ws/tools/tartanair/tartanair_to_bag.py /data/10-interim/tartanair/%s "
          "/data/20-processed/tartanair/%s.bag" % (os.path.basename(out_dir), os.path.basename(out_dir)))


if __name__ == "__main__":
    main()
