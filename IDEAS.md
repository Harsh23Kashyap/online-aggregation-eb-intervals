# Ideas

## Candidates

1. Variance-adaptive conservative interval. Replace equation (1) with a two-sided empirical Bernstein bound for the small group under index striding, and measure tuples needed to reach a fixed half-width and the empirical coverage. Mechanism: the bound's leading term uses the sample variance instead of the worst-case range.
2. Coverage audit of the large-sample interval. Measure how often equation (3) misses the true group mean for group S at n = 50 to 5,000 under index striding, on a low-variance and a two-point (0 or 4) table. Mechanism: the normal approximation is poor at small n for bounded, skewed or discrete values.
3. Width-targeted stride weights. Set the round-robin weights so every group's interval reaches a common half-width at the same time, using the current interval width per group, and compare total tuples against equal weights. Mechanism: equal weights over-sample groups whose interval is already narrow.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is the one this paper cites for its interval formulas: P. J. Haas, Large-sample and deterministic confidence intervals for online aggregation, IBM Research Report RJ 10050, 1996. It was not read, so candidate 1 may already appear there or in later online-aggregation work. The empirical Bernstein bound itself is from Maurer and Pontil, COLT 2009 (https://arxiv.org/abs/0907.3740); this package does not claim it is new, only tests it in the paper's index-striding setting.

## Chosen hypothesis

Candidate 1, with candidate 2's coverage measure as a secondary.

Under equal-weight index striding on the synthetic table, group S, p = 0.95, a = 0, b = 4:

- H1 (low-variance table, grade standard deviation about 0.6): the median ratio of S tuples equation (1) needs to reach half-width 0.05 (11,805) to the tuples the empirical Bernstein interval needs is at least 2, with empirical coverage at or above 0.95.
- Mechanism check (maximum-variance table, grades only 0 or 4): the same ratio is at most 1, because the sample variance is near the worst case and the extra 1/n range term makes the empirical Bernstein interval wider.

These outcomes can be told apart: a variance-driven effect gives a ratio of 2 or more on the first table and at most 1 on the second; an artifact that shortens every interval (for example a coding error that drops the range term) would give a ratio above 1 on both tables and show low coverage.
