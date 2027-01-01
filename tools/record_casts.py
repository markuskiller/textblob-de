"""Record the examples of the handbook and of the README.

Every example at the Python prompt that the handbook shows is a recording of
a real run. The input is a file ``docs/examples/NAME.py``; this script runs
it statement by statement, as if it were typed at the prompt ``>>>``, and
stores what Python printed after each statement in ``docs/casts.json``. The
pages show a recording with the directive ``{cast} NAME``
(``docs/_ext/casts.py``). Nothing in a recording is typed by hand.

    uv run python tools/record_casts.py            # record all, write docs/casts.json
    uv run python tools/record_casts.py --check    # record all, compare, exit 1 on a difference
    uv run python tools/record_casts.py NAME ...   # record these examples only

The examples of ``README.md`` are recorded in the file itself: the lines with
a prompt (``>>>``, ``...``) in its ``python`` blocks are the input, and this
script writes what Python printed below them. All blocks are one session, from
top to bottom.

    uv run python tools/record_casts.py --readme   # the README only

``--check`` is run by CI and by ``tests/test_casts.py`` and
``tests/test_readme.py``: neither the handbook nor the README can show a
result that the library no longer produces.

An example file holds statements only, no comments: the text around an
example is written on the page, in both languages. Each file runs in a
Python process of its own.
"""

import argparse
import ast
import contextlib
import difflib
import io
import json
import os
import subprocess
import sys
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = ROOT / "docs" / "examples"
CASTS = ROOT / "docs" / "casts.json"
README = ROOT / "README.md"

FENCE = "```"


def run_session(path: Path) -> list[dict[str, str]]:
    """Run the statements of a file as at the prompt; return input and output of each."""
    return run_source(path.read_text(encoding="utf-8"), {"__name__": "__main__"})


def run_source(source: str, namespace: dict[str, object]) -> list[dict[str, str]]:
    """Run statements in a namespace as at the prompt; return input and output of each."""
    lines = source.splitlines()
    steps = []
    for node in ast.parse(source).body:
        # "single" is the mode of the prompt: the value of an expression is printed.
        code = compile(ast.Interactive(body=[node]), "<stdin>", "single")
        output = io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            try:
                exec(code, namespace)
            except Exception as error:
                output.write("Traceback (most recent call last):\n  ...\n")
                output.write("".join(traceback.format_exception_only(type(error), error)))
        steps.append(
            {"in": "\n".join(lines[node.lineno - 1 : node.end_lineno]), "out": output.getvalue()}
        )
    return steps


def fresh_process(*arguments: str) -> str:
    """Run this script in a fresh Python process; return what it printed."""
    environment = {
        **os.environ,
        "PYTHONHASHSEED": "0",
        "PYTHONIOENCODING": "utf-8",
        "COLUMNS": "80",
        "NO_COLOR": "1",
    }
    result = subprocess.run(
        [sys.executable, "-X", "utf8", str(Path(__file__).resolve()), *arguments],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=environment,
        cwd=ROOT,
    )
    if result.returncode != 0 or result.stderr:
        sys.exit(f"{arguments[-1]}: the recording failed\n{result.stdout}\n{result.stderr}")
    return result.stdout


def record(name: str) -> list[dict[str, str]]:
    """Record one example in a fresh Python process."""
    steps: list[dict[str, str]] = json.loads(fresh_process("--session", name))
    return steps


def transcript(steps: list[dict[str, str]]) -> str:
    """The recording as it looks at the prompt."""
    lines = []
    for step in steps:
        first, *rest = step["in"].split("\n")
        lines.append(">>> " + first)
        lines.extend("... " + line for line in rest)
        lines.extend(step["out"].splitlines())
    return "\n".join(lines) + "\n"


def readme_blocks(text: str) -> list[tuple[int, int]]:
    """First and last line (exclusive) of the content of every ``python`` block with a prompt."""
    lines = text.splitlines()
    blocks = []
    start = None
    for number, line in enumerate(lines):
        if start is None and line.strip() == FENCE + "python":
            start = number + 1
        elif start is not None and line.strip() == FENCE:
            if any(inner.startswith(">>> ") for inner in lines[start:number]):
                blocks.append((start, number))
            start = None
    return blocks


