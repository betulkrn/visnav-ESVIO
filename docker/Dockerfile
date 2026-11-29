# ESVIO (event-based stereo visual-inertial odometry) -- delivery image
# Ubuntu 20.04 + ROS Noetic + Ceres 1.14.0, linux/amd64.
#
# One file replaces the original image chain
#   esvio:noetic -> esvio:noetic-gui -> (esvio container with hand-installed packages)
#   esvio:noetic-esim
# Everything that was installed by hand is installed here with pinned versions.
#
#   make build              # -> esvio-wp1:latest  (upstream ESVIO, no patch)
#
# Datasets are not part of the image; mount them at /data, run outputs at /runs and
# the package at /ws (see Makefile).

FROM --platform=linux/amd64 osrf/ros:noetic-desktop-full

ARG DEBIAN_FRONTEND=noninteractive
ARG ESVIO_COMMIT=b9e5aee7db647b70cee6f1128e2f49f47107ca84
ARG RPG_VID2E_COMMIT=ecbb11a
ARG PYBIND11_VERSION=2.11.1
SHELL ["/bin/bash", "-o", "pipefail", "-c"]

# ---------------------------------------------------------------------------
# 1. System packages (build tools, ESVIO/Ceres deps, GUI stack for RViz over VNC)
# ---------------------------------------------------------------------------
RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential cmake git wget unzip ca-certificates \
        python3-pip python3-venv python3-catkin-tools python3-osrf-pycommon \
        libeigen3-dev libboost-all-dev libgoogle-glog-dev libgflags-dev \
        libatlas-base-dev libsuitesparse-dev libopencv-dev \
        ros-noetic-cv-bridge ros-noetic-image-transport ros-noetic-tf \
        ros-noetic-pcl-ros ros-noetic-eigen-conversions ros-noetic-tf-conversions \
        xvfb x11vnc novnc websockify fluxbox mesa-utils libgl1-mesa-dri \
    && rm -rf /var/lib/apt/lists/*

# ---------------------------------------------------------------------------
# 2. ESVIO at a fixed commit
# ---------------------------------------------------------------------------
RUN mkdir -p /catkin_ws_dvs/src
WORKDIR /catkin_ws_dvs/src
RUN git clone https://github.com/arclab-hku/ESVIO.git \
    && git -C ESVIO checkout --quiet "${ESVIO_COMMIT}" \
    && git -C ESVIO submodule update --init --recursive \
    && test "$(git -C ESVIO rev-parse HEAD)" = "${ESVIO_COMMIT}"

# ---------------------------------------------------------------------------
# 3. Ceres Solver 1.14.0 (zip shipped in the ESVIO repo)
# ---------------------------------------------------------------------------
RUN mkdir -p /opt/ceres-src && cd /opt/ceres-src \
    && unzip -q /catkin_ws_dvs/src/ESVIO/dependences/ceres-solver-1.14.0.zip \
    && cd ceres-solver-1.14.0 && mkdir build && cd build \
    && cmake .. -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=OFF -DBUILD_EXAMPLES=OFF \
    && make -j"$(nproc)" && make install && ldconfig \
    && rm -rf /opt/ceres-src

# ---------------------------------------------------------------------------
# 4. Workspace preparation
# ---------------------------------------------------------------------------
# Upstream launch files start nodes in gnome-terminal (fails headless)
RUN sed -i 's/ *launch-prefix="gnome-terminal -x"//g' \
        /catkin_ws_dvs/src/ESVIO/esvio_estimator/launch/*.launch
# Hard-coded output path of the upstream configs
RUN mkdir -p /home/cpy/Datasets/output
# dependences/ is not built (Ceres comes from step 3)
RUN touch /catkin_ws_dvs/src/ESVIO/dependences/CATKIN_IGNORE
# dvs_msgs Python bindings (ESVIO only ships gencpp headers); vendored copy, same commit
RUN cp -r /catkin_ws_dvs/src/ESVIO/dependences/rpg_dvs_ros/dvs_msgs /catkin_ws_dvs/src/dvs_msgs


# ---------------------------------------------------------------------------
# 5. catkin build (camera_model first: missing build_depend upstream)
# ---------------------------------------------------------------------------
WORKDIR /catkin_ws_dvs
RUN source /opt/ros/noetic/setup.bash \
    && catkin config --init --mkdirs --extend /opt/ros/noetic --merge-devel \
        --cmake-args -DCMAKE_BUILD_TYPE=Release \
    && catkin build dvs_msgs camera_model -j"$(nproc)" \
    && catkin build esvio_estimator feature_tracker pose_graph -j"$(nproc)"

# ---------------------------------------------------------------------------
# 6. Python packages, system Python 3.8 (h5py, hdf5plugin, dataset download tools)
# ---------------------------------------------------------------------------
# Slow or flaky networks: long timeouts and retries for pip and uv downloads
ENV PIP_DEFAULT_TIMEOUT=300 PIP_RETRIES=10 UV_HTTP_TIMEOUT=300
COPY requirements.txt /tmp/requirements.txt
RUN python3 -m pip install --no-cache-dir -r /tmp/requirements.txt

# esim_py (ESIM event simulator, rpg_vid2e) built against pybind11 2.11.1
RUN python3 -m pip install --no-cache-dir "pybind11[global]==${PYBIND11_VERSION}" \
    && git clone https://github.com/uzh-rpg/rpg_vid2e.git /opt/rpg_vid2e \
    && git -C /opt/rpg_vid2e checkout --quiet "${RPG_VID2E_COMMIT}" \
    && CMAKE_PREFIX_PATH=/usr/local/lib/python3.8/dist-packages/pybind11/share/cmake/pybind11 \
       python3 -m pip install --no-cache-dir /opt/rpg_vid2e/esim_py \
    && python3 -c "import esim_py"

# ---------------------------------------------------------------------------
# 7. evo in its own venv (needs numpy >= 1.20; ROS keeps numpy 1.17.4)
# ---------------------------------------------------------------------------
COPY requirements-eval.txt /tmp/requirements-eval.txt
RUN python3 -m venv /opt/venv-eval \
    && /opt/venv-eval/bin/pip install --no-cache-dir "pip==24.0" \
    && /opt/venv-eval/bin/pip install --no-cache-dir -r /tmp/requirements-eval.txt \
    && for b in evo_ape evo_rpe evo_traj evo_res evo_config; do \
           ln -s /opt/venv-eval/bin/$b /usr/local/bin/$b; done

# ---------------------------------------------------------------------------
# 8. 12 km tools: Python 3.12 venv (jsbsim 1.3.3 needs Python >= 3.10)
# ---------------------------------------------------------------------------
ARG UV_VERSION=0.9.5
ARG PY12KM_VERSION=3.12.12
ENV UV_PYTHON_INSTALL_DIR=/opt/uv-python
COPY requirements-12km.txt /tmp/requirements-12km.txt
RUN python3 -m pip install --no-cache-dir "uv==${UV_VERSION}" \
    && uv python install "${PY12KM_VERSION}" \
    && uv venv --python "${PY12KM_VERSION}" /opt/venv-12km \
    && uv pip install --no-cache --python /opt/venv-12km/bin/python -r /tmp/requirements-12km.txt \
    && printf '%s\n' '#!/bin/sh' 'exec /opt/venv-12km/bin/python "$@"' > /usr/local/bin/python-12km \
    && chmod +x /usr/local/bin/python-12km \
    && python-12km -c "import jsbsim; assert jsbsim.__version__ == '1.3.3'"

# ---------------------------------------------------------------------------
# 9. Shell setup
# ---------------------------------------------------------------------------
# Every command (interactive or not) gets ROS + the ESVIO workspace sourced.
RUN printf '%s\n' '#!/bin/bash' \
        'source /opt/ros/noetic/setup.bash' \
        'source /catkin_ws_dvs/devel/setup.bash' \
        'exec "$@"' > /esvio_entrypoint.sh \
    && chmod +x /esvio_entrypoint.sh \
    && echo "source /opt/ros/noetic/setup.bash" >> /root/.bashrc \
    && echo "source /catkin_ws_dvs/devel/setup.bash" >> /root/.bashrc \
    && mkdir -p /ws /data /runs
ENV PYTHONDONTWRITEBYTECODE=1
WORKDIR /ws
ENTRYPOINT ["/esvio_entrypoint.sh"]
CMD ["/bin/bash"]
