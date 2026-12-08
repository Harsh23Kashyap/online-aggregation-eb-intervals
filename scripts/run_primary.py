"""Sealed primary run: empirical Bernstein versus equation (1) for group S under index striding.

Evaluation orderings use seeds 10000 to 11824 (1,825 orderings), disjoint from the development seeds 0 to 19.
"""
import json
import math
import os
import sys
import time

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.abspath(os.path.join(PKG, "..", "..", "toolkit")))
import oagg  # noqa: E402
from prt import integrity  # noqa: E402

EVAL_SEEDS = range(10_000, 10_000 + 1_825)
TABLE_SEED = 0
TARGET = 0.05
P = 0.95
COVER_N = [100, 500, 1000, 5000]
VARIANTS = ("lowvar", "maxvar")


def wilson(k, n, z=oagg.Z_95):
    phat = k / n
    den = 1 + z * z / n
    mid = (phat + z * z / (2 * n)) / den
    half = z * math.sqrt(phat * (1 - phat) / n + z * z / (4 * n * n)) / den
    return mid - half, mid + half


def run_variant(variant, n_h):
    gid, vals = oagg.make_table(TABLE_SEED, variant)
    s_vals = vals[gid == oagg.GROUP_S]
    mu = s_vals.mean()
    ratios, never = [], 0
    hits = {n: {"eb": 0, "clt": 0, "hoeffding": 0} for n in COVER_N}
    stop_cover = 0
    for seed in EVAL_SEEDS:
        within = np.random.default_rng(seed).permutation(s_vals)
        mean, var = oagg.running_mean_var(within)
        n = np.arange(1, within.size + 1)
        hw = oagg.eb_halfwidth(var, n, P)
        ok = np.flatnonzero((n >= 2) & (hw <= TARGET))
        if ok.size == 0:
            never += 1
            ratios.append(0.0)
        else:
            n_eb = int(n[ok[0]])
            ratios.append(n_h / n_eb)
            stop_cover += abs(mean[n_eb - 1] - mu) <= hw[n_eb - 1]
        for m in COVER_N:
            err = abs(mean[m - 1] - mu)
            hits[m]["eb"] += err <= oagg.eb_halfwidth(var[m - 1], m, P)
            hits[m]["clt"] += err <= oagg.clt_halfwidth(var[m - 1], m)
            hits[m]["hoeffding"] += err <= oagg.hoeffding_halfwidth(m, P)
    r = np.array(ratios)
    boot = np.random.default_rng(7).choice(r, size=(2000, r.size), replace=True)
    R = len(EVAL_SEEDS)
    cov = {str(m): {k: {"rate": v / R, "wilson95": wilson(int(v), R)} for k, v in h.items()} for m, h in hits.items()}
    return {
        "sd_S": float(s_vals.std()), "orderings": R, "never_reached": never,
        "ratio_median": float(np.median(r)), "ratio_median_ci95": [float(x) for x in np.percentile(np.median(boot, axis=1), [2.5, 97.5])],
        "ratio_min": float(r.min()), "ratio_max": float(r.max()),
        "coverage_at_stop_eb": stop_cover / max(R - never, 1), "coverage": cov,
    }


def main():
    problems = integrity.check_seal(PKG)
    if problems:
        sys.exit("seal check failed: " + "; ".join(problems))
    out_dir = os.path.join(PKG, "results", "primary")
    out = os.path.join(out_dir, "results.json")
    if os.path.exists(out):
        sys.exit("refusing to overwrite " + out)
    os.makedirs(out_dir, exist_ok=True)
    started = time.time()
    n_h = oagg.hoeffding_n_for(TARGET, P)
    res = {"evidence": "actual local execution", "slice": "evaluation", "seeds": [EVAL_SEEDS.start, EVAL_SEEDS.stop - 1],
           "hoeffding_n_needed": n_h, "target_halfwidth": TARGET, "p": P}
    for variant in VARIANTS:
        res[variant] = run_variant(variant, n_h)
        integrity.append_progress(os.path.join(out_dir, "progress.jsonl"), {"variant": variant, "t": round(time.time() - started, 2)})
    res["seconds"] = round(time.time() - started, 2)
    with integrity.open_new(out) as f:
        json.dump(res, f, indent=1)
    print(json.dumps({v: {k: res[v][k] for k in ("ratio_median", "ratio_median_ci95", "never_reached")} for v in VARIANTS}))


if __name__ == "__main__":
    main()
