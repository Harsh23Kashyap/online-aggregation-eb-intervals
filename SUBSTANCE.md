# Substance

## What an expert learns

For a small group under index striding with a 0 to 4 grade range, a two-sided empirical Bernstein interval reached half-width 0.05 with a median of 4.470 times fewer tuples than the paper's conservative equation (1) on a low-variance synthetic table, kept 1,825 of 1,825 coverage, and lost to equation (1) (median ratio 0.837) when the variance was near its maximum.

## Strongest objection

The table is synthetic and its spread (standard deviation 0.6 on a 0 to 4 range) was chosen by us, not taken from the paper. The 4.470 factor is a property of that spread: on a table with spread near the bound it reverses, and the real enrollment data could sit anywhere between. Empirical Bernstein bounds are also well known outside databases, so what this adds is a measured size of the saving in this setting, not a new bound.

## Auditor verdict

Accept. All 13 claims in claims.json resolve to their evidence pointers and their display values appear in the built site; the validator (81 of 81 checks, 8 of 8 planted corruptions rejected) and the clean rerun (97 fields, 0 differences at 1e-9) back the primary number. The finding is narrow and says so: one synthetic table spread chosen by us, with a maximum-variance control where the saving reverses (median ratio 0.837). It is a measured size in one setting, not a new bound, and is accepted on those terms.
