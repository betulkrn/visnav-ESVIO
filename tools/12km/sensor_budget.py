#!/usr/bin/env python3
"""Sensor/motion budget for a dataset to be rendered (altitude, FOV, resolution, speed,
turn rate, stereo baseline), computed before rendering.

Assumptions: nadir camera, flat ground, work depth = altitude; velocity perpendicular to the
optical axis (worst case); rotational flow is depth-independent, translational flow ~ 1/Z;
both flows add up (worst case).

  f           = W / (2*tan(FOV/2))              [px]
  GSD         = 2*h*tan(FOV/2) / W = h / f      [m/px]
  flow_trans  = v / GSD = f*v/h                 [px/s]
  flow_rot    = omega * f*pi/180                [px/s]
  disparity   = f*B / Z                         [px]
  sigma_Z     = Z^2 * sigma_d / (f*B)           [m]
  f_render    = flow_total / max_px_shift       [Hz]

Usage:
    python3 sensor_budget.py [--config path.yaml] [--csv out.csv]
    python3 sensor_budget.py --only "<scenario-name>"   # single scenario
    python3 sensor_budget.py --no-sweeps
"""
import argparse
import csv
import math
import os
import sys

# --- Geometry (pure functions, no config / printing; unit-tested) ----------


def focal_px(width_px, fov_deg):
    """Pinhole focal length [px] from horizontal FOV and width."""
    return width_px / (2.0 * math.tan(math.radians(fov_deg) / 2.0))


def ground_sample_distance(altitude_m, fov_deg, width_px):
    """GSD [m/px]: 2*h*tan(FOV/2)/W (= h/f)."""
    return 2.0 * altitude_m * math.tan(math.radians(fov_deg) / 2.0) / width_px


def swath_m(altitude_m, fov_deg):
    """Ground footprint width [m]."""
    return 2.0 * altitude_m * math.tan(math.radians(fov_deg) / 2.0)


def flow_translation(speed_mps, gsd_m_px):
    """Translational optical flow [px/s]; inversely proportional to depth."""
    return speed_mps / gsd_m_px


def px_per_deg(f_px):
    """Pixels per degree of rotation at the image center."""
    return f_px * math.pi / 180.0


def flow_rotation(rate_dps, f_px, fov_deg=None, at_edge=False):
    """Rotational optical flow [px/s], depth-independent.

    f*omega at the center; at the horizontal edge (x=W/2) scaled by sec^2(FOV/2).
    """
    flow = rate_dps * px_per_deg(f_px)
    if at_edge:
        if fov_deg is None:
            raise ValueError("fov_deg required for at_edge")
        flow /= math.cos(math.radians(fov_deg) / 2.0) ** 2
    return flow


def disparity_px(f_px, baseline_m, depth_m):
    """Stereo disparity [px]."""
    return f_px * baseline_m / depth_m


def depth_at_disparity(f_px, baseline_m, disparity):
    """Depth [m] at a given disparity; 1 px -> range limit."""
    return f_px * baseline_m / disparity


def depth_sigma(depth_m, f_px, baseline_m, disp_sigma_px):
    """Depth uncertainty [m]: Z^2 * sigma_d / (f*B); quadratic in Z."""
    return depth_m ** 2 * disp_sigma_px / (f_px * baseline_m)


def render_rate(total_flow_px_s, max_px_shift):
    """Render rate [Hz] keeping inter-frame shift below max_px_shift."""
    return total_flow_px_s / max_px_shift


# --- Scenario evaluation ---------------------------------------------------

DEFAULT_CONFIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "scenarios-12km.yaml")


