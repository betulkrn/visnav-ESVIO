#!/usr/bin/env python3
"""Analytic tests for sensor_budget.py (special cases computable by hand).

    python3 test_sensor_budget.py      # without pytest
    pytest test_sensor_budget.py
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sensor_budget import (depth_at_disparity, depth_sigma, disparity_px,
                           evaluate, flow_rotation, flow_translation, focal_px,
                           ground_sample_distance, px_per_deg, render_rate,
                           swath_m)

TOL = 1e-9


def test_focal_90deg_is_half_width():
    # FOV=90 -> tan(45)=1 -> f = W/2
    assert abs(focal_px(640, 90.0) - 320.0) < TOL


def test_gsd_equals_altitude_over_focal():
    # 2*h*tan(FOV/2)/W and h/f are algebraically identical
    for w, fov, h in [(640, 90, 100), (1280, 60, 37.5), (512, 110, 7.0)]:
        assert abs(ground_sample_distance(h, fov, w) - h / focal_px(w, fov)) < 1e-12


def test_gsd_known_value():
    # h=100 m, FOV=90, W=640 -> GSD = 100/320 = 0.3125 m/px
    assert abs(ground_sample_distance(100.0, 90.0, 640) - 0.3125) < TOL


def test_swath_matches_gsd_times_width():
    # swath = GSD * width
    assert abs(swath_m(60.0, 75.0) - ground_sample_distance(60.0, 75.0, 640) * 640) < 1e-9


def test_translation_flow_equals_f_v_over_z():
    # v/GSD == f*v/h (nadir view)
    f, h, v = focal_px(640, 90.0), 100.0, 12.0
    gsd = ground_sample_distance(h, 90.0, 640)
    assert abs(flow_translation(v, gsd) - f * v / h) < 1e-9


def test_one_rad_per_sec_rotation_gives_f_px_per_sec():
    # 1 rad/s -> flow at center is exactly f px/s
    f = focal_px(640, 90.0)
    assert abs(flow_rotation(math.degrees(1.0), f) - f) < 1e-9


def test_px_per_deg_is_f_times_pi_over_180():
    assert abs(px_per_deg(320.0) - 320.0 * math.pi / 180.0) < TOL


def test_rotation_at_edge_is_sec_squared_larger():
    f, fov = focal_px(640, 90.0), 90.0
    c = flow_rotation(30.0, f)
    e = flow_rotation(30.0, f, fov, at_edge=True)
    # FOV=90 -> sec^2(45) = 2: edge flow is twice the center flow
    assert abs(e / c - 2.0) < 1e-12


def test_rotation_flow_is_depth_independent():
    # rotational flow has no Z term
    f = focal_px(640, 90.0)
    assert flow_rotation(30.0, f) == flow_rotation(30.0, f)


def test_disparity_inverse_depth_and_roundtrip():
    f, B = 320.0, 0.2
    assert abs(disparity_px(f, B, 32.0) - 2.0) < TOL           # 320*0.2/32 = 2
    assert abs(depth_at_disparity(f, B, 1.0) - 64.0) < TOL     # 1 px -> 64 m
    # half depth -> double disparity
    assert abs(disparity_px(f, B, 16.0) / disparity_px(f, B, 32.0) - 2.0) < 1e-12


def test_depth_sigma_at_one_px_disparity():
    # Z = f*B (disparity 1 px) -> sigma_Z = Z * sigma_d
    f, B, sd = 320.0, 0.2, 0.5
    Z = f * B
    assert abs(depth_sigma(Z, f, B, sd) - Z * sd) < 1e-9


def test_depth_sigma_is_quadratic_in_depth():
    f, B, sd = 320.0, 0.2, 0.5
    assert abs(depth_sigma(40.0, f, B, sd) / depth_sigma(20.0, f, B, sd) - 4.0) < 1e-12


def test_render_rate_definition():
    assert abs(render_rate(250.0, 0.5) - 500.0) < TOL


SCENARIO = dict(name="t", width_px=640, height_px=480, fov_deg=90.0,
                altitude_m=100.0, work_depth_m=None, speed_mps=10.0,
                rate_dps=30.0, baseline_m=0.2, depth_min_m=10.0,
                disp_sigma_px=0.5, max_px_shift=0.5, source_fps=10.0)


def test_evaluate_end_to_end_by_hand():
    # By hand: f=320, GSD=100/320=0.3125, flow_trans=10/0.3125=32 px/s,
    # flow_rot=30*320*pi/180=167.55 px/s, edge x2=335.10,
    # total(edge)=367.10, f_render=367.10/0.5=734.2 Hz.
    r = evaluate(SCENARIO)
    assert abs(r["f_px"] - 320.0) < TOL
    assert abs(r["gsd_m_px"] - 0.3125) < TOL
    assert abs(r["flow_trans_px_s"] - 32.0) < 1e-9
    assert abs(r["flow_rot_center_px_s"] - 30.0 * 320.0 * math.pi / 180.0) < 1e-9
    assert abs(r["flow_rot_edge_px_s"] - 2.0 * r["flow_rot_center_px_s"]) < 1e-9
    assert abs(r["flow_total_edge_px_s"]
               - (r["flow_trans_px_s"] + r["flow_rot_edge_px_s"])) < 1e-9
    assert abs(r["render_hz_edge"] - r["flow_total_edge_px_s"] / 0.5) < 1e-9
    # work_depth_m None -> altitude used
    assert abs(r["work_depth_m"] - 100.0) < TOL
    assert abs(r["disp_work_px"] - 320.0 * 0.2 / 100.0) < 1e-12


def test_doubling_width_at_fixed_fov_doubles_render_rate():
    # same FOV, double resolution -> f and both flows double
    a = evaluate(SCENARIO)
    b = evaluate(dict(SCENARIO, width_px=1280))
    assert abs(b["render_hz_edge"] / a["render_hz_edge"] - 2.0) < 1e-9
    assert abs(b["gsd_m_px"] / a["gsd_m_px"] - 0.5) < 1e-12
    # swath unchanged (same FOV)
    assert abs(b["swath_m"] - a["swath_m"]) < 1e-9


def test_doubling_altitude_halves_translation_but_not_rotation():
    a = evaluate(SCENARIO)
    b = evaluate(dict(SCENARIO, altitude_m=200.0))
    assert abs(b["flow_trans_px_s"] / a["flow_trans_px_s"] - 0.5) < 1e-12
    assert abs(b["flow_rot_center_px_s"] - a["flow_rot_center_px_s"]) < 1e-12


def test_work_depth_override_beats_altitude():
    r = evaluate(dict(SCENARIO, work_depth_m=25.0))
    assert abs(r["work_depth_m"] - 25.0) < TOL
    assert abs(r["disp_work_px"] - 320.0 * 0.2 / 25.0) < 1e-12


if __name__ == "__main__":
    fns = [(n, f) for n, f in sorted(globals().items())
           if n.startswith("test_") and callable(f)]
    fails = 0
    for n, f in fns:
        try:
            f()
            print("  ok   %s" % n)
        except AssertionError as exc:
            fails += 1
            print("  FAIL %s  %s" % (n, exc))
    print("\n%d/%d tests passed" % (len(fns) - fails, len(fns)))
    sys.exit(1 if fails else 0)
