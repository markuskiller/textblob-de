"""Read by mypy, not run: the public names keep their types.

``textblob_de/__init__.py`` imports its classes on first use. A type checker
must still see the classes themselves and not the ``object`` that the
module-level ``__getattr__`` returns. ``uv run mypy`` checks this file
(``files`` in ``[tool.mypy]``); a wrong type below is an error there.
"""

import textblob_de
from textblob_de import (
    BlobberDE,
    LexiconAnalyzer,
    NLTKPunktTokenizer,
    PatternAnalyzer,
    PatternParser,
    PatternParserLemmatizer,
    PatternParserNPExtractor,
    PatternTagger,
    PatternTokenizer,
    Sentence,
    TextBlobDE,
    Word,
    WordList,
)
from textblob_de import blob as blob_module


def check() -> None:
    blob: TextBlobDE = TextBlobDE("Das ist ein Satz.", tokenizer=NLTKPunktTokenizer())
    same: blob_module.TextBlobDE = textblob_de.TextBlobDE("Noch einer.")
    sentences: list[str] = NLTKPunktTokenizer(newlines="break").sent_tokenize("Eins. Zwei.")
    tagger: PatternTagger = textblob_de.PatternTagger()
    classes: tuple[type, ...] = (
        BlobberDE,
        LexiconAnalyzer,
        PatternAnalyzer,
        PatternParser,
        PatternParserLemmatizer,
        PatternParserNPExtractor,
        PatternTokenizer,
        Sentence,
        Word,
        WordList,
    )
    polarity: float = LexiconAnalyzer(threshold=0.0).analyze("Das ist gut.")[0]
    del blob, same, sentences, tagger, classes, polarity