def evaluate(s):
    """Derived quantities for one scenario dict."""
    f = focal_px(s["width_px"], s["fov_deg"])
    gsd = ground_sample_distance(s["altitude_m"], s["fov_deg"], s["width_px"])

    # no work depth given: nadir assumption, ground at altitude
    Z = s.get("work_depth_m") or s["altitude_m"]

    tr = flow_translation(s["speed_mps"], gsd)
    ro_c = flow_rotation(s["rate_dps"], f)
    ro_e = flow_rotation(s["rate_dps"], f, s["fov_deg"], at_edge=True)

    total_c = tr + ro_c
    total_e = tr + ro_e

    B = s["baseline_m"]
    d_work = disparity_px(f, B, Z)
    d_near = disparity_px(f, B, s["depth_min_m"])
    z_1px = depth_at_disparity(f, B, 1.0)
    sz = depth_sigma(Z, f, B, s["disp_sigma_px"])

    return {
        "name": s["name"],
        "f_px": f,
        "gsd_m_px": gsd,
        "gsd_cm_px": gsd * 100.0,
        "swath_m": swath_m(s["altitude_m"], s["fov_deg"]),
        "work_depth_m": Z,
        "px_per_deg": px_per_deg(f),
        "flow_trans_px_s": tr,
        "flow_rot_center_px_s": ro_c,
        "flow_rot_edge_px_s": ro_e,
        "flow_total_center_px_s": total_c,
        "flow_total_edge_px_s": total_e,
        "rot_share": ro_c / total_c if total_c else float("nan"),
        "disp_work_px": d_work,
        "disp_near_px": d_near,
        "depth_1px_m": z_1px,
        "sigma_Z_m": sz,
        "sigma_Z_pct": 100.0 * sz / Z,
        "render_hz_center": render_rate(total_c, s["max_px_shift"]),
        "render_hz_edge": render_rate(total_e, s["max_px_shift"]),
        "shift_at_source_px": total_e / s["source_fps"] if s.get("source_fps") else float("nan"),
    }


def stereo_verdict(r, s):
    """One-line verdict on stereo usefulness."""
    if r["disp_work_px"] < 1.0:
        return "NO - disparity < 1 px at work depth, stereo equivalent to mono"
    if r["disp_work_px"] < 2.0:
        return "WEAK - disparity 1-2 px, scale observable but noisy"
    if r["sigma_Z_pct"] > 20.0:
        return "MARGINAL - disparity present but sigma_Z > 20%"
    return "YES - disparity >= 2 px and sigma_Z <= 20%"


def print_scenario(s, r):
    print("=" * 74)
    print("SCENARIO: %s" % r["name"])
    print("=" * 74)
    print("  input   : %d x %d px, FOV %.1f deg, h %.0f m, v %.1f m/s, "
          "omega %.1f deg/s, B %.0f cm"
          % (s["width_px"], s["height_px"], s["fov_deg"], s["altitude_m"],
             s["speed_mps"], s["rate_dps"], s["baseline_m"] * 100))
    print()
    print("  -- geometry --")
    print("    f (focal)                   %8.1f px" % r["f_px"])
    print("    GSD                         %8.2f cm/px   (%.4f m/px)"
          % (r["gsd_cm_px"], r["gsd_m_px"]))
    print("    swath                       %8.1f m" % r["swath_m"])
    print("    scale                       %8.1f px/deg" % r["px_per_deg"])
    print()
    print("  -- optical flow [px/s] --")
    print("    transl.  (v/GSD)            %8.1f" % r["flow_trans_px_s"])
    print("    rotation (center)           %8.1f" % r["flow_rot_center_px_s"])
    print("    rotation (edge, sec^2)      %8.1f" % r["flow_rot_edge_px_s"])
    print("    TOTAL    (center / edge)    %8.1f / %.1f"
          % (r["flow_total_center_px_s"], r["flow_total_edge_px_s"]))
    print("    rotation share              %8.0f %%" % (100 * r["rot_share"]))
    print()
    print("  -- stereo (Z = %.0f m) --" % r["work_depth_m"])
    print("    disparity @ work depth      %8.2f px" % r["disp_work_px"])
    print("    disparity @ nearest %.0f m     %8.2f px" % (s["depth_min_m"], r["disp_near_px"]))
    print("    depth at 1 px disparity     %8.1f m   (range limit)" % r["depth_1px_m"])
    print("    sigma_Z (sigma_d=%.1f px)    %8.2f m   (%.1f%%)"
          % (s["disp_sigma_px"], r["sigma_Z_m"], r["sigma_Z_pct"]))
    print("    -> %s" % stereo_verdict(r, s))
    print()
    print("  -- render rate (inter-frame <= %.2f px) --" % s["max_px_shift"])
    print("    from center flow            %8.1f Hz" % r["render_hz_center"])
    print("    from edge flow (binding)    %8.1f Hz" % r["render_hz_edge"])
    if s.get("source_fps"):
        print("    shift at %.0f Hz source      %8.2f px  -> %.0fx upsampling"
              % (s["source_fps"], r["shift_at_source_px"],
                 math.ceil(r["render_hz_edge"] / s["source_fps"])))
    print()


