# Baseline fidelity

Written before the baseline ran. The Verdict section is filled after the run.

## Reported

- Figures 6 and 7, page 9 of the author PDF (sha256 517f712b...725a): half-width of the 95% conservative interval for AVG(grade) per college, for group L (925,596 rows) and group S (15,619 rows), under a sequential scan, clustered and unclustered index striding, and striding with the other groups stopped, against wall-clock seconds over about 600 seconds.
- Stated ordering (Section 5): for L the sequential scan shrinks fastest; for S index striding shrinks faster than the sequential scan. Figure 7 shows S under "S only" below 0.05 before 200 seconds. No numbers are tabulated.
- The authors released no code, outputs, logs or checkpoints, so the baseline is the smallest run that shows the ordering, not a replay.

## Ours

- Synthetic table: 1,547,606 rows, 16 groups, L = 925,596, S = 15,619, the other 14 groups split 606,391 rows (13 of 43,314 and one of 43,309). Grades: per-group mean 2.6 to 3.4, normal with standard deviation 0.6, rounded to 0.1 and clipped to [0, 4]. Bounds a = 0, b = 4 (not stated in the paper).
- Plans: sequential scan in random order (a uniform random permutation of all rows) and equal-weight index striding (one tuple per non-exhausted group per round, rows within a group in random order). Clustered versus unclustered striding differ only in I/O cost, which a tuple count does not model, so they are one plan here. The "other groups stopped" plans are not run.
- x-axis: tuples retrieved, checkpoints N = 16,000, 50,000, 100,000, 200,000, 400,000, 800,000, 1,200,000.
- Development slice: table seed 0, scan seeds 0 to 19 (20 orderings). Evaluation seeds start at 10,000 and are not touched before the seal.

## Tolerance

- Ordering: at every checkpoint, the mean equation (1) half-width for L is smaller under the sequential scan than under striding, and for S it is smaller under striding than under the sequential scan, in all 20 of 20 dev orderings.
- Pipeline check: the computed half-width equals (b - a) * sqrt(ln(2 / (1 - p)) / (2n)) to 1e-12 at every checkpoint, and the striding tuple counts sum to N.
- Coverage: equation (1) intervals cover the true group mean in at least 95% of the 20 x 7 x 2 x 2 = 560 (ordering, checkpoint, plan, group) cells.
- Any single miss on the ordering is a discrepancy to report, not to tune away.

## Verdict

Within tolerance. Evidence: actual local execution, 2026-12-06, results/baseline/dev-summary.json, receipt results/baseline-receipt.json.gz (return code 0, 3.5 seconds).

- Ordering: 280 of 280 (group, checkpoint, ordering) comparisons match the paper (L: sequential narrower at all 7 checkpoints in 20 of 20 orderings; S: striding narrower at all 7 in 20 of 20).
- Pipeline check: largest difference from the closed form 0.0; striding counts sum to N at all 7 checkpoints.
- Coverage: 560 of 560 equation (1) intervals contain the true group mean.
- Mean half-width at N = 100,000: L 0.0222 (sequential, about 59,804 L tuples) versus 0.0687 (striding, 6,250); S 0.1702 (sequential, about 1,019 S tuples) versus 0.0687 (striding, 6,250).
- Under striding S is exhausted at N = 249,904 (16 x 15,619) and its half-width stops at 0.0435; the sequential scan reaches 0.0494 for S only by N = 1,200,000. This matches the paper's statement that S drops faster under striding; the paper's seconds cannot be compared with tuple counts.
- Synthetic grade standard deviation: L 0.596, S 0.599, true means L 2.599, S 2.650.
