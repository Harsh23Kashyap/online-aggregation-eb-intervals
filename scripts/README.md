# scripts

- run_baseline.py: development-slice baseline against the ordering in the paper's Figures 6 and 7 (seeds 0 to 19). Refuses to overwrite its output.
- dev_power.py: development power check that set the cohort size (results/dev-power.json).
- run_primary.py: the sealed primary run (1,825 orderings, seeds 10,000 to 11,824). Checks results/freeze.json first and refuses to overwrite results/primary/results.json.

Run with environment/.venv/bin/python from the package folder.
