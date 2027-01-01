"""
Raise the PyBaMM floor of PyTES to the start of the supported window (DESIGN D16).

PyTES supports the PyBaMM releases of the last 3 months, counted in calendar months against
PyBaMM's ``year.month`` versions: the floor is the release series of the month 3 months
before the current one (26.10 in January 2027). If PyBaMM made no release in that month,
the floor is the next series that exists, as the CI job on the oldest supported release
checks that it runs on the floor's own series.

This script sets ``pybamm>=...`` in ``pyproject.toml`` and the same requirement in
``uv.lock``, and never lowers the floor. It is run by
``.github/workflows/pybamm-floor.yml``, which opens the pull request. To try it by hand::

    python .github/scripts/pybamm_floor.py --today 2027-02-01 --dry-run
"""

import argparse
import datetime
import json
import os
import pathlib
import re
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[2]
#: Months of PyBaMM releases that PyTES supports, before the current one
WINDOW = 3
#: The requirement as written in each file, with the floor as the only group
REQUIREMENTS = {
    "pyproject.toml": r'"pybamm>=([0-9.]+)"',
    "uv.lock": r'\{ name = "pybamm", specifier = ">=([0-9.]+)" \}',
}


def window_start(today):
    """The (year, month) series that opens the window on the date ``today``"""
    months = today.year * 12 + (today.month - 1) - WINDOW
    return months // 12 % 100, months % 12 + 1


def released_series():
    """The (year, month) series of the final PyBaMM releases on PyPI, in order"""
    with urllib.request.urlopen("https://pypi.org/pypi/pybamm/json") as response:
        releases = json.load(response)["releases"]
    series = set()
    for version, files in releases.items():
        # CalVer releases only (year.month.patch...), with files, and not pre-releases
        if files and re.fullmatch(r"\d\d\.\d+(\.\d+)+", version):
            year, month = version.split(".")[:2]
            series.add((int(year), int(month)))
    return sorted(series)


def new_floor(today, series):
    """
    The oldest series in ``series`` that is in the window on the date ``today``, or None
    if PyBaMM has made no release in the window
    """
    start = window_start(today)
    return min((s for s in series if s >= start), default=None)


def current_floor():
    """The (year, month) floor in ``pyproject.toml``"""
    text = (ROOT / "pyproject.toml").read_text()
    year, month = re.search(REQUIREMENTS["pyproject.toml"], text)[1].split(".")[:2]
    return int(year), int(month)


def write_floor(floor):
    """Set the floor in each file, which must hold the requirement exactly once"""
    for name, pattern in REQUIREMENTS.items():
        path = ROOT / name
        text = path.read_text()
        matches = list(re.finditer(pattern, text))
        if len(matches) != 1:
            raise SystemExit(
                f"{name}: expected one pybamm requirement, found {len(matches)}"
            )
        start, end = matches[0].span(1)
        path.write_text(text[:start] + floor + text[end:])


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument(
        "--today", type=datetime.date.fromisoformat, help="default: now, UTC"
    )
    parser.add_argument("--dry-run", action="store_true", help="report, change nothing")
    args = parser.parse_args()
    today = args.today or datetime.datetime.now(datetime.UTC).date()

    previous = current_floor()
    floor = new_floor(today, released_series()) or previous
    changed = floor > previous
    outputs = {
        "previous": "{}.{}".format(*previous),
        "floor": "{}.{}".format(*floor),
        "changed": str(changed).lower(),
    }
    print(
        f"On {today}: floor {outputs['previous']} -> {outputs['floor']}, changed: {changed}"
    )
    if changed and not args.dry_run:
        write_floor(outputs["floor"])
    if "GITHUB_OUTPUT" in os.environ:
        with open(os.environ["GITHUB_OUTPUT"], "a") as file:
            file.writelines(f"{key}={value}\n" for key, value in outputs.items())


if __name__ == "__main__":
    main()
