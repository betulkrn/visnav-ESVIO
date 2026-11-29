#!/usr/bin/env python3
"""Scan evaluated runs under RUNS_ROOT and generate results/results.md (generated file, do not edit).

    python3 scripts/results_table.py            # $RUNS_ROOT -> results/results.md
    python3 scripts/results_table.py --runs-root /other/path --out /other/results.md

Numbers are read from stats.json in evo's --save_results zips; path lengths from eval/*.tum.
Only the runs listed in results/reported-runs.txt (one run folder per line) are tabulated when that
file exists; pass --all to tabulate every evaluated run under RUNS_ROOT.
"""
import argparse
import json
import math
import os
import zipfile

MANIFEST_DEFAULT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "config", "runs.yaml")
REPORTED_DEFAULT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "reported-runs.txt")


def stats_from_zip(path):
    """stats.json from an evo --save_results zip."""
    if not os.path.exists(path):
        return None
    try:
        with zipfile.ZipFile(path) as z:
            name = next((n for n in z.namelist() if n.endswith("stats.json")), None)
            if name is None:
                return None
            return json.loads(z.read(name).decode())
    except (zipfile.BadZipFile, ValueError, KeyError):
        return None


def tum_path_length(path):
    """Path length [m] and pose count of a TUM file."""
    if not os.path.exists(path):
        return None, 0
    pts = []
    with open(path) as f:
        for line in f:
            c = line.split()
            if len(c) >= 4:
                pts.append((float(c[1]), float(c[2]), float(c[3])))
    if len(pts) < 2:
        return None, len(pts)
    L = sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))
    return L, len(pts)


def find_runs(root):
    """All run dirs containing eval/ (including one sublevel, r1/r2/...)."""
    out = []
    for name in sorted(os.listdir(root)):
        d = os.path.join(root, name)
        if not os.path.isdir(d) or name.startswith("_"):
            continue
        if os.path.isdir(os.path.join(d, "eval")):
            out.append(name)
        else:
            for sub in sorted(os.listdir(d)):
                if os.path.isdir(os.path.join(d, sub, "eval")):
                    out.append(os.path.join(name, sub))
    return out


def fmt(v, spec="%.3f"):
    return spec % v if isinstance(v, (int, float)) else "—"


def ct_label(ct, dataset):
    """Event contrast threshold column; non-synthesized arms show the event source.

    MVSEC: real DAVIS346 events. TartanAir V2: dataset's own ESIM events, threshold unpublished.
    """
    if ct is not None:
        return "%.4g" % float(ct)
    if dataset == "mvsec":
        return "real"
    if dataset == "tartanair":
        return "native"
    return "—"


