# Gap analysis: Online Aggregation (SIGMOD 1997)

## Demonstrated

- The paper shows running AVG estimates with running confidence intervals over a 1,547,606 row enrollment table with 16 colleges, on Postgres95 1.3 (Section 5).
- Query 5 (Figures 6 and 7): for the large college L (925,596 rows) a sequential scan in random order shrinks the 95% conservative interval fastest; for the small college S (15,619 rows) index striding, even unclustered, shrinks it faster than the sequential scan, because the stride fetches an S tuple every round while a random scan meets S in about 1 of 99 rows.
- Assumptions: tuples arrive in random order, so a prefix is a uniform sample without replacement; the conservative interval needs a priori bounds a and b on the aggregated column (equation 1); the large-sample interval (equation 3) needs n large enough and can undercover.
- The figures plot against wall-clock seconds on 1997 hardware. No numeric table is given; the curves are read qualitatively.

## Reproducible here

- Equations (1) and (3) and the equal-weight round robin of Section 3.2.3 are closed form and reimplemented in numpy (src/oagg.py).
- The enrollment table is not released. A synthetic table keeps the stated row count, group count and the sizes of L and S; the other 14 groups split the remaining 606,391 rows evenly. Grades are bounded by a = 0 and b = 4, a recorded choice, since the paper does not state a and b.
- The x-axis becomes tuples retrieved instead of seconds, so the reproduction tests the ordering of plans, not the timings.

## Weakness

- The conservative interval of equation (1) depends only on n and the range b - a. When the column's variance is far below the worst case (b - a)^2 / 4, the interval stays wide for a long time. On a 0 to 4 grade scale with a standard deviation near 0.6, equation (1) needs 11,805 tuples to reach a half-width of 0.05 at 95%, which is 76% of all 15,619 rows of group S.
- The paper's alternative, the large-sample interval, is shorter but has no guarantee; the authors say its coverage can be "less (sometimes much less)" than nominal. The small group under index striding is where a user would stop early, which is where the large-sample assumption is weakest.

## Prior work

- The paper cites [Haa96b] (P. J. Haas, Large-sample and deterministic confidence intervals for online aggregation, IBM Research Report RJ 10050, 1996) for interval formulas; that report was not read at quick depth, so whether it already uses a variance-adaptive bound with a guarantee is not known here.
- Empirical Bernstein bounds (Maurer and Pontil, COLT 2009, arXiv 0907.3740) give a finite-sample interval whose width scales with the sample standard deviation plus a 1/n range term. A literature search for their use in online aggregation was not run (quick depth).

## Outcomes

- Useful: on the low-variance synthetic table, under index striding, the empirical Bernstein interval reaches half-width 0.05 for group S with at most half the tuples equation (1) needs, while its empirical coverage stays at or above 95%; and on a maximum-variance table the advantage disappears, as the mechanism predicts.
- Tie: the ratio of tuples needed falls inside 0.9 to 1.1.
- Failure: coverage below 95% beyond Monte Carlo error, or no reduction on the low-variance table.
