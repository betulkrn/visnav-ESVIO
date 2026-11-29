#!/usr/bin/env python3
"""Legacy path: forwards to tools/esim/frames_to_events.py (same CLI).

    python3 tartanground_to_events.py <image_dir> <cam_time.npy> <out.h5> [options]

Kept so existing references keep working; use tools/esim/frames_to_events.py directly.
"""
import os
import sys

NEW = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "esim", "frames_to_events.py")

if __name__ == "__main__":
    sys.stderr.write("NOTE: moved to tools/esim/frames_to_events.py; "
                     "forwarding the call.\n")
    os.execv(sys.executable, [sys.executable, NEW] + sys.argv[1:])
