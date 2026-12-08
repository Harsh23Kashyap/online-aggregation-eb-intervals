"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
RESULTS = "results/primary/results.json"
CHECKPOINTS = ["100", "500", "1000", "5000"]
CHECKPOINT_LABELS = {"100": "100", "500": "500", "1000": "1,000", "5000": "5,000"}

# Each fact is rebuilt from results.json by pointer and format, so check_projection.py can recompute it.
CASES = [
    {"id": "lowvar-eb", "table": "Low-variance table", "method": "Empirical Bernstein interval (our extension)",
     "setting_claim": "C7", "setting": "Group S, 15,619 of 1,547,606 rows, standard deviation 0.599, bounds 0 to 4",
     "facts": [
         {"label": "Median times fewer tuples than equation (1)", "claim": "C1", "parts": [["lowvar/ratio_median", "f3"]], "tmpl": "{0}"},
         {"label": "Bootstrap 95% interval of that median", "claim": "C1", "parts": [["lowvar/ratio_median_ci95/0", "f3"], ["lowvar/ratio_median_ci95/1", "f3"]], "tmpl": "{0} to {1}"},
         {"label": "Range over orderings", "claim": "C2", "parts": [["lowvar/ratio_min", "f3"], ["lowvar/ratio_max", "f3"]], "tmpl": "{0} to {1}"},
     ],
     "coverage": {"claim": "C3", "path": "lowvar/coverage/{n}/eb/rate", "fmt": "covered"}},
    {"id": "lowvar-eq1", "table": "Low-variance table", "method": "Equation (1), the paper's conservative interval (control)",
     "setting_claim": "C7", "setting": "Group S, 15,619 of 1,547,606 rows, standard deviation 0.599, bounds 0 to 4",
     "facts": [
         {"label": "Tuples needed for half-width 0.05", "claim": "C4", "parts": [["hoeffding_n_needed", "int"]], "tmpl": "{0}"},
     ],
     "coverage": {"claim": "C4", "path": "lowvar/coverage/{n}/hoeffding/rate", "fmt": "covered"}},
    {"id": "lowvar-eq3", "table": "Low-variance table", "method": "Equation (3), the paper's large-sample interval",
     "setting_claim": "C7", "setting": "Group S, 15,619 of 1,547,606 rows, standard deviation 0.599, bounds 0 to 4",
     "facts": [
         {"label": "Wilson 95% interval of coverage at n = 100", "claim": "C9", "parts": [["lowvar/coverage/100/clt/wilson95/0", "f3"], ["lowvar/coverage/100/clt/wilson95/1", "f3"]], "tmpl": "{0} to {1}"},
     ],
     "coverage": {"claim": "C9", "path": "lowvar/coverage/{n}/clt/rate", "fmt": "pct1"}},
    {"id": "maxvar-eb", "table": "Maximum-variance table", "method": "Empirical Bernstein interval (mechanism check)",
     "setting_claim": "C5", "setting": "Group S with every grade at one of the two bounds, standard deviation 1.889",
     "facts": [
         {"label": "Median times fewer tuples than equation (1)", "claim": "C5", "parts": [["maxvar/ratio_median", "f3"]], "tmpl": "{0}"},
         {"label": "Bootstrap 95% interval of that median", "claim": "C5", "parts": [["maxvar/ratio_median_ci95/0", "f4"], ["maxvar/ratio_median_ci95/1", "f4"]], "tmpl": "{0} to {1}"},
     ],
     "coverage": {"claim": "C10", "path": "maxvar/coverage/{n}/eb/rate", "fmt": "missed", "only": ["1000", "5000"]}},
]


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def lookup(doc, pointer):
    for key in pointer.split("/"):
        doc = doc[int(key)] if isinstance(doc, list) else doc[key]
    return doc


def fmt(value, kind, orderings):
    if kind == "f3":
        return f"{value:.3f}"
    if kind == "f4":
        return f"{value:.4f}"
    if kind == "int":
        return f"{value:,}"
    if kind == "pct1":
        return f"{value * 100:.1f}%"
    if kind == "covered":
        return f"{round(value * orderings):,} of {orderings:,}"
    if kind == "missed":
        return f"{orderings - round(value * orderings):,} of {orderings:,} missed (coverage {value:.4f})"
    raise ValueError(kind)


def project(results, claims):
    orderings = results["lowvar"]["orderings"]
    assert orderings == results["maxvar"]["orderings"]
    cases = []
    for spec in CASES:
        facts = []
        for f in spec["facts"]:
            parts = [fmt(lookup(results, p), k, orderings) for p, k in f["parts"]]
            facts.append({"label": f["label"], "claim": f["claim"], "value": f["tmpl"].format(*parts), "source": [RESULTS + "#/" + p for p, _ in f["parts"]]})
        cov = spec["coverage"]
        series = []
        for n in CHECKPOINTS:
            if n not in cov.get("only", CHECKPOINTS):
                series.append({"n": CHECKPOINT_LABELS[n], "value": None, "claim": None, "source": None})
                continue
            path = cov["path"].format(n=n)
            series.append({"n": CHECKPOINT_LABELS[n], "value": fmt(lookup(results, path), cov["fmt"], orderings), "claim": cov["claim"], "source": RESULTS + "#/" + path})
        for f in facts + [s for s in series if s["claim"]]:
            assert f["claim"] in claims, f["claim"]
        cases.append({"id": spec["id"], "table": spec["table"], "method": spec["method"], "setting": spec["setting"], "setting_claim": spec["setting_claim"], "facts": facts, "coverage": series})
    return cases


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    results = json.load(open(os.path.join(PKG, RESULTS)))
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "label", "display_values")} for c in claims],
            "results_sha256": sha256(os.path.join(PKG, RESULTS)),
            "chart": {"lowvar_median": results["lowvar"]["ratio_median"], "lowvar_min": results["lowvar"]["ratio_min"],
                      "lowvar_max": results["lowvar"]["ratio_max"], "maxvar_median": results["maxvar"]["ratio_median"]},
            "cases": project(results, {c["id"] for c in claims})}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
