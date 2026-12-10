---
venue: ICRA
year: 2020
repo: CAOR-MINES-ParisTech__ukfm
url: https://github.com/CAOR-MINES-ParisTech/ukfm
commit: fa6c135
paper: A Code for Unscented Kalman Filtering on Manifolds (UKF-M)
languages: Python, MATLAB
ros: none
upstream_docker: none
replication_files: CLAUDE.md, Dockerfile, docker/run_demo.sh, docker/run_demo.py, docker/octave_demo.m, docker/octave_stubs/localization_results_plot.m
base_image: python:3.7-slim-bookworm
gpu_required: "no"
data: bundled (wifibot and KITTI IMU/GNSS text files in python/examples/data; others simulated)
demo: runs all 7 Python examples (simulated + wifibot + KITTI IMU-GNSS), the 2D localization Monte-Carlo benchmark (UKF, left/right SE(2) UKF, EKF, IEKF; N_mc=10) and the MATLAB localization tutorial under GNU Octave; PNG figures to /out
run_command: docker build --progress=plain -t osrr/caor-mines-paristech__ukfm:demo . && docker run --rm --name osrr_ukfm -v $PWD/out:/out osrr/caor-mines-paristech__ukfm:demo
result: success
result_detail: "7/7 Python examples + localization benchmark ran (28 figures), left/right SE(2) UKF pos RMSE 0.36 m vs EKF 0.53 m, NEES ~0.6-0.8 vs EKF 3.2/90; Octave main_localization pos RMSE 0.070 m; FINAL RESULT: PASS"
fixes: "text.usetex disabled (no LaTeX in image) by patching ukfm.set_matplotlib_config at runtime; Agg backend and figures saved to PNG; N_mc reduced in memory 100->10; editable pip install so models find ../../examples/data; Octave: shadow localization_results_plot (MATLAB-only abbreviated property 'interprete')"
image_size: 953 MB
build_minutes: 10
work_minutes: 55
date: "2026-12-04"
---

## Summary

