"""Accept a case note exported from the bench only if it matches the page data exactly.

Usage: python3 website/tools/check_export.py <note.json>  (run from the package root)
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main(path):
    note = json.load(open(path))
    data_path = next(p for p in (os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")) if os.path.exists(p))
    data = json.load(open(data_path))
    problems = []
    if note.get("schema") != 1 or note.get("kind") != "case-note":
        problems.append("not a case note")
    if note.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 does not match the page data")
    if note.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    known = {c["id"] for c in data["claims"]}
    cases = {c["id"]: c for c in data["cases"]}
    if not note.get("cases"):
        problems.append("no cases")
    used = set()
    for c in note.get("cases", []):
        if cases.get(c.get("id")) != c:
            problems.append(f"case {c.get('id')} differs from the page data")
            continue
        used |= {c["setting_claim"]} | {f["claim"] for f in c["facts"]} | {s["claim"] for s in c["coverage"] if s["claim"]}
    ids = set(note.get("claim_ids", []))
    if not ids <= known:
        problems.append(f"unknown claim ids {sorted(ids - known)}")
    if ids != used:
        problems.append("claim_ids do not match the claims the cases cite")
    for p in problems:
        print("FAIL", p)
    print("case note", "FAIL" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
