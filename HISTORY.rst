Changelog
---------

0.5.0 (unreleased)
++++++++++++++++++

* ``CONTRIBUTING.rst`` describes how a release is published, and how a release tag is changed
* Tests: ``tests/test_golden.py`` compares the output on a fixed German text (46 texts, about 275 sentences, written for this project) with ``tests/data/golden.json``, which was recorded with release 0.4.4 as installed from PyPI: sentences, tokens, tags, lemmas, noun phrases, parse output and sentiment, and the bundled inflection functions on a word list. ``python tests/golden.py --write`` regenerates the file. A change that is not meant to alter output must leave it untouched

0.4.4 (31/12/2026)
++++++++++++++++++

* Fixed installation with ``TextBlob`` 0.18 and later (``ModuleNotFoundError: No module named 'textblob.translate'``, `Issue #24 <https://github.com/markuskiller/textblob-de/issues/24>`_). Merged `Pull Request #25 <https://github.com/markuskiller/textblob-de/pull/25>`_ (thanks @fmos)
* Removed ``translate()`` and ``detect_language()``, following their removal from ``TextBlob``. Both raise ``NotImplementedError`` on blobs, sentences and words, with every supported ``TextBlob`` version (without this, ``TextBlob`` < 0.18 would still send the text to Google)
* Supported Python versions: 3.8 to 3.15 (``python_requires='>=3.8'``). Python 2 and Python < 3.8 are no longer supported; use ``textblob-de==0.4.3`` there
* Minimum ``TextBlob`` version is now 0.15.3
* Fixed ``TypeError`` in ``pattern_de.tenses()`` for verb forms that are both past participle and finite form, e.g. ``entschieden`` (`Issue #23 <https://github.com/markuskiller/textblob-de/issues/23>`_, thanks @RajK853)
* ``setup.py`` reads the README and the changelog as UTF-8, independent of the locale (`Issue #13 <https://github.com/markuskiller/textblob-de/issues/13>`_)
* The package description on PyPI is Markdown now (``README.md`` and the new ``HISTORY.md``, which ``make docs`` generates from ``HISTORY.rst``). At present PyPI shows reStructuredText descriptions of new uploads as plain text
* Fixed invalid escape sequences in the bundled ``pattern`` code (``SyntaxWarning`` on Python 3.12 and later)
* Tests run on GitHub Actions (replaces Travis-CI); ``pynose`` replaces ``nose`` as test runner
* ``python run_tests.py`` (used by ``tox`` and ``make test``) found no tests on Windows and reported success. It finds them now, and fails when no test runs
* Fixed docs build on `RTD <http://textblob-de.readthedocs.org>`_ (``.readthedocs.yaml``, theme installed from PyPI)
* Merged `Pull Request #21 <https://github.com/markuskiller/textblob-de/pull/21>`_ (thanks @anetschka)
* Fixed tests
* ``PatternTokenizer``: extended list of abbreviations. New are legal abbreviations (``BGBl.``, ``ABl.``, ``Bundesgesetzbl.``, ``gem.``, ``v.``), spaced forms such as ``z. B.``, and the ordinals ``0.`` to ``31.``

  * Changed behaviour: dates and ordinals no longer end a sentence. ``Heute ist der 3. Mai.`` and ``Er wohnt im 2. Stock.`` are one sentence each (0.4.3 split them after the number)
  * Known limitation: a sentence that ends in a number from 0 to 31 or in one of the new abbreviations runs into the next sentence. ``Er ist 3. Sie ist 4.`` is one sentence now (two in 0.4.3). This also changes results that depend on sentence boundaries, for example the sentiment of a blob created with ``tokenizer=PatternTokenizer()``
  * ``PatternTagger``, ``PatternParser``, ``PatternAnalyzer`` and ``PatternParserNPExtractor`` use ``PatternTokenizer`` when they are used on their own. The default tokenizer of ``TextBlobDE``, ``NLTKPunktTokenizer``, is not affected


0.4.3 (03/01/2019)
++++++++++++++++++

* Added support for Python3.7 (``StopIteration --> return``) `Pull Request #18 <https://github.com/markuskiller/textblob-de/pull/18>`_ (thanks @andrewmfiorillo)
* Fixed tests for Google translation examples
* Updated tox/Travis-CI config files to include latest Python & pypy versions
* Updated sphinx_rtd_theme to version 0.4.2 to fix rendering problems on `RTD <http://textblob-de.readthedocs.org>`_
* Updated ``setup.py publish`` commands, ``Makefile`` & ``Manifest.in`` to new PyPI (using ``twine``)

0.4.2 (02/05/2015)
++++++++++++++++++

* Removed dependency on `NLTK, <https://github.com/nltk/nltk/>`_ as it already is a `TextBlob <http://textblob.readthedocs.org/en/dev/>`_ dependency
* Temporary workaround for `NLTK Issue #824 <https://github.com/nltk/nltk/issues/824>`_ for tox/Travis-CI
* (update 13/01/2015) `NLTK Issue #824 <https://github.com/nltk/nltk/issues/824>`_ fixed, workaround removed
* Enabled ``pattern`` tagset conversion (``'penn'|'universal'|'stts'``) for ``PatternTagger``
* Added tests for tagset conversion
* Fixed test for Arabic translation example (Google translation has changed)
* Added tests for lemmatizer
* Bugfix: ``PatternAnalyzer`` no longer breaks on subsequent ocurrences of the same ``(word, tag)`` pairs on Python3 see comments to `Pull Request #11 <https://github.com/markuskiller/textblob-de/pull/11>`_
* Bugfix/performance enhancement: Sentiment dictionary in ``PatternAnalyzer`` no longer reloaded for every sentence `Pull Request #11 <https://github.com/markuskiller/textblob-de/pull/11>`_ (thanks @Arttii)

