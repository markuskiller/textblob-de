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


# --- tagger lexicon ---------------------------------------------------------------

LEXICON_HEAD = ";;; comment\n"
VERBS = "gehen,gehe,gehst,geht,gehen,geht,gehend,ging\n"
GOOD_LEXICON = [
    "Hund NN ",
    "gehe VVFIN ",
    "gehen VVINF VVFIN",
    "gehst VVFIN ",
    "geht VVFIN ",
    "ging VVFIN ",
]


def tagger_files(tmp_path, monkeypatch, lexicon_lines, context="", morphology="", sort=True):
    """Point the audits to a package directory that holds only the given files."""
    import tagger_lexicon
    import tagger_rules

    directory = tmp_path / "ext" / "_pattern" / "text" / "de"
    directory.mkdir(parents=True)
    lines = sorted(lexicon_lines) if sort else lexicon_lines
    (directory / "de-lexicon.txt").write_bytes((LEXICON_HEAD + "\n".join(lines)).encode("utf-8"))
    (directory / "de-verbs.txt").write_bytes(VERBS.encode("utf-8"))
    (directory / "de-context.txt").write_bytes(context.encode("utf-8"))
    (directory / "de-morphology.txt").write_bytes(morphology.encode("utf-8"))
    monkeypatch.setattr(tagger_lexicon, "package_directory", lambda: tmp_path)
    monkeypatch.setattr(tagger_rules, "package_directory", lambda: tmp_path)
    monkeypatch.setattr(tagger_lexicon, "LOWER_CASE_NOUNS_ACCEPTED", set())
    monkeypatch.setattr(tagger_lexicon, "_auxiliaries", lambda: {"ging"})
    return tagger_lexicon, tagger_rules


def test_tagger_lexicon_without_mistakes(tmp_path, monkeypatch):
    audit, _ = tagger_files(tmp_path, monkeypatch, [*GOOD_LEXICON, "Ein- TRUNC ", "- - "])
    assert audit.check() == []


@pytest.mark.parametrize(
    ("lines", "finding"),
    [
        ([*GOOD_LEXICON, "Hund NE "], "form listed twice: Hund"),
        ([*GOOD_LEXICON, "Katze NN  "], "line is not a form and its tags"),
        ([*GOOD_LEXICON, "Katze"], "line is not a form and its tags"),
        ([*GOOD_LEXICON, "Katze NN Maus NN"], "same tag twice in one entry: Katze"),
        ([*GOOD_LEXICON, "Katze\tNN"], "line is not a form and its tags"),
        ([*GOOD_LEXICON, ""], "line is not a form and its tags"),
        ([*GOOD_LEXICON, "laufen VB "], "tag that the code does not know: laufen (VB)"),
        ([*GOOD_LEXICON, "ihr PPER POSS"], "tag that the code does not know: ihr (POSS)"),
        ([*GOOD_LEXICON, "Straße NN "], "form with ß"),
        ([*GOOD_LEXICON, "hund NN "], "noun without a capital letter: hund"),
        ([*GOOD_LEXICON, "hans NE "], "noun without a capital letter: hans"),
        ([*GOOD_LEXICON, "StraÃe NN "], "not printable or was wrongly decoded"),
        ([*GOOD_LEXICON, "Stra\u200be NN "], "not printable or was wrongly decoded"),
        ([*GOOD_LEXICON, "Katze NN \r"], "carriage return in the file"),
        (
            [line for line in GOOD_LEXICON if not line.startswith("gehst")],
            "not in the lexicon: gehst",
        ),
        (
            [line.replace("ging VVFIN", "ging NN") for line in GOOD_LEXICON],
            "auxiliary or modal verb that is missing or not tagged as a verb: ging",
        ),
    ],
)
def test_tagger_lexicon_mistakes_are_found(tmp_path, monkeypatch, lines, finding):
    audit, _ = tagger_files(tmp_path, monkeypatch, lines)
    findings = audit.check()
    assert any(finding in message for message in findings), findings


def test_tagger_lexicon_must_be_sorted(tmp_path, monkeypatch):
    lines = [*sorted(GOOD_LEXICON), "Apfel NN "]
    audit, _ = tagger_files(tmp_path, monkeypatch, lines, sort=False)
    assert "entries are not sorted by code point: Apfel" in audit.check()


def test_tagger_lexicon_must_be_utf8(tmp_path, monkeypatch):
    audit, _ = tagger_files(tmp_path, monkeypatch, GOOD_LEXICON)
    path = tmp_path / "ext" / "_pattern" / "text" / "de" / "de-lexicon.txt"
    path.write_bytes(path.read_bytes() + "\nKäse NN ".encode("latin-1"))
    assert audit.check()[0].startswith("file is not UTF-8")


