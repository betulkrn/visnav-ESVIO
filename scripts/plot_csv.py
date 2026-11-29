#!/usr/bin/env python3
"""Clean ESVIO trajectory plot from the estimator's CSV/TXT exports.
Usage: python3 plot_csv.py <output_dir> [out.png]"""
import sys, csv, math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

outdir = sys.argv[1] if len(sys.argv) > 1 else "/runs"
out_png = sys.argv[2] if len(sys.argv) > 2 else outdir + "/trajectory_clean.png"

def load_csv(path):
    t, x, y, z = [], [], [], []
    with open(path) as f:
        r = csv.DictReader(f)
        for row in r:
            try:
                t.append(float(row["time"]) / 1e9)
                x.append(float(row["x"])); y.append(float(row["y"])); z.append(float(row["z"]))
            except (ValueError, KeyError):
                continue
    return t, x, y, z

def load_tum(path):
    t, x, y, z = [], [], [], []
    with open(path) as f:
        for line in f:
            p = line.split()
            if len(p) >= 4:
                t.append(float(p[0])); x.append(float(p[1])); y.append(float(p[2])); z.append(float(p[3]))
    return t, x, y, z

tn, xn, yn, zn = load_csv(outdir + "/esvio_result_no_loop.csv")
try:
    tl, xl, yl, zl = load_tum(outdir + "/esvio_result_loop.txt")
except FileNotFoundError:
    tl = xl = yl = zl = []

def path_len(x, y, z):
    return sum(math.sqrt((x[i]-x[i-1])**2 + (y[i]-y[i-1])**2 + (z[i]-z[i-1])**2) for i in range(1, len(x)))

L = path_len(xn, yn, zn)
dur = (tn[-1] - tn[0]) if len(tn) > 1 else 0
drift = math.sqrt((xn[-1]-xn[0])**2 + (yn[-1]-yn[0])**2 + (zn[-1]-zn[0])**2) if xn else 0
print("VIO poses: %d   duration: %.1fs   path length: %.1fm   start-end gap: %.2fm" % (len(xn), dur, L, drift))

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.5))
ax1.plot(xn, yn, "-", color="#1f77b4", lw=1.3, label="VIO (no loop)")
if xl:
    ax1.plot(xl, yl, "-", color="#2ca02c", lw=1.1, alpha=0.8, label="loop-closed")
ax1.plot(xn[0], yn[0], "go", ms=10, label="start")
ax1.plot(xn[-1], yn[-1], "ks", ms=9, label="end")
ax1.set_xlabel("x [m]"); ax1.set_ylabel("y [m]")
ax1.set_title("Top-down trajectory (XY)")
ax1.axis("equal"); ax1.grid(True, alpha=0.3); ax1.legend()

ax2.plot([tt - tn[0] for tt in tn], zn, "-", color="#1f77b4", lw=1.2, label="height z")
ax2.set_xlabel("time [s]"); ax2.set_ylabel("z [m]")
ax2.set_title("Height over time")
ax2.grid(True, alpha=0.3); ax2.legend()

seq = sys.argv[3] if len(sys.argv) > 3 else "MVSEC indoor_flying"
fig.suptitle("ESVIO on %s  |  %d poses, %.0fs, %.1f m flown" % (seq, len(xn), dur, L))
fig.tight_layout()
fig.savefig(out_png, dpi=130)
print("Saved:", out_png)
