"""The pages of the handbook: ``docs/en`` and ``docs/de``.

The rule of the handbook: a reader never sees a result that nobody has run.
Every code example on a page is a recording (directive ``{cast}``, checked
by ``tests/test_casts.py``), an example in a docstring of the API reference
(run here), or one of the few command lines listed below.
"""

import ast
import doctest
import importlib
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
EDITIONS = ("en", "de")
CASTS: dict[str, list[dict[str, str]]] = json.loads(
    (DOCS / "casts.json").read_text(encoding="utf-8")
)
PAGES = sorted(path for edition in EDITIONS for path in (DOCS / edition).glob("*.md"))

# Fences that are directives: they hold no code that is typed by hand.
DIRECTIVES = {"{cast}", "{toctree}", "{include}", "{literalinclude}", "{eval-rst}"}
# The only lines that may stand in a code block of a page. They are commands
# for a shell or a browser notebook, which cannot be recorded at the prompt.
# The installation in a browser is run by the CI job "Pyodide" (micropip) and,
# for the hand-out page and the console, by tools/check_browser.py and
# tools/check_handbook.py.
COMMANDS = {
    "console": {
        "pip install -U textblob-de",
        "uv run python benchmarks/fetch_ud.py",
        "uv run python benchmarks/sentences.py",
        "uv run python benchmarks/newlines.py",
        "uv run python benchmarks/words.py",
        "uv run python benchmarks/tagging.py",
        "uv run python benchmarks/fetch_sentiment.py",
        "uv run python benchmarks/sentiment.py",
        "uv run python benchmarks/sentiment.py --analyzer LexiconAnalyzer",
    },
    "python": {
        "%pip install textblob-de",
        "import micropip",
        'await micropip.install("textblob-de")',
    },
}
FENCE = re.compile(
    r"^```(?P<language>\S*)[^\n]*\n(?P<body>.*?)^```[ \t]*$", re.DOTALL | re.MULTILINE
)
CAST = re.compile(r"^```\{cast\} *(?P<name>\S*)\n(?P<options>(?::[^\n]*\n)*)```", re.MULTILINE)
LINK = re.compile(r"\]\((?!https?://|mailto:)(?P<page>[^)#\s]*)(?:#(?P<anchor>[^)\s]+))?\)")


def page_id(path: Path) -> str:
    return f"{path.parent.name}/{path.name}"


def casts_of(path: Path) -> list[tuple[str, str]]:
    """Name and ``:steps:`` (or "") of each recording that a page shows, in order."""
    shown = []
    for match in CAST.finditer(path.read_text(encoding="utf-8")):
        steps = re.search(r"^:steps: *(.*)$", match["options"], re.MULTILINE)
        shown.append((match["name"], steps[1].strip() if steps else ""))
    return shown


def slugs(path: Path) -> set[str]:
    """The anchors of the headings of a page, as MyST makes them."""
    found = set()
    for line in FENCE.sub("", path.read_text(encoding="utf-8")).splitlines():
        if line.startswith("#"):
            heading = line.lstrip("#").strip().lower()
            found.add(re.sub(r"[^\w\- ]", "", heading).replace(" ", "-"))
    return found


def test_there_are_pages():
    assert {path.parent.name for path in PAGES} >= {"en"}


@pytest.mark.parametrize("path", PAGES, ids=page_id)
def test_a_code_block_is_a_recording_or_a_listed_command(path):
    text = path.read_text(encoding="utf-8")
    for match in FENCE.finditer(text):
        language = match["language"]
        if language in DIRECTIVES:
            continue
        assert language in COMMANDS, f"code block {language!r}: use a recording ({{cast}})"
        lines = {line for line in match["body"].splitlines() if line.strip()}
        assert lines <= COMMANDS[language], sorted(lines - COMMANDS[language])
    # No prompt outside a recording, and no code block made by indentation.
    outside = FENCE.sub("", text)
    assert not re.search(r"^\s*>>> ", outside, re.MULTILINE)
    assert not re.search(r"\n\n {4,}\S[^\n]*\n", re.sub(r"^\s*([-*]|\d+\.) .*$", "", outside))


@pytest.mark.parametrize("path", PAGES, ids=page_id)
def test_a_page_shows_recordings_that_exist(path):
    text = path.read_text(encoding="utf-8")
    shown = casts_of(path)
    assert len(shown) == text.count("{cast}"), "a {cast} block that is not written as usual"
    last: dict[str, int] = {}
    for name, steps in shown:
        assert name in CASTS, f"no recording {name!r}"
        length = len(CASTS[name])
        if not steps:
            first, end = 1, length
        else:
            part = re.fullmatch(r"(\d+)(-(\d*))?", steps)
            assert part, f"{name}: steps {steps!r}"
            first = int(part[1])
            end = (int(part[3]) if part[3] else length) if part[2] else first
        assert 1 <= first <= end <= length, f"{name}: steps {steps!r} outside 1-{length}"
        # The parts of one recording follow each other down the page.
        assert first > last.get(name, 0), f"{name}: steps {steps!r} shown twice or out of order"
        last[name] = end


