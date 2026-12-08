"""Compare the clean rerun with the first run, field by field, under PROTOCOL.md Rerun tolerance (1e-9)."""
import hashlib
import json
import os

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A, B = "results/primary/results.json", "results/rerun/ws/results/primary/results.json"
EXCLUDED = {"seconds"}


def leaves(x, path=""):
    if isinstance(x, dict):
        for k, v in x.items():
            if k not in EXCLUDED:
                yield from leaves(v, f"{path}.{k}" if path else k)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from leaves(v, f"{path}[{i}]")
    else:
        yield path, x


a = dict(leaves(json.load(open(os.path.join(PKG, A)))))
b = dict(leaves(json.load(open(os.path.join(PKG, B)))))
diffs = [{"field": k, "first": a.get(k), "rerun": b.get(k)} for k in sorted(set(a) | set(b))
         if k not in a or k not in b or (isinstance(a[k], (int, float)) and not isinstance(a[k], bool) and abs(a[k] - b[k]) > 1e-9)
         or (not isinstance(a[k], (int, float)) and a[k] != b[k])]
rec = {
    "label": "clean rerun",
    "environment": "same locked environment (environment/.venv from environment/uv.lock, numpy 2.3.5), no new build; "
                   "python -B -I with PYTHONDONTWRITEBYTECODE=1 and PYTHONNOUSERSITE=1; sealed files copied into a new "
                   "directory results/rerun/ws with no __pycache__; seal check inside the runner passed",
    "commands": ["cd ../../toolkit && python3 -m prt heavy -- /usr/bin/env "
                 "PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 PYTHONPATH=<toolkit> <pkg>/environment/.venv/bin/python -B -I "
                 "-c \"runpy.run_path('<pkg>/results/rerun/ws/scripts/run_primary.py', run_name='__main__')\""],
    "methods_rerun": ["empirical Bernstein (treatment)", "equation (1) Hoeffding (control)", "equation (3) large-sample (secondary)"],
    "variants": ["lowvar", "maxvar"],
    "inputs_sha256": {p: hashlib.sha256(open(os.path.join(PKG, p), "rb").read()).hexdigest() for p in (A, B)},
    "compared": sorted(set(a) | set(b)),
    "n_compared": len(set(a) | set(b)),
    "excluded_fields": sorted(EXCLUDED),
    "tolerances": {"numeric": 1e-9, "other": "exact"},
    "matched": not diffs,
    "differences": diffs,
}
with open(os.path.join(PKG, "results/rerun.json"), "x") as f:
    json.dump(rec, f, indent=1)
print(rec["matched"], rec["n_compared"], len(diffs))
