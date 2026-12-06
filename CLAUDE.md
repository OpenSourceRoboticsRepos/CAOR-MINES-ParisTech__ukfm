# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

UKF-M (Brossard, Barrau, Bonnabel, ICRA 2020): Unscented Kalman Filtering on (parallelizable) manifolds and Lie groups. The user supplies a model (propagation `f`, measurement `h`) and an uncertainty representation (retraction `phi` and inverse retraction `phi_inv`); the generic UKF then works on the manifold. Two independent implementations of the same thing:

- `python/` (recommended) - package `ukfm` (numpy/scipy/matplotlib only).
- `matlab/` - function-only code (no classes), tested on R2019a, also runs under GNU Octave.

`docs/` is the generated Sphinx HTML site (gh-pages content), `docsource/` its sources. No ROS, no GPU, no neural networks.

## Architecture (Python)

```
python/ukfm/
├── geometry/   SO2, SE2, SEK2, SO3, SE3, SEK3: exp/log/inv/wedge/... as classmethods on numpy arrays
├── ukf/ukf.py  UKF (generic: state0, P0, f, h, Q, R, phi, phi_inv, alpha) and JUKF (Jacobian/"
│               parallel" variant for large states, used in slam2d / imugnss)
├── ukf/ekf.py  EKF with analytic Jacobians (FG_ana, H_ana) - used for EKF/IEKF baselines in benchmarks
├── model/      one class per problem: LOCALIZATION, ATTITUDE, INERTIAL_NAVIGATION, SLAM2D, PENDULUM,
│               IMUGNSS. Each defines a nested STATE / INPUT, f, h, phi/phi_inv (+ left_/right_ variants),
│               simu_f/simu_h simulators, errors/nees, plot_results, benchmark_plot/benchmark_print
└── utils.py    set_matplotlib_config() - turns on text.usetex (needs LaTeX!)
python/examples/    tutorials (localization.py is THE tutorial; wifibot.py = real data, imugnss.py = KITTI)
python/examples/data/   wifibot1-5.txt, KittiEquivBiasedImu.txt, KittiGps_converted.txt (bundled)
python/benchmarks/  Monte-Carlo comparisons (N_mc = 100) of UKF variants vs EKF/IEKF
```

- Models locate data through `os.path.dirname(__file__) + "../../examples/data/"`, so the package must be used in place (`pip install -e python`), not a normal site-packages install.
- Example/benchmark scripts are flat scripts (no `main()`), they call `plt.show()` nowhere; figures are created by `model.plot_results(...)`.
- MATLAB: `matlab/importukfm.m` adds paths (and asks interactively to savepath); examples are `matlab/examples/main_*.m`, benchmarks `matlab/benchmarks/benchmark_*.m`.

## Commands

```bash
cd python && pip install -r requirements.txt && pip install -e .
python examples/localization.py          # needs a display and LaTeX (usetex) unless patched
python benchmarks/localization.py        # 100 Monte-Carlo runs, slow-ish
```

## Docker (replication)

Files added (untracked): `Dockerfile`, `docker/run_demo.sh`, `docker/run_demo.py`, `docker/octave_demo.m`, `docker/octave_stubs/localization_results_plot.m`.

```bash
docker build --progress=plain -t osrr/caor-mines-paristech__ukfm:demo .
docker run --rm --name osrr_ukfm -v $PWD/out:/out osrr/caor-mines-paristech__ukfm:demo
```

- Base `python:3.7-slim-bookworm` with era pins numpy 1.17.4 / scipy 1.3.3 / matplotlib 3.1.3, plus Debian `octave`.
- `run_demo.py` executes upstream scripts unchanged in memory: Agg backend, `set_matplotlib_config` replaced by a no-usetex version, `N_mc` substituted (env `N_MC`, default 10), seed `SEED`; figures saved as PNG to `/out`; computes rotation/position RMSE vs. ground truth for the examples.
- Env: `EXAMPLES=all|a,b`, `BENCHMARKS=localization|all|none`, `N_MC`, `SKIP_OCTAVE=1`.
- `octave_demo.m` runs `matlab/examples/main_localization.m` under Octave and prints its RMSE. The upstream plot function uses the MATLAB-only abbreviated property `interprete`, so it is shadowed by a no-op stub in `docker/octave_stubs/`.
- Full run takes ~6.5 min on CPU; `imugnss` (KITTI IMU+GNSS, JUKF) alone takes ~4-5 min.
- Final line: `[demo] FINAL RESULT: PASS|FAIL`.

<!-- osrr-prebuilt-image -->
- Prebuilt image (instead of building): the fork's GitHub Actions workflow (`.github/workflows/osrr-docker.yml`)
  builds this Dockerfile on every push to `osrr-replication` and publishes it as a public package (linux/amd64):
  `docker pull ghcr.io/opensourceroboticsrepos/caor-mines-paristech__ukfm:demo`
  `docker tag ghcr.io/opensourceroboticsrepos/caor-mines-paristech__ukfm:demo osrr/caor-mines-paristech__ukfm:demo`
  then use the same `docker run` command as above. The demo itself still runs locally (data/GPU as noted above).
