#!/usr/bin/env python3
"""Synthesize events from an image sequence with ESIM (esim_py). Dataset-independent.

Usage:
    python3 frames_to_events.py <image_dir> <timestamps> <out.h5> [options]

  <timestamps>: .npy file (seconds, one row per frame) or "fps:<value>" (constant rate,
  e.g. frames decoded from mp4).

Examples:
    # TartanGround, full sequence, C = 1.03
    python3 frames_to_events.py \\
        /data/10-interim/tartanground/downtown-p2000/image_lcam_front \\
        /data/10-interim/tartanground/downtown-p2000/imu/cam_time.npy \\
        /runs/_scratch/events_lcam.h5 --cp 1.03 --cn 1.03

    # 1000 Hz frames decimated to 10 Hz (frame-rate ablation)
    python3 frames_to_events.py <1000hz_dir> fps:1000 out.h5 --stride 100

    # Count only, no h5 written (threshold search)
    python3 frames_to_events.py <dir> fps:1000 /dev/null --cp 0.5 --count-only

Output layout matches TartanAir V2 (read unchanged by tools/tartanair/tartanair_to_bag.py):
    events/t  int64   ns from sequence start
    events/x  uint16
    events/y  uint16
    events/p  uint8   0 = negative, 1 = positive
    ms_to_idx uint64  ms bucket -> first index into events/*
All generation parameters are stored as h5 attributes.

Limitation: ESIM assumes at most a few pixels of motion between consecutive frames;
low source frame rates violate this (check with tools/tartanground/measure_flow.py).
"""
import argparse
import glob
import json
import os
import sys
import time

import numpy as np


def load_timestamps(spec, n_paths):
    """Timestamps [s] from a .npy file or 'fps:<value>'."""
    if spec.startswith("fps:"):
        fps = float(spec[4:])
        if fps <= 0:
            sys.exit("fps must be positive: " + spec)
        return np.arange(n_paths, dtype=np.float64) / fps
    return np.load(spec).astype(np.float64)


def _flush_progress(f, chunks_done, total, pos_count, first_t, last_t):
    """Write progress to h5 attributes at a chunk boundary and flush.

    An interruption costs at most one chunk on --resume.
    """
    f.attrs["_chunks_done"] = int(chunks_done)
    f.attrs["_total"] = int(total)
    f.attrs["_pos_count"] = int(pos_count)
    f.attrs["_first_t"] = int(first_t) if first_t is not None else -1
    f.attrs["_last_t"] = int(last_t) if last_t is not None else -1
    f.flush()


