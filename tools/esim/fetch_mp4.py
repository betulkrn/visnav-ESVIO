#!/usr/bin/env python3
"""Download the TartanAir V2 1000 Hz `mp4` modality (input of the native event generation).

The mp4 modality is not on the Hugging Face mirror, only on the airlab source, which has
no trajectory filter: the WHOLE environment is downloaded (ArchVizTinyHouseDay mp4 2.05 GB,
GothicIsland 33.59 GB). mp4 exists for lcam_front only (monocular).

Usage (on the host, with the tartanair venv; --root defaults to
$DATA_ROOT/30-external/tartanair):
    tools/tartanair/.venv/bin/python tools/esim/fetch_mp4.py ArchVizTinyHouseDay --yes
"""
import argparse
import os
import sys


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("env", help="environment name, e.g. ArchVizTinyHouseDay")
    ap.add_argument("--difficulty", default="easy", choices=["easy", "hard"],
                    help="event and mp4 modalities exist only for 'easy'")
    ap.add_argument("--root", default=None)
    ap.add_argument("--keep-zip", action="store_true", help="keep the zip file")
    ap.add_argument("--yes", action="store_true", help="skip the size confirmation")
    args = ap.parse_args()
    if args.root is None:
        if not os.environ.get("DATA_ROOT"):
            ap.error("set DATA_ROOT or pass --root")
        args.root = os.path.join(os.environ["DATA_ROOT"], "30-external", "tartanair")

    import tartanair as ta

    if not args.yes:
        print("WARNING: no trajectory filter; the WHOLE environment is downloaded.")
        print("         ArchVizTinyHouseDay ~2.05 GB, GothicIsland ~33.6 GB.")
        print("         Pass --yes to continue.")
        sys.exit(1)

    os.makedirs(args.root, exist_ok=True)
    ta.init(args.root)
    ta.download(env=[args.env],
                difficulty=[args.difficulty],
                modality=["mp4"],
                camera_name=["lcam_front"],
                unzip=True,
                delete_zip=not args.keep_zip,
                data_source="airlab")
    print("\nDone. Expected layout:")
    print("  %s/%s/Data_%s/<Pxxx>/... mp4 files" % (args.root, args.env, args.difficulty))


if __name__ == "__main__":
    main()
