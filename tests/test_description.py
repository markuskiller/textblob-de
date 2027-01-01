"""The description on PyPI is ``README.md``; the changelog is ``CHANGELOG.md``.

PyPI shows the README outside the repository, so relative links and images
would be broken there. The changelog has one section per version, newest
first, with ISO dates.
"""

import re
from pathlib import Path

import pytest

import textblob_de

ROOT = Path(__file__).resolve().parent.parent

pytestmark = pytest.mark.skipif(
    not (ROOT / "CHANGELOG.md").is_file(), reason="needs the source tree"
)

VERSION_HEADING = re.compile(r"^## (\S+(?: - \S+)?) \(([^)]+)\)$", re.M)


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def version_key(version):
    return tuple(int(part) for part in version.split(" ")[-1].split("."))


def test_pyproject_uses_the_readme_as_description():
    assert re.search(r'^readme = "README\.md"$', read("pyproject.toml"), re.M)


def unclosed_fence(text):
    """The opening line of a code fence (``` or ~~~) that is never closed, or None.

    As in CommonMark: a fence is closed by a line of the same character, at
    least as long as the opening, with nothing after it.
    """
    opened = None
    for line in text.splitlines():
        match = re.match(r" {0,3}(`{3,}|~{3,})(.*)$", line)
        if not match:
            continue
        fence, rest = match.groups()
        if opened is None:
            opened = (fence, line)
        elif fence[0] == opened[0][0] and len(fence) >= len(opened[0]) and not rest.strip():
            opened = None
    return opened[1] if opened else None


@pytest.mark.parametrize("name", ["README.md", "CHANGELOG.md", "CONTRIBUTING.md"])
def test_code_fences_are_closed(name):
    # A fence without a partner shows all text after it as code.
    assert unclosed_fence(read(name)) is None


def test_unclosed_fence_is_found():
    assert unclosed_fence("a\n```python\nx = 1\n```\nb") is None
    assert unclosed_fence("a\n~~~\nx = 1\n~~~\nb") is None
    assert unclosed_fence("a\n~~~\nx = 1\nb") == "~~~"
    assert unclosed_fence("a\n```python\nx = 1\n~~~\nb") == "```python"
    assert unclosed_fence("````\n```\n````") is None


def test_readme_has_only_absolute_links():
    targets = re.findall(r"\]\(([^)\s]+)", read("README.md"))
    targets += re.findall(r'(?:src|href)="([^"]+)"', read("README.md"))
    assert len(targets) > 10
    relative = [t for t in targets if not t.startswith(("https://", "http://"))]
    assert relative == []


def test_readme_shows_the_supported_python_versions():
    assert "img.shields.io/pypi/pyversions/textblob-de" in read("README.md")


def test_changelog_sections_are_newest_first():
    headings = VERSION_HEADING.findall(read("CHANGELOG.md"))
    assert len(headings) >= 19
    assert len(re.findall(r"^## ", read("CHANGELOG.md"), re.M)) == len(headings)
    versions = [version_key(version) for version, _ in headings]
    assert versions == sorted(versions, reverse=True)
    assert len(set(versions)) == len(versions)


def test_changelog_dates_are_iso_dates():
    dates = [date for _, date in VERSION_HEADING.findall(read("CHANGELOG.md"))]
    released = [date for date in dates if date != "unreleased"]
    assert dates[1:] == released[-len(dates[1:]) :], "only the first section may be unreleased"
    for date in released:
        assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", date), date
    assert released == sorted(released, reverse=True)


def test_package_version_has_a_changelog_entry():
    release = re.match(r"\d+\.\d+\.\d+", textblob_de.__version__).group(0)
    assert release in [v for v, _ in VERSION_HEADING.findall(read("CHANGELOG.md"))]
