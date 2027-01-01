"""The recorded examples of the handbook (``docs/casts.json``).

Every example that the handbook shows at the Python prompt is a recording,
made by ``tools/record_casts.py`` from a file in ``docs/examples``. These
tests run the examples again and compare: the handbook cannot show a result
that the library no longer produces. They run on every supported Python and
TextBlob version and in the browser's Python, so the recordings are also the
proof that the examples give the same result everywhere.
"""

import importlib.util
import json
import subprocess
import sys
from pathlib import Path
from types import ModuleType

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "tools" / "record_casts.py"
EXAMPLES = ROOT / "docs" / "examples"
CASTS = ROOT / "docs" / "casts.json"


def recorder() -> ModuleType:
    spec = importlib.util.spec_from_file_location("record_casts", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def stored() -> dict[str, list[dict[str, str]]]:
    casts: dict[str, list[dict[str, str]]] = json.loads(CASTS.read_text(encoding="utf-8"))
    return casts


NAMES = sorted(path.stem for path in EXAMPLES.glob("*.py"))


def test_every_example_is_recorded_and_every_recording_has_its_example():
    assert NAMES, "no examples in docs/examples"
    assert sorted(stored()) == NAMES


@pytest.mark.parametrize("name", NAMES)
def test_example_gives_the_recorded_output(name):
    """Run in this process, so that the test also runs in a browser."""
    fresh = recorder().run_session(EXAMPLES / f"{name}.py")
    assert fresh == stored()[name]


@pytest.mark.subprocess
def test_the_check_of_the_recorder_passes():
    """What CI runs: every example in a fresh process of its own."""
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "--check"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    assert result.returncode == 0, result.stdout + result.stderr


def test_the_file_is_written_as_the_recorder_writes_it():
    """Sorted, one format: a new recording changes only its own lines."""
    casts = stored()
    text = json.dumps(dict(sorted(casts.items())), ensure_ascii=False, indent=1) + "\n"
    assert CASTS.read_text(encoding="utf-8") == text


@pytest.mark.parametrize("name", NAMES)
def test_a_recording_has_input_and_output_for_each_statement(name):
    steps = stored()[name]
    assert steps
    for step in steps:
        assert set(step) == {"in", "out"}
        assert step["in"].strip() == step["in"] != ""
        # A statement that printed something ends its output with a line break.
        assert step["out"] == "" or step["out"].endswith("\n")


@pytest.mark.parametrize("name", NAMES)
def test_an_example_has_no_comments(name):
    """The text around an example is on the page, in both languages."""
    source = (EXAMPLES / f"{name}.py").read_text(encoding="utf-8")
    assert not any(line.lstrip().startswith("#") for line in source.splitlines())


def test_a_changed_result_is_reported(tmp_path, monkeypatch, capsys):
    module = recorder()
    casts = stored()
    name = NAMES[0]
    casts[name][-1]["out"] += "something else\n"
    changed = tmp_path / "casts.json"
    changed.write_text(json.dumps(casts), encoding="utf-8")
    monkeypatch.setattr(module, "CASTS", changed)
    # One example, recorded in this process: the test runs in a browser too.
    monkeypatch.setattr(module, "record", lambda name: module.run_session(EXAMPLES / f"{name}.py"))
    monkeypatch.setattr(sys, "argv", ["record_casts.py", "--check", name])
    assert module.main() == 1
    printed = capsys.readouterr().out
    assert f"{name}: the recording differs from a fresh run" in printed
    assert "-something else" in printed


def test_an_exception_is_recorded_as_the_prompt_shows_it(tmp_path):
    example = tmp_path / "example.py"
    example.write_text('x = 1\nx\nprint("a")\n1 / 0\n', encoding="utf-8")
    assert recorder().run_session(example) == [
        {"in": "x = 1", "out": ""},
        {"in": "x", "out": "1\n"},
        {"in": 'print("a")', "out": "a\n"},
        {
            "in": "1 / 0",
            "out": "Traceback (most recent call last):\n  ...\nZeroDivisionError: division by zero\n",
        },
    ]
