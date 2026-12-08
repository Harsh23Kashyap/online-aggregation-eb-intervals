"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
import project_data  # noqa: E402

PKG = project_data.PKG
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")
NUM = re.compile(r"\d[\d,]*(?:\.\d+)?%?")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    results = json.load(open(os.path.join(PKG, project_data.RESULTS)))
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif any(src[k] != c[k] for k in ("text", "label", "display_values")):
            problems.append(f"claim {c['id']} differs from claims.json")
    if data["results_sha256"] != project_data.sha256(os.path.join(PKG, project_data.RESULTS)):
        problems.append("results_sha256 differs")
    if data["cases"] != project_data.project(results, set(claims)):
        problems.append("cases differ from a fresh projection of results.json")
    for key, ptr in (("lowvar_median", "lowvar/ratio_median"), ("lowvar_min", "lowvar/ratio_min"), ("lowvar_max", "lowvar/ratio_max"), ("maxvar_median", "maxvar/ratio_median")):
        if data["chart"][key] != project_data.lookup(results, ptr):
            problems.append(f"chart {key} differs")
    for case in data["cases"]:
        shown = [(f["value"], f["claim"]) for f in case["facts"]] + [(s["value"], s["claim"]) for s in case["coverage"] if s["claim"]]
        shown.append((case["setting"], case["setting_claim"]))
        for value, cid in shown:
            backed = " ".join(claims[cid]["display_values"])
            for tok in NUM.findall(value):
                if tok not in backed:
                    problems.append(f"{case['id']}: {tok} not in {cid} display_values")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the content")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
