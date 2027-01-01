# Changelog

## 0.5.0 (unreleased)

- **Python 3.10 or later is required** (`requires-python = ">=3.10"`, was 3.8). Use `textblob-de==0.4.4` on Python 3.8 and 3.9
- **Sentence splitting by rule; no NLTK data is needed any more.** This changes output. `NLTKPunktTokenizer`, the default tokenizer, keeps its name and still runs the code of NLTK's Punkt tokenizer, but without the trained German model: a list of abbreviations (new data file `textblob_de/data/de-abbreviations.txt`, 173 entries) and eight rules take its place. Nothing is downloaded: `python -m textblob.download_corpora` and `python -m nltk.downloader punkt_tab` are no longer necessary, and the result no longer depends on the installed NLTK version (tested with NLTK 3.7 to 3.10)
  - Fixed: ordinal numbers no longer end a sentence, `Mein 1. Hauptfach war doof mein 2. Versuch war etwas besser.` is one sentence ([Issue #8](https://github.com/markuskiller/textblob-de/issues/8)). A sentence that ends in a number is still found: `Er ist 3. Sie ist 4.`. An ordinal is recognised after an article, a possessive or a short preposition (`die 8. Klasse`, `ein 2. Versuch`, `im 1. Stock`, `die 1000. Ausgabe`, `die 3. UN-Resolution`); a year after a preposition ends the sentence (`seit 1990. Deutschland ...`)
  - Fixed: a sentence that ends in a full stop and a closing quotation mark (`.«`, `.“`, `.»`, `."`) is split from the next one ([Issue #14](https://github.com/markuskiller/textblob-de/issues/14)), and `»Komm!«, rief sie.` stays one sentence
  - Fixed: common abbreviations such as `ggf.`, `i.d.R.`, `Abb.`, `Abschn.`, `ca.`, `evtl.`, `Fa.` do not split a sentence. **New:** `NLTKPunktTokenizer(abbreviations=["Hst.", "lfd."])` adds abbreviations of your own texts; pass the tokenizer to `TextBlobDE(text, tokenizer=...)` or `BlobberDE(tokenizer=...)` ([Issue #20](https://github.com/markuskiller/textblob-de/issues/20))
  - **New:** `NLTKPunktTokenizer(newlines=...)` says what a single line break means: `"space"` (default: nothing; only a blank line ends a sentence), `"break"` (every line break ends a sentence) or `"auto"` (a line break ends a sentence after a short line without final punctuation, for headings and lists; not for narrow columns)
  - Changed: a blank line always ends a sentence (a heading without a full stop used to run into the next paragraph), a sentence is split after `...` or `…` when a capital letter follows, and a sentence no longer starts with white space when the text does
  - Measured on eight test sets (four German Universal Dependencies test files, two dialogue texts in two quotation styles, 5,712 sentence boundaries): mean F1 .910 → .972, false splits 100 → 39, missed boundaries 567 → 567. On held-out text that no rule was written on (11,400 boundaries): false splits 218 → 150, missed 1,239 → 1,241. Speed: more than 1 million characters per second. `benchmarks/sentences.py` reproduces the figures; the results are in `benchmarks/results/`. `benchmarks/fetch_ud.py` fetches the files of Universal Dependencies release 2.19 and checks each one against its SHA-256 value
  - Limits: a sentence without final punctuation (a heading) is only found at a blank line or with `newlines="break"` or `"auto"`; these are 511 of the 567 missed boundaries. After an abbreviation of the list, a new sentence is found if it starts with an article, pronoun, preposition, conjunction or adverb (`... Brot usw. Dann geht er.`), but not if it starts with a noun or a name
  - `PatternTokenizer` and the bundled `pattern` parser: the numbers `0.` to `31.` are no longer listed as abbreviations (`ABBREVIATIONS_DE`, `pattern_de.ABBREVIATIONS`). The same rules as above decide whether a number with a full stop is an ordinal inside a sentence. This removes the limitation of 0.4.4 (`Er ist 3. Sie ist 4.` is two sentences again) and covers larger numbers (`seinen 43. Geburtstag`, `die 100. Ausgabe`)
  - Everything that depends on the sentence boundaries changes with them: on the project's fixed text (46 short texts) the default tokenizer finds 278 sentences where 0.4.4 found 320 (21 texts differ; the blob sentiment of 14 and the noun phrases of 11 texts change with the boundaries). `tests/data/golden.json` is regenerated
  - The development set-up needs no NLTK data, and CI downloads none. One CI job runs with NLTK 3.8.1
- **Sentiment: nouns are found.** This changes output. `PatternAnalyzer` (the default analyzer) lower-cased the text before it looked a word up, and the 3,800 nouns of the polarity lexicon are written with a capital letter, so that no noun was ever found: `Das ist ein Erfolg` had polarity 0.0 ([Issue #22](https://github.com/markuskiller/textblob-de/issues/22))
  - Fixed: a word is looked up as it is written. `Das ist ein Erfolg` is 1.0, `Das war kein Erfolg` is -0.5, `Sie hat Angst.` is -1.0. A noun is also found in a text without capital letters (`das war ein erfolg`), unless its lower-case spelling is another German word: `Er sucht seinen Hund.` stays 0.0 (`sucht` is not `Sucht`), and so do `trotz`, `nichts` and the other words that the tagger lexicon or the verb table list in lower case
  - Changed: an adjective before a noun keeps its own value (`ein schöner Erfolg` gives two values; the bundled pattern code treated the adjective as an intensifier of the noun and dropped it). An entry with polarity 0 (`Auto`, `Hund`; 594 nouns) counts as an unknown word, so `Das ist ein hässliches Auto.` stays -1.0
  - Changed: an intensity word that no known word follows (`viel`, `mehr`, `kaum`, `wenig`, `extrem`, `gar`, `überhaupt`) counts for nothing. In 0.4.4 it lowered the mean polarity and was the only source of a subjectivity above 0.0: `Das Auto ist schön und kostet viel.` was (0.5, 0.5) and is (1.0, 0.0). Subjectivity is now 0.0 except for emoticons
  - The polarity lexicon `textblob_de/data/de-sentiment.xml` was audited and 69 of its entries corrected: the polarity sign of 41 entries contradicted the plain meaning of the word and is reversed (`furchtlos`, `schmerzlos`, `feinfühlig` were negative; `anwidern`, `androhen`, `krisengeschüttelt`, `Bärendienst` were positive), the spelling of 22 entries is corrected (`erqickend`, `Diphterie`, `Exitenzkrise`) and 6 entries are removed (five misspelled doubles of listed words, and `osteuropäisch`). The header of the file lists every changed entry; `LICENSES.md` and `NOTICE` record the modification. The lexicon now has 7,958 entries
  - Measured in three classes (macro-F1) on three German test sets, SB10k, GermEval 2017 and PotTS: .442 → .470, .356 → .374, .384 → .421; mean .394 → .422. A text takes 2 to 4 ms instead of 80 to 100 ms. `benchmarks/sentiment.py` reproduces the figures, `benchmarks/fetch_sentiment.py` fetches the test sets (not part of the repository)
  - **New:** `python tools/audit` checks the bundled lexicons for mistakes of form (duplicates, malformed entries, values outside the allowed set, a noun in lower case, the same word with opposite signs). It runs in CI
  - On the project's fixed text, the sentiment of 10 of the 46 texts changes. `tests/data/golden.json` is regenerated
- **Faster start, and no repeated work per blob.** No change to output (the golden test passes unchanged)
  - `import textblob_de` imports neither NLTK nor `TextBlob` and reads no data file: 2 to 3 ms instead of about 335 ms. The classes are imported when they are first used (`textblob_de.TextBlobDE`, `from textblob_de import TextBlobDE`, `from textblob_de import *` and `textblob_de.blob` work as before). On Python 3.15 the package also declares its submodules in `__lazy_modules__` (PEP 810). Type checkers see the real classes
  - Each data file is read once per process, at first use, and shared: a second `TextBlobDE("...")` costs about 0.02 ms (0.4.4: 84 ms, it built the sentence tokenizer again), and a later blob with all properties about 3 ms (0.4.4: 127 ms). `PatternParserNPExtractor` no longer reads the verb table again for each instance
  - This also holds when several threads start together: the data files and the sentence tokenizer are loaded under a lock, each once, and a thread never works with a half-filled table. (The bundled `pattern` code loaded its tables without a lock.) A table whose file could not be read is empty again and is loaded at the next use
  - The first use of a class still pays for the import of NLTK and TextBlob (about 0.33 s, as before), and the first blob for the data it uses: about 0.09 s with all properties (0.4.4: 0.27 s). Figures: one Windows laptop, Python 3.10, 3.13 and 3.15; `tests/test_startup.py` checks the properties (no NLTK after import, no data file read at import, each file read once) and one time: a later blob is created in under a millisecond
- Project base renewed, without a change to the package's code or output:
  - One `pyproject.toml` (PEP 621, build backend `hatchling`) replaces `setup.py` with its custom commands, `MANIFEST.in`, `tox.ini`, `run_tests.py` and the three `requirements*.txt`. The package is in `src/textblob_de`. The version is written in one place, `__version__` in `src/textblob_de/__init__.py`
  - Licence metadata is the SPDX expression `MIT AND BSD-3-Clause AND Apache-2.0` (own code; bundled `pattern` code and data; German Polarity Lexicon). New file `textblob_de/data/LICENSES.md` lists every bundled data file with source, licence and whether it was modified. `NOTICE` now names the German Polarity Lexicon, and the distribution includes the text of the Apache License 2.0
  - Development uses `uv` with dependency groups (`test`, `docs`, `lint`, `build`, `dev`) and a lock file; `uv sync` prepares a fresh clone. `ruff` is configured in `pyproject.toml`
  - The `Makefile` is gone. Its targets are replaced by GitHub Actions workflows and by the plain commands in the new `AGENTS.md`; `CONTRIBUTING.md` links to it. Targets without use today (Bitbucket push, `register`, PDF docs) are dropped
  - One README and one changelog, in Markdown: `README.md`, `CHANGELOG.md` (was `HISTORY.rst`, dates are ISO dates now), `AUTHORS.md`, `CONTRIBUTING.md`. The `.rst` twins, `prepare_docs.py` and the pandoc step are removed. The description on PyPI is `README.md`
  - Removed the Wing IDE project files and the unused theme copy `docs/src/_themes`; removed the docs pages about the Makefile
  - CI: tests run on Python 3.10 to 3.15 with `TextBlob` 0.15.3 (the declared minimum, was 0.17.1) and the newest release. The new job *CI passed* summarises all jobs and is the only required check. `dependabot.yml` keeps the pinned actions and the development dependencies current
- Code modernisation, without a change to output (the golden test passes unchanged):
  - Python 2 support is removed from the code: `textblob_de.compat` is gone, `Word` subclasses `str`, no `from __future__` imports, coding cookies, `unicode` or `basestring`
  - The bundled `pattern` code is always used; an installed package named `pattern` is never imported (the PyPI project of that name is an unrelated package, and upstream pattern is archived). The bundled code uses package-relative imports, so `import textblob_de` no longer edits `sys.path` and no longer creates a top-level module `_pattern`. `from _pattern.de import ...` with `textblob_de/ext` on the `PYTHONPATH` therefore no longer works; use `from textblob_de.packages import pattern_de`
  - **Removed** the bundled `pattern` `search` module and its export `textblob_de.packages.pattern_search`: nothing used it and it could not run on Python 3 (`xrange`, `sort(cmp=...)`). Also removed the bundled `_pattern/compat.py`
  - `pattern_text.Model()` raises `ImportError` with a clear message instead of trying to import `pattern.vector`, which was never bundled
  - Type hints on all functions of the package's own modules and a `py.typed` marker; `mypy` checks the package's own code (`disallow_untyped_defs`), the bundled pattern code is excluded
  - Only `str` counts as a string: `WordList.append(b"...")` and `.extend()` no longer turn bytes into a `Word` with the text `b'...'`, and the classifiers no longer treat bytes as a file name
  - `PatternParserNPExtractor` reads the verb table as UTF-8 on every platform (it used the locale's encoding, which on Windows with Python before 3.15 garbled verb forms with umlauts)
  - `python -m textblob_de.ext._pattern.text.de -s "Das ist ein Satz."` works (the bundled command line used an import that only worked on Python 2)
  - The bundled parser and sentiment functions decode byte strings as UTF-8 before they work on them (on Python 3 they raised `TypeError`). The lexicon files are closed after reading (no `ResourceWarning`). `pattern_text.parse()` and the other functions that choose a language module raise `ImportError` for a language that is not bundled, instead of a `ValueError` from a Python 2 import call
- Tests and CI:
  - The tests are plain pytest (`assert`, `pytest.raises`, fixtures, markers). `nose`/`pynose` and every `unittest.TestCase` are gone. 187 tests are collected (131 before)
  - The 13 tests of `tests/test_blob.py` that were skipped are reviewed: 12 run now (they check the `NotImplementedError` of the methods that have no German implementation, and the classifier and analyzer overrides); one is an expected failure with a written reason (`WordList.lemmatize()` does not reduce plural nouns). About 600 lines of commented-out English tests are removed, and 39 new tests cover `TextBlobDE` with German text
  - New `tests/test_packaging.py`: the installed distribution holds its data files and licence files, every data file is listed in `LICENSES.md`, the only dependency is `textblob`, and the import leaves `sys.path` alone. `tests/test_baseline.py` replaces the script `tests/check_baseline.py`
  - The tests no longer need NLTK's `wordnet` data
  - CI runs the tests on **Linux, macOS and Windows** (Python 3.10 to 3.15, oldest and newest `TextBlob`, 36 jobs, each testing the built wheel). New jobs: *Lint and type check* (`ruff check`, `ruff format --check`, `mypy`, bundled code compiles without warnings), *Docs* (Sphinx build, warnings are errors) and a check of the file lists of sdist and wheel in *Build* (`tools/check_dist.py`). All are part of *CI passed*
  - `ruff check` and `ruff format --check` pass for the whole repository, not only for `src/`
- `CONTRIBUTING.md` describes how a release is published, and how a release tag is changed. The upload jobs of `publish.yml` stop if the release tag no longer points to the commit they built
- Docs: the licence page describes the three licences of the package and shows `NOTICE`
- Tests: `tests/test_golden.py` compares the output on a fixed German text (46 texts, about 275 sentences, written for this project) with `tests/data/golden.json`, which was recorded with release 0.4.4 as installed from PyPI: sentences, tokens, tags, lemmas, noun phrases, parse output and sentiment, and the bundled inflection functions on a word list. `python tests/golden.py --write` regenerates the file. A change that is not meant to alter output must leave it untouched

## 0.4.4 (2026-12-31)

- Fixed installation with `TextBlob` 0.18 and later (`ModuleNotFoundError: No module named 'textblob.translate'`, [Issue #24](https://github.com/markuskiller/textblob-de/issues/24)). Merged [Pull Request #25](https://github.com/markuskiller/textblob-de/pull/25) (thanks @fmos)
- Removed `translate()` and `detect_language()`, following their removal from `TextBlob`. Both raise `NotImplementedError` on blobs, sentences and words, with every supported `TextBlob` version (without this, `TextBlob` < 0.18 would still send the text to Google)
- Supported Python versions: 3.8 to 3.15 (`python_requires='>=3.8'`). Python 2 and Python < 3.8 are no longer supported; use `textblob-de==0.4.3` there
- Minimum `TextBlob` version is now 0.15.3
- Fixed `TypeError` in `pattern_de.tenses()` for verb forms that are both past participle and finite form, e.g. `entschieden` ([Issue #23](https://github.com/markuskiller/textblob-de/issues/23), thanks @RajK853)
- `setup.py` reads the README and the changelog as UTF-8, independent of the locale ([Issue #13](https://github.com/markuskiller/textblob-de/issues/13))
- The package description on PyPI is Markdown now (`README.md` and the new `HISTORY.md`, which `make docs` generates from `HISTORY.rst`). At present PyPI shows reStructuredText descriptions of new uploads as plain text
- Fixed invalid escape sequences in the bundled `pattern` code (`SyntaxWarning` on Python 3.12 and later)
- Tests run on GitHub Actions (replaces Travis-CI); `pynose` replaces `nose` as test runner
- `python run_tests.py` (used by `tox` and `make test`) found no tests on Windows and reported success. It finds them now, and fails when no test runs
- Fixed docs build on [RTD](http://textblob-de.readthedocs.org) (`.readthedocs.yaml`, theme installed from PyPI)
- Merged [Pull Request #21](https://github.com/markuskiller/textblob-de/pull/21) (thanks @anetschka)
- Fixed tests
- `PatternTokenizer`: extended list of abbreviations. New are legal abbreviations (`BGBl.`, `ABl.`, `Bundesgesetzbl.`, `gem.`, `v.`), spaced forms such as `z. B.`, and the ordinals `0.` to `31.`
  - Changed behaviour: dates and ordinals no longer end a sentence. `Heute ist der 3. Mai.` and `Er wohnt im 2. Stock.` are one sentence each (0.4.3 split them after the number)
  - Known limitation: a sentence that ends in a number from 0 to 31 or in one of the new abbreviations runs into the next sentence. `Er ist 3. Sie ist 4.` is one sentence now (two in 0.4.3). This also changes results that depend on sentence boundaries, for example the sentiment of a blob created with `tokenizer=PatternTokenizer()`
  - `PatternTagger`, `PatternParser`, `PatternAnalyzer` and `PatternParserNPExtractor` use `PatternTokenizer` when they are used on their own. The default tokenizer of `TextBlobDE`, `NLTKPunktTokenizer`, is not affected

## 0.4.3 (2019-01-03)

- Added support for Python3.7 (`StopIteration --> return`) [Pull Request #18](https://github.com/markuskiller/textblob-de/pull/18) (thanks @andrewmfiorillo)
- Fixed tests for Google translation examples
- Updated tox/Travis-CI config files to include latest Python & pypy versions
- Updated sphinx_rtd_theme to version 0.4.2 to fix rendering problems on [RTD](http://textblob-de.readthedocs.org)
- Updated `setup.py publish` commands, `Makefile` & `Manifest.in` to new PyPI (using `twine`)

## 0.4.2 (2015-05-02)

- Removed dependency on [NLTK,](https://github.com/nltk/nltk/) as it already is a [TextBlob](http://textblob.readthedocs.org/en/dev/) dependency
- Temporary workaround for [NLTK Issue #824](https://github.com/nltk/nltk/issues/824) for tox/Travis-CI
- (update 13/01/2015) [NLTK Issue #824](https://github.com/nltk/nltk/issues/824) fixed, workaround removed
- Enabled `pattern` tagset conversion (`'penn'|'universal'|'stts'`) for `PatternTagger`
- Added tests for tagset conversion
- Fixed test for Arabic translation example (Google translation has changed)
- Added tests for lemmatizer
- Bugfix: `PatternAnalyzer` no longer breaks on subsequent ocurrences of the same `(word, tag)` pairs on Python3 see comments to [Pull Request #11](https://github.com/markuskiller/textblob-de/pull/11)
- Bugfix/performance enhancement: Sentiment dictionary in `PatternAnalyzer` no longer reloaded for every sentence [Pull Request #11](https://github.com/markuskiller/textblob-de/pull/11) (thanks @Arttii)

## 0.4.1 (2014-10-03)

- Docs hosted on [RTD](http://textblob-de.readthedocs.org)
- Removed dependency on nltk's depricated `PunktWordTokenizer` and replaced it with `TreebankWordTokenizer` see [nltk/nltk#746 (comment)](https://github.com/nltk/nltk/pull/746#issuecomment-57625756) for details

## 0.4.0 (2014-09-17)

- Fixed [Issue #7](https://github.com/markuskiller/textblob-de/issues/7) (restore `textblob>=0.9.0` compatibility)
- Depend on `nltk3`. Vendorized `nltk` was removed in `textblob>=0.9.0`
- Fixed `ImportError` on Python2 (`unicodecsv`)

## 0.3.1 (2014-08-29)

- Improved `PatternParserNPExtractor` (less false positives in verb filter)
- Made sure that all keyword arguments with default `None` are checked with `is not None`
- Fixed shortcut to `_pattern.de` in vendorized library
- Added `Makefile` to facilitate development process
- Added docs and API reference

## 0.3.0 (2014-08-14)

- Fixed [Issue #5](https://github.com/markuskiller/textblob-de/issues/5) (text + space + period)

## 0.2.9 (2014-08-14)

- Fixed tokenization in `PatternParser` (if initialized manually, punctuation was not always separated from words)
- Improved handling of empty strings (Issue #3) and of strings containing single punctuation marks (Issue #4) in `PatternTagger` and `PatternParser`
- Added tests for empty strings and for strings containing single punctuation marks

## 0.2.8 (2014-08-14)

- Fixed [Issue #3](https://github.com/markuskiller/textblob-de/issues/3) (empty string)
- Fixed [Issue #4](https://github.com/markuskiller/textblob-de/issues/4) (space + punctuation)

## 0.2.7 (2014-08-13)

- Fixed [Issue #1](https://github.com/markuskiller/textblob-de/issues/1) lemmatization of strings containing a forward slash (`/`)
- Enhancement [Issue #2](https://github.com/markuskiller/textblob-de/issues/2) use the same rtype as `textblob` for sentiment detection.
- Fixed tokenization in `PatternParserLemmatizer`

## 0.2.6 (2014-08-04)

- Fixed `MANIFEST.in` for package data in `sdist`

## 0.2.5 (2014-08-04)

- `sdist` is non-functional as important files are missing due to a misconfiguration in `MANIFEST.in` - does not affect `wheels`
- Major internal refactoring (but no backwards-incompatible API changes) with the aim of restoring complete compatibility to original `pattern>=2.6` library on Python2
- Separation of `textblob` and `pattern` code
- On Python2 the vendorized version of `pattern.text.de` is only used if original is not installed (same as `nltk`)
- Made `pattern.de.pprint` function and all parser keywords accessible to customise parser output
- Access to complete `pattern.text.de` API on Python2 and Python3 `from textblob_de.packages import pattern_de as pd`
- `tox` passed on all major platforms (Win/Linux/OSX)

## 0.2.3 (2014-07-26)

- Lemmatizer: `PatternParserLemmatizer()` extracts lemmata from Parser output
- Improved polarity analysis through look-up of lemmatised word forms

## 0.2.2 (2014-07-22)

- Option: Include punctuation in `tags`/`pos_tags` properties (`b = TextBlobDE(text, tagger=PatternTagger(include_punc=True))`)
- Added `BlobberDE()` class initialized with German models
- `TextBlobDE()`, `Sentence()`, `WordList()` and `Word()` classes are now all initialized with German models
- Restored complete API compatibility with `textblob.tokenizers` module of the main [TextBlob](http://textblob.readthedocs.org/en/dev/) library

## 0.2.1 (2014-07-20)

- Noun Phrase Extraction: `PatternParserNPExtractor()` extracts NPs from Parser output
- Refactored the way `TextBlobDE()` passes on arguments and keyword arguments to individual tools
- *Backwards-incompatible*: Deprecate `parser_show_lemmata=True` keyword in `TextBlob()`. Use `parser=PatternParser(lemmata=True)` instead.

## 0.2.0 (2014-07-18)

- vastly improved tokenization (`NLTKPunktTokenizer` and `PatternTokenizer` with tests)
- consistent use of specified tokenizer for all tools
- `TextBlobDE` with initialized default models for German
- Parsing (`PatternParser`) plus `test_parsers.py`
- **EXPERIMENTAL** implementation of Polarity detection (`PatternAnalyzer`)
- first attempt at extracting German Polarity clues into `de-sentiment.xml`
- tox tests passing for py26, py27, py33 and py34

## 0.1.3 (2014-07-09)

- First release on PyPI

## 0.1.0 - 0.1.2 (2014-07-09)

- First release on github
- A number of experimental releases for testing purposes
- Adapted version badges, tests & travis-ci config
- Code adapted from sample extension [textblob-fr](https://github.com/sloria/textblob-fr)
- Language specific linguistic resources copied from [pattern-de](https://github.com/clips/pattern/tree/master/pattern/text/de)
