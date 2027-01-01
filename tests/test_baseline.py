"""Values shown in the README and kept stable since release 0.4.4."""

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
    assert tuple(blob.sentiment) == (-0.5, 0.0)
    assert tuple(blob.sentences[1].sentiment) == (-1.0, 0.0)


def test_pattern_tagger():
    assert PatternTagger().tag("Das ist ein schönes Auto.") == [
        ("Das", "DT"),
        ("ist", "VB"),
        ("ein", "DT"),
        ("schönes", "JJ"),
        ("Auto", "NN"),
    ]
