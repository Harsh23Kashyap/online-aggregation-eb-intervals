# Protocol: variance-adaptive intervals for the small group under index striding

## Status at registration

UNRUN; locally frozen on 2026-12-06 by `python3 -m prt seal` (results/freeze.json). Development slice used before the seal: table seed 0, ordering seeds 0 to 19 (results/exposure-ledger.md). Baseline within tolerance (BASELINE_FIDELITY.md).

## Question

In the setting of Hellerstein, Haas and Wang (SIGMOD 1997), Query 5, does a variance-adaptive interval with a finite-sample guarantee let the small group S reach a usable interval with fewer tuples than the conservative interval of equation (1), without losing coverage?

## Hypothesis

H1: on the low-variance table, under equal-weight index striding, at p = 0.95 with a = 0 and b = 4, the median over orderings of (tuples equation (1) needs for half-width 0.05) / (tuples the two-sided empirical Bernstein interval needs) is at least 2, and empirical Bernstein coverage is at least 0.95.

Mechanism check: on the maximum-variance table (grades 0 or 4 only), the same median ratio is at most 1.

## Data

Synthetic table from src/oagg.py make_table(seed=0, variant): 1,547,606 rows, 16 groups, L = 925,596, S = 15,619, the other 14 groups 43,314 rows each except one of 43,309. Variant lowvar: per-group mean 2.6 + 0.8 g / 15 for g = 0 to 15, normal with standard deviation 0.6, rounded to 0.1, clipped to [0, 4]; group S standard deviation 0.599. Variant maxvar: value 4 with probability mean / 4, else 0; group S standard deviation 1.889. The original enrollment table is not available.

## Evaluation cohort

Independent unit: one random within-group ordering of group S's 15,619 values, which is what equal-weight index striding with rows in random order delivers for S. Cohort: ordering seeds 10,000 to 11,824 (R = 1,825) for each table variant, fixed now and disjoint from the development seeds 0 to 19. R = 1,825 is the smallest R for which the 95% normal half-width of a coverage estimate at 0.95, 1.96 x sqrt(0.95 x 0.05 / R), is at most 0.010 (the precision floor).

## Methods

For each ordering, compute prefix means and unbiased prefix variances. Treatment: two-sided empirical Bernstein half-width sqrt(2 V ln(4 / (1 - p)) / n) + 7 (b - a) ln(4 / (1 - p)) / (3 (n - 1)) (Maurer and Pontil 2009, Theorem 4, with delta split across the two tails). Record the first n >= 2 at which it is at most 0.05. Runner: scripts/run_primary.py; library: src/oagg.py; tests: tests/test_oagg.py.

## Control

Equation (1), the paper's conservative interval with the same a, b and p, which needs n = 11,805 for half-width 0.05 independent of the data. It is the strongest equally informed control: it uses the same a priori bounds and holds a guarantee for every n. The large-sample interval of equation (3) is reported as a secondary, not as a control, because it carries no guarantee.

## Primary endpoint

Median ratio 11,805 / n_EB across the 1,825 orderings of the lowvar table. Target: at least 2.0. An ordering where the empirical Bernstein interval never reaches 0.05 within 15,619 tuples scores ratio 0.

## Analysis plan

- Independent unit: ordering; no clustering, since every ordering uses the same fixed table (table-to-table variation is out of scope and listed under Validation scope).
- Interval for the median ratio: percentile bootstrap, 2,000 resamples, generator seed 7.
- Minimum detectable effect: development orderings gave a median ratio of 4.45 with standard deviation 0.056 over 20 orderings (results/dev-power.json); at R = 1,825 the standard error of the median is about 0.002, far below the distance from 2.0 and from the tie band.
- Discordant-pair floor: not applicable; both intervals are computed on the same ordering, and the ratio is a paired quantity by construction.
- Tie: median ratio within 0.9 to 1.1 on lowvar.
- Coverage: rate at which each interval contains the true group mean at n = 100, 500, 1,000 and 5,000, with Wilson 95% intervals; empirical Bernstein coverage also at its stopping point.
- H1 supported: lowvar median ratio >= 2.0 with bootstrap lower bound >= 2.0, and the Wilson upper bound of empirical Bernstein coverage >= 0.95 at all 4 values of n and at the stopping point.
- Mechanism check passes: maxvar median ratio <= 1.0 with bootstrap upper bound <= 1.0.
- Inconclusive: the bootstrap interval for the lowvar ratio contains 2.0, or the mechanism check fails while H1 holds (the effect would then not be attributed to variance).
- Refuted: lowvar median ratio below 2.0 with bootstrap upper bound below 2.0, or coverage failure as defined above.

## Secondary measures

- Large-sample interval coverage (equation 3) for group S at n = 100, 500, 1,000 and 5,000 on both variants.
- Equation (1) coverage at the same n.
- Minimum and maximum ratio across orderings; count of orderings that never reach 0.05.

## Costs

CPU only. Estimated under 1 minute of wall time for both variants (development: under 2 seconds for 20 orderings). Run through `python3 -m prt heavy`. No network, no credentials.

## Rerun tolerance

The run is deterministic given the seeds and numpy 2.3.5. A clean rerun must reproduce every reported ratio and coverage rate exactly; any difference above 1e-9 is a discrepancy to investigate.

## Failure handling

A failed or interrupted run keeps its log and receipt. A fix to code after the seal is written as AMENDMENT-1.md with the reason, a new seal and a new results directory; the first results are never overwritten. If H1 is refuted the result is reported as refuted.

## Validation scope

- Covers: one synthetic table per variant, equal-weight striding, group S, p = 0.95, a = 0, b = 4, target 0.05.
- Does not cover: the original enrollment data, other grade distributions, unequal stride weights, wall-clock time or I/O cost, joins, the large group L, or sampling-without-replacement corrections (both bounds are applied in their with-replacement form, which the coverage measurement checks empirically).

## Unrun

- The primary run itself: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_primary.py`
- A literature search for variance-adaptive intervals in online aggregation (quick depth), including the cited Haas 1996 report.
- Candidate 3 (width-targeted stride weights).
