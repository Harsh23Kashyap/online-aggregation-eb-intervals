# Environment setup

Needs uv (0.11 or later) and network access for the first install only.

```
cd environment
uv sync --frozen
cd ..
environment/.venv/bin/python -m pytest -q tests
```

`uv sync --frozen` installs exactly the versions in uv.lock (numpy 2.3.5, pytest 8.4.2) into environment/.venv. No credentials, GPU or compiled toolchain are needed.

Runs:

- `environment/.venv/bin/python scripts/run_baseline.py`: development-slice baseline; refuses to run if its output exists.
- `environment/.venv/bin/python scripts/run_primary.py`: sealed primary run; stops if results/freeze.json does not match the files it covers, and refuses to overwrite results/primary/results.json.
