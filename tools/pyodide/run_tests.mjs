// Installs the built wheel into Pyodide (Python as WebAssembly, the Python of
// browser notebooks and teaching tools) and runs the tests there.
//
//     npm ci --prefix tools/pyodide
//     node tools/pyodide/run_tests.mjs dist/textblob_de-0.5.0-py3-none-any.whl [pytest arguments]
//
// The run fails if
//   - the wheel cannot be installed with one call of micropip.install(),
//   - that call installs anything but the packages listed in EXPECTED
//     (a new dependency would have to exist for the browser too),
//   - the quick-start example does not run as it is (nothing is downloaded
//     after the installation, and there is no NLTK data),
//   - a test fails, or a test is skipped for another reason than "needs a
//     process" or "needs a thread".
//
// Node.js stands in for the browser: the Python interpreter, its standard
// library and the packages are the same files that a browser loads.
import { readFileSync } from "node:fs";
import { basename, dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { loadPyodide } from "pyodide";

const EXPECTED = ["micropip", "nltk", "regex", "textblob", "textblob-de"];

const [wheel, ...pytestArguments] = process.argv.slice(2);
if (!wheel) {
  console.error("usage: node tools/pyodide/run_tests.mjs WHEEL [pytest arguments]");
  process.exit(2);
}
const repository = resolve(dirname(fileURLToPath(import.meta.url)), "..", "..");

const started = Date.now();
const pyodide = await loadPyodide();
console.log(`Pyodide ${pyodide.version}, ready after ${Date.now() - started} ms`);
await pyodide.loadPackage("micropip");

pyodide.FS.writeFile(`/tmp/${basename(wheel)}`, readFileSync(wheel));
pyodide.FS.mkdirTree("/repository");
pyodide.FS.mount(pyodide.FS.filesystems.NODEFS, { root: repository }, "/repository");
pyodide.globals.set("WHEEL", `emfs:/tmp/${basename(wheel)}`);
pyodide.globals.set("EXPECTED", pyodide.toPy(EXPECTED));
pyodide.globals.set("PYTEST_ARGUMENTS", pyodide.toPy(pytestArguments));

const exitCode = await pyodide.runPythonAsync(`
import os
import sys
import time

import micropip

sys.dont_write_bytecode = True
print("Python", sys.version.split()[0], sys.platform)

# 1. One install line and nothing else.
start = time.perf_counter()
await micropip.install(WHEEL)
installed = sorted(distribution.name for distribution in micropip.list().values())
print(f"installed in {time.perf_counter() - start:.1f} s:", ", ".join(installed))
if installed != sorted(EXPECTED):
    raise SystemExit(f"installed packages differ from the expected list {sorted(EXPECTED)}")

# 2. The quick-start, as a learner would type it.
start = time.perf_counter()
from textblob_de import TextBlobDE

blob = TextBlobDE("Das ist ein schönes Auto. Heute ist der 3. Mai 2014 und Dr. Meier feiert.")
first = (len(blob.sentences), blob.tags[3], list(blob.noun_phrases), blob.sentiment.polarity)
print(f"first result after {time.perf_counter() - start:.1f} s:", first)
assert first == (2, ("schönes", "JJ"), ["schönes Auto", "Mai 2014", "Dr. Meier"], 0.85), first

import nltk.data
from textblob_de import LexiconAnalyzer

assert not any(os.path.exists(path) for path in nltk.data.path), "there is NLTK data"
assert LexiconAnalyzer().analyze("Das Essen war nicht gut :-(") == (-1.0, 0.5)

# 3. The test suite of the repository, against the installed wheel.
await micropip.install(["pytest", "packaging"])
import pytest

import textblob_de

assert "/repository" not in textblob_de.__file__, textblob_de.__file__
os.chdir("/repository")
sys.path.insert(0, "/repository")


class Outcomes:
    def __init__(self):
        self.passed = 0
        self.skipped = []

    def pytest_runtest_logreport(self, report):
        if report.when == "call" and report.passed:
            self.passed += 1
        if report.skipped and not hasattr(report, "wasxfail"):
            self.skipped.append(report.longrepr[2])


outcomes = Outcomes()
code = int(pytest.main(["-q", "-p", "no:cacheprovider", *PYTEST_ARGUMENTS], plugins=[outcomes]))
other = sorted({reason for reason in outcomes.skipped if "in a browser" not in reason})
print(f"{outcomes.passed} passed, {len(outcomes.skipped)} skipped (no process or thread in a browser)")
if other:
    print("skipped for another reason:", other)
    code = code or 1
if not outcomes.passed:
    code = code or 1
code
`);
process.exit(exitCode);