@pytest.mark.parametrize("edition", [e for e in EDITIONS if (DOCS / e / "index.md").is_file()])
def test_every_recording_is_shown_in_the_edition(edition):
    shown = {name for path in (DOCS / edition).glob("*.md") for name, _ in casts_of(path)}
    assert shown == set(CASTS)


@pytest.mark.parametrize("path", PAGES, ids=page_id)
def test_links_to_other_pages_lead_somewhere(path):
    text = FENCE.sub("", path.read_text(encoding="utf-8"))
    for match in LINK.finditer(text):
        target = path.parent / match["page"] if match["page"] else path
        assert target.suffix == ".md", f"link to {match['page']!r}: name the .md file"
        assert target.is_file(), f"link to a page that does not exist: {match['page']}"
        if match["anchor"]:
            assert match["anchor"] in slugs(target), f"no heading for {match[0]}"
    for name in re.findall(r'<a href="([^"]+)"', text):
        assert (DOCS / "browser" / name).is_file(), f"no file docs/browser/{name}"


def test_both_editions_have_the_same_pages():
    english = {path.name for path in (DOCS / "en").glob("*.md")}
    german = {path.name for path in (DOCS / "de").glob("*.md")}
    assert english == german


@pytest.mark.parametrize("name", sorted(path.name for path in (DOCS / "en").glob("*.md")))
def test_a_page_shows_the_same_examples_in_both_editions(name):
    """The same recordings, parts, commands and tables of figures, in the same order."""
    english, german = DOCS / "en" / name, DOCS / "de" / name
    assert casts_of(english) == casts_of(german)

    def commands(path: Path) -> list[tuple[str, str]]:
        found = FENCE.findall(path.read_text(encoding="utf-8"))
        return [(language, body) for language, body in found if language in COMMANDS]

    assert commands(english) == commands(german)

    def figures(path: Path) -> list[str]:
        """The numbers of the tables; 1,000 is written 1'000 in the German edition."""
        text = FENCE.sub("", path.read_text(encoding="utf-8"))
        rows = [line for line in text.splitlines() if line.startswith("|")]
        return re.findall(r"\d[\d.]*", re.sub(r"(?<=\d)[,'](?=\d{3})", "", "\n".join(rows)))

    assert figures(english) == figures(german)


def test_commands_of_the_pages_name_files_that_exist():
    if not (ROOT / "benchmarks").is_dir():  # the sdist has no benchmarks
        return
    for command in COMMANDS["console"]:
        for word in command.split():
            if word.startswith("benchmarks/"):
                assert (ROOT / word).is_file(), command


def test_the_console_and_the_hand_out_page_load_the_same_python():
    """One Pyodide release and one integrity value, written in two files."""
    console = (DOCS / "_static" / "console.js").read_text(encoding="utf-8")
    page = (DOCS / "browser" / "textblob-de-im-browser.html").read_text(encoding="utf-8")
    for name in ("PYODIDE", "PYODIDE_INTEGRITY"):
        value = re.search(rf'{name} =\s*"([^"]+)"', console)
        assert value and f'const {name} = "{value[1]}"' in page, name
    # The hand-out page installs the release from PyPI; the console installs the
    # wheel that docs/build.py puts into the handbook (docs/conf.py names it).
    assert '"textblob-de>=0.5.0"' in page
    assert "SCRIPT.dataset.wheel" in console and "textblob-de>=" not in console
    assert '("console.js", {"data-wheel": WHEEL})' in (DOCS / "conf.py").read_text(
        encoding="utf-8"
    )


def test_the_console_suggests_the_statements_of_the_first_example():
    """The list in console.js is the input of the recording "start"."""
    console = (DOCS / "_static" / "console.js").read_text(encoding="utf-8")
    block = re.search(r"var EXAMPLE = (\[.*?\]);", console, re.DOTALL)
    assert block, "console.js has no list EXAMPLE"
    casts = json.loads((DOCS / "casts.json").read_text(encoding="utf-8"))
    assert ast.literal_eval(block[1]) == [step["in"] for step in casts["start"]]


@pytest.mark.parametrize("edition", EDITIONS)
def test_the_browser_page_has_the_console(edition):
    text = (DOCS / edition / "browser.md").read_text(encoding="utf-8")
    assert text.count('<div class="live-console">') == 1
    # What the console says before it loads anything is also said on the page.
    assert "9 MB" in text
    for server in ("cdn.jsdelivr.net", "pypi.org", "files.pythonhosted.org"):
        assert server in text


def reference_modules() -> list[str]:
    text = (DOCS / "en" / "api_reference.md").read_text(encoding="utf-8")
    modules = set(re.findall(r"automodule:: ([\w.]+)", text))
    modules |= {name.rpartition(".")[0] for name in re.findall(r"autoclass:: ([\w.]+)", text)}
    return sorted(modules)


def test_the_reference_shows_modules_of_the_package():
    modules = reference_modules()
    assert len(modules) >= 8
    assert all(name.startswith("textblob_de.") for name in modules)


@pytest.mark.parametrize("name", reference_modules())
def test_docstring_examples_of_the_reference_run(name):
    result = doctest.testmod(importlib.import_module(name), optionflags=doctest.ELLIPSIS)
    assert result.failed == 0
