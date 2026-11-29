#!/usr/bin/env python3
"""Acceptance tests for a JSBSim -> aerialsynth (external) trajectory CSV.

Usage:  python3 r1_kabul_testleri.py traj.csv [--bank-max 15] [--rate-max 10]
Expected CSV (aerialsynth (external) layout, trajectory.rs:7-13 + 246-259):
  t,lat,lon,h,qw,qx,qy,qz[,roll,pitch,yaw][,vn,ve,vd],f_x,f_y,f_z,w_x,w_y,w_z  (+ ignored extra cols)
  t [s]; lat/lon [deg, geodetic WGS84]; h [m, ellipsoid]; q = Hamilton, body(FRD)->NED, wxyz
  f [m/s^2] specific force, body FRD; w [rad/s] inertial angular rate, body FRD
Thresholds are estimates; revisit with real data.
"""
import argparse, sys
import numpy as np
import pandas as pd

A, FL = 6378137.0, 1 / 298.257223563
E2, OM = FL * (2 - FL), 7.292115e-5          # WGS84, Earth rate (as in aerialsynth (external) geodesy/frames.rs:895)


def lla2ecef(lat, lon, h):
    n = A / np.sqrt(1 - E2 * np.sin(lat) ** 2)
    return np.stack([(n + h) * np.cos(lat) * np.cos(lon), (n + h) * np.cos(lat) * np.sin(lon),
                     (n * (1 - E2) + h) * np.sin(lat)], -1)


def r_ecef_ned(lat, lon):                     # columns = N, E, D axes in ECEF
    sl, cl, so, co = np.sin(lat), np.cos(lat), np.sin(lon), np.cos(lon)
    z = np.zeros_like(lat)
    return np.stack([np.stack([-sl * co, -sl * so, cl], -1), np.stack([-so, co, z], -1),
                     np.stack([-cl * co, -cl * so, -sl], -1)], -1)


def q2r(q):                                   # Hamilton, active: v_ned = R v_body
    w, x, y, z = q.T
    return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], -1),
                     np.stack([2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], -1),
                     np.stack([2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)], -1)], -2)


def normal_gravity(lat, h):                   # Somigliana + height correction
    s2 = np.sin(lat) ** 2
    g0 = 9.7803253359 * (1 + 0.00193185265241 * s2) / np.sqrt(1 - E2 * s2)
    m = 0.00344978650684
    return g0 * (1 - 2 / A * (1 + FL + m - 2 * FL * s2) * h + 3 / A ** 2 * h * h)


def rot_log(R):                               # SO(3) log -> axis*angle
    c = np.clip((np.trace(R, axis1=-2, axis2=-1) - 1) / 2, -1, 1)
    th = np.arccos(c)
    v = np.stack([R[..., 2, 1] - R[..., 1, 2], R[..., 0, 2] - R[..., 2, 0], R[..., 1, 0] - R[..., 0, 1]], -1)
    k = np.where(th < 1e-9, 0.5, th / (2 * np.sin(np.maximum(th, 1e-12))))
    return v * k[..., None]


