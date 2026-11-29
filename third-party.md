# Third-party components

No third-party source code is vendored in this package. Everything below is fetched at a fixed
version when `docker/Dockerfile` is built, and is contained in `esvio-wp1-image.tar.gz`.
The package code runs as a derivative of ESVIO, hence `LICENSE` is GPL-3.0.

| Component                                   | Version                                    | License                         | Where                                                                                          |
| ------------------------------------------- | ------------------------------------------ | ------------------------------- | ---------------------------------------------------------------------------------------------- |
| ESVIO (`arclab-hku/ESVIO`)                  | `b9e5aee7db647b70cee6f1128e2f49f47107ca84` | GPL-3.0                         | `/catkin_ws_dvs/src/ESVIO`                                                                     |
| Ceres Solver                                | 1.14.0 (zip in the ESVIO repo)             | BSD-3-Clause                    | `/usr/local`                                                                                   |
| `rpg_dvs_ros/dvs_msgs`                      | vendored in ESVIO at the same commit       | MIT                             | `/catkin_ws_dvs/src/dvs_msgs`                                                                  |
| ROS Noetic (`osrf/ros:noetic-desktop-full`) | base image, Ubuntu 20.04, Python 3.8       | BSD and others                  | image base                                                                                     |
| esim_py (`uzh-rpg/rpg_vid2e`)               | `ecbb11a`                                  | GPL-3.0                         | `/opt/rpg_vid2e`, system Python                                                                |
| pybind11                                    | 2.11.1                                     | BSD-3-Clause                    | system Python                                                                                  |
| h5py, hdf5plugin                            | 3.11.0 / 5.1.0                             | BSD-3 / MIT (+ plugin licenses) | system Python, `docker/requirements.txt`                                                       |
| huggingface-hub, fsspec                     | 0.36.2 / 2025.3.0                          | Apache-2.0 / BSD-3              | system Python (dataset download)                                                               |
| evo                                         | 1.31.1 (+ numpy 1.24.4, scipy, matplotlib) | GPL-3.0                         | `/opt/venv-eval`, `docker/requirements-eval.txt`                                               |
| uv                                          | 0.9.5                                      | Apache-2.0 / MIT                | installs the Python 3.12 below                                                                 |
| CPython                                     | 3.12.12 (python-build-standalone)          | PSF                             | `/opt/uv-python`                                                                               |
| JSBSim (Python)                             | 1.3.3 (+ numpy 2.2.6, pandas 2.2.3)        | LGPL-2.1                        | `/opt/venv-12km`, `python-12km`, `docker/requirements-12km.txt`                                |
| aerialsynth                                 | --                                         | --                              | **not included (external).** Comments in `tools/12km/` refer to it as `aerialsynth (external)` |

Optional host environments (not needed with the image): `tools/eval/requirements-eval.txt`
(evo on a newer host Python), `tools/tartanair/requirements-tartanair.txt` (tartanairpy toolkit).

## Datasets

Not included. Sources, licenses, sizes and download commands: `data/datasets.md` and `README.md`.
