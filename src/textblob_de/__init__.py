"""German language support for TextBlob.

Documentation: https://textblob-de.readthedocs.io/

``import textblob_de`` is cheap: the classes are imported when they are first
used (``textblob_de.TextBlobDE``, ``from textblob_de import TextBlobDE``).
Only then are TextBlob and NLTK imported, which takes about 0.3 seconds.
"""

import sys
from importlib import import_module

# Not imported from "typing": that import alone would take most of the time
# this module needs. Type checkers treat a variable of this name as true.
TYPE_CHECKING = False

__version__ = "0.5.0rc1"

__author__ = "Markus Killer"
__license__ = "MIT"

__all__ = [
    "BlobberDE",
    "LexiconAnalyzer",
    "NLTKPunktTokenizer",
    "PatternAnalyzer",
    "PatternParser",
    "PatternParserLemmatizer",
    "PatternParserNPExtractor",
    "PatternTagger",
    "PatternTokenizer",
    "Sentence",
    "TextBlobDE",
    "Word",
    "WordList",
]

# Where each public name is defined.
_EXPORTS = {
    "BlobberDE": "textblob_de.blob",
    "Sentence": "textblob_de.blob",
    "TextBlobDE": "textblob_de.blob",
    "Word": "textblob_de.blob",
    "WordList": "textblob_de.blob",
    "PatternParserLemmatizer": "textblob_de.lemmatizers",
    "PatternParserNPExtractor": "textblob_de.np_extractors",
    "PatternParser": "textblob_de.parsers",
    "LexiconAnalyzer": "textblob_de.sentiments",
    "PatternAnalyzer": "textblob_de.sentiments",
    "PatternTagger": "textblob_de.taggers",
    "NLTKPunktTokenizer": "textblob_de.tokenizers",
    "PatternTokenizer": "textblob_de.tokenizers",
}
_SUBMODULES = frozenset(
    {
        "_sentences",
        "base",
        "blob",
        "classifiers",
        "ext",
        "lemmatizers",
        "lexicon_sentiment",
        "np_extractors",
        "packages",
        "parsers",
        "sentiments",
        "taggers",
        "tokenizers",
    }
)

# Python 3.15 and later (PEP 810): imports of these modules in this file are
# lazy. The module is loaded when one of the imported names is first used.
# Earlier Python versions ignore the list and use __getattr__ below.
__lazy_modules__ = [
    "textblob_de.blob",
    "textblob_de.lemmatizers",
    "textblob_de.np_extractors",
    "textblob_de.parsers",
    "textblob_de.sentiments",
    "textblob_de.taggers",
    "textblob_de.tokenizers",
]

if TYPE_CHECKING or sys.version_info >= (3, 15):
    from textblob_de.blob import BlobberDE, Sentence, TextBlobDE, Word, WordList
    from textblob_de.lemmatizers import PatternParserLemmatizer
    from textblob_de.np_extractors import PatternParserNPExtractor
    from textblob_de.parsers import PatternParser
    from textblob_de.sentiments import LexiconAnalyzer, PatternAnalyzer
    from textblob_de.taggers import PatternTagger
    from textblob_de.tokenizers import NLTKPunktTokenizer, PatternTokenizer


if not TYPE_CHECKING:

    def __getattr__(name: str) -> object:
        """Import a public class or a submodule when it is first asked for."""
        if name not in _EXPORTS and name not in _SUBMODULES:
            raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
        module = _EXPORTS.get(name, f"{__name__}.{name}")
        try:
            value = import_module(module)
        except AttributeError as error:
            # Python reports an AttributeError from this function as "cannot
            # import name 'TextBlobDE'" and drops the reason. The reason is an
            # error inside the imported module or one of its dependencies.
            raise ImportError(f"cannot import {module}: {error}", name=module) from error
        if name in _EXPORTS:
            value = getattr(value, name)
        globals()[name] = value
        return value

    def __dir__() -> list[str]:
        return sorted({*globals(), *_EXPORTS, *_SUBMODULES})
