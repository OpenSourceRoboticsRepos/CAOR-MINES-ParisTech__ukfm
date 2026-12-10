#!/usr/bin/env python3
"""Headless UKF-M demo runner (replication helper, not upstream).

Runs the Python examples (tutorials) and, optionally, the Monte-Carlo
benchmarks with a reduced number of runs. Figures are saved as PNG to
$OUT_DIR instead of being shown. Upstream files are not modified: the
scripts are read, N_mc is substituted in memory, and executed.

Env vars:
  UKFM_ROOT      python/ folder of the repo        (default /opt/ukfm/python)
  OUT_DIR        where PNGs go                      (default /out)
  EXAMPLES       comma list or 'all'                (default all)
  BENCHMARKS     comma list, 'all' or 'none'        (default localization)
  N_MC           Monte-Carlo runs per benchmark     (default 10; paper: 100)
  SEED           numpy random seed                  (default 0)
"""
import os, re, sys, time, traceback
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = os.environ.get("UKFM_ROOT", "/opt/ukfm/python")
OUT = os.environ.get("OUT_DIR", "/out")
N_MC = int(os.environ.get("N_MC", "10"))
SEED = int(os.environ.get("SEED", "0"))
os.makedirs(OUT, exist_ok=True)

import ukfm
import ukfm.utils

# upstream sets text.usetex=True (needs a LaTeX install) -> plain mathtext
def _cfg():
    matplotlib.rcParams["text.usetex"] = False
    matplotlib.rcParams["legend.loc"] = "upper right"
ukfm.utils.set_matplotlib_config = _cfg
ukfm.set_matplotlib_config = _cfg   # some scripts call it at package level

ALL_EX = ["localization", "attitude", "inertial_navigation", "slam2d",
          "pendulum", "wifibot", "imugnss"]
ALL_BM = ["localization", "attitude", "inertial_navigation", "slam2d"]


def sel(var, default, allv):
    v = os.environ.get(var, default)
    if v == "all":
        return allv
    if v in ("none", ""):
        return []
    return [x.strip() for x in v.split(",")]


def save_figs(tag):
    n = 0
    for num in plt.get_fignums():
        plt.figure(num).savefig(os.path.join(OUT, "%s_%02d.png" % (tag, num)), dpi=80)
        n += 1
    plt.close("all")
    return n


def metrics(g):
    """Final/overall estimation error vs. ground truth when available."""
    states, est = g.get("states"), g.get("ukf_states")
    if states is None or est is None or not hasattr(states, "__len__"):
        return ""
    n = min(len(states), len(est))
    out = []
    s0 = states[0]
    mdl = g.get("model")
    if hasattr(mdl, "L") and hasattr(mdl, "e3"):
        # spherical pendulum: only the mass position L*Rot*e3 is observable
        e = np.array([np.linalg.norm(mdl.L * (np.asarray(states[i].Rot) -
                      np.asarray(est[i].Rot)).dot(mdl.e3)) for i in range(n)])
        return "mass position RMSE %.3f m (final %.3f m)" % (np.sqrt(np.mean(e ** 2)), e[-1])
    if hasattr(s0, "Rot"):
        angs = []
        for i in range(n):
            R = np.asarray(states[i].Rot).T.dot(np.asarray(est[i].Rot))
            if R.shape == (2, 2):
                angs.append(np.arctan2(R[1, 0], R[0, 0]))
            else:
                c = np.clip((np.trace(R) - 1) / 2, -1, 1)
                angs.append(np.arccos(c))
        angs = np.degrees(np.abs(np.array(angs)))
        out.append("rot RMSE %.3f deg (final %.3f deg)" %
                   (np.sqrt(np.mean(angs ** 2)), angs[-1]))
    if hasattr(s0, "p"):
        e = np.array([np.linalg.norm(np.asarray(states[i].p)[:2] -
                                     np.asarray(est[i].p)[:2]) for i in range(n)])
        out.append("pos RMSE %.3f m (final %.3f m)" % (np.sqrt(np.mean(e ** 2)), e[-1]))
    return ", ".join(out)


def run(path, tag, src_patch=None):
    src = open(path).read()
    if src_patch:
        src = src_patch(src)
    np.random.seed(SEED)
    _cfg()
    g = {"__name__": "__main__", "__file__": path}
    t0 = time.time()
    exec(compile(src, path, "exec"), g)
    dt = time.time() - t0
    nf = save_figs(tag)
    return g, dt, nf


results = []
for ex in sel("EXAMPLES", "all", ALL_EX):
    path = os.path.join(ROOT, "examples", ex + ".py")
    print("\n[demo] ===== example: %s =====" % ex, flush=True)
    try:
        g, dt, nf = run(path, "ex_" + ex)
        m = metrics(g)
        print("[demo] example %s OK in %.1f s, %d figures; %s" % (ex, dt, nf, m), flush=True)
        results.append(("example " + ex, True))
    except Exception:
        traceback.print_exc()
        print("[demo] example %s FAILED" % ex, flush=True)
        results.append(("example " + ex, False))

patch = lambda s: re.sub(r"^N_mc\s*=\s*\d+", "N_mc = %d" % N_MC, s, flags=re.M)
for bm in sel("BENCHMARKS", "localization", ALL_BM):
    path = os.path.join(ROOT, "benchmarks", bm + ".py")
    print("\n[demo] ===== benchmark: %s (N_mc=%d) =====" % (bm, N_MC), flush=True)
    try:
        g, dt, nf = run(path, "bm_" + bm, patch)
        print("[demo] benchmark %s OK in %.1f s, %d figures" % (bm, dt, nf), flush=True)
        results.append(("benchmark " + bm, True))
    except Exception:
        traceback.print_exc()
        print("[demo] benchmark %s FAILED" % bm, flush=True)
        results.append(("benchmark " + bm, False))

print("\n[demo] ===== summary =====")
for name, ok in results:
    print("[demo] %-32s %s" % (name, "ok" if ok else "FAILED"))
npng = len([f for f in os.listdir(OUT) if f.endswith(".png")])
print("[demo] %d PNG figures in %s" % (npng, OUT))
ok = results and all(r[1] for r in results)
print("[demo] RESULT: %s" % ("PASS" if ok else "FAIL"))
sys.exit(0 if ok else 1)
