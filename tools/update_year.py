"""Set the last year of the copyright line in ``LICENSE`` to the current year.

    uv run python tools/update_year.py           # write
    uv run python tools/update_year.py --check   # exit 1 if the year is not current

The rule of the repository: no end year is written by hand. The handbook
computes its year when it is built (``docs/conf.py``). ``LICENSE`` is a
static file, so it is the one place with a written year; this command keeps
it current, and the release check (``.github/scripts/check_release.py``)
refuses to publish when it is not. Run the command in the pull request that
prepares a release. ``tests/test_years.py`` fails for a range of years in any
other file.
"""

import argparse
import datetime
import re
import sys
from pathlib import Path

LICENSE = Path(__file__).resolve().parent.parent / "LICENSE"
# The first line of LICENSE: first year, last year, holder.
LINE = re.compile(r"\ACopyright (\d{4})-(\d{4}) (.+)\n")


def last_year(text: str) -> int:
    """The last year of the copyright line."""
    match = LINE.match(text)
    if not match:
        raise ValueError("LICENSE does not begin with 'Copyright YEAR-YEAR NAME'")
    return int(match[2])


def with_year(text: str, year: int) -> str:
    """The text of LICENSE with ``year`` as the last year."""
    last_year(text)
    return LINE.sub(lambda match: f"Copyright {match[1]}-{year} {match[3]}\n", text, count=1)


def main(argv: list[str] | None = None, path: Path = LICENSE) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--check", action="store_true", help="do not write; exit 1 if not current")
    arguments = parser.parse_args(argv)
    year = datetime.datetime.now(datetime.timezone.utc).year
    text = path.read_text(encoding="utf-8")
    found = last_year(text)
    if found == year:
        print(f"ok: {path.name} ends in {year}")
        return 0
    if arguments.check:
        print(f"{path.name} ends in {found}, the year is {year}: run python tools/update_year.py")
        return 1
    path.write_text(with_year(text, year), encoding="utf-8", newline="\n")
    print(f"{path.name}: {found} -> {year}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
