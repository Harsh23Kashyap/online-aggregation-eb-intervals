# validate

- validate_primary.py: separately implemented validator. It imports no producer code, rebuilds the table and orderings from PROTOCOL.md, recomputes the primary endpoint and coverage counts, checks the seal, receipt and progress log, and rejects planted corruptions. Usage: `environment/.venv/bin/python validate/validate_primary.py results/primary/results.json <output.json>`.
- compare_rerun.py: compares the clean rerun in results/rerun/ws with the first run at tolerance 1e-9 and writes results/rerun.json.