def movavg(x, n):
    k = np.ones(n) / n
    return np.stack([np.convolve(x[:, i], k, mode="valid") for i in range(x.shape[1])], -1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("--bank-max", type=float, default=15.0)
    ap.add_argument("--rate-max", type=float, default=10.0)
    a = ap.parse_args()
    df = pd.read_csv(a.csv, comment="#", skipinitialspace=True)
    df.columns = [c.strip().lower() for c in df.columns]
    res = []

    def rep(name, ok, msg):
        res.append(ok)
        print(f"[{'PASS' if ok else 'FAIL'}] {name}: {msg}")

    # T1 schema / units / time
    need = ["t", "lat", "lon", "h", "qw", "qx", "qy", "qz", "f_x", "f_y", "f_z", "w_x", "w_y", "w_z"]
    miss = [c for c in need if c not in df.columns]
    if miss:
        rep("T1 schema", False, f"missing columns {miss}  (without f_*/w_* aerialsynth (external) silently uses Truth::Numeric)")
        sys.exit(1)
    t = df.t.to_numpy(float)
    dt = np.diff(t)
    nan = int(df[need].isna().sum().sum())
    h = df.h.to_numpy(float)
    F = df[["f_x", "f_y", "f_z"]].to_numpy(float)
    W = df[["w_x", "w_y", "w_z"]].to_numpy(float)
    fn = np.median(np.linalg.norm(F, axis=1))
    ok = (dt.min() > 0) and nan == 0 and (dt.std() / dt.mean() < 1e-3) and 9000 < np.median(h) < 15000 and 9.5 < fn < 10.5
    rep("T1 schema/time/units", ok, f"N={len(t)}, dt={dt.mean()*1e3:.4f} ms (std/mean={dt.std()/dt.mean():.1e}), min dt>0: {dt.min()>0}, NaN={nan}, "
        f"h_med={np.median(h):.1f} m (40000 -> ft!), |f|_med={fn:.3f} m/s^2 (32 -> ft/s^2!)")

    # T2 quaternion
    q = df[["qw", "qx", "qy", "qz"]].to_numpy(float)
    qn = np.abs(np.linalg.norm(q, axis=1) - 1).max()
    q = q / np.linalg.norm(q, axis=1)[:, None]
    Rnb = q2r(q)
    roll = np.degrees(np.arctan2(Rnb[:, 2, 1], Rnb[:, 2, 2]))
    pitch = np.degrees(-np.arcsin(np.clip(Rnb[:, 2, 0], -1, 1)))
    yaw = np.degrees(np.arctan2(Rnb[:, 1, 0], Rnb[:, 0, 0]))
    msg, ok = f"max||q|-1|={qn:.1e} (aerialsynth (external) normalizes silently: trajectory.rs:123)", qn < 1e-6
    if {"roll", "pitch", "yaw"} <= set(df.columns):
        d = lambda x, y: np.abs((x - y + 180) % 360 - 180).max()
        de = max(d(roll, df.roll), d(pitch, df.pitch), d(yaw, df.yaw))
        msg += f", q<->Euler max diff={de:.4f} deg (large -> q conjugated, check JSBSim local->body direction)"
        ok = ok and de < 0.05
    rep("T2 quaternion", ok, msg)

    # T3 velocity = derivative of position
    lat, lon = np.radians(df.lat.to_numpy(float)), np.radians(df.lon.to_numpy(float))
    P = lla2ecef(lat, lon, h)
    Ren = r_ecef_ned(lat, lon)
    if {"vn", "ve", "vd"} <= set(df.columns):
        ve_ = (P[2:] - P[:-2]) / (t[2:] - t[:-2])[:, None]
        vned = np.einsum("nji,nj->ni", Ren[1:-1], ve_)
        dv = vned - df[["vn", "ve", "vd"]].to_numpy(float)[1:-1]
        r = np.sqrt((dv ** 2).mean(0))
        rep("T3 vel=d(pos)/dt", r.max() < 0.05, f"RMS diff NED = {np.round(r, 4)} m/s")
    else:
        rep("T3 vel=d(pos)/dt", False, "vn,ve,vd missing - request velocity columns (unused by aerialsynth (external), needed here)")

    # T4 IMU truth <-> pose consistency (ECEF derivatives; same physics as aerialsynth (external) imu.rs:124-146)
    k = max(1, int(round(0.02 / dt.mean())))          # 20 ms step: suppresses rounding noise
    i = np.arange(k, len(t) - k)
    hh = (t[i + k] - t[i - k]) / 2
    acc = (P[i + k] - 2 * P[i] + P[i - k]) / hh[:, None] ** 2
    vel = (P[i + k] - P[i - k]) / (2 * hh)[:, None]
    om = np.array([0, 0, OM])
    g_e = np.einsum("nij,j->ni", Ren[i], np.array([0, 0, 1.0])) * normal_gravity(lat[i], h[i])[:, None]
    f_e = acc + 2 * np.cross(om, vel) - g_e
    Reb = np.einsum("nij,njk->nik", Ren, Rnb)
    f_num = np.einsum("nji,nj->ni", Reb[i], f_e)
    dR = np.einsum("nji,njk->nik", Reb[i - k], Reb[i + k])
    w_num = rot_log(dR) / (2 * hh)[:, None] + np.einsum("nji,j->ni", Reb[i], om)
    m = max(1, int(round(1.0 / dt.mean())))           # 1 s moving average: DC/low-frequency comparison
    ef = np.sqrt(((movavg(F[i], m) - movavg(f_num, m)) ** 2).mean(0))
    ew = np.sqrt(((movavg(W[i], m) - movavg(w_num, m)) ** 2).mean(0))
    rep("T4 IMU<->pose", ef.max() < 0.02 and ew.max() < 1e-5,
        f"RMS f diff={np.round(ef, 4)} m/s^2, RMS w diff={np.array2string(ew, precision=2)} rad/s "
        f"(w diff ~7e-5 -> Earth rate missing; f direction error -> q/frame)")
    W_rel = W - np.einsum("nji,j->ni", Reb, om)
    calm = np.linalg.norm(W_rel, axis=1) < 1e-4
    if calm.any():
        print(f"       info: calm cruise |w|_med={np.median(np.linalg.norm(W[calm],axis=1)):.3e} rad/s "
              f"(~1.1e-4 expected [39.9N, east, 194 m/s]; ~0 -> w referenced to local/ECEF)")

    # T5 flight envelope
    rmax = np.degrees(np.abs(W_rel)).max(0)
    nz = -F[:, 2] / normal_gravity(lat, h)
    fy = np.percentile(np.abs(F[:, 1]), 99)
    ok = np.abs(roll).max() <= a.bank_max + 0.5 and rmax.max() <= a.rate_max + 0.5
    rep("T5 envelope", ok, f"max|roll|={np.abs(roll).max():.2f} deg, max body rate (wrt ECEF) p,q,r={np.round(rmax, 2)} deg/s, "
        f"n_z=[{nz.min():.3f},{nz.max():.3f}] g, |f_y| p99={fy:.3f} m/s^2 (~0 in coordinated turn)")
    print(f"\nRESULT: {sum(res)}/{len(res)} passed")
    sys.exit(0 if all(res) else 1)


if __name__ == "__main__":
    main()