UKF-M is a small, pure numpy/scipy library (plus an independent MATLAB port) for unscented Kalman filtering on manifolds/Lie groups. The Docker image runs every Python example of the paper (2D localization, attitude, inertial navigation, 2D SLAM, spherical pendulum, Wifibot real data, KITTI IMU-GNSS), the 2D localization Monte-Carlo benchmark comparing the UKF variants with EKF and IEKF (the paper's main comparison), and the MATLAB tutorial under GNU Octave. Everything runs headless on CPU in about 6.5 minutes and ends with `[demo] FINAL RESULT: PASS`. The benchmark shows the paper's qualitative result: the left/right SE(2) UKFs match the IEKF and beat the SO(2)xR^2 UKF and the EKF, in both RMSE and consistency (NEES).

## Repository

- `python/ukfm/` holds the package: `geometry/` (SO2/SE2/SEK2/SO3/SE3/SEK3), `ukf/ukf.py` (UKF, JUKF), `ukf/ekf.py`, and `model/` with one class per problem.
- `python/examples/` holds the tutorial scripts, and `python/examples/data/` holds the bundled wifibot and KITTI text data. `python/benchmarks/` holds the Monte-Carlo comparisons (N_mc = 100).
- `matlab/` is a function-only port tested on R2019a, with `examples/main_*.m` and `benchmarks/`.
- `docs/` and `docsource/` contain the Sphinx documentation.
- There is no Dockerfile, no tests and no CI. The requirements are just numpy, scipy and matplotlib, and the README says it was tested with Python 3.5 on Ubuntu 16.04.

## Steps

1. I read the README, setup.py and the examples. The scripts are flat (no `main`) and only create figures through `model.plot_results`. `ukfm.utils.set_matplotlib_config()` sets `text.usetex=True`, which needs a LaTeX install. The models load their data through `os.path.dirname(__file__)/../../examples/data`, so the package needs an editable install.
2. I wrote a Dockerfile on `python:3.7-slim-bookworm` with era pins numpy 1.17.4, scipy 1.3.3 and matplotlib 3.1.3, plus Debian `octave`, and `pip install -e python`. The build was slow only because of the network: the base image pull took 282 s and pip took 209 s. Total build was about 10 min.
3. I wrote `docker/run_demo.py`. It execs each upstream script unchanged in memory, with the Agg backend and the matplotlib config replaced by a no-usetex version. It substitutes `N_mc` with `$N_MC` (default 10), seeds numpy, saves every figure to `/out`, and computes rotation/position RMSE against ground truth.
4. First run: localization, attitude and inertial_navigation passed. slam2d, pendulum and wifibot failed with `RuntimeError: Failed to process string with tex because latex could not be found`. The cause was that some scripts call `ukfm.set_matplotlib_config()` (the package-level re-export), not `ukfm.utils.set_matplotlib_config()`, so usetex stayed on. Fix: patch both names and reset the rc before each script.
5. For the pendulum I first computed a full-rotation RMSE (105 deg). That metric is meaningless because rotation about the vertical axis is unobservable from position measurements. I replaced it with the mass position error (`L*Rot*e3`), which is what the upstream plots show.
6. Octave, first error: `graphics_toolkit: gnuplot toolkit is not available`. I removed that call and use invisible figures instead.
7. Octave, second error: `invalid text property 'interprete'` in `localization_results_plot` (MATLAB accepts abbreviated property names, Octave does not). The filter itself had already finished. I shadowed the plot function with a no-op stub in `docker/octave_stubs/` and compute the RMSE in `docker/octave_demo.m`.
8. I rebuilt and ran the full demo: PASS, in 384 s wall time.

## Result

```
[demo] example localization OK in 1.3 s, 4 figures; rot RMSE 0.523 deg (final 0.368 deg), pos RMSE 0.060 m (final 0.061 m)
[demo] example attitude OK in 9.8 s, 4 figures; rot RMSE 1.514 deg (final 1.811 deg)
[demo] example inertial_navigation OK in 5.7 s, 3 figures; rot RMSE 2.895 deg (final 2.214 deg), pos RMSE 0.647 m (final 0.084 m)
[demo] example slam2d OK in 4.2 s, 4 figures; rot RMSE 4.529 deg (final 3.725 deg), pos RMSE 1.002 m (final 1.419 m)
[demo] example pendulum OK in 2.5 s, 4 figures; mass position RMSE 1.528 m (final 0.589 m)
[demo] example wifibot OK in 2.7 s, 3 figures; rot RMSE 7.744 deg (final 4.579 deg), pos RMSE 0.063 m (final 0.026 m)
[demo] example imugnss OK in 284.5 s, 1 figures;
[demo] ===== benchmark: localization (N_mc=10) =====
Root Mean Square Error w.r.t. orientation (deg)
    -SO(2) x R^2 UKF: 9.80
    -left SE(2) UKF : 9.39
    -right SE(2) UKF: 9.39
    -EKF            : 9.81
    -IEKF           : 9.39
Root Mean Square Error w.r.t. position (m)
    -SO(2) x R^2 UKF: 0.52
    -left SE(2) UKF : 0.36
    -right SE(2) UKF: 0.36
    -EKF            : 0.53
    -IEKF           : 0.36
 Normalized Estimation Error Squared (NEES) w.r.t. orientation
    -SO(2) x R^2 UKF:  2.80   -left SE(2) UKF :  0.63   -right SE(2) UKF:  0.63   -EKF :  3.15   -IEKF :  0.68
 Normalized Estimation Error Squared (NEES) w.r.t. position
    -SO(2) x R^2 UKF:  18.73  -left SE(2) UKF :  0.77   -right SE(2) UKF:  0.79   -EKF :  89.96  -IEKF :  1.63
[demo] 28 PNG figures in /out
[demo] RESULT: PASS
[demo] ===== MATLAB implementation under GNU Octave =====
[octave] main_localization: 4000 steps, rot RMSE 0.609 deg, pos RMSE 0.070 m
[octave] RESULT: PASS
[demo] FINAL RESULT: PASS
```

Logs are in `/data/ecervera/replication_scratch/CAOR-MINES-ParisTech__ukfm/` (`build*.log`, `run3.log`, `out/*.png`).

## How to reproduce

```bash
git clone -b osrr-replication https://github.com/OpenSourceRoboticsRepos/CAOR-MINES-ParisTech__ukfm.git
cd CAOR-MINES-ParisTech__ukfm
docker build --progress=plain -t osrr/caor-mines-paristech__ukfm:demo .
docker run --rm --name osrr_ukfm -v $PWD/out:/out osrr/caor-mines-paristech__ukfm:demo
# paper-scale benchmarks (100 Monte-Carlo runs each, all four problems; much longer):
docker run --rm --name osrr_ukfm -e N_MC=100 -e BENCHMARKS=all -e EXAMPLES=localization -v $PWD/out:/out osrr/caor-mines-paristech__ukfm:demo
```

## Limitations / notes

- The benchmark uses 10 Monte-Carlo runs instead of the paper's 100, and only the localization benchmark runs by default. `BENCHMARKS=all` adds attitude, inertial navigation and SLAM2D, which have not been run here. The numbers are not compared to the paper's tables, but the ranking matches its claims: the left/right UKFs are about as good as the IEKF and better than the EKF, and they are consistent.
- The imugnss (KITTI) example has no ground truth in the script, so it is only checked to run and produce its trajectory figure. It takes about 4-5 min.
- Figures use matplotlib mathtext instead of LaTeX (usetex is off), so they look slightly different from the docs.
- The MATLAB port runs under Octave 7 for the localization tutorial only. Upstream result plots that use abbreviated property names (`interprete`) will not work in Octave without similar stubs. Other MATLAB examples were not tried.
- CPU only. There is no GPU path, and none is needed.

## Comparison with Run to the Source (2024)

The paper's example for the Python application with graphical output is the UKF-M repository (fork `icra-2020/ukfm`). The authors report that the README's tested platform (Python 3.5, Ubuntu 16.04) could not be built because of Python package installation errors. The Dockerfile in Algorithm 3 uses Python 3.8 on Ubuntu 20.04, installs `python3-pip` and `python3-tk` (not mentioned in the documentation), installs `requirements.txt` and the package, and the image is built by a GitHub Actions workflow and run with `rocker --x11 ghcr.io/icra-2020/ukfm:master` (demo.py or `examples/pendulum.py`). The repository is described as easy to build, with a requirements file and clear instructions.

- **Same finding:** the 2016 platform from the README is not usable today. This replication used Python 3.7 (`python:3.7-slim-bookworm`) with pins close to the README era (numpy 1.17.4, scipy 1.3.3, matplotlib 3.1.3) and an editable `pip install -e python`.
- **New problems met:** `text.usetex` needs LaTeX (turned off by a runtime patch, and the package-level re-export had to be patched too), and the Octave plot function uses an abbreviated property name (`interprete`) that Octave does not accept.
- **Beyond a graphical demo:** the paper runs a demo with X11 output. Here everything is headless, saving figures to PNG, with all 7 Python examples, the localization Monte-Carlo benchmark and the MATLAB version under GNU Octave. The benchmark was run with 10 runs (the paper uses 100) and reproduces the ranking: left/right SE(2) UKF and IEKF position RMSE 0.36 m against EKF 0.53 m, with NEES near 0.6 to 0.8 compared with 3.2 and 90 for the EKF.