def collect(root, exp):
    d = os.path.join(root, exp)
    ev = os.path.join(d, "eval")
    r = {"exp": exp}
    r["se3"] = stats_from_zip(os.path.join(ev, "ape_se3.zip"))
    r["sim3"] = stats_from_zip(os.path.join(ev, "ape_sim3.zip"))
    r["rpe1s"] = stats_from_zip(os.path.join(ev, "rpe_1s.zip"))
    r["rpe10m"] = stats_from_zip(os.path.join(ev, "rpe_10m.zip"))
    r["gt_len"], r["gt_n"] = tum_path_length(os.path.join(ev, "gt.tum"))
    r["est_len"], r["est_n"] = tum_path_length(os.path.join(ev, "est.tum"))
    meta = os.path.join(d, "meta.json")
    if os.path.exists(meta):
        try:
            m = json.load(open(meta))
            r["commit"] = (m.get("code", {}).get("git_hash") or "")[:7]
            r["dirty"] = m.get("code", {}).get("git_dirty")
            r["rate"] = m.get("params", {}).get("playback_rate")
        except ValueError:
            pass
    # commit.txt (written on the host by rerun.sh at the START of the campaign) is the
    # authoritative commit: meta.json git_hash was read inside the container and can
    # be null or name a later commit made during the run (results-notes A2c).
    # DIRTY flag: meta.json git_dirty covers the whole repo (also docs/, tools/);
    # commit.txt dirty_run (rerun.sh) covers only scripts/launch/config/src/docker -- use that.
    ctxt = os.path.join(d, "commit.txt")
    if os.path.exists(ctxt):
        for line in open(ctxt, encoding="utf-8"):
            if line.startswith("dirty_run:"):
                r["dirty"] = line.split(":", 1)[1].split("#")[0].strip() == "yes"
            elif line.startswith("commit:"):
                r["commit"] = line.split(":", 1)[1].strip()[:7]

    ent = os.path.join(d, "manifest-entry.yaml")
    if os.path.exists(ent):
        try:
            import yaml
            e = yaml.safe_load(open(ent))
            r["key"] = e.get("key")
            r["previous_ate"] = e.get("previous_ate")
            r["events_ct"] = e.get("events_ct")
            r["dataset"] = e.get("dataset")
            r["runner"] = e.get("runner", "headless")
            # run_esvio_rviz.sh writes no meta.json; take rate from the manifest
            r.setdefault("rate", e.get("rate"))
            if r.get("rate") is None:
                r["rate"] = e.get("rate")
        except Exception:                      # noqa: BLE001 - print the row even if the manifest is unreadable
            pass
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs-root", default=os.environ.get("RUNS_ROOT"))
    ap.add_argument("--manifest", default=os.path.normpath(MANIFEST_DEFAULT))
    ap.add_argument("--reported", default=os.path.normpath(REPORTED_DEFAULT),
                    help="list of run folders to tabulate (default results/reported-runs.txt)")
    ap.add_argument("--all", action="store_true", help="tabulate every evaluated run, ignore --reported")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "results.md"))
    a = ap.parse_args()
    if not a.runs_root:
        ap.error("set RUNS_ROOT or pass --runs-root")

    done = find_runs(a.runs_root)
    if not a.all and os.path.exists(a.reported):
        keep = [l.strip() for l in open(a.reported) if l.strip() and not l.startswith("#")]
        missing = [k for k in keep if k not in done]
        if missing:
            print("WARNING: listed in %s but not evaluated under %s: %s" % (a.reported, a.runs_root, ", ".join(missing)))
        done = [d for d in done if d in keep]
    rows = [collect(a.runs_root, e) for e in done]

    planned = []
    ct_by_key = {}
    try:
        import yaml
        man = yaml.safe_load(open(a.manifest))
        for r in man["runs"]:
            planned.append((r["key"], r["group"], r.get("repeats", 1),
                            r.get("events_ct"), r.get("previous_ate") or "—"))
            if r.get("events_ct") is not None:
                ct_by_key[r["key"]] = r["events_ct"]
    except Exception as e:                      # noqa: BLE001
        print("cannot read manifest (%s): %s" % (a.manifest, e))

    # events_ct was added to the manifest later; older runs' manifest-entry.yaml lacks it,
    # so fill it in by key.
    for r in rows:
        if r.get("events_ct") is None and r.get("key") in ct_by_key:
            r["events_ct"] = ct_by_key[r["key"]]

    L = []
    L.append("# Rerun results")
    L.append("")
    L.append("> **GENERATED FILE** -- do not edit by hand.")
    L.append("> Regenerate with: `python3 scripts/results_table.py`")
    L.append(">")
    L.append("> Numbers are read from `stats.json` in evo's `--save_results` zips.")
    L.append("> Alignment: **SE3** = rigid Umeyama (no scale correction, primary number);")
    L.append("> **Sim3** = Umeyama with scale. The difference between them is the scale error.")
    L.append("> RPE: `--pose_relation trans_part`, delta 1 s and delta 10 m.")
    L.append("> Run format and conversion: [docs/tartanair-event-format.md](../docs/tartanair-event-format.md)")
    L.append("")
    L.append("## Results")
    L.append("")
    if rows:
        L.append("| Run | mode | commit | rate | event C | ATE SE3 RMSE [m] | %path | ATE Sim3 RMSE [m] | RPE 1 s RMSE [m] | RPE 10 m RMSE [m] | path ratio | poses |")
        L.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
        for r in rows:
            se3 = r["se3"] or {}
            sim3 = r["sim3"] or {}
            pct = (100 * se3["rmse"] / r["gt_len"]) if (se3.get("rmse") and r.get("gt_len")) else None
            ratio = (r["est_len"] / r["gt_len"]) if (r.get("est_len") and r.get("gt_len")) else None
            L.append("| `%s` | %s | %s%s | %s | %s | %s | %s | %s | %s | %s | %s | %d |" % (
                r["exp"], r.get("runner", "headless"),
                r.get("commit", "—"), " **DIRTY**" if r.get("dirty") else "",
                fmt(r.get("rate"), "%.2f"), ct_label(r.get("events_ct"), r.get("dataset")),
                fmt(se3.get("rmse")), fmt(pct, "%.2f %%"),
                fmt(sim3.get("rmse")), fmt((r["rpe1s"] or {}).get("rmse")),
                fmt((r["rpe10m"] or {}).get("rmse")), fmt(ratio), r.get("est_n", 0)))
    else:
        L.append("_No runs evaluated with evo yet._")
    L.append("")
    L.append("## Comparison with previous results")
    L.append("")
    L.append("| Run (manifest) | Group | Repeats | event C | Status | Previous result and source |")
    L.append("|---|---|---|---|---|---|")
    done_keys = {r.get("key") for r in rows if r.get("key")}
    ds_by_key = {r.get("key"): r.get("dataset") for r in rows if r.get("key")}
    for key, group, rep, ct, prev in planned:
        state = "**done**" if key in done_keys else "not run"
        L.append("| `%s` | %s | %d | %s | %s | %s |"
                 % (key, group, rep, ct_label(ct, ds_by_key.get(key, group)), state, prev))
    L.append("")
    # Hand-written notes are appended verbatim, so regeneration keeps them.
    notes = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "results-notes.md")
    if os.path.exists(notes):
        L.append("")
        L.append(open(notes, encoding="utf-8").read().rstrip("\n"))
        L.append("")
        L.append("_(Notes section comes from `results/results-notes.md`; edit it there.)_")

    out = os.path.normpath(a.out)
    open(out, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("%s written -- %d evaluated runs, %d manifest entries" % (out, len(rows), len(planned)))


if __name__ == "__main__":
    main()
