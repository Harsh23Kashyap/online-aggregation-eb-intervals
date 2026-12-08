"""Independent validator for results/primary/results.json.

Built from PROTOCOL.md (Data, Evaluation cohort, Methods, Analysis plan) and the
paper's equation (1). It imports nothing from src/ or scripts/: the table, the
orderings, the interval widths, the stopping rule, the coverage counts, the
Wilson intervals and the bootstrap are all recomputed here.

Usage: python validate/validate_primary.py [results.json] [output.json]
"""
import copy
import gzip
import hashlib
import json
import math
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOL = 1e-9

# PROTOCOL.md, Data
TOTAL, N_GROUPS, SIZE_L, SIZE_S, GROUP_S = 1_547_606, 16, 925_596, 15_619, 1
A, B, P, TARGET = 0.0, 4.0, 0.95, 0.05
SEEDS = list(range(10_000, 11_825))
COVER_N = [100, 500, 1000, 5000]
Z = 1.959963984540054  # standard normal 0.975 quantile


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def table(variant):
    """PROTOCOL.md Data: 16 groups (L, S, then 14 groups of 43,314 with the last 43,309), table seed 0."""
    rest = TOTAL - SIZE_L - SIZE_S
    each = -(-rest // 14)
    sizes = [SIZE_L, SIZE_S] + [each] * 13 + [rest - 13 * each]
    g = np.repeat(np.arange(N_GROUPS), sizes)
    mu = (2.6 + 0.8 * np.arange(N_GROUPS) / 15.0)[g]
    rng = np.random.default_rng(0)
    if variant == "lowvar":
        v = np.clip(np.round(rng.normal(mu, 0.6), 1), A, B)
    else:
        v = np.where(rng.random(g.size) < mu / B, B, A)
    return sizes, v[g == GROUP_S]


def hoeffding_n():
    """Equation (1): half-width (b - a) sqrt(ln(2 / (1 - p)) / (2 n)) <= target."""
    return math.ceil((B - A) ** 2 * math.log(2 / (1 - P)) / (2 * TARGET ** 2))


def wilson(k, n):
    ph = k / n
    den = 1 + Z * Z / n
    mid = (ph + Z * Z / (2 * n)) / den
    half = Z * math.sqrt(ph * (1 - ph) / n + Z * Z / (4 * n * n)) / den
    return [mid - half, mid + half]


def recompute(variant, n_h):
    _, s = table(variant)
    mu = float(np.mean(s))
    L = math.log(4 / (1 - P))
    ratios, never, stop_hits = [], 0, 0
    hits = {m: {"eb": 0, "clt": 0, "hoeffding": 0} for m in COVER_N}
    n = np.arange(1, s.size + 1, dtype=float)
    for seed in SEEDS:
        x = np.random.default_rng(seed).permutation(s)
        # centred sums for the prefix variance (a different numerical path from raw second moments)
        c = x - mu
        sc, sc2 = np.cumsum(c), np.cumsum(c * c)
        mean_dev = sc / n
        var = np.zeros_like(n)
        var[1:] = np.maximum((sc2[1:] - n[1:] * mean_dev[1:] ** 2) / (n[1:] - 1), 0.0)
        hw = np.full_like(n, np.inf)
        hw[1:] = np.sqrt(2 * var[1:] * L / n[1:]) + 7 * (B - A) * L / (3 * (n[1:] - 1))
        idx = np.flatnonzero(hw <= TARGET)
        if idx.size == 0:
            never += 1
            ratios.append(0.0)
        else:
            k = int(idx[0])
            ratios.append(n_h / (k + 1))
            stop_hits += abs(mean_dev[k]) <= hw[k]
        for m in COVER_N:
            e = abs(mean_dev[m - 1])
            hits[m]["eb"] += e <= hw[m - 1]
            hits[m]["clt"] += e <= Z * math.sqrt(var[m - 1] / m)
            hits[m]["hoeffding"] += e <= (B - A) * math.sqrt(math.log(2 / (1 - P)) / (2 * m))
    r = np.array(ratios)
    boot = np.median(np.random.default_rng(7).choice(r, size=(2000, r.size), replace=True), axis=1)
    return {"sd_S": float(np.std(s)), "S_size": int(s.size), "ratios": r, "never": never, "stop_hits": stop_hits,
            "hits": hits, "median": float(np.median(r)), "ci": [float(q) for q in np.percentile(boot, [2.5, 97.5])]}


def close(a, b):
    return abs(float(a) - float(b)) <= TOL


def check(res, rec, n_h):
    """Return a list of (name, ok, detail). rec holds the independent recomputation per variant."""
    out = []
    add = lambda name, ok, detail="": out.append((name, bool(ok), detail))
    add("hoeffding_n_needed equals equation (1)", res.get("hoeffding_n_needed") == n_h == 11_805, f"{res.get('hoeffding_n_needed')} vs {n_h}")
    add("p and target match protocol", res.get("p") == P and res.get("target_halfwidth") == TARGET)
    add("seed range matches cohort", res.get("seeds") == [SEEDS[0], SEEDS[-1]], str(res.get("seeds")))
    add("evaluation slice", res.get("slice") == "evaluation")
    R = len(SEEDS)
    for v in ("lowvar", "maxvar"):
        x, c = res.get(v, {}), rec[v]
        add(f"{v}: group S size 15,619", c["S_size"] == SIZE_S)
        add(f"{v}: orderings = cohort size", x.get("orderings") == R == 1825, str(x.get("orderings")))
        add(f"{v}: sd_S", close(x.get("sd_S", -1), c["sd_S"]), f"{x.get('sd_S')} vs {c['sd_S']}")
        add(f"{v}: never_reached", x.get("never_reached") == c["never"], f"{x.get('never_reached')} vs {c['never']}")
        add(f"{v}: ratio_median (primary endpoint for lowvar)", close(x.get("ratio_median", -1), c["median"]), f"{x.get('ratio_median')} vs {c['median']}")
        ci = x.get("ratio_median_ci95", [None, None])
        add(f"{v}: bootstrap ci95", len(ci) == 2 and all(close(a, b) for a, b in zip(ci, c["ci"])), f"{ci} vs {c['ci']}")
        add(f"{v}: ci95 ordered and brackets median", ci[0] <= x.get("ratio_median", -1) <= ci[1])
        add(f"{v}: ratio_min", close(x.get("ratio_min", -1), c["ratios"].min()))
        add(f"{v}: ratio_max", close(x.get("ratio_max", -1), c["ratios"].max()))
        add(f"{v}: min <= median <= max", x.get("ratio_min", 1) <= x.get("ratio_median", 0) <= x.get("ratio_max", -1))
        stop = c["stop_hits"] / max(R - c["never"], 1)
        add(f"{v}: coverage_at_stop_eb", close(x.get("coverage_at_stop_eb", -1), stop), f"{x.get('coverage_at_stop_eb')} vs {stop}")
        cov = x.get("coverage", {})
        add(f"{v}: coverage keys are n = 100, 500, 1000, 5000", sorted(cov, key=int) == [str(m) for m in COVER_N])
        for m in COVER_N:
            for meth in ("eb", "clt", "hoeffding"):
                cell = cov.get(str(m), {}).get(meth, {})
                k = c["hits"][m][meth]
                rate = cell.get("rate", -1)
                add(f"{v}: coverage n={m} {meth} rate", close(rate, k / R) and abs(rate * R - round(rate * R)) < 1e-6, f"{rate} vs {k}/{R}")
                w = cell.get("wilson95", [None, None])
                add(f"{v}: coverage n={m} {meth} wilson95", len(w) == 2 and all(close(a, b) for a, b in zip(w, wilson(k, R))))
    lv, mv = res.get("lowvar", {}), res.get("maxvar", {})
    h1 = lv.get("ratio_median", 0) >= 2 and lv.get("ratio_median_ci95", [0])[0] >= 2
    add("H1 decision recomputed from the analysis plan matches recomputed data", h1 == (rec["lowvar"]["median"] >= 2 and rec["lowvar"]["ci"][0] >= 2))
    mech = mv.get("ratio_median", 9) <= 1 and mv.get("ratio_median_ci95", [9, 9])[1] <= 1
    add("mechanism decision matches recomputed data", mech == (rec["maxvar"]["median"] <= 1 and rec["maxvar"]["ci"][1] <= 1))
    return out


def corruptions(res):
    """Planted corruptions of results.json; each must make check() fail."""
    cs = []
    c = copy.deepcopy(res); c["lowvar"]["ratio_median_ci95"] = c["lowvar"]["ratio_median_ci95"][::-1]
    cs.append(("reorder: swap the two bootstrap bounds for lowvar", c))
    c = copy.deepcopy(res); c["lowvar"], c["maxvar"] = c["maxvar"], c["lowvar"]
    cs.append(("reorder: swap the lowvar and maxvar blocks", c))
    c = copy.deepcopy(res); c["lowvar"]["ratio_median"] += 1e-4
    cs.append(("score change: lowvar ratio_median + 1e-4", c))
    c = copy.deepcopy(res); c["maxvar"]["coverage"]["1000"]["eb"]["rate"] = 1.0
    cs.append(("score change: maxvar eb coverage at n=1000 set to 1.0", c))
    c = copy.deepcopy(res); c["lowvar"]["orderings"] = 1824
    cs.append(("membership change: orderings 1824", c))
    c = copy.deepcopy(res); c["seeds"] = [10_000, 11_823]
    cs.append(("membership change: seed range ends at 11,823", c))
    c = copy.deepcopy(res); cv = c["lowvar"]["coverage"]["100"]; cv["eb"], cv["clt"] = cv["clt"], cv["eb"]
    cs.append(("label flip: eb and clt coverage at n=100 swapped", c))
    c = copy.deepcopy(res); cv = c["maxvar"]["coverage"]["100"]; cv["hoeffding"], cv["eb"] = cv["eb"], cv["hoeffding"]
    cs.append(("label flip: hoeffding and eb coverage at n=100 swapped (maxvar)", c))
    return cs


def main():
    rel = sys.argv[1] if len(sys.argv) > 1 else "results/primary/results.json"
    out_rel = sys.argv[2] if len(sys.argv) > 2 else "results/primary-validation.json"
    path = os.path.join(PKG, rel)
    res = json.load(open(path))
    n_h = hoeffding_n()
    rec = {v: recompute(v, n_h) for v in ("lowvar", "maxvar")}
    checks = check(res, rec, n_h)
    # integrity: seal hashes and receipt
    seal = json.load(open(os.path.join(PKG, "results/freeze.json")))
    bad = [f for f, d in seal["files"].items() if sha256(os.path.join(PKG, f)) != d]
    checks.append(("sealed files unchanged (sha256)", not bad, ", ".join(bad)))
    if rel == "results/primary/results.json":
        rc = json.load(gzip.open(os.path.join(PKG, "results/primary-receipt.json.gz")))
        printed = json.loads(rc["stdout"].strip().splitlines()[-1])
        same = all(close(printed[v]["ratio_median"], res[v]["ratio_median"]) and printed[v]["never_reached"] == res[v]["never_reached"] for v in printed)
        checks.append(("receipt exit 0 and its printed medians equal results.json", rc["returncode"] == 0 and same, ""))
        prog = [json.loads(line) for line in open(os.path.join(PKG, "results/primary/progress.jsonl"))]
        checks.append(("progress.jsonl has one line per variant", [p["variant"] for p in prog] == ["lowvar", "maxvar"], ""))
    ctests = []
    for name, bad_res in corruptions(res):
        failed = [n for n, ok, _ in check(bad_res, rec, n_h) if not ok]
        ctests.append({"name": name, "rejected": bool(failed), "failed_checks": failed[:3]})
    passed = all(ok for _, ok, _ in checks)
    record = {
        "validator": "validate/validate_primary.py",
        "inputs": {rel: sha256(path), "PROTOCOL.md": sha256(os.path.join(PKG, "PROTOCOL.md"))},
        "passed": passed,
        "n_checks": len(checks), "n_failed": sum(not ok for _, ok, _ in checks),
        "checks": [{"name": n, "ok": ok, "detail": d} for n, ok, d in checks],
        "corruption_tests": ctests,
        "recomputed": {"primary_endpoint": rec["lowvar"]["median"], "primary_endpoint_ci95": rec["lowvar"]["ci"],
                       "maxvar_median_ratio": rec["maxvar"]["median"], "maxvar_ci95": rec["maxvar"]["ci"],
                       "hoeffding_n_needed": n_h},
    }
    out = os.path.join(PKG, out_rel)
    with open(out, "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"passed": passed, "failed": [n for n, ok, _ in checks if not ok],
                      "rejected": f"{sum(t['rejected'] for t in ctests)}/{len(ctests)}", "recomputed": record["recomputed"]}))
    sys.exit(0 if passed and all(t["rejected"] for t in ctests) else 1)


if __name__ == "__main__":
    main()
