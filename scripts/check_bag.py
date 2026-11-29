#!/usr/bin/env python3
"""Check a bag's topics against ESVIO configs (run before launching ESVIO).

Usage:
  python3 check_bag.py <bag> [config_name]
Examples:
  python3 check_bag.py /data/30-external/mvsec/indoor_flying3_data.bag esvio_mvsec_flying
  python3 check_bag.py /data/20-processed/tartanair/new.bag   # tries all configs, suggests best
"""
import sys, os, re, glob
import rosbag

# Config roots: upstream ESVIO (in image) and repo configs (/ws/config)
CFG_ROOTS = ["/catkin_ws_dvs/src/ESVIO/config", "/ws/config"]
KEYS = ["imu_topic", "event_left_topic", "event_right_topic",
        "image_left_topic", "image_right_topic"]

def read_cfg(name):
    """Read topic names and resolution from esvio.yaml / esio.yaml in a config dir."""
    d = next((os.path.join(r, name) for r in CFG_ROOTS
              if os.path.isdir(os.path.join(r, name))), os.path.join(CFG_ROOTS[0], name))
    cand = [os.path.join(d, "esvio.yaml"), os.path.join(d, "esio.yaml")]
    path = next((c for c in cand if os.path.exists(c)), None)
    if path is None:
        f = sorted(glob.glob(os.path.join(d, "*.yaml")))
        if not f: return None
        path = f[0]
    out = {"_file": path}
    with open(path) as fh:
        for line in fh:
            m = re.match(r'\s*(\w+)\s*:\s*"?([^"#\n]+)"?', line)
            if m and m.group(1) in KEYS + ["image_width","image_height","event_width","event_height"]:
                out[m.group(1)] = m.group(2).strip()
    return out

def bag_info(bag_path):
    b = rosbag.Bag(bag_path)
    info = b.get_type_and_topic_info().topics
    dur = b.get_end_time() - b.get_start_time()
    b.close()
    return info, dur

def score(cfg, topics):
    need = [cfg[k] for k in KEYS if k in cfg]
    have = [t for t in need if t in topics]
    return len(have), need, have

def main():
    bag_path = sys.argv[1]
    want = sys.argv[2] if len(sys.argv) > 2 else None

    if not os.path.exists(bag_path):
        print("ERROR: bag not found:", bag_path); sys.exit(1)

    try:
        topics, dur = bag_info(bag_path)
    except Exception as e:
        print("ERROR: cannot read bag (incomplete download?):", e); sys.exit(1)

    print("=" * 62)
    print("BAG:", os.path.basename(bag_path))
    print("  duration: %.1f s   topics: %d" % (dur, len(topics)))
    print("  size: %.2f GB" % (os.path.getsize(bag_path) / 1e9))
    print("-" * 62)
    print("TOPICS IN BAG:")
    for t, i in sorted(topics.items()):
        print("   %-34s %-26s %d msg" % (t, i.msg_type, i.message_count))

    names = [want] if want else sorted(
        d for r in CFG_ROOTS if os.path.isdir(r)
        for d in os.listdir(r) if os.path.isdir(os.path.join(r, d)))

    print("-" * 62)
    results = []
    for n in names:
        cfg = read_cfg(n)
        if not cfg: continue
        k, need, have = score(cfg, topics)
        results.append((k, len(need), n, cfg, need, have))
    results.sort(reverse=True)

    if want:
        k, tot, n, cfg, need, have = results[0]
        print("SELECTED CONFIG: %s   (%d/%d topics matched)" % (n, k, tot))
        for t in need:
            print("   %s %s" % ("OK  " if t in have else "MISSING", t))
        iw, ih = cfg.get("image_width"), cfg.get("image_height")
        ew, eh = cfg.get("event_width"), cfg.get("event_height")
        print("   config resolution: image %sx%s, events %sx%s" % (iw, ih, ew, eh))
        print("-" * 62)
        if k == tot:
            print("RESULT: FULL MATCH. This config can be used as is.")
        elif k == 0:
            print("RESULT: NO MATCH. Pick another config or")
            print("        remap topic names with rosbag play.")
        else:
            print("RESULT: PARTIAL MATCH. Missing topics need a remap;")
            print("        with events+IMU only, try the esio_* (event-only) configs.")
    else:
        print("BEST MATCHING CONFIGS:")
        for k, tot, n, cfg, need, have in results[:5]:
            mark = "  <-- full match" if k == tot and tot > 0 else ""
            print("   %-28s %d/%d%s" % (n, k, tot, mark))
        print("-" * 62)
        best = results[0]
        if best[0] == best[1] and best[1] > 0:
            print("SUGGESTION: config/%s  ->  stock launch: %s.launch" % (best[2], best[2]))
            print("            (stock launch starts rviz + gnome-terminal;")
            print("             remove them in a local copy for headless runs)")
        else:
            print("SUGGESTION: no fully matching config; topic names need a remap.")
    print("=" * 62)

main()
