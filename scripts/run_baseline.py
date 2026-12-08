"""Development-slice baseline: equation (1) half-widths for L and S, sequential scan versus index striding."""
import json
import os
import sys
import time

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.abspath(os.path.join(PKG, "..", "..", "toolkit")))
import oagg  # noqa: E402
from prt import integrity  # noqa: E402

CHECKPOINTS = [16_000, 50_000, 100_000, 200_000, 400_000, 800_000, 1_200_000]
DEV_SEEDS = range(0, 20)
TABLE_SEED = 0
P = 0.95


def main():
    out_dir = os.path.join(PKG, "results", "baseline")
    summary_path = os.path.join(out_dir, "dev-summary.json")
    progress = os.path.join(out_dir, "progress.jsonl")
    if os.path.exists(summary_path):
        sys.exit("refusing to overwrite " + summary_path)
    os.makedirs(out_dir, exist_ok=True)
    started = time.time()
    gid, vals = oagg.make_table(TABLE_SEED, "lowvar")
    sizes = oagg.group_sizes()
    true_mean = np.array([vals[gid == g].mean() for g in range(oagg.N_GROUPS)])
    stride = np.array([oagg.stride_counts(sizes, n) for n in CHECKPOINTS])
    assert all(stride[i].sum() == n for i, n in enumerate(CHECKPOINTS))
    rows = []
    for seed in DEV_SEEDS:
        rng = np.random.default_rng(seed)
        perm = rng.permutation(gid.size)
        g_scan, v_scan = gid[perm], vals[perm]
        seq = oagg.sequential_counts(g_scan, CHECKPOINTS)
        for grp, name in ((oagg.GROUP_L, "L"), (oagg.GROUP_S, "S")):
            within = v_scan[g_scan == grp]
            mean, _ = oagg.running_mean_var(within)
            for plan, counts in (("sequential", seq), ("stride", stride)):
                for i, n_tot in enumerate(CHECKPOINTS):
                    n = int(counts[i, grp])
                    hw = float(oagg.hoeffding_halfwidth(n, P))
                    closed = (oagg.GRADE_HI - oagg.GRADE_LO) * np.sqrt(np.log(2 / (1 - P)) / (2 * n))
                    rows.append({
                        "seed": seed, "group": name, "plan": plan, "N": n_tot, "n_group": n,
                        "halfwidth": hw, "closed_form_err": abs(hw - closed),
                        "covered": bool(abs(mean[n - 1] - true_mean[grp]) <= hw),
                    })
        integrity.append_progress(progress, {"seed": seed, "t": round(time.time() - started, 2)})
    ordering_ok, table = True, []
    for name in ("L", "S"):
        for n_tot in CHECKPOINTS:
            cell = {}
            for plan in ("sequential", "stride"):
                sel = [r for r in rows if r["group"] == name and r["plan"] == plan and r["N"] == n_tot]
                cell[plan] = float(np.mean([r["halfwidth"] for r in sel]))
                cell[plan + "_n_mean"] = float(np.mean([r["n_group"] for r in sel]))
            per_seed = []
            for seed in DEV_SEEDS:
                hs = {r["plan"]: r["halfwidth"] for r in rows if r["group"] == name and r["N"] == n_tot and r["seed"] == seed}
                per_seed.append(hs["sequential"] < hs["stride"] if name == "L" else hs["stride"] < hs["sequential"])
            cell.update({"group": name, "N": n_tot, "orderings_matching": int(sum(per_seed)), "orderings": len(per_seed)})
            ordering_ok &= all(per_seed)
            table.append(cell)
    summary = {
        "evidence": "actual local execution", "slice": "development", "table_seed": TABLE_SEED,
        "scan_seeds": list(DEV_SEEDS), "p": P, "a": oagg.GRADE_LO, "b": oagg.GRADE_HI, "checkpoints": CHECKPOINTS,
        "true_mean_L": float(true_mean[oagg.GROUP_L]), "true_mean_S": float(true_mean[oagg.GROUP_S]),
        "sd_L": float(vals[gid == oagg.GROUP_L].std()), "sd_S": float(vals[gid == oagg.GROUP_S].std()),
        "table": table, "ordering_all_match": bool(ordering_ok),
        "max_closed_form_err": max(r["closed_form_err"] for r in rows),
        "coverage": sum(r["covered"] for r in rows) / len(rows), "cells": len(rows),
        "seconds": round(time.time() - started, 2),
    }
    with integrity.open_new(summary_path) as f:
        json.dump(summary, f, indent=1)
    print(json.dumps({k: summary[k] for k in ("ordering_all_match", "max_closed_form_err", "coverage", "cells", "seconds")}))


if __name__ == "__main__":
    main()
