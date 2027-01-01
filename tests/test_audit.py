"""The bundled word lists and lexicons pass the checks of ``tools/audit``."""

import sys
from pathlib import Path

import pytest

AUDIT = Path(__file__).resolve().parent.parent / "tools" / "audit"
sys.path.insert(0, str(AUDIT))

import common  # noqa: E402
import sentiment_lexicon  # noqa: E402

GOOD = (
    '<word confidence="1.0" form="{}" intensity="1.0" polarity="{}" pos="{}" subjectivity="0.0"/>'
)


def lexicon(tmp_path, monkeypatch, *words):
    """Point the audit to a lexicon that holds only the given <word> elements."""
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "de-sentiment.xml").write_text(
        '<sentiment language="de">' + "".join(words) + "</sentiment>", encoding="utf-8"
    )
    monkeypatch.setattr(sentiment_lexicon, "package_directory", lambda: tmp_path)
    monkeypatch.setattr(sentiment_lexicon, "OPPOSITE_SIGNS_ACCEPTED", set())


def test_the_installed_package_has_no_findings():
    import runpy

    with pytest.raises(SystemExit) as finished:
        runpy.run_path(str(AUDIT), run_name="__main__")
    assert finished.value.code == 0


def test_the_audit_reads_the_installed_package():
    import textblob_de

    assert common.package_directory() == Path(textblob_de.__file__).parent


def test_sentiment_lexicon_without_mistakes(tmp_path, monkeypatch):
    lexicon(
        tmp_path,
        monkeypatch,
        GOOD.format("Erfolg", "1.0", "NN"),
        GOOD.format("gut", "1.0", "JJ"),
        GOOD.format("gut_gelaunt", "0.7", "JJ"),
        GOOD.format("Reha-Kur", "0.7", "NN"),
        '<word confidence="1.0" form="viel" intensity="2.0" polarity="0.0" pos="RB" subjectivity="1.0"/>',
    )
    assert sentiment_lexicon.check() == []


@pytest.mark.parametrize(
    ("words", "finding"),
    [
        ([GOOD.format("gut", "1.0", "JJ")] * 2, "entry listed twice: gut (JJ)"),
        ([GOOD.format("erfolg", "1.0", "NN")], "noun without a capital letter: erfolg"),
        (
            [GOOD.format("Gut", "1.0", "JJ")],
            "capital letter on an entry of one word that is not a noun",
        ),
        ([GOOD.format("gut", "0.5", "JJ")], "polarity is not one of"),
        ([GOOD.format("gut", "gut", "JJ")], "polarity is not one of"),
        (
            [GOOD.format("gut", "1.0", "JJ").replace('confidence="1.0"', 'confidence="high"')],
            "confidence is not a number above 0 and at most 1: gut",
        ),
        (
            [GOOD.format("gut", "1.0", "JJ").replace('confidence="1.0"', 'confidence="1.5"')],
            "confidence is not a number above 0 and at most 1: gut",
        ),
        (
            [GOOD.format("gut", "1.0", "JJ").replace('subjectivity="0.0"', 'subjectivity="x"')],
            "subjectivity is not between 0 and 1: gut",
        ),
        (
            [GOOD.format("gut", "1.0", "JJ").replace('intensity="1.0"', 'intensity="x"')],
            "intensity is not above 0: gut",
        ),
        ([GOOD.format("gut", "1.0", "ADJ")], "part of speech is not NN, JJ, VB or RB: gut (ADJ)"),
        ([GOOD.format("groß", "0.7", "JJ")], "form is not a word: 'groß'"),
        ([GOOD.format("sehr gut", "1.0", "JJ")], "form is not a word: 'sehr gut'"),
        ([GOOD.format(" gut", "1.0", "JJ")], "form is not a word: ' gut'"),
        (
            [GOOD.format("Staunen", "-0.7", "NN"), GOOD.format("staunen", "1.0", "VB")],
            "spellings that differ only in case have opposite signs: staunen",
        ),
        (
            ['<word form="gut" polarity="1.0" pos="JJ"/>'],
            "entry without exactly the six attributes: gut",
        ),
        (
            [
                '<word confidence="1.0" form="gut" intensity="2.0" polarity="1.0" pos="JJ" subjectivity="0.0"/>'
            ],
            "intensity other than 1 on an entry that is not an adverb with polarity 0: gut",
        ),
    ],
)
def test_sentiment_lexicon_mistakes_are_found(tmp_path, monkeypatch, words, finding):
    lexicon(tmp_path, monkeypatch, *words)
    findings = sentiment_lexicon.check()
    assert any(finding in message for message in findings), findings


def test_findings_name_at_most_ten_examples():
    findings = common.Findings()
    findings.add("rule", [str(n) for n in range(25)])
    assert findings.messages == ["rule: 0, 1, 2, 3, 4, 5, 6, 7, 8, 9 and 15 more"]
