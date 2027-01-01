"""Build the handbook.

    uv run python docs/build.py                  # into docs/_build/html
    uv run python docs/build.py --out DIRECTORY  # Read the Docs: $READTHEDOCS_OUTPUT/html

Every edition (a language) is built from the same configuration
(``docs/conf.py``) with warnings as errors: the sources ``docs/LANGUAGE``
into the folder that ``EDITIONS`` names. The layout of the result::

    index.html, quickstart.html, ...       English (docs/en)
    de/index.html, de/quickstart.html ...  German (docs/de), same page names

After the build the script checks what Sphinx does not: that all editions
have the same pages, that the addresses of the old documentation still exist,
that each edition says which language it is in, and that every link inside
the handbook leads to a page and a place that exist.
"""

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote

DOCS = Path(__file__).resolve().parent
# Language and the folder of its edition in the result ("": the top folder).
EDITIONS = {"en": "", "de": "de"}
# Addresses of the documentation before 0.5.0. They must not disappear:
# other sites link to them.
OLD_ADDRESSES = (
    "index.html",
    "readme.html",
    "quickstart.html",
    "advanced_usage.html",
    "extensions.html",
    "api_reference.html",
    "changelog.html",
    "contributing.html",
    "authors.html",
    "license.html",
)


def pages(language: str) -> set[str]:
    """The names of the source pages of one edition."""
    return {path.stem for path in (DOCS / language).glob("*.md")}


def build(language: str, out: Path) -> None:
    """Build one edition; a warning is an error."""
    command = [sys.executable, "-m", "sphinx", "-b", "html", "-W", "--keep-going", "-q"]
    command += ["-c", str(DOCS), "-d", str(DOCS / "_build" / "doctrees" / language)]
    command += ["-D", f"language={language}", str(DOCS / language), str(out)]
    if subprocess.run(command).returncode != 0:
        sys.exit(f"the {language} edition was not built: see the messages of Sphinx above")


def check(out: Path) -> list[str]:
    """What is wrong with the built handbook (an empty list: nothing)."""
    problems = []
    everywhere = set().union(*(pages(language) for language in EDITIONS))
    for language in EDITIONS:
        missing = sorted(everywhere - pages(language))
        problems += [f"docs/{language} has no page {name}.md" for name in missing]
    for language, folder in EDITIONS.items():
        for address in OLD_ADDRESSES:
            if not (out / folder / address).is_file():
                problems.append(f"{language}: the old address {address} is missing")
        for name in sorted(pages(language)):
            page = out / folder / f"{name}.html"
            if not page.is_file():
                problems.append(f"{language}: {name}.html was not built")
                continue
            html = page.read_text(encoding="utf-8")
            tag = re.search(r"<html[^>]*>", html)
            if not tag or f'lang="{language}"' not in tag.group(0):
                problems.append(f'{language}: {name}.html does not say lang="{language}"')
            problems += [f"{language}: {name}.html: {link}" for link in dead_links(page, html)]
    return problems


def dead_links(page: Path, html: str) -> list[str]:
    """Links of a built page to a file or a heading of the handbook that does not exist."""
    dead = []
    for link in sorted(set(re.findall(r'href="([^"#:?]*)(#[^"]*)?"', html))):
        file, anchor = link
        target = (page.parent / file) if file else page
        if target.is_dir():
            target = target / "index.html"
        if not target.is_file():
            dead.append(f"link to {file}, which does not exist")
        elif anchor[1:] and target.suffix == ".html":
            text = html if target == page else target.read_text(encoding="utf-8")
            if not re.search(rf'id="{re.escape(unquote(anchor[1:]))}"', text):
                dead.append(f"link to {file}{anchor}: no such place on the page")
    return dead


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--out", type=Path, default=DOCS / "_build" / "html")
    args = parser.parse_args(argv)
    out = args.out.resolve()
    if out.exists():
        shutil.rmtree(out)
    for language, folder in EDITIONS.items():
        build(language, out / folder)
    problems = check(out)
    for problem in problems:
        print(problem, file=sys.stderr)
    if not problems:
        print(f"ok: {len(EDITIONS)} edition(s) built in {out}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
