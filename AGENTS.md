# Working on textblob-de

Commands for developers and coding agents. Everything that must always hold (tests, lint, package build) also runs in GitHub Actions, see `.github/workflows/`. There is no Makefile; the commands below are all there is.

The project uses [uv](https://docs.astral.sh/uv/) for environments and tasks. Run every command from the repository root.

## Set-up

```
uv sync
```

Creates `.venv`, installs the package in editable mode and the `dev` dependency group (tests, docs, lint, build). Nothing else is needed before running the tests: the package and its tests use no NLTK data.

## Tests

```
uv run pytest                       # whole suite
uv run pytest tests/test_golden.py  # output on the fixed text only
uv run pytest -k tokeniz            # by name
uv run pytest -m "not slow"         # without the slow tests
```

The tests are plain pytest: `assert`, `pytest.raises`, fixtures, markers. A test that is known to fail carries `@pytest.mark.xfail(strict=True, reason=...)` with the reason written out; there are no skipped tests without one.

`tests/data/golden.json` records the output of the library on a fixed German text. A change that is not meant to alter output must leave it untouched. A change that is meant to alter output regenerates the file in the same pull request and reports what changed:

```
uv run python tests/golden.py           # list the differences
uv run python tests/golden.py --write   # regenerate tests/data/golden.json
```

Test another Python or TextBlob version:

```
uv run --python 3.10 --with "textblob==0.17.1" pytest
```

## Tests in the browser's Python (Pyodide)

```
uv build
npm ci --prefix tools/pyodide                                   # once: the pinned Pyodide release
node tools/pyodide/run_tests.mjs dist/textblob_de-*-py3-none-any.whl
```

Needs Node.js 22 or later and network access (Pyodide's packages and `textblob` are fetched). The script installs the built wheel into Pyodide with one call of `micropip.install()`, runs the quick-start and then the test suite. It fails if the installation brings a package that is not on its list, if a test fails, or if a test is skipped for another reason than the markers `subprocess` and `threads`: a test that starts a Python process or a thread carries one of them, because a browser can do neither. The CI job *Pyodide (Python in the browser)* runs the same command. A new runtime dependency or a file access that does not work in a browser therefore fails CI.

The page that a teacher can hand out, `docs/browser/textblob-de-im-browser.html`, is run in Chromium, Firefox and WebKit (the engine of Safari):

```
uv run --group browser playwright install chromium firefox webkit   # once, about 400 MB
uv run --group browser python tools/check_browser.py                # after uv build
```

The script serves the page and the built wheel from this machine, clicks *Ausführen* and compares the output with a local run of the same program. The CI job *Browser page (Chromium, Firefox, WebKit)* runs it. The page names a Pyodide release and the integrity value of its `pyodide.js`; the script fails when the two do not fit together. Change both together with `tools/pyodide/package.json`.

## Benchmarks

```
uv run python benchmarks/fetch_ud.py                 # once: test sets, to benchmarks/data (ignored)
uv run python benchmarks/sentences.py                # sentence splitting, development sets
uv run python benchmarks/sentences.py --errors GSD   # read the errors of one development set
uv run python benchmarks/sentences.py --heldout      # held-out part: totals only
uv run python benchmarks/newlines.py                 # the option newlines on simulated layouts
uv run python benchmarks/words.py                    # word tokenisation on four treebank test files
uv run python benchmarks/tagging.py                  # tags and lemmas on three treebank test files
uv run python benchmarks/fetch_sentiment.py          # once: three sentiment test sets
uv run python benchmarks/sentiment.py                # sentiment, macro-F1 in three classes
uv run python benchmarks/sentiment.py --analyzer LexiconAnalyzer
```

Each table of the handbook page *What the library can and cannot do* comes from one of these commands; the results of each version are in `benchmarks/results` (`--json FILE` writes them; `newlines.py` prints its table). A change that moves a figure updates the result file and the page in the same pull request.

`benchmarks/` is not part of the sdist or the wheel. The downloaded corpora are data for measuring: nothing from them enters the repository. A new sentence rule must follow the protocol in [CONTRIBUTING.md](CONTRIBUTING.md#sentence-rules).

## Audit of the bundled data

```
uv run python tools/audit
```

Checks the bundled lexicons, the tagger rules, the verb table and the German word lists written in the code for mistakes of form (duplicates, malformed entries, values or tags outside the allowed set, a noun in lower case, a wrong umlaut, the same word with opposite signs, a rule with a command that the code does not implement) and for contradictions between the files (a form of the verb table that the tagger lexicon lacks). It must print `ok` for every file; `tests/test_audit.py` runs the same checks, and the CI job *Lint and type check* runs the command. A change to a bundled lexicon or rule file lists every changed entry in the pull request and reports the benchmark figures before and after; no test set may get worse.

## Lint and format

```
uv run ruff check
uv run ruff format --check
```

Both must pass for the whole repository (package, tests, `tools/`, `.github/scripts`, `docs/`); the CI job *Lint and type check* runs them. The examples in `docs/examples` are sessions at the Python prompt and are excluded.

## Type check

```
uv run mypy
```

Checks the package's own code: every function must be annotated. The bundled pattern code is excluded. It also reads `tests/typing_public_names.py`, which fails if the lazily imported public names lose their types. Configuration: `[tool.mypy]` in `pyproject.toml`.

The bundled pattern code under `src/textblob_de/ext` keeps its upstream style and is excluded from Ruff. It must stay free of syntax errors and syntax warnings:

```
uv run python -W error -m compileall -q -f src/textblob_de/ext
```

## Handbook (docs)

```
uv run python docs/build.py                   # both editions, into docs/_build/html
uv run python tools/record_casts.py           # record the examples again (handbook and README)
uv run python tools/record_casts.py --check   # compare the recordings with a fresh run
```

Open `docs/_build/html/index.html`; the German edition is in `docs/_build/html/de/`. The build treats a warning as an error and checks that both editions have the same pages and that the addresses of the old documentation still exist. Read the Docs runs the same script from `dev` (`.readthedocs.yaml`); the CI job *Docs* runs it too.

- Sources: `docs/en` and `docs/de`, Markdown (MyST), the same file names in both. One configuration: `docs/conf.py`.
- **No example is typed by hand.** An example at the Python prompt is a file `docs/examples/NAME.py` (statements only, no comments). `tools/record_casts.py` runs it and stores input and output in `docs/casts.json`; a page shows it with the directive `{cast} NAME` (option `:steps: 2-4` for a part). After a change to an example or to the output of the library, record again and commit `docs/casts.json`.
- The examples of `README.md` are recordings as well, kept in the file itself: the lines with a prompt in its `python` blocks are the input, `tools/record_casts.py` (alone: `--readme`) writes the output below them, and `--check` compares. `tests/test_readme.py` runs them again everywhere, once in a process that refuses every network connection and every request for NLTK data.
- `tests/test_casts.py` runs every example again, on every Python and TextBlob version of the matrix and in Pyodide. `tests/test_docs.py` fails for a code block that is not a recording (the few allowed command lines are listed there), for a link to a page or heading that does not exist, and for a page or recording that one edition has and the other lacks.
- The player of the recordings is `docs/_static/handbook.js`; the pages work without it. The console of the page *textblob-de in the browser* is `docs/_static/console.js`; it loads Pyodide only after a click. It installs textblob-de from the handbook itself: `docs/build.py` builds the wheel of the source tree (with `hatchling`, in the dependency group `docs`) and puts it into `_static` of both editions, so the console runs the version that the pages describe, also before a release.
- In real browsers (Chromium, Firefox, WebKit; CI job *Browser page*):

  ```
  uv build
  uv run --group browser playwright install chromium firefox webkit   # once
  uv run --group browser python tools/check_handbook.py               # player, language switch, console
  uv run --group browser python tools/check_browser.py                # the hand-out page
  ```

## Package build

```
uv build
uv run twine check --strict dist/*
uv run python tools/check_dist.py
```

`dist/` then holds one sdist and one wheel. `tools/check_dist.py` compares the files in both with the expected list; a new module or data file must be added to that list (and a data file to `src/textblob_de/data/LICENSES.md`, which `tests/test_packaging.py` checks). The version is read from `__version__` in `src/textblob_de/__init__.py`; this is the only place where it is written.

## Preparing a release

The steps, from the version bump to the upload, are in [CONTRIBUTING.md](CONTRIBUTING.md#publishing-a-release-maintainer). In short: set `__version__`, add the section to `CHANGELOG.md`, run `uv run python tools/update_year.py` (the copyright year of `LICENSE`), merge into `dev` by pull request, create a GitHub pre-release on `dev` (TestPyPI) or a release on `main` (PyPI). The workflow `.github/workflows/publish.yml` builds, tests and uploads.

## Rules of the repository

- `dev` and `main` change only by pull request. The check `CI passed` must be green and all review comments must be resolved.
- Every pull request adds its changes to `CHANGELOG.md`.
- `pip install textblob-de` must not gain a dependency beyond `textblob`. Pure Python only. Nothing is downloaded at import.
- Bundled data files are listed in `src/textblob_de/data/LICENSES.md` with source, licence and whether they were modified. Keep that file, `LICENSE` and `NOTICE` in step with the data.
- GitHub Actions are pinned to commit hashes, with the version as a comment.
- No end year is written by hand: no range of years, as in a copyright line, in a source header, a docstring or a page. The handbook computes its year; `LICENSE` is the one file with a range, kept current by `tools/update_year.py` and checked when a release is published. `tests/test_years.py` scans the repository and lists the few allowed files.
