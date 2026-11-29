#!/usr/bin/env python3
"""Compare one or more event sets (arms) against a reference event set.

Reference = TartanAir V2 native events; arms = esim_py outputs (1000 Hz, 10 Hz, ...).
Metrics: event count and density (events/px/s), rate over time (Pearson / log / Spearman r,
RMS relative error), polarity fraction, spatial block-density correlation and shape L1,
side-by-side event images. Reads per time bucket via ms_to_idx (events/t is not loaded;
falls back to events/t with a warning), so 229 M-event files fit in memory.

Usage:
    python3 compare_events.py --ref <native.h5> \\
        --arm "1000 Hz:/runs/_scratch/ev_1000hz.h5" \\
        --arm "10 Hz:/runs/_scratch/ev_10hz.h5" \\
        --out-dir /runs/<EXP-ID>/events

Options:
    --bin-ms 100      time bucket width [ms]
    --window-ms 20    event-image accumulation window [ms]
    --windows 4       number of windows (evenly spaced over the sequence)
    --block 32        spatial block size [px]
"""
import argparse
import json
import os
import sys

import numpy as np


# ---------------------------------------------------------------- reading

class EventFile:
    """Event h5 reader, one time bucket at a time (bounded memory)."""

    def __init__(self, path, label):
        import h5py
        try:
            import hdf5plugin  # noqa: F401  TartanAir h5 files are Blosc-compressed
        except ImportError:
            print("WARNING: hdf5plugin missing; TartanAir files may not open.")
        self.path = path
        self.label = label
        self.f = h5py.File(path, "r")
        self.t = self.f["events/t"]
        self.x = self.f["events/x"]
        self.y = self.f["events/y"]
        self.p = self.f["events/p"]
        self.n = int(self.t.shape[0])
        self.attrs = {k: _plain(v) for k, v in self.f.attrs.items()}
        if "ms_to_idx" in self.f:
            self.ms_to_idx = self.f["ms_to_idx"][:]
        else:
            print("WARNING [%s]: no ms_to_idx, reading events/t (slow, memory)." % label)
            self.ms_to_idx = None
        self.t0 = int(self.t[0])
        self.t1 = int(self.t[self.n - 1])

    @property
    def duration_s(self):
        return (self.t1 - self.t0) / 1e9

    def slice_idx(self, ms_a, ms_b):
        """Index bounds of events in [ms_a, ms_b) milliseconds."""
        if self.ms_to_idx is not None:
            m = len(self.ms_to_idx)
            a = int(self.ms_to_idx[min(ms_a, m - 1)]) if ms_a < m else self.n
            b = int(self.ms_to_idx[min(ms_b, m - 1)]) if ms_b < m else self.n
            return a, min(b, self.n)
        tt = self.t[:]  # fallback
        a = int(np.searchsorted(tt, ms_a * 1_000_000, "left"))
        b = int(np.searchsorted(tt, ms_b * 1_000_000, "left"))
        return a, b

    def close(self):
        self.f.close()


def _plain(v):
    if isinstance(v, (np.integer,)):
        return int(v)
    if isinstance(v, (np.floating,)):
        return float(v)
    if isinstance(v, (np.bool_,)):
        return bool(v)
    if isinstance(v, bytes):
        return v.decode("utf-8", "replace")
    return v


# ---------------------------------------------------------------- metrics

def scan(ev, bin_ms, W, H):
    """Single pass: per-bucket counts / positive counts + total spatial histogram."""
    n_bins = int(np.ceil((ev.t1 / 1e6 + 1) / bin_ms))
    counts = np.zeros(n_bins, dtype=np.int64)
    pos = np.zeros(n_bins, dtype=np.int64)
    dens = np.zeros((H, W), dtype=np.int64)

    for b in range(n_bins):
        a_i, b_i = ev.slice_idx(b * bin_ms, (b + 1) * bin_ms)
        if b_i <= a_i:
            continue
        xs = ev.x[a_i:b_i].astype(np.int64)
        ys = ev.y[a_i:b_i].astype(np.int64)
        ps = ev.p[a_i:b_i]
        counts[b] = b_i - a_i
        pos[b] = int(ps.sum())
        np.add.at(dens, (np.clip(ys, 0, H - 1), np.clip(xs, 0, W - 1)), 1)
        if (b + 1) % 200 == 0:
            print("    [%s] %d/%d buckets" % (ev.label, b + 1, n_bins), flush=True)
    return counts, pos, dens


