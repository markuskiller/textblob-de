"""Values of the README examples. A change of one of them is a change for every user."""

import pytest

from textblob_de import PatternTagger, TextBlobDE

TEXT = (
    "Heute ist der 3. Mai 2014 und Dr. Meier feiert seinen 43. Geburtstag. "
    "Das ist ein hässliches Auto."
)


def test_sentences():
    assert len(TextBlobDE(TEXT).sentences) == 2


def test_tags():
    assert TextBlobDE(TEXT).tags[:8] == [
        ("Heute", "RB"),
        ("ist", "VB"),
        ("der", "DT"),
        ("3.", "LS"),
        ("Mai", "NN"),
        ("2014", "CD"),
        ("und", "CC"),
        ("Dr.", "NN"),
    ]


def test_noun_phrases():
    assert list(TextBlobDE(TEXT).noun_phrases) == [
        "Mai 2014",
        "Dr. Meier",
        "seinen 43. Geburtstag",
        "hässliches Auto",
    ]


def test_sentiment():
    blob = TextBlobDE(TEXT)
    assert tuple(blob.sentences[1].sentiment) == (-1.0, 0.0)
    # Since 0.5.0 the tagger knows "feiert": its lemma "feiern" is in the sentiment
    # lexicon (0.7), so the first sentence is positive. The text has the mean of both.
    assert tuple(blob.sentences[0].sentiment) == (0.7, 0.0)
    assert tuple(blob.sentiment) == (pytest.approx(-0.15), 0.0)


def test_pattern_tagger():
    assert PatternTagger().tag("Das ist ein schönes Auto.") == [
        ("Das", "DT"),
        ("ist", "VB"),
        ("ein", "DT"),
        ("schönes", "JJ"),
        ("Auto", "NN"),
    ]
