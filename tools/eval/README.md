# evo evaluation environment

`experiments/campaigns/eval_run.sh` looks for `evo` on the **host** and stops if it is not found.

## Host, not container

evo is pure Python, needs no ROS, and works on TUM text files. The container is x86-emulated
Python 3.8, where current evo may hit numpy version conflicts; host arm64 Python is fast and
clean. The only ROS step (GT rosbag -> TUM) runs in the container via `experiments/campaigns/to_tum.py`.

## Setup

```bash
python3 -m venv tools/eval/.venv
tools/eval/.venv/bin/python -m pip install -U pip evo    # or -r tools/eval/requirements-eval.txt
tools/eval/.venv/bin/evo_ape --help | head -3
```

`.venv/` is gitignored; `eval_run.sh` adds it to `PATH`.

## Alignment

`eval_run.sh` produces both for every run:

| File | evo flag | Meaning |
|---|---|---|
| `ape_se3.zip` | `--align` | rigid Umeyama, **no scale correction**; the number to report |
| `ape_sim3.zip` | `--align --correct_scale` | Umeyama with scale; difference to SE3 = scale error |

RPE with two deltas (1 s and 10 m), `--pose_relation trans_part`.

## Relation to `scripts/ate.py`

`ate.py` is a quick in-project check that keeps the earlier metric definitions for comparability
with older numbers; its RPE definition is **not** evo's. Reported numbers come from **evo**;
`ate.py` output is a cross-check only.

## Pitfalls (`evo 1.37.1`)

1. No `--delta_unit s`: evo delta units are `{f, d, r, m}` (frames, degrees, radians, meters).
   "RPE 1 s" is passed in frames, computed from the `est.tum` sample rate (`round(1/dt)`,
   10 frames for gothic) and written to `evo.txt`; matches `k = 10` in `ate_numpy.py`.
2. Plot backend: evo defaults to `TkAgg`; without `_tkinter` it crashes during plotting, and
   since `--save_results` is written after plotting, `ape_se3.zip` is never created.
   Fix: `evo_settings.json` (`plot_backend: Agg`) passed with `-c` to every evo call
   (user-wide `~/.config/evo` left untouched).

## Validation

End-to-end on `EXP-0006-gothic-headless2`:

| Source | ATE RMSE | mean | max |
|---|---|---|---|
| evo `--align` (SE3) | 0.258 m | 0.180 | 0.986 |
| `scripts/ate.py` (SE3) | 0.26 m | 0.18 | 0.99 |
| earlier report | 0.255 m | 0.179 | 0.960 |

All three agree; evo results are comparable with the earlier numbers.