def prompt_input(block: list[str]) -> list[str]:
    """The statements typed in a block: the lines after ``>>>`` and ``...``."""
    statements: list[str] = []
    for line in block:
        if line.startswith(">>> "):
            statements.append(line[4:])
        elif statements and (line.startswith("... ") or line == "..."):
            statements[-1] += "\n" + line[4:]
    return statements


def run_readme(text: str) -> str:
    """The README with the output of a fresh run below every statement of its examples."""
    lines = text.splitlines()
    namespace: dict[str, object] = {"__name__": "__main__"}
    result = []
    position = 0
    for start, end in readme_blocks(text):
        statements = prompt_input(lines[start:end])
        steps = run_source("\n".join(statements), namespace)
        if [step["in"] for step in steps] != statements:
            sys.exit(f"README.md, line {start + 1}: one statement after each >>>, please")
        shown = [line.rstrip() for line in transcript(steps).splitlines()]
        result += lines[position:start] + shown
        position = end
    return "\n".join(result + lines[position:]) + "\n"


def record_readme() -> str:
    """Run the examples of the README in a fresh Python process."""
    return fresh_process("--session-readme", str(README))


def names() -> list[str]:
    return sorted(path.stem for path in EXAMPLES.glob("*.py"))


def load() -> dict[str, list[dict[str, str]]]:
    if not CASTS.exists():
        return {}
    casts: dict[str, list[dict[str, str]]] = json.loads(CASTS.read_text(encoding="utf-8"))
    return casts


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("names", nargs="*", help="examples to record (default: all)")
    parser.add_argument("--check", action="store_true", help="compare with docs/casts.json")
    parser.add_argument("--readme", action="store_true", help="the examples of README.md only")
    parser.add_argument("--session", metavar="NAME", help=argparse.SUPPRESS)
    parser.add_argument("--session-readme", metavar="FILE", help=argparse.SUPPRESS)
    arguments = parser.parse_args()
    if arguments.session_readme:
        text = Path(arguments.session_readme).read_text(encoding="utf-8")
        sys.stdout.write(run_readme(text))
        return 0
    if arguments.session:
        steps = run_session(EXAMPLES / f"{arguments.session}.py")
        sys.stdout.write(json.dumps(steps, ensure_ascii=True))
        return 0

    unknown = sorted(set(arguments.names) - set(names()))
    if unknown:
        sys.exit(f"no such example in {EXAMPLES}: {', '.join(unknown)}")
    if arguments.readme and arguments.names:
        sys.exit("--readme takes no names")
    stored = load()
    selected = [] if arguments.readme else arguments.names or names()
    fresh = {name: record(name) for name in selected}
    readme_old = README.read_text(encoding="utf-8")
    # The README is run with every recording, and alone with --readme.
    readme_new = readme_old if arguments.names else record_readme()

    if arguments.check:
        differences = 0
        if readme_new != readme_old:
            differences += 1
            print("README.md: the examples differ from a fresh run")
            old, new = readme_old.splitlines(), readme_new.splitlines()
            for line in difflib.unified_diff(old, new, "README.md", "now", lineterm=""):
                print("    " + line)
        for name, steps in fresh.items():
            old = transcript(stored.get(name, [])).splitlines()
            new = transcript(steps).splitlines()
            if stored.get(name) != steps:
                differences += 1
                print(f"{name}: the recording differs from a fresh run")
                for line in difflib.unified_diff(old, new, "docs/casts.json", "now", lineterm=""):
                    print("    " + line)
        for name in [] if arguments.readme else sorted(set(stored) - set(names())):
            differences += 1
            print(f"{name}: recorded, but docs/examples/{name}.py does not exist")
        if differences:
            print(f"{differences} difference(s). Record again: python tools/record_casts.py")
            return 1
        if fresh:
            print(f"ok: {len(fresh)} recordings are up to date")
        if not arguments.names:
            print("ok: the examples of README.md are up to date")
        return 0

    if readme_new != readme_old:
        README.write_text(readme_new, encoding="utf-8", newline="\n")
        print("README.md: output of the examples written")
    if arguments.readme:
        return 0
    casts = {name: steps for name, steps in {**stored, **fresh}.items() if name in names()}
    text = json.dumps(dict(sorted(casts.items())), ensure_ascii=False, indent=1) + "\n"
    CASTS.write_text(text, encoding="utf-8", newline="\n")
    print(
        f"recorded {len(fresh)} example(s); {CASTS.relative_to(ROOT).as_posix()} has {len(casts)}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
