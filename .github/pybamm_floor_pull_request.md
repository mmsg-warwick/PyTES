Raises the PyBaMM floor from @PREVIOUS@ to @FLOOR@ (`pyproject.toml`, `uv.lock`).

PyTES supports the PyBaMM releases of the last 3 months, counted in calendar months against PyBaMM's `year.month` versions (DESIGN D16), and @FLOOR@ is now the oldest release series in that window. This pull request was opened by `.github/workflows/pybamm-floor.yml`, which runs on the first of each month.

## Before merging

- [ ] **Shims.** If `tests/toolkit/test_compat.py` fails, it names each shim in `pytes.compat` whose fix the new floor has: remove those shims in this pull request (CONTRIBUTING, "PyTES and PyBaMM conventions"), and update the tracker of upstream fixes.
- [ ] **Python of the oldest-PyBaMM job.** In `.github/workflows/tests.yml`, set the Python version of the "Oldest supported PyBaMM" job to the newest one that the first @FLOOR@ release supports, and update the comments there that name the floor.
- [ ] **Fallbacks.** Look for code that only exists for PyBaMM releases older than @FLOOR@ (`git grep -n "@PREVIOUS@"`), and remove it.

## Checks

The tests were started on this branch by the workflow, so their results show below. The changelog check does not run that way, and later pushes by people start every check as usual. To run every check now, close and reopen this pull request.
