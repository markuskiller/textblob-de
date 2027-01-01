"""German language support for TextBlob.

Documentation: https://textblob-de.readthedocs.io/
"""

from textblob_de.blob import BlobberDE, Sentence, TextBlobDE, Word, WordList
from textblob_de.lemmatizers import PatternParserLemmatizer
from textblob_de.np_extractors import PatternParserNPExtractor
from textblob_de.parsers import PatternParser
from textblob_de.sentiments import PatternAnalyzer
from textblob_de.taggers import PatternTagger
from textblob_de.tokenizers import NLTKPunktTokenizer, PatternTokenizer

__version__ = "0.5.0a1"

__author__ = "Markus Killer"
__license__ = "MIT"

__all__ = [
    "BlobberDE",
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