SWEEP_COLS = [
    ("GSD cm/px", "gsd_cm_px", "%.2f"),
    ("flow_trans", "flow_trans_px_s", "%.1f"),
    ("flow_rot", "flow_rot_center_px_s", "%.1f"),
    ("total(edge)", "flow_total_edge_px_s", "%.1f"),
    ("disp px", "disp_work_px", "%.2f"),
    ("sigmaZ %", "sigma_Z_pct", "%.1f"),
    ("render Hz", "render_hz_edge", "%.1f"),
]

COL_W = 15   # fixed column width; keeps header and numbers aligned


def print_sweep(sw, base, results):
    print("=" * 74)
    print("SWEEP: %s  (%s varied, rest from scenario '%s')"
          % (sw["name"], sw["param"], base["name"]))
    print("=" * 74)
    header = "  %-12s" % sw["param"] + "".join(
        "%*s" % (COL_W, h) for h, _, _ in SWEEP_COLS)
    print(header)
    print("  " + "-" * (len(header) - 2))
    for val, r in results:
        row = "  %-12s" % ("%g" % val)
        for _, key, fmt in SWEEP_COLS:
            row += "%*s" % (COL_W, fmt % r[key])
        print(row)
    print()


def load_config(path):
    import yaml
    with open(path) as fh:
        cfg = yaml.safe_load(fh)
    defaults = cfg.get("defaults", {})
    scenarios = []
    for entry in cfg.get("scenarios", []):
        s = dict(defaults)
        s.update(entry)
        scenarios.append(s)
    return cfg, scenarios


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default=DEFAULT_CONFIG, help="scenario yaml")
    ap.add_argument("--only", default="", help="only the scenario with this name")
    ap.add_argument("--no-sweeps", action="store_true", help="skip sweep tables")
    ap.add_argument("--csv", default="", help="write all scenarios to this csv")
    args = ap.parse_args()

    if not os.path.exists(args.config):
        sys.exit("config not found: " + args.config)
    cfg, scenarios = load_config(args.config)

    if args.only:
        scenarios = [s for s in scenarios if s["name"] == args.only]
        if not scenarios:
            sys.exit("scenario not found: " + args.only)

    print()
    print("config: %s" % args.config)
    print("assumptions: nadir view, flat ground, velocity perpendicular to optical axis, "
          "flows summed (worst case)")
    print()

    rows = []
    for s in scenarios:
        r = evaluate(s)
        rows.append(r)
        print_scenario(s, r)

    by_name = {s["name"]: s for s in scenarios}
    if not args.no_sweeps:
        for sw in cfg.get("sweeps", []):
            base = by_name.get(sw.get("base"))
            if base is None:
                print("  (sweep '%s' skipped: base scenario '%s' missing)"
                      % (sw["name"], sw.get("base")))
                continue
            res = []
            for val in sw["values"]:
                s = dict(base)
                s[sw["param"]] = val
                res.append((val, evaluate(s)))
            print_sweep(sw, base, res)

    if args.csv:
        with open(args.csv, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
        print("csv: %s" % args.csv)


if __name__ == "__main__":
    main()
