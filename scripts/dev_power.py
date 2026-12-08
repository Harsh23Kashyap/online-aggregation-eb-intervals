"""Discriminating-power check on the development slice (scan seeds 0 to 19) before the seal."""
import json
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.abspath(os.path.join(PKG, "..", "..", "toolkit")))
import oagg  # noqa: E402
from prt import integrity  # noqa: E402

TARGET = 0.05
COVER_N = [100, 500, 1000, 5000]


def eb_n_needed(within, p=0.95):
    mean, var = oagg.running_mean_var(within)
    n = np.arange(1, within.size + 1)
    hw = oagg.eb_halfwidth(var, n, p)
    hit = np.flatnonzero(n >= 2)
    hit = hit[hw[hit] <= TARGET]
    return (int(n[hit[0]]) if hit.size else None), mean, var


def main():
    out = os.path.join(PKG, "results", "dev-power.json")
    n_h = oagg.hoeffding_n_for(TARGET)
    res = {"evidence": "actual local execution", "slice": "development", "scan_seeds": list(range(20)),
           "hoeffding_n_needed": n_h}
    for variant in ("lowvar", "maxvar"):
        gid, vals = oagg.make_table(0, variant)
        s_vals = vals[gid == oagg.GROUP_S]
        mu = s_vals.mean()
        ratios, cover_eb, cover_clt = [], [], []
        for seed in range(20):
            within = np.random.default_rng(seed).permutation(s_vals)
            n_eb, mean, var = eb_n_needed(within)
            ratios.append(n_h / n_eb if n_eb else 0.0)
            for n in COVER_N:
                cover_eb.append(abs(mean[n - 1] - mu) <= oagg.eb_halfwidth(var[n - 1], n))
                cover_clt.append(abs(mean[n - 1] - mu) <= oagg.clt_halfwidth(var[n - 1], n))
        r = np.array(ratios)
        res[variant] = {"sd_S": float(s_vals.std()), "ratio_median": float(np.median(r)), "ratio_sd": float(r.std(ddof=1)),
                        "ratio_min": float(r.min()), "ratio_max": float(r.max()),
                        "coverage_eb": float(np.mean(cover_eb)), "coverage_clt": float(np.mean(cover_clt)),
                        "coverage_cells": len(cover_eb)}
    with integrity.open_new(out) as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