def test_an_accepted_lower_case_noun_must_still_be_in_the_lexicon(tmp_path, monkeypatch):
    audit, _ = tagger_files(tmp_path, monkeypatch, [*GOOD_LEXICON, "km NN "])
    monkeypatch.setattr(audit, "LOWER_CASE_NOUNS_ACCEPTED", {"km", "kg"})
    assert audit.check() == ["accepted exception that is no longer an exception: kg"]


def test_the_lexicon_has_every_form_of_the_auxiliary_and_modal_verbs():
    """The forms that issue #9 missed (bist, seid, hast ...) cannot get lost again."""
    import tagger_lexicon

    forms = tagger_lexicon._auxiliaries()
    assert {"bist", "seid", "hast", "habt", "wirst", "willst", "wollt", "sollst"} <= forms
    assert len(forms) > 140


# --- tagger rules -----------------------------------------------------------------

GOOD_CONTEXT = (
    "NN NE PREVTAG NE\n* KON CURWD und\nNN ADJA SURROUNDTAG STAART NN\nADV KON LBIGRAM , aber"
)
GOOD_MORPHOLOGY = "XX e fchar ADJA 926.7\n- char NN 4\nADJA t fhassuf 1 VVPP 245.9\nung hassuf 3 NN 12\nNN s fhassuf 1 NNS 3"


def test_tagger_rules_without_mistakes(tmp_path, monkeypatch):
    _, audit = tagger_files(tmp_path, monkeypatch, GOOD_LEXICON, GOOD_CONTEXT, GOOD_MORPHOLOGY)
    assert audit.check() == []


@pytest.mark.parametrize(
    ("rule", "finding"),
    [
        (
            "ARTDEF PRELS SURROUNDTAG C ARTDIND",
            "contextual rule with a tag that the code does not know: line 5",
        ),
        ("ARTDEF PRELATIV NEXTTAG NN", "contextual rule with a tag that the code does not know"),
        ("STAART NN NEXTTAG NN", "contextual rule with a tag that the code does not know"),
        ("NN * NEXTTAG NN", "contextual rule with a tag that the code does not know"),
        ("ADV KON PREV1OR2OR3WORD weder", "command that the code does not implement: line 5"),
        ("NN NE PREVTAG", "contextual rule without a command and its arguments"),
        ("NN NE SURROUNDTAG NE", "contextual rule without a command and its arguments"),
        ("NN NE PREVTAG NE NE", "contextual rule without a command and its arguments"),
        ("NN  NE PREVTAG NE", "contextual rule without a command and its arguments"),
    ],
)
def test_contextual_rule_mistakes_are_found(tmp_path, monkeypatch, rule, finding):
    _, audit = tagger_files(tmp_path, monkeypatch, GOOD_LEXICON, GOOD_CONTEXT + "\n" + rule)
    findings = audit.check()
    assert any(finding in message for message in findings), findings


@pytest.mark.parametrize(
    ("rule", "finding"),
    [
        ("ung hassuf 3 NOUN 12", "morphological rule with a tag that the code does not know"),
        ("NOUN s fhassuf 1 NNS 3", "morphological rule with a tag that the code does not know"),
        ("ung hassuffix 3 NN 12", "morphological rule without a command, a tag and a score"),
        ("ung hassuf 3 NN many", "morphological rule without a command, a tag and a score"),
        ("ung hassuf", "morphological rule without a command, a tag and a score"),
    ],
)
def test_morphological_rule_mistakes_are_found(tmp_path, monkeypatch, rule, finding):
    _, audit = tagger_files(
        tmp_path, monkeypatch, GOOD_LEXICON, GOOD_CONTEXT, GOOD_MORPHOLOGY + "\n" + rule
    )
    findings = audit.check()
    assert any(finding in message for message in findings), findings


def test_the_code_implements_every_command_that_the_audit_accepts():
    """A rule with a command the code does not have would never apply, without a message."""
    import inspect

    import tagger_rules

    from textblob_de.ext._pattern.text import Context, Morphology

    context = inspect.getsource(Context.apply)
    for command in tagger_rules.CONTEXT_COMMANDS:
        assert f'cmd == "{command}"' in context, command
    morphology = inspect.getsource(Morphology.apply)
    for command in tagger_rules.MORPHOLOGY_COMMANDS:
        assert f'cmd == "{command}"' in morphology, command
