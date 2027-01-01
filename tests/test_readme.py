"""The examples of ``README.md`` are recordings, too.

The README is the first page a user reads, on GitHub and on PyPI. Its
examples at the Python prompt are run again here and compared with what the
page shows, on every supported Python and TextBlob version and in the
browser's Python. One test runs them in a process that refuses every network
connection and every request for NLTK data: after ``pip install textblob-de``
the examples work with no further command.

The output below the prompts is written by ``tools/record_casts.py --readme``.
"""

import importlib.util
import subprocess
import sys
from pathlib import Path
from types import ModuleType

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "tools" / "record_casts.py"
README = ROOT / "README.md"

# Runs the examples where nothing can be fetched, and prints the page with their output.
OFFLINE = """
import importlib.util, socket, sys
def no_network(*args, **kwargs):
    raise AssertionError(f"network used: {args!r}")
socket.socket.connect = socket.socket.connect_ex = no_network
socket.create_connection = socket.getaddrinfo = no_network
import nltk.data
nltk.data.path[:] = []
def no_data(*args, **kwargs):
    raise AssertionError(f"NLTK data requested: {args!r}")
nltk.data.find = nltk.data.load = no_data
spec = importlib.util.spec_from_file_location("record_casts", sys.argv[1])
recorder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(recorder)
with open(sys.argv[2], encoding="utf-8") as page:
    sys.stdout.write(recorder.run_readme(page.read()))
"""


def recorder() -> ModuleType:
    spec = importlib.util.spec_from_file_location("record_casts", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def readme() -> str:
    return README.read_text(encoding="utf-8")


def test_examples_give_the_output_that_the_readme_shows():
    """Run in this process, so that the test also runs in a browser."""
    assert recorder().run_readme(readme()) == readme()


@pytest.mark.subprocess
def test_examples_run_without_network_and_without_nltk_data(tmp_path):
    result = subprocess.run(
        [sys.executable, "-X", "utf8", "-c", OFFLINE, str(SCRIPT), str(README)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=None,
        cwd=tmp_path,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout == readme()


@pytest.mark.subprocess
def test_the_offline_process_refuses_a_connection(tmp_path):
    """The test above proves something only if a connection would fail there."""
    page = tmp_path / "page.md"
    lines = ["```python", ">>> import socket", '>>> socket.create_connection(("localhost", 9))']
    page.write_text("\n".join([*lines, "```", ""]), encoding="utf-8")
    result = subprocess.run(
        [sys.executable, "-X", "utf8", "-c", OFFLINE, str(SCRIPT), str(page)],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert result.returncode == 0, result.stderr
    assert "AssertionError: network used: (('localhost', 9),)" in result.stdout


def test_every_python_block_of_the_readme_is_an_example_at_the_prompt():
    """A block without a prompt would be code that nothing runs."""
    blocks = recorder().readme_blocks(readme())
    assert len(blocks) >= 7
    assert readme().count("```python") == len(blocks)


def test_every_statement_of_the_readme_is_run():
    tool = recorder()
    lines = readme().splitlines()
    statements = [
        s
        for start, end in tool.readme_blocks(readme())
        for s in tool.prompt_input(lines[start:end])
    ]
    assert len(statements) >= 30
    assert statements[0] == "from textblob_de import TextBlobDE as TextBlob"
    assert any("\n" in statement for statement in statements), "a statement of several lines"
    assert len(statements) == sum(line.startswith(">>> ") for line in lines)


def test_a_changed_result_is_replaced_by_the_real_one():
    shown = "WordList(['das', 'sein', 'ein', 'hässlich', 'Auto'])"
    assert readme().count(shown) == 1
    for wrong in ["WordList(['das'])", "one line\nand another", ""]:
        changed = readme().replace(shown + "\n", wrong + "\n" if wrong else "")
        assert changed != readme()
        assert recorder().run_readme(changed) == readme()


def test_blocks_are_one_session_and_other_blocks_are_left_alone():
    page = "\n".join(
        [
            "# Title",
            "```",
            "$ pip install something",
            "```",
            "```python",
            ">>> numbers = [",
            "...     1,",
            "...     2,",
            "... ]",
            ">>> for number in numbers:",
            "...     print(number)",
            "old output",
            "```",
            "text",
            "```python",
            ">>> sum(numbers)",
            ">>> 1 / 0",
            "```",
            "",
        ]
    )
    expected = page.replace("old output", "1\n2").replace(
        ">>> sum(numbers)\n>>> 1 / 0",
        ">>> sum(numbers)\n3\n>>> 1 / 0\n"
        "Traceback (most recent call last):\n  ...\nZeroDivisionError: division by zero",
    )
    assert recorder().run_readme(page) == expected


def test_two_statements_after_one_prompt_are_refused():
    page = "```python\n>>> a = 1; b = 2\n```\n"
    with pytest.raises(SystemExit, match="line 2: one statement after each >>>"):
        recorder().run_readme(page)
