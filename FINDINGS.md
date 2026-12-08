# Findings

Paper: Hellerstein, Haas and Wang, Online Aggregation, SIGMOD 1997. Setting: Query 5, the small group S (15,619 of 1,547,606 rows) under equal-weight index striding, p = 0.95, grade bounds a = 0 and b = 4, target half-width 0.05. All runs are on a synthetic table; the original enrollment table is not available.

## Primary result

On the low-variance table (group S standard deviation 0.599), the two-sided empirical Bernstein interval reached half-width 0.05 with a median of 4.470 times fewer tuples than equation (1), the paper's conservative interval, across 1,825 of 1,825 orderings (bootstrap 95% interval 4.468 to 4.473, range 4.294 to 4.640). It reached 0.05 in all 1,825 orderings. The protocol's target was a median ratio of at least 2.0, so H1 is supported. Evidence label: actual local execution, sealed protocol, first run kept.

Coverage of the true group mean by the empirical Bernstein interval was 1,825 of 1,825 at n = 100, 500, 1,000 and 5,000 and at the stopping point (Wilson 95% interval 0.998 to 1.0 at each n).

## Control

Equation (1) needs 11,805 tuples for half-width 0.05 whatever the data, and its coverage was 1,825 of 1,825 at all 4 values of n on the low-variance table. The ratio above is 11,805 divided by the empirical Bernstein stopping point of each ordering.

## Mechanism check

On the maximum-variance table (grades 0 or 4 only, group S standard deviation 1.889), the median ratio was 0.837 (bootstrap 95% interval 0.8369 to 0.8371) across 1,825 orderings, at or below the protocol's bound of 1.0. So the saving comes from low variance: when the variance is near its maximum for the bounds, the empirical Bernstein interval needs more tuples than equation (1), not fewer.

## Baseline against the paper

Before the extension, the reimplementation of equation (1) was checked against the ordering in the paper's Figures 6 and 7 on 20 development orderings: the paper's ordering held in 280 of 280 comparisons (group L narrower under the sequential scan, group S narrower under striding, at all 7 checkpoints), and 560 of 560 equation (1) intervals contained the true group mean. The axis is tuples retrieved, not seconds, so the paper's timings were not compared.

## Secondary: the large-sample interval

Equation (3), which carries no finite-sample guarantee, covered the group S mean on the low-variance table in 94.6%, 95.5%, 95.9% and 97.9% of 1,825 orderings at n = 100, 500, 1,000 and 5,000. At n = 100 the Wilson interval is 0.935 to 0.956, so it does not establish 95% coverage there.

## What failed

Nothing in the sealed plan failed. On the maximum-variance table the empirical Bernstein interval missed the true mean in 1 of 1,825 orderings at n = 1,000 and at n = 5,000 (coverage 0.9995), which is above the nominal 0.95.

## Checks on the result

- A separately implemented validator that imports no producer code rebuilt the table and the orderings from the protocol and passed 81 of 81 checks, recomputing the primary median ratio to the same value. It rejected 8 of 8 planted corruptions.
- A clean rerun from the sealed files compared 97 fields at tolerance 1e-9 and found 0 differences.

## Limits

- One synthetic table per variant, built from recorded choices (a = 0, b = 4, grade standard deviation 0.6) that the paper does not state. Table-to-table variation is not measured.
- Only group S, only equal-weight striding, only p = 0.95 and half-width 0.05.
- The measure is tuples retrieved. Wall-clock time, I/O cost and joins are out of scope.
- Both intervals are applied in their with-replacement form; the coverage counts check this empirically but do not prove it.
- The empirical Bernstein bound is from Maurer and Pontil (2009), Theorem 4, split across two tails. Whether later online aggregation work already uses such intervals was not searched.

## Unrun

- A literature search for variance-adaptive intervals in online aggregation, including the cited Haas 1996 report RJ 10050.
- Width-targeted stride weights (candidate 3 in IDEAS.md).
- The unit tests in tests/test_oagg.py were not rerun in the rerun stage. Command: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python -m pytest ./tests/test_oagg.py`
