# UKF-M (ICRA 2020) - Unscented Kalman Filtering on Manifolds, replication image.
#
# Build:  docker build --progress=plain -t osrr/caor-mines-paristech__ukfm:demo .
# Run:    docker run --rm --name osrr_ukfm -v $PWD/out:/out osrr/caor-mines-paristech__ukfm:demo
#   - runs all 7 Python examples (localization, attitude, inertial navigation,
#     SLAM2D, pendulum, wifibot real data, IMU-GNSS KITTI data), the 2D
#     localization Monte-Carlo benchmark (UKF / left-UKF / right-UKF / EKF / IEKF)
#     with N_MC=10 runs, then main_localization.m under GNU Octave;
#     PNG figures land in /out; ends with "[demo] FINAL RESULT: PASS|FAIL".
# Env:    -e N_MC=100 (paper setting)  -e BENCHMARKS=all|none|localization,slam2d,...
#         -e EXAMPLES=all|localization,...  -e SKIP_OCTAVE=1  -e SEED=0
#   (Octave: localization_results_plot is shadowed by docker/octave_stubs, MATLAB-only syntax)
# CPU only, no GPU, no ROS.
FROM python:3.7-slim-bookworm

# era pins (repo tested with Python 3.5 / 2019 numpy-scipy-matplotlib)
RUN pip install --no-cache-dir numpy==1.17.4 scipy==1.3.3 matplotlib==3.1.3

RUN apt-get update && apt-get install -y --no-install-recommends octave \
    && rm -rf /var/lib/apt/lists/*

COPY python /opt/ukfm/python
COPY matlab /opt/ukfm/matlab
COPY docker /opt/ukfm/docker
# editable install: the models load data via ../../examples/data relative to the package
RUN pip install --no-cache-dir --no-deps -e /opt/ukfm/python

ENV MPLBACKEND=Agg OUT_DIR=/out
CMD ["/opt/ukfm/docker/run_demo.sh"]
