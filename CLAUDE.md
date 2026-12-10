# CLAUDE.md

## What this is

UKF-M (Brossard, Barrau, Bonnabel, "A Code for Unscented Kalman Filtering on Manifolds (UKF-M)", ICRA 2020): a
small pure numpy/scipy/matplotlib library, plus an independent MATLAB port, for unscented Kalman filtering on
manifolds and Lie groups. The user writes a model (propagation function, measurement function, retraction
`phi` and inverse retraction `phi_inv`) and the UKF works on any manifold. No ROS, no GPU, no tests, no CI.
README: tested with Python 3.5 on Ubuntu 16.04 (MATLAB port on R2019a).

## Layout

- `python/ukfm/` - the package: `geometry/` (SO2, SE2, SEK2, SO3, SE3, SEK3), `ukf/ukf.py` (`UKF`, `JUKF` for
  large states such as SLAM), `ukf/ekf.py` (EKF / IEKF baselines), `model/` (one class per problem:
  localization, attitude, inertial_navigation, slam2d, pendulum, imugnss), `utils.py`
  (`set_matplotlib_config` sets `text.usetex=True`, needs LaTeX).
- `python/examples/*.py` - flat tutorial scripts (no `main`; figures via `model.plot_results`);
  `python/examples/data/` bundled real data (wifibot 1-5, KITTI IMU + GPS text files). Models load data via
  `os.path.dirname(__file__)/../../examples/data`, so the package must be installed editable.
- `python/benchmarks/*.py` - Monte-Carlo comparisons (`N_mc = 100`) of UKF variants vs EKF / IEKF: localization,
  attitude, inertial_navigation, slam2d (RMSE and NEES).
- `matlab/` - MATLAB port: `ukfm/`, `geometry/`, `examples/main_*.m`, `benchmarks/`; `importukfm.m`.
- `docs/`, `docsource/` - Sphinx documentation (sphinx-gallery from the example scripts).

## Build / run (upstream)

```bash
cd python && pip install -r requirements.txt && pip install -e .
python examples/localization.py
python benchmarks/localization.py
```

## Docker (replication)

- `Dockerfile` (`python:3.7-slim-bookworm`): era pins numpy 1.17.4, scipy 1.3.3, matplotlib 3.1.3; Debian
  `octave`; copies `python/`, `matlab/`, `docker/` to `/opt/ukfm`; `pip install -e /opt/ukfm/python`;
  `MPLBACKEND=Agg`, `OUT_DIR=/out`. CPU only.
- `docker/run_demo.py` - execs each upstream script unchanged in memory: Agg backend, `set_matplotlib_config`
  replaced (both `ukfm.utils.` and the package-level `ukfm.` name) by a no-usetex version, `N_mc` substituted by
  `$N_MC`, numpy seeded; saves every figure as PNG to `/out`; prints rotation/position RMSE vs ground truth per
  example (pendulum: mass position error, since rotation about the vertical is unobservable) and
  `[demo] RESULT: PASS|FAIL` (all selected scripts ran). Env: `EXAMPLES=all|localization,...` (default all 7),
  `BENCHMARKS=localization|all|none|<list>` (default localization), `N_MC=10` (paper: 100), `SEED=0`.
- `docker/octave_demo.m` - runs `matlab/examples/main_localization.m` under GNU Octave with invisible figures,
  computes RMSE, prints `[octave] RESULT: PASS|FAIL`; `docker/octave_stubs/localization_results_plot.m` shadows
  the upstream plot function (MATLAB-only abbreviated property `'interprete'`).
- `docker/run_demo.sh` (default CMD) - `run_demo.py`, then (unless `SKIP_OCTAVE=1`) the Octave demo, then
  `[demo] FINAL RESULT: PASS|FAIL`.

```bash
docker build --progress=plain -t osrr/caor-mines-paristech__ukfm:demo .
docker run --rm --name osrr_ukfm -v $PWD/out:/out osrr/caor-mines-paristech__ukfm:demo
# paper-scale benchmarks (100 Monte-Carlo runs, all four problems; much longer)
docker run --rm --name osrr_ukfm -e N_MC=100 -e BENCHMARKS=all -e EXAMPLES=localization -v $PWD/out:/out \
    osrr/caor-mines-paristech__ukfm:demo
```
No data download (bundled or simulated). Image ~950 MB, build ~10 min (mostly network), run ~6.5 min (the KITTI
`imugnss` example alone takes ~4-5 min).

Replication result (2026-12-04): 7/7 Python examples + localization benchmark (N_mc=10) ran, 28 PNG figures;
left/right SE(2) UKF position RMSE 0.36 m (= IEKF) vs SO(2)xR^2 UKF 0.52 m and EKF 0.53 m, NEES ~0.6-0.8 vs EKF
3.2 (orientation) / 90 (position); Octave `main_localization` position RMSE 0.070 m; `[demo] FINAL RESULT: PASS`.

Known issues: figures use matplotlib mathtext instead of LaTeX. `imugnss` has no ground truth in the script, so
it is only checked to run. `BENCHMARKS=all` (attitude, inertial navigation, SLAM2D) was not run in the
replication. Only the localization tutorial of the MATLAB port was tried under Octave; other upstream MATLAB plot
functions with abbreviated property names would need similar stubs.

<!-- osrr-prebuilt-image -->
- Prebuilt image (instead of building): the fork's GitHub Actions workflow (`.github/workflows/osrr-docker.yml`)
  builds this Dockerfile on every push to `osrr-replication` and publishes it as a public package (linux/amd64):
  `docker pull ghcr.io/opensourceroboticsrepos/caor-mines-paristech__ukfm:demo`
  `docker tag ghcr.io/opensourceroboticsrepos/caor-mines-paristech__ukfm:demo osrr/caor-mines-paristech__ukfm:demo`
  then use the same `docker run` command as above. The demo itself still runs locally (data/GPU as noted above).
