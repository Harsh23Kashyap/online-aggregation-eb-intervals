# Variance-adaptive intervals for online aggregation

This project reimplements the running confidence intervals from Online Aggregation (Hellerstein, Haas and Wang, SIGMOD 1997) on a synthetic table and measures one extension: a two-sided empirical Bernstein interval in place of the paper's conservative interval, equation (1).

## Question

For the small group S (15,619 of 1,547,606 rows) under equal-weight index striding, p = 0.95 and grades bounded in 0 to 4, does the empirical Bernstein interval reach half-width 0.05 with at least 2 times fewer tuples than equation (1), while still covering the true group mean in at least 95% of orderings?

## Finding

- On the low-variance table (group S standard deviation 0.599), the median ratio of tuples needed was 4.470 (equation (1) tuples divided by empirical Bernstein tuples) over 1,825 orderings, bootstrap 95% interval 4.468 to 4.473, range 4.294 to 4.640. Coverage was 1,825 of 1,825 at n = 100, 500, 1,000 and 5,000 and at the stopping point.
- Control: equation (1) needs 11,805 tuples for half-width 0.05 whatever the data. Its coverage was 1,825 of 1,825 at all 4 values of n.
- Mechanism check: on the maximum-variance table (grades 0 or 4 only), the median ratio was 0.837 over 1,825 orderings. The saving comes from low variance and reverses when the variance is near its bound.
- Main limit: the table is synthetic and its spread is our choice, not the paper's. The 4.470 factor belongs to that spread.

## Reproduced, extended, built

- Reproduced: the ordering of equation (1) widths in the paper's Figures 6 and 7 (group L narrower under the sequential scan, group S narrower under striding) held in 280 of 280 comparisons on 20 development orderings, with 560 of 560 intervals covering the true mean. The axis is tuples retrieved, not seconds.
- Extended and measured: the empirical Bernstein interval against equation (1) under a sealed protocol (PROTOCOL.md), first run kept.
- Secondary: equation (3), the large-sample interval, covered the group S mean in 94.6%, 95.5%, 95.9% and 97.9% of 1,825 orderings at the 4 values of n.
- Application: a static site that lets a reader pick one of 4 measured cases, compare it with equation (1), replay 4 checkpoints and export a case note.

FINDINGS.md has the full numbers; CLAIMS.md and claims.json trace each one to its file.

## Install and run

Needs uv 0.11 or later, Python 3, and Node with npm.

```
cd environment && uv sync --frozen && cd ..
environment/.venv/bin/python -m pytest -q tests
environment/.venv/bin/python validate/validate_primary.py results/primary/results.json "$(mktemp -d)/validation.json"
```

The primary run is scripts/run_primary.py; it refuses to overwrite results/primary/results.json. The clean rerun and its comparison are recorded in results/rerun.json (97 fields, 0 differences at 1e-9).

Site:

```
cd website && npm ci && npm run build && npm run check && npm run preview
```

## Evidence labels

- Primary and mechanism results: actual local execution, locally frozen protocol.
- Validator: separately implemented local validation, 81 of 81 checks, 8 of 8 planted corruptions rejected.
- Rerun: clean rerun, same locked environment.
- Site: locally QA checked, 39 of 39 checks.
- Hosting: awaiting deployment.

## Limits

- One synthetic table per variant; table-to-table variation is not measured.
- Only group S, equal-weight striding, p = 0.95 and half-width 0.05.
- Tuples retrieved only; wall-clock time, I/O and joins are out of scope.
- Both intervals are applied in their with-replacement form; coverage counts check this empirically but do not prove it.
- Prior use of empirical Bernstein intervals in online aggregation was not searched.

## Licenses and credits

Our code is MIT (LICENSE). The paper is by Hellerstein, Haas and Wang (SIGMOD 1997); its PDF is not redistributed. The empirical Bernstein bound is Maurer and Pontil (2009), Theorem 4. See DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

Written with help from AI tools; every number was produced by the code in this repository. This project is independent and not affiliated with or endorsed by the paper's authors or their institutions.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