def event_image(ev, t_center_s, window_ms, W, H):
    """Accumulate events in a window into an RGB image (red +, blue -)."""
    c_ms = int(round(t_center_s * 1000))
    a_ms = max(0, c_ms - window_ms // 2)
    b_ms = a_ms + window_ms
    a_i, b_i = ev.slice_idx(a_ms, b_ms)
    img = np.ones((H, W, 3), dtype=np.float32)
    if b_i <= a_i:
        return img, 0
    xs = np.clip(ev.x[a_i:b_i].astype(np.int64), 0, W - 1)
    ys = np.clip(ev.y[a_i:b_i].astype(np.int64), 0, H - 1)
    ps = ev.p[a_i:b_i]
    acc_p = np.zeros((H, W), dtype=np.int32)
    acc_n = np.zeros((H, W), dtype=np.int32)
    np.add.at(acc_p, (ys[ps > 0], xs[ps > 0]), 1)
    np.add.at(acc_n, (ys[ps == 0], xs[ps == 0]), 1)
    # Saturate at 1 event per pixel.
    sp = np.clip(acc_p, 0, 1).astype(np.float32)
    sn = np.clip(acc_n, 0, 1).astype(np.float32)
    img[..., 1] -= np.maximum(sp, sn) * 0.85      # both polarities reduce green
    img[..., 2] -= sp * 0.85                      # positive -> red
    img[..., 0] -= sn * 0.85                      # negative -> blue
    return np.clip(img, 0, 1), int(b_i - a_i)


def blockify(dens, block):
    H, W = dens.shape
    bh, bw = H // block, W // block
    return dens[:bh * block, :bw * block].reshape(bh, block, bw, block).sum(axis=(1, 3))


def corr(a, b):
    a = np.asarray(a, dtype=np.float64).ravel()
    b = np.asarray(b, dtype=np.float64).ravel()
    n = min(len(a), len(b))
    a, b = a[:n], b[:n]
    if a.std() == 0 or b.std() == 0:
        return float("nan")
    return float(np.corrcoef(a, b)[0, 1])


def corr_log(a, b):
    """Pearson r on log10(1 + x).

    Rate profiles span >10x; raw Pearson is dominated by a few peaks."""
    return corr(np.log10(1.0 + np.asarray(a, dtype=np.float64)),
                np.log10(1.0 + np.asarray(b, dtype=np.float64)))


def corr_rank(a, b):
    """Spearman rank correlation (scale-invariant)."""
    a = np.asarray(a, dtype=np.float64).ravel()
    b = np.asarray(b, dtype=np.float64).ravel()
    n = min(len(a), len(b))
    ra = np.argsort(np.argsort(a[:n])).astype(np.float64)
    rb = np.argsort(np.argsort(b[:n])).astype(np.float64)
    return corr(ra, rb)


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ref", required=True, help="reference h5 (TartanAir native events)")
    ap.add_argument("--ref-label", default="native")
    ap.add_argument("--arm", action="append", default=[],
                    help="arm as 'label:path.h5'; repeatable")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--bin-ms", type=int, default=100)
    ap.add_argument("--window-ms", type=int, default=20)
    ap.add_argument("--windows", type=int, default=4)
    ap.add_argument("--block", type=int, default=32)
    ap.add_argument("--width", type=int, default=640)
    ap.add_argument("--height", type=int, default=640)
    args = ap.parse_args()

    if not args.arm:
        sys.exit("Give at least one --arm.")
    os.makedirs(args.out_dir, exist_ok=True)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    W, H = args.width, args.height
    files = [EventFile(args.ref, args.ref_label)]
    for spec in args.arm:
        if ":" not in spec:
            sys.exit("--arm must be 'label:path.h5': " + spec)
        label, path = spec.split(":", 1)
        files.append(EventFile(path, label))

    print("=== scan ===")
    data = {}
    for ev in files:
        print("  %s  (%s events, %.3f s)" % (ev.label, "{:,}".format(ev.n), ev.duration_s))
        counts, pos, dens = scan(ev, args.bin_ms, W, H)
        data[ev.label] = {"counts": counts, "pos": pos, "dens": dens}

    ref = files[0]
    rc = data[ref.label]["counts"]
    rp = data[ref.label]["pos"]
    rd = data[ref.label]["dens"]
    rblk = blockify(rd, args.block)

    # ------------------------------------------------------------ metrics
    rows = []
    for ev in files:
        d = data[ev.label]
        c, p, dn = d["counts"], d["pos"], d["dens"]
        nb = min(len(c), len(rc))
        pos_frac = p.sum() / max(c.sum(), 1)
        row = {
            "label": ev.label,
            "path": ev.path,
            "attrs": ev.attrs,
            "num_events": int(c.sum()),
            "duration_s": ev.duration_s,
            "events_per_px_per_s": float(c.sum() / ev.duration_s / (W * H)) if ev.duration_s else 0.0,
            "positive_fraction": float(pos_frac),
        }
        if ev is not ref:
            row["count_rel_err"] = float((c.sum() - rc.sum()) / rc.sum())
            row["positive_fraction_diff"] = float(pos_frac - rp.sum() / max(rc.sum(), 1))
            row["rate_pearson_r"] = corr(c[:nb], rc[:nb])
            row["rate_log_r"] = corr_log(c[:nb], rc[:nb])
            row["rate_spearman_r"] = corr_rank(c[:nb], rc[:nb])
            denom = np.maximum(rc[:nb], 1)
            row["rate_rms_rel_err"] = float(np.sqrt(np.mean(((c[:nb] - rc[:nb]) / denom) ** 2)))
            blk = blockify(dn, args.block)
            row["spatial_block_r"] = corr(blk, rblk)
            row["spatial_block_log_r"] = corr_log(blk, rblk)
            row["spatial_pixel_r"] = corr(dn, rd)
            # Spatial shape: both maps normalized to unit sum (density removed).
            pa = blk / max(blk.sum(), 1)
            pr = rblk / max(rblk.sum(), 1)
            row["spatial_shape_l1"] = float(np.abs(pa - pr).sum() / 2.0)
            # polarity profile: mean abs. difference of per-bucket positive fraction
            with np.errstate(invalid="ignore", divide="ignore"):
                pf_a = np.where(c[:nb] > 0, p[:nb] / np.maximum(c[:nb], 1), np.nan)
                pf_r = np.where(rc[:nb] > 0, rp[:nb] / np.maximum(rc[:nb], 1), np.nan)
            m = ~(np.isnan(pf_a) | np.isnan(pf_r))
            row["polarity_profile_mad"] = float(np.mean(np.abs(pf_a[m] - pf_r[m]))) if m.any() else float("nan")
        rows.append(row)

    # ------------------------------------------------------------ table
    print("\n=== SUMMARY ===")
    hdr = "%-18s %14s %8s %7s %8s %7s %7s %7s %7s %7s %7s" % (
        "arm", "events", "ev/px/s", "pos.fr", "count", "r_rate", "r_rlog", "r_rank",
        "r_space", "sp.L1", "pol.MAD")
    print(hdr)
    print("-" * len(hdr))
    for r in rows:
        if "count_rel_err" in r:
            print("%-18s %14s %8.3f %7.4f %+7.1f%% %7.3f %7.3f %7.3f %7.3f %7.3f %7.4f" % (
                r["label"], "{:,}".format(r["num_events"]), r["events_per_px_per_s"],
                r["positive_fraction"], 100 * r["count_rel_err"],
                r["rate_pearson_r"], r["rate_log_r"], r["rate_spearman_r"],
                r["spatial_block_r"], r["spatial_shape_l1"], r["polarity_profile_mad"]))
        else:
            print("%-18s %14s %8.3f %7.4f %8s %7s %7s %7s %7s %7s %7s" % (
                r["label"], "{:,}".format(r["num_events"]), r["events_per_px_per_s"],
                r["positive_fraction"], "(ref)", "-", "-", "-", "-", "-", "-"))
    print("\n  r_rate = Pearson on raw counts (dominated by large peaks)")
    print("  r_rlog = Pearson on log10(1+count)  <- metric for profile tracking")
    print("  r_rank = Spearman rank correlation")
    print("  sp.L1  = spatial shape difference (sum-normalized, 0 = same, 1 = disjoint)")

    # ------------------------------------------------------------ figure 1: rate
    t = (np.arange(len(rc)) * args.bin_ms) / 1000.0
    fig, axes = plt.subplots(2, 1, figsize=(12, 7), sharex=True)
    for ev in files:
        c = data[ev.label]["counts"]
        rate = c / (args.bin_ms / 1000.0)
        style = dict(lw=2.0, color="k", zorder=5) if ev is ref else dict(lw=1.2)
        axes[0].plot(t[:len(c)], rate[:len(t)], label=ev.label, **style)
    axes[0].set_ylabel("event rate [events/s]")
    axes[0].set_yscale("log")
    axes[0].grid(alpha=.3)
    axes[0].legend(fontsize=8, ncol=len(files))
    axes[0].set_title("Event rate over time (%d ms buckets)" % args.bin_ms)

    for ev in files:
        c, p = data[ev.label]["counts"], data[ev.label]["pos"]
        with np.errstate(invalid="ignore"):
            pf = np.where(c > 0, p / np.maximum(c, 1), np.nan)
        style = dict(lw=2.0, color="k", zorder=5) if ev is ref else dict(lw=1.0, alpha=.8)
        axes[1].plot(t[:len(pf)], pf[:len(t)], label=ev.label, **style)
    axes[1].set_ylabel("positive event fraction")
    axes[1].set_xlabel("sequence time [s]")
    axes[1].set_ylim(0, 1)
    axes[1].grid(alpha=.3)
    fig.tight_layout()
    p1 = os.path.join(args.out_dir, "rate_and_polarity.png")
    fig.savefig(p1, dpi=130)
    plt.close(fig)

    # ------------------------------------------------------------ figure 2: spatial
    fig, axes = plt.subplots(1, len(files), figsize=(4.2 * len(files), 4.4))
    axes = np.atleast_1d(axes)
    vmax = max(np.percentile(blockify(data[f.label]["dens"], args.block), 99) for f in files)
    for ax, ev in zip(axes, files):
        blk = blockify(data[ev.label]["dens"], args.block)
        im = ax.imshow(blk, cmap="magma", vmin=0, vmax=vmax)
        ttl = ev.label if ev is ref else "%s  (r=%.3f)" % (
            ev.label, next(r["spatial_block_r"] for r in rows if r["label"] == ev.label))
        ax.set_title(ttl, fontsize=10)
        ax.set_xticks([]); ax.set_yticks([])
    fig.colorbar(im, ax=axes.tolist(), shrink=.8, label="events per block (%dpx)" % args.block)
    p2 = os.path.join(args.out_dir, "spatial_density.png")
    fig.savefig(p2, dpi=130, bbox_inches="tight")
    plt.close(fig)

    # ------------------------------------------------------------ figure 3: event images
    dur = ref.duration_s
    centers = np.linspace(0.08 * dur, 0.92 * dur, args.windows)
    fig, axes = plt.subplots(args.windows, len(files),
                             figsize=(3.1 * len(files), 3.2 * args.windows))
    axes = np.atleast_2d(axes)
    if axes.shape != (args.windows, len(files)):
        axes = axes.reshape(args.windows, len(files))
    for i, tc in enumerate(centers):
        for j, ev in enumerate(files):
            img, k = event_image(ev, tc, args.window_ms, W, H)
            ax = axes[i, j]
            ax.imshow(img)
            ax.set_xticks([]); ax.set_yticks([])
            if i == 0:
                ax.set_title(ev.label, fontsize=10)
            if j == 0:
                ax.set_ylabel("t = %.1f s" % tc, fontsize=9)
            ax.text(0.02, 0.97, "{:,}".format(k), transform=ax.transAxes,
                    fontsize=7, va="top", ha="left",
                    bbox=dict(fc="w", ec="none", alpha=.7, pad=1.5))
    fig.suptitle("Event images - %d ms accumulation (red +, blue -)" % args.window_ms,
                 fontsize=11)
    fig.tight_layout(rect=[0, 0, 1, 0.98])
    p3 = os.path.join(args.out_dir, "event_frames.png")
    fig.savefig(p3, dpi=130)
    plt.close(fig)

    # ------------------------------------------------------------ JSON
    out = {"ref": ref.path, "bin_ms": args.bin_ms, "window_ms": args.window_ms,
           "block": args.block, "arms": rows,
           "figures": [p1, p2, p3]}
    jp = os.path.join(args.out_dir, "compare_events.json")
    with open(jp, "w") as fh:
        json.dump(out, fh, indent=2)

    # Raw arrays saved so metrics can be recomputed without rescanning the h5 files.
    npz = os.path.join(args.out_dir, "compare_events_arrays.npz")
    np.savez_compressed(npz, labels=np.array([f.label for f in files]),
                        **{("counts__%s" % f.label): data[f.label]["counts"] for f in files},
                        **{("pos__%s" % f.label): data[f.label]["pos"] for f in files},
                        **{("blocks__%s" % f.label): blockify(data[f.label]["dens"], args.block)
                           for f in files})
    out["arrays"] = npz

    for ev in files:
        ev.close()

    print("\nWritten:")
    for p in (p1, p2, p3, jp):
        print("  " + p)


if __name__ == "__main__":
    main()