def _build_ms_to_idx(t_ds, slice_len=20_000_000):
    """Build ms_to_idx by scanning events/t in slices (bounded memory).

    ms_to_idx[i] = index of the first event with t_ms >= i; length = last_ms + 1.
    """
    n_tot = int(t_ds.shape[0])
    last_ms = int(t_ds[n_tot - 1]) // 1_000_000
    n_ms = last_ms + 1
    out = np.zeros(n_ms, dtype=np.uint64)
    next_ms = 0
    for start in range(0, n_tot, slice_len):
        stop = min(start + slice_len, n_tot)
        t_ms = t_ds[start:stop] // 1_000_000
        hi = int(t_ms[-1])
        if hi < next_ms:
            continue
        targets = np.arange(next_ms, min(hi + 1, n_ms), dtype=np.int64)
        if len(targets) == 0:
            continue
        out[next_ms:next_ms + len(targets)] = (
            np.searchsorted(t_ms, targets, side="left").astype(np.uint64) + start)
        next_ms += len(targets)
        del t_ms
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("image_dir", help="frame directory (*.png)")
    ap.add_argument("timestamps", help=".npy file [s] or 'fps:<value>'")
    ap.add_argument("out_h5", help="output h5 file (ignored with --count-only)")
    ap.add_argument("--limit", type=int, default=0,
                    help="process only the first N frames (0 = all)")
    ap.add_argument("--stride", type=int, default=1,
                    help="frame decimation step (1 = none); 100 for 1000 Hz -> 10 Hz")
    ap.add_argument("--chunk", type=int, default=200,
                    help="frames per chunk (default 200; 0 = no chunking). The whole "
                         "sequence does not fit in RAM: esim_py's N x 4 float64 output "
                         "is ~8.8 GB for 276 M events.")
    ap.add_argument("--cp", type=float, default=0.2, help="positive contrast threshold")
    ap.add_argument("--cn", type=float, default=-1.0,
                    help="negative contrast threshold (default: same as --cp)")
    ap.add_argument("--refractory", type=float, default=0.0,
                    help="refractory period [s] (0 = off)")
    ap.add_argument("--log-eps", type=float, default=1e-3, help="epsilon inside log(I + eps)")
    ap.add_argument("--no-log", action="store_true",
                    help="use linear instead of log intensity")
    ap.add_argument("--count-only", action="store_true",
                    help="do not write h5; only count events / write summary (threshold search)")
    ap.add_argument("--json-out", default="",
                    help="write the summary to this JSON file")
    ap.add_argument("--quiet", action="store_true", help="no per-chunk progress output")
    ap.add_argument("--resume", action="store_true",
                    help="if out_h5 exists, continue from the last completed chunk. "
                         "Chunks are independent (esim.cpp resets is_initialized_ on "
                         "every call), so a resumed run gives a bit-identical file. "
                         "Aborts if the parameters differ from those in the file.")
    args = ap.parse_args()

    if args.cn < 0:
        args.cn = args.cp

    try:
        import esim_py
    except ImportError:
        sys.exit("esim_py not found. Run this script inside the esvio container:\n"
                 "  docker exec esvio python3 /ws/tools/esim/frames_to_events.py ...")
    import h5py

    # ---- frames ----
    paths = sorted(glob.glob(os.path.join(args.image_dir, "*.png")))
    if not paths:
        sys.exit("No .png files in: " + args.image_dir)

    ts = load_timestamps(args.timestamps, len(paths))
    if len(ts) != len(paths):
        print("WARNING: timestamp count (%d) differs from frame count (%d); "
              "truncating to the shorter." % (len(ts), len(paths)))
    n_full = min(len(ts), len(paths))
    if args.limit:
        n_full = min(n_full, args.limit)
    paths, ts = paths[:n_full], ts[:n_full]

    # ---- decimation (ablation) ----
    # Selects frames only; timestamps and sequence duration are unchanged, so
    # events/px/s stays directly comparable across strides.
    if args.stride > 1:
        paths, ts = paths[::args.stride], ts[::args.stride]
    n = len(paths)
    if n < 2:
        sys.exit("At least 2 frames required (%d left after decimation)." % n)

    dt = np.diff(ts)
    src_fps = 1.0 / dt.mean() if dt.mean() > 0 else float("nan")
    if not args.quiet:
        print("Frames           : %d  (stride %d, raw %d)" % (n, args.stride, n_full))
        print("Duration         : %.3f s  (%.2f Hz)" % (ts[-1] - ts[0], src_fps))
        print("Contrast thresh. : +%.4f / -%.4f   refractory: %.4g s   log: %s (eps %.1e)"
              % (args.cp, args.cn, args.refractory, not args.no_log, args.log_eps))

    # ---- ESIM (chunked) ----
    # Chunks share one end frame: [0..C], [C..2C], ... -> no gaps, no duplicates.
    # The simulator's reference intensity resets at each chunk start, so the first
    # interval of each chunk differs slightly from a continuous run (negligible).
    sim = esim_py.EventSimulator(args.cp, args.cn, args.refractory,
                                 args.log_eps, not args.no_log)
    C = args.chunk if args.chunk and args.chunk < n else n
    bounds = sorted(set(list(range(0, n - 1, max(C - 1, 1))) + [n - 1]))

    t0 = time.time()
    total = 0
    pos_count = 0
    first_t = last_t = None

    if args.count_only:
        # No file: count only (avoids writing ~1 GB per bisection step).
        for bi in range(len(bounds) - 1):
            a, b = bounds[bi], bounds[bi + 1]
            ev = sim.generateFromStampedImageSequence(list(paths[a:b + 1]), list(ts[a:b + 1]))
            if ev is None or len(ev) == 0:
                continue
            ev = np.asarray(ev)
            tns = np.round(ev[:, 2] * 1e9).astype(np.int64)
            pos_count += int((ev[:, 3] > 0).sum())
            total += len(tns)
            if first_t is None:
                first_t = tns.min()
            last_t = max(last_t if last_t is not None else tns.max(), tns.max())
            del ev, tns
            if not args.quiet:
                print("  chunk %2d/%d  frames %4d-%-4d  total %s"
                      % (bi + 1, len(bounds) - 1, a, b, "{:,}".format(total)), flush=True)
    else:
        os.makedirs(os.path.dirname(os.path.abspath(args.out_h5)) or ".", exist_ok=True)

        # ---- resume ----
        # Parameter fingerprint: never complete a partial file with other settings.
        fingerprint = json.dumps({
            "image_dir": os.path.abspath(args.image_dir),
            "timestamps": args.timestamps,
            "limit": args.limit, "stride": args.stride, "chunk": C, "n": n,
            "cp": args.cp, "cn": args.cn, "refractory": args.refractory,
            "log_eps": args.log_eps, "use_log": not args.no_log,
        }, sort_keys=True)

        start_chunk = 0
        mode = "w"
        if args.resume and os.path.exists(args.out_h5):
            try:
                with h5py.File(args.out_h5, "r") as f:
                    have = f.attrs.get("_fingerprint")
            except OSError as e:
                sys.exit("--resume: cannot open %s (%s). Delete it and start over."
                         % (args.out_h5, e))
            if have is None:
                sys.exit("--resume: %s has no progress record (older version or "
                         "written without --resume). Delete it and start over." % args.out_h5)
            if str(have) != fingerprint:
                sys.exit("--resume: parameters DIFFER from those in the file.\n"
                         "  file: %s\n  now : %s\n"
                         "Use another output name or delete the file."
                         % (have, fingerprint))
            with h5py.File(args.out_h5, "r") as f:
                if int(f.attrs.get("_complete", 0)):
                    # Completed file is not an error: exit 0 so callers can rerun.
                    print("--resume: %s already COMPLETE (%s events). Nothing to do."
                          % (args.out_h5, "{:,}".format(int(f.attrs["_total"]))))
                    return
                start_chunk = int(f.attrs.get("_chunks_done", 0))
                total = int(f.attrs["_total"])
                pos_count = int(f.attrs["_pos_count"])
                ft = f.attrs.get("_first_t", -1)
                first_t = None if int(ft) < 0 else int(ft)
                lt = f.attrs.get("_last_t", -1)
                last_t = None if int(lt) < 0 else int(lt)
                if int(f["events/t"].shape[0]) != total:
                    sys.exit("--resume: progress record (%d) does not match event count "
                             "in file (%d); file may be partially written. Delete it."
                             % (total, f["events/t"].shape[0]))
            mode = "a"
            if not args.quiet:
                print("RESUME           : from chunk %d/%d, %s events present"
                      % (start_chunk + 1, len(bounds) - 1, "{:,}".format(total)),
                      flush=True)
        elif args.resume:
            if not args.quiet:
                print("RESUME           : no file, starting from scratch", flush=True)

        with h5py.File(args.out_h5, mode) as f:
            if mode == "w":
                g = f.create_group("events")
                dsets = {name: g.create_dataset(name, shape=(0,), maxshape=(None,), dtype=dtp,
                                                chunks=(1 << 20,), compression="gzip",
                                                compression_opts=1)
                         for name, dtp in (("t", np.int64), ("x", np.uint16),
                                           ("y", np.uint16), ("p", np.uint8))}
                f.attrs["_fingerprint"] = fingerprint
                f.attrs["_chunks_done"] = 0
                f.attrs["_total"] = 0
                f.attrs["_pos_count"] = 0
                f.attrs["_first_t"] = -1
                f.attrs["_last_t"] = -1
                f.attrs["_complete"] = 0
                f.attrs["_num_chunks"] = len(bounds) - 1
                f.flush()
            else:
                dsets = {name: f["events/" + name] for name in ("t", "x", "y", "p")}

            for bi in range(start_chunk, len(bounds) - 1):
                a, b = bounds[bi], bounds[bi + 1]
                ev = sim.generateFromStampedImageSequence(list(paths[a:b + 1]), list(ts[a:b + 1]))
                if ev is None or len(ev) == 0:
                    _flush_progress(f, bi + 1, total, pos_count, first_t, last_t)
                    continue
                ev = np.asarray(ev)              # N x 4 : [x, y, t, polarity(+-1)]
                xs = ev[:, 0].astype(np.uint16)
                ys = ev[:, 1].astype(np.uint16)
                tns = np.round(ev[:, 2] * 1e9).astype(np.int64)
                ps = (ev[:, 3] > 0).astype(np.uint8)   # +1/-1 -> 1/0 (TartanAir convention)
                del ev

                order = np.argsort(tns, kind="stable")  # ESVIO expects time-sorted events
                xs, ys, tns, ps = xs[order], ys[order], tns[order], ps[order]

                k = len(tns)
                for name, arr in (("t", tns), ("x", xs), ("y", ys), ("p", ps)):
                    d = dsets[name]
                    d.resize((total + k,))
                    d[total:total + k] = arr
                if first_t is None:
                    first_t = tns[0]
                last_t = tns[-1]
                pos_count += int(ps.sum())
                total += k
                _flush_progress(f, bi + 1, total, pos_count, first_t, last_t)
                if not args.quiet:
                    print("  chunk %2d/%d  frames %4d-%-4d  +%s events  (total %s)  [%.0f s]"
                          % (bi + 1, len(bounds) - 1, a, b,
                             "{:,}".format(k), "{:,}".format(total),
                             time.time() - t0), flush=True)
                del xs, ys, tns, ps

    elapsed = time.time() - t0
    if total == 0:
        sys.exit("ESIM produced no events. Try a lower contrast threshold (--cp/--cn).")

    if not args.count_only:
        # ---- ms_to_idx ----
        # Required by tartanair_to_bag.py (write_events) to split events into 1 ms
        # EventArray messages; missing -> KeyError. ms_to_idx[i] = first index of
        # ms i; length = last_event_ms + 1 (TartanAir: t[-1]=107098999306 ns -> 107099).
        with h5py.File(args.out_h5, "a") as f:
            # Sliced scan: at low thresholds the int64 t array can exceed the
            # container's 10 GB. events/t is globally sorted (chunks in frame order,
            # each sorted internally).
            ms_to_idx = _build_ms_to_idx(f["events/t"])
            if "ms_to_idx" in f:
                del f["ms_to_idx"]
            f.create_dataset("ms_to_idx", data=ms_to_idx,
                             compression="gzip", compression_opts=1)
            if not args.quiet:
                print("  ms_to_idx: %s entries" % "{:,}".format(len(ms_to_idx)))

            # Store all generation parameters as attributes.
            f.attrs["source"] = "esim_py (rpg_vid2e) via tools/esim/frames_to_events.py"
            f.attrs["image_dir"] = args.image_dir
            f.attrs["timestamps"] = args.timestamps
            f.attrs["num_frames"] = n
            f.attrs["num_frames_available"] = n_full
            f.attrs["stride"] = args.stride
            f.attrs["source_fps"] = src_fps
            f.attrs["contrast_threshold_pos"] = args.cp
            f.attrs["contrast_threshold_neg"] = args.cn
            f.attrs["refractory_period"] = args.refractory
            f.attrs["log_eps"] = args.log_eps
            f.attrs["use_log"] = not args.no_log
            f.attrs["chunk_frames"] = C
            f.attrs["_complete"] = 1

    # ---- summary ----
    dur = (last_t - first_t) / 1e9
    import cv2
    h, w = cv2.imread(paths[0], cv2.IMREAD_GRAYSCALE).shape
    summary = {
        "image_dir": args.image_dir,
        "out_h5": None if args.count_only else args.out_h5,
        "num_frames": n,
        "stride": args.stride,
        "source_fps": src_fps,
        "cp": args.cp, "cn": args.cn,
        "refractory": args.refractory,
        "log_eps": args.log_eps, "use_log": not args.no_log,
        "num_events": total,
        "duration_s": dur,
        "events_per_px_per_s": total / dur / (h * w) if dur > 0 else 0.0,
        "positive_fraction": pos_count / total,
        "width": w, "height": h,
        "elapsed_s": elapsed,
    }

    print("\n--- result ---")
    print("Events           : {:,}".format(total))
    print("Duration         : %.3f s" % dur)
    print("Event rate       : {:,.0f} events/s".format(total / dur if dur > 0 else 0))
    print("Per pixel        : %.3f events/px/s" % summary["events_per_px_per_s"])
    print("Positive fraction: %.4f" % summary["positive_fraction"])
    print("Elapsed          : %.1f s" % elapsed)
    if not args.count_only:
        print("Written          : %s (%.1f MB)"
              % (args.out_h5, os.path.getsize(args.out_h5) / 1e6))

    if args.json_out:
        os.makedirs(os.path.dirname(os.path.abspath(args.json_out)) or ".", exist_ok=True)
        with open(args.json_out, "w") as fh:
            json.dump(summary, fh, indent=2)
        print("JSON summary     : %s" % args.json_out)


if __name__ == "__main__":
    main()
