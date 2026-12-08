# Claims

Every sentence and number intended for the site or the email, with its evidence label and pointers. Source of truth: claims.json.

## C1

On the low-variance table, the two-sided empirical Bernstein interval reached half-width 0.05 for group S with a median of 4.470 times fewer tuples than equation (1), across 1,825 orderings (bootstrap 95% interval 4.468 to 4.473).

- Label: actual local execution
- Evidence: results/primary/results.json#/lowvar/ratio_median, results/primary/results.json#/lowvar/ratio_median_ci95, results/primary/results.json#/lowvar/orderings, PROTOCOL.md
- Display values: 0.05, 4.470, 1,825, 95%, 4.468, 4.473

## C2

The ratio ranged from 4.294 to 4.640, and the empirical Bernstein interval reached 0.05 in 1,825 of 1,825 orderings.

- Label: actual local execution
- Evidence: results/primary/results.json#/lowvar/ratio_min, results/primary/results.json#/lowvar/ratio_max, results/primary/results.json#/lowvar/never_reached
- Display values: 4.294, 4.640, 1,825

## C3

Empirical Bernstein coverage of the true group mean was 1,825 of 1,825 at n = 100, 500, 1,000 and 5,000 and at the stopping point (Wilson 95% interval 0.998 to 1.0).

- Label: actual local execution
- Evidence: results/primary/results.json#/lowvar/coverage, results/primary/results.json#/lowvar/coverage_at_stop_eb
- Display values: 1,825, 100, 500, 1,000, 5,000, 95%, 0.998, 1.0

## C4

Equation (1), the control, needs 11,805 tuples for half-width 0.05 whatever the data, and covered the mean in 1,825 of 1,825 orderings at all 4 values of n.

- Label: actual local execution
- Evidence: results/primary/results.json#/hoeffding_n_needed, results/primary/results.json#/lowvar/coverage/100/hoeffding/rate, results/primary/results.json#/lowvar/coverage/5000/hoeffding/rate
- Display values: (1), 11,805, 0.05, 1,825, 4

## C5

On the maximum-variance table (group S standard deviation 1.889), the median ratio was 0.837 (bootstrap 95% interval 0.8369 to 0.8371), so the saving comes from low variance.

- Label: actual local execution
- Evidence: results/primary/results.json#/maxvar/ratio_median, results/primary/results.json#/maxvar/ratio_median_ci95, results/primary/results.json#/maxvar/sd_S
- Display values: 1.889, 0.837, 95%, 0.8369, 0.8371

## C6

The protocol's target was a median ratio of at least 2.0 with the mechanism check at or below 1.0; H1 is supported.

- Label: locally frozen
- Evidence: PROTOCOL.md, results/freeze.json
- Display values: 2.0, 1.0, 1

## C7

Group S has 15,619 of 1,547,606 rows in the synthetic table, with standard deviation 0.599 on the low-variance table; bounds a = 0 and b = 4, p = 0.95.

- Label: actual local execution
- Evidence: PROTOCOL.md, results/primary/results.json#/lowvar/sd_S, results/primary/results.json#/p
- Display values: 15,619, 1,547,606, 0.599, 0, 4, 0.95

## C8

The reimplementation of equation (1) matched the ordering in the paper's Figures 6 and 7 in 280 of 280 comparisons at 7 checkpoints over 20 development orderings, and 560 of 560 intervals contained the true mean.

- Label: actual local execution
- Evidence: results/baseline/dev-summary.json#/ordering_all_match, results/baseline/dev-summary.json#/coverage, BASELINE_FIDELITY.md
- Display values: (1), 6, 7, 280, 20, 560

## C9

Equation (3) covered the group S mean in 94.6%, 95.5%, 95.9% and 97.9% of 1,825 orderings at n = 100, 500, 1,000 and 5,000; at n = 100 its Wilson interval is 0.935 to 0.956.

- Label: actual local execution
- Evidence: results/primary/results.json#/lowvar/coverage/100/clt, results/primary/results.json#/lowvar/coverage/500/clt/rate, results/primary/results.json#/lowvar/coverage/1000/clt/rate, results/primary/results.json#/lowvar/coverage/5000/clt/rate
- Display values: (3), 94.6%, 95.5%, 95.9%, 97.9%, 1,825, 100, 500, 1,000, 5,000, 0.935, 0.956

## C10

On the maximum-variance table the empirical Bernstein interval missed the true mean in 1 of 1,825 orderings at n = 1,000 and 5,000 (coverage 0.9995).

- Label: actual local execution
- Evidence: results/primary/results.json#/maxvar/coverage/1000/eb/rate, results/primary/results.json#/maxvar/coverage/5000/eb/rate
- Display values: 1, 1,825, 1,000, 5,000, 0.9995

## C11

A separately implemented validator passed 81 of 81 checks and rejected 8 of 8 planted corruptions.

- Label: separately implemented local validation
- Evidence: results/primary-validation.json#/n_checks, results/primary-validation.json#/corruption_tests
- Display values: 81, 8

## C12

A clean rerun from the sealed files compared 97 fields at tolerance 1e-9 and found 0 differences.

- Label: clean rerun
- Evidence: results/rerun.json#/n_compared, results/rerun.json#/differences
- Display values: 97, 1e-9, 0

## C13

Not done: a literature search for variance-adaptive intervals in online aggregation, width-targeted stride weights, and a rerun of the unit tests.

- Label: unrun
- Evidence: PROTOCOL.md, CONTINUATION.md