0.4.1 (03/10/2014)
++++++++++++++++++

* Docs hosted on `RTD <http://textblob-de.readthedocs.org>`_
* Removed dependency on nltk's depricated ``PunktWordTokenizer`` and replaced it with ``TreebankWordTokenizer`` see  `nltk/nltk#746 (comment) <https://github.com/nltk/nltk/pull/746#issuecomment-57625756>`_ for details

0.4.0 (17/09/2014)
++++++++++++++++++

* Fixed `Issue #7 <https://github.com/markuskiller/textblob-de/issues/7>`_ (restore ``textblob>=0.9.0`` compatibility)
* Depend on ``nltk3``. Vendorized ``nltk`` was removed in ``textblob>=0.9.0``
* Fixed ``ImportError`` on Python2 (``unicodecsv``)


0.3.1 (29/08/2014)
++++++++++++++++++

* Improved ``PatternParserNPExtractor`` (less false positives in verb filter)
* Made sure that all keyword arguments with default ``None`` are checked with ``is not None``
* Fixed shortcut to ``_pattern.de`` in vendorized library
* Added ``Makefile`` to facilitate development process
* Added docs and API reference

0.3.0 (14/08/2014)
++++++++++++++++++

* Fixed `Issue #5 <https://github.com/markuskiller/textblob-de/issues/5>`_ (text + space + period)

0.2.9 (14/08/2014)
++++++++++++++++++

* Fixed tokenization in ``PatternParser`` (if initialized manually, punctuation was not always separated from words)
* Improved handling of empty strings (Issue #3) and of strings containing single punctuation marks (Issue #4) in ``PatternTagger`` and ``PatternParser``
* Added tests for empty strings and for strings containing single punctuation marks

0.2.8 (14/08/2014)
++++++++++++++++++

* Fixed `Issue #3 <https://github.com/markuskiller/textblob-de/issues/3>`_ (empty string)
* Fixed `Issue #4 <https://github.com/markuskiller/textblob-de/issues/4>`_ (space + punctuation)

0.2.7 (13/08/2014)
++++++++++++++++++

* Fixed `Issue #1 <https://github.com/markuskiller/textblob-de/issues/1>`_ lemmatization of strings containing a forward slash (``/``)
* Enhancement `Issue #2 <https://github.com/markuskiller/textblob-de/issues/2>`_ use the same rtype as ``textblob`` for sentiment detection.
* Fixed tokenization in ``PatternParserLemmatizer``

0.2.6 (04/08/2014)
++++++++++++++++++

* Fixed ``MANIFEST.in`` for package data in ``sdist``

0.2.5 (04/08/2014)
++++++++++++++++++

* ``sdist`` is non-functional as important files are missing due to a misconfiguration in ``MANIFEST.in`` - does not affect ``wheels``
* Major internal refactoring (but no backwards-incompatible API changes) with the aim of restoring complete compatibility to original ``pattern>=2.6`` library on Python2
* Separation of ``textblob`` and ``pattern`` code
* On Python2 the vendorized version of ``pattern.text.de`` is only used if original is not installed (same as ``nltk``)
* Made ``pattern.de.pprint`` function and all parser keywords accessible to customise parser output
* Access to complete ``pattern.text.de`` API on Python2 and Python3 ``from textblob_de.packages import pattern_de as pd``
* ``tox`` passed on all major platforms (Win/Linux/OSX)

0.2.3 (26/07/2014)
++++++++++++++++++

* Lemmatizer: ``PatternParserLemmatizer()`` extracts lemmata from Parser output
* Improved polarity analysis through look-up of lemmatised word forms

0.2.2 (22/07/2014)
++++++++++++++++++

* Option: Include punctuation in ``tags``/``pos_tags`` properties (``b = TextBlobDE(text, tagger=PatternTagger(include_punc=True))``)
* Added ``BlobberDE()`` class initialized with German models
* ``TextBlobDE()``, ``Sentence()``, ``WordList()`` and ``Word()`` classes are now all initialized with German models
* Restored complete API compatibility with ``textblob.tokenizers`` module of the main `TextBlob <http://textblob.readthedocs.org/en/dev/>`_ library

0.2.1 (20/07/2014)
++++++++++++++++++

* Noun Phrase Extraction: ``PatternParserNPExtractor()`` extracts NPs from Parser output
* Refactored the way ``TextBlobDE()`` passes on arguments and keyword arguments to individual tools
* *Backwards-incompatible*: Deprecate ``parser_show_lemmata=True`` keyword in ``TextBlob()``. Use ``parser=PatternParser(lemmata=True)`` instead.

0.2.0 (18/07/2014)
++++++++++++++++++

* vastly improved tokenization (``NLTKPunktTokenizer`` and ``PatternTokenizer`` with tests)
* consistent use of specified tokenizer for all tools
* ``TextBlobDE`` with initialized default models for German
* Parsing (``PatternParser``) plus ``test_parsers.py``
* **EXPERIMENTAL** implementation of Polarity detection (``PatternAnalyzer``)
* first attempt at extracting German Polarity clues into ``de-sentiment.xml``
* tox tests passing for py26, py27, py33 and py34

0.1.3 (09/07/2014)
++++++++++++++++++

* First release on PyPI

0.1.0 - 0.1.2 (09/07/2014)
++++++++++++++++++++++++++

* First release on github
* A number of experimental releases for testing purposes
* Adapted version badges, tests & travis-ci config
* Code adapted from sample extension `textblob-fr <https://github.com/sloria/textblob-fr>`_
* Language specific linguistic resources copied from `pattern-de <https://github.com/clips/pattern/tree/master/pattern/text/de>`_
