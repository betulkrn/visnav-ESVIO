#!/usr/bin/env python3
"""Rank TartanAir V2 trajectories by altitude range / speed without downloading the data.

Reads only the pose_*.txt members of each env's remote image_lcam_front.zip via HTTP range
requests (a few hundred MB for all envs instead of TBs). Runs in the container or on a host venv:
    source tools/tartanair/.venv/bin/activate
    python3 tartanair_scan_trajectories.py --difficulty easy --top 15

Columns: altitude range (max-min of pose z), mean speed, path length, duration.
Speed stays in a narrow ~2.0-2.6 m/s band across the dataset; altitude range discriminates.
"""
import argparse
import json
import re
import sys
import time
import zipfile

import fsspec
import numpy as np
from huggingface_hub import HfApi, hf_hub_url

REPO = "theairlabcmu/tartanair2"
FPS = 10.0  # image/pose rate inside image_*.zip


def list_environments(difficulty):
    """Every env that actually has an image_lcam_front.zip at this difficulty."""
    files = HfApi().list_repo_files(REPO, repo_type="dataset")
    pat = re.compile(r"^([^/]+)/Data_%s/image_lcam_front\.zip$" % re.escape(difficulty))
    return sorted(m.group(1) for m in (pat.match(f) for f in files) if m)


def scan_environment(env, difficulty):
    """Pull just the pose files out of one remote zip and summarise each trajectory."""
    url = hf_hub_url(REPO, "%s/Data_%s/image_lcam_front.zip" % (env, difficulty),
                     repo_type="dataset")
    out = []
    with fsspec.open(url, "rb") as fh:
        zf = zipfile.ZipFile(fh)
        for name in (n for n in zf.namelist() if n.endswith("pose_lcam_front.txt")):
            rows = [list(map(float, ln.split()))
                    for ln in zf.read(name).decode().strip().splitlines() if ln.strip()]
            arr = np.array(rows)
            if arr.shape[0] < 2:
                continue
            xyz = arr[:, :3]
            steps = np.linalg.norm(np.diff(xyz, axis=0), axis=1)
            duration = arr.shape[0] / FPS
            out.append(dict(
                env=env, difficulty=difficulty, traj=name.split("/")[-2],
                frames=int(arr.shape[0]),
                z_range=float(xyz[:, 2].max() - xyz[:, 2].min()),
                path_len=float(steps.sum()), duration=float(duration),
                speed=float(steps.sum() / duration),
            ))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--difficulty", default="easy", choices=["easy", "hard"])
    ap.add_argument("--envs", nargs="*", help="limit to these environments (default: all)")
    ap.add_argument("--top", type=int, default=15, help="how many rows to print per ranking")
    ap.add_argument("--json", help="also write the full result list to this JSON file")
    args = ap.parse_args()

    envs = args.envs or list_environments(args.difficulty)
    print("scanning %d environments at difficulty '%s'" % (len(envs), args.difficulty))

    results, failed = [], []
    for i, env in enumerate(envs, 1):
        t0 = time.time()
        try:
            got = scan_environment(env, args.difficulty)
            results.extend(got)
            print("  [%d/%d] %-32s %2d traj  %4.1fs" % (i, len(envs), env, len(got),
                                                        time.time() - t0), flush=True)
        except Exception as exc:                      # keep going; report at the end
            failed.append((env, str(exc)[:120]))
            print("  [%d/%d] %-32s FAILED: %s" % (i, len(envs), env, exc), flush=True)

    if not results:
        sys.exit("no trajectories scanned")

    def table(title, key):
        print("\n=== top %d by %s ===" % (args.top, title))
        print("  %-9s %-8s %-9s %-8s  %s" % ("alt-range", "speed", "path", "dur", "trajectory"))
        for r in sorted(results, key=lambda r: -r[key])[:args.top]:
            print("  %7.1f m %5.2f m/s %7.1f m %6.1fs  %s/%s/%s"
                  % (r["z_range"], r["speed"], r["path_len"], r["duration"],
                     r["env"], r["difficulty"], r["traj"]))

    table("altitude range", "z_range")
    table("speed", "speed")

    print("\nscanned %d trajectories across %d environments" % (len(results), len(envs)))
    # Report skipped envs explicitly; a silently short list is misleading.
    if failed:
        print("WARNING: %d environments failed and are NOT in the ranking:" % len(failed))
        for env, err in failed:
            print("  %-32s %s" % (env, err))

    if args.json:
        with open(args.json, "w") as fh:
            json.dump(results, fh, indent=1)
        print("full results -> %s" % args.json)


if __name__ == "__main__":
    main()
