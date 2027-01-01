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
    monkeypatch.setattr(tagger_lexicon, "VERB_FORMS_NOT_LISTED", frozenset())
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
            # the same word with a capital letter is another entry
            [*(line for line in GOOD_LEXICON if not line.startswith("gehst")), "Gehst NN "],
            "not in the lexicon: gehst",
        ),
        ([*GOOD_LEXICON, "Feür NN "], "ue, ae or oe was wrongly made an umlaut: Feür"),
        ([*GOOD_LEXICON, "Qülle NN "], "ue, ae or oe was wrongly made an umlaut: Qülle"),
        ([], "file has no entries"),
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


def test_a_word_with_an_umlaut_after_a_vowel_can_be_accepted(tmp_path, monkeypatch):
    audit, _ = tagger_files(tmp_path, monkeypatch, [*GOOD_LEXICON, "geübt VVPP "])
    assert audit.check() == []


def test_a_verb_form_can_be_accepted_as_not_listed(tmp_path, monkeypatch):
    """Only by name, and only while the reason holds: the word with a capital letter."""
    without = [line for line in GOOD_LEXICON if not line.startswith("gehst")]
    audit, _ = tagger_files(tmp_path, monkeypatch, [*without, "Gehst NN "])
    monkeypatch.setattr(audit, "VERB_FORMS_NOT_LISTED", frozenset({"gehst"}))
    assert audit.check() == []


@pytest.mark.parametrize(
    ("lines", "accepted"),
    [
        (GOOD_LEXICON, "gehst"),  # is listed
        ([line for line in GOOD_LEXICON if not line.startswith("gehst")], "gehst"),  # no Gehst
        ([*GOOD_LEXICON, "Laufe NN "], "laufe"),  # not a form of the verb table
    ],
)
def test_an_accepted_verb_form_must_still_be_an_exception(tmp_path, monkeypatch, lines, accepted):
    audit, _ = tagger_files(tmp_path, monkeypatch, lines)
    monkeypatch.setattr(audit, "VERB_FORMS_NOT_LISTED", frozenset({accepted}))
    findings = audit.check()
    assert any(
        message.startswith("verb form accepted as not listed") and message.endswith(accepted)
        for message in findings
    ), findings


def test_the_verb_forms_that_are_not_listed_are_few():
    """The list does not grow without notice: each form is an open question of the audit."""
    import tagger_lexicon

    assert len(tagger_lexicon.VERB_FORMS_NOT_LISTED) == 298
    assert {"ass", "biss", "wand", "frage"} <= tagger_lexicon.VERB_FORMS_NOT_LISTED
    assert not {"essen", "berichtet", "versagt"} & tagger_lexicon.VERB_FORMS_NOT_LISTED


def test_the_audit_knows_the_forms_of_the_auxiliary_and_modal_verbs():
    """The forms that issue #9 missed (bist, seid, hast ...) cannot get lost again:
    the audit of the lexicon asks for each of these forms."""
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
        # the code does not find a command in capital letters
        ("ung HASSUF 3 NN 12", "morphological rule without a command, a tag and a score"),
        ("NN s FHASSUF 1 NNS 3", "morphological rule without a command, a tag and a score"),
    ],
)
def test_morphological_rule_mistakes_are_found(tmp_path, monkeypatch, rule, finding):
    _, audit = tagger_files(
        tmp_path, monkeypatch, GOOD_LEXICON, GOOD_CONTEXT, GOOD_MORPHOLOGY + "\n" + rule
    )
    findings = audit.check()
    assert any(finding in message for message in findings), findings


@pytest.mark.parametrize(
    ("context", "morphology", "name"),
    [("", GOOD_MORPHOLOGY, "de-context.txt"), (GOOD_CONTEXT, "", "de-morphology.txt")],
)
def test_a_rule_file_without_rules_is_found(tmp_path, monkeypatch, context, morphology, name):
    _, audit = tagger_files(tmp_path, monkeypatch, GOOD_LEXICON, context, morphology)
    assert audit.check() == [f"file has no rules: {name}"]


def test_the_code_reads_the_command_of_a_morphological_rule_in_lower_case_only():
    """Why the audit does not accept HASSUF: the rule would not apply."""
    from textblob_de.ext._pattern.text import Morphology

    rules = Morphology()
    list.extend(rules, [["ung", "hassuf", "3", "NN", "12"]])
    assert rules.apply(["Zeitung", "XX"]) == ["Zeitung", "NN"]
    list.clear(rules)
    list.extend(rules, [["x", "hassuf", "1", "YY", "1"], ["ung", "HASSUF", "3", "NN", "12"]])
    assert rules.apply(["Zeitung", "XX"]) == ["Zeitung", "XX"]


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


# --- verb table -------------------------------------------------------------------

GOOD_VERBS = [
    "gehen,gehe,gehst,geht,gehen,geht,gehend,ging,gingst,ging,gingen,gingt,gegangen,"
    "geh,geht,gehen,gehe,gehest,gehen,gehet,ginge,gingest,gingen,ginget",
    "ausgehen,gehe aus,gehst aus,geht aus,ausgehen,geht aus,ausgehend,,,,,,ausgegangen,,,,,,,,,,,",
]


def verb_file(tmp_path, monkeypatch, lines, head=";;; comment\n"):
    import verb_table

    directory = tmp_path / "ext" / "_pattern" / "text" / "de"
    directory.mkdir(parents=True)
    (directory / "de-verbs.txt").write_bytes((head + "\n".join(lines)).encode("utf-8"))
    monkeypatch.setattr(verb_table, "package_directory", lambda: tmp_path)
    return verb_table


def test_verb_table_without_mistakes(tmp_path, monkeypatch):
    assert verb_file(tmp_path, monkeypatch, GOOD_VERBS).check() == []


@pytest.mark.parametrize(
    ("line", "finding"),
    [
        (GOOD_VERBS[0].replace("gingen,gingt", "Gingen,gingt"), "not letters in lower case"),
        (GOOD_VERBS[0].replace("gehst", "gehst2"), "not letters in lower case"),
        (GOOD_VERBS[0].replace("gehe,gehst", "gehe  aus,gehst"), "not letters in lower case"),
        (GOOD_VERBS[0].replace("geh,geht", "geht"), "line without 24 forms"),
        (GOOD_VERBS[0].replace("gehen,gehe,", ",gehe,", 1), "without an infinitive: line 4"),
        (GOOD_VERBS[0].replace("ging,", "giß,", 1), "form with ß"),
        (GOOD_VERBS[0].replace("gehe,", "qülle,", 1), "wrongly made an umlaut: qülle"),
        (GOOD_VERBS[0].replace("gehe,", "braü,", 1), "wrongly made an umlaut: braü"),
        (GOOD_VERBS[0], "line listed twice: gehen"),
        (GOOD_VERBS[1] + "\r", "carriage return in the file"),
    ],
)
def test_verb_table_mistakes_are_found(tmp_path, monkeypatch, line, finding):
    findings = verb_file(tmp_path, monkeypatch, [*GOOD_VERBS, line]).check()
    assert any(finding in message for message in findings), findings


def test_verb_table_must_have_a_comment_and_verbs(tmp_path, monkeypatch):
    audit = verb_file(tmp_path, monkeypatch, GOOD_VERBS, head="")
    assert audit.check() == ["file does not start with its comment: ;;;"]
    (tmp_path / "ext" / "_pattern" / "text" / "de" / "de-verbs.txt").write_bytes(b";;; comment")
    assert audit.check() == ["file has no verbs: ext/_pattern/text/de/de-verbs.txt"]


def test_verb_table_must_be_utf8(tmp_path, monkeypatch):
    audit = verb_file(tmp_path, monkeypatch, GOOD_VERBS)
    path = tmp_path / "ext" / "_pattern" / "text" / "de" / "de-verbs.txt"
    path.write_bytes(path.read_bytes() + "\nüben".encode("latin-1"))
    assert audit.check()[0].startswith("file is not UTF-8")


def test_the_verb_table_has_the_forms_that_were_damaged():
    """überqüren, qüllen, beqümen, qütschen, tü and braü are gone; the lemma is right."""
    from textblob_de.packages import pattern_de

    lemma = pattern_de.verbs.lemma
    assert lemma("überquert") == "überqueren"
    assert lemma("quillt") == "quellen"
    assert lemma("quetschte") == "quetschen"
    assert lemma("tue") == "tun"
    assert lemma("wuchsen") == "wachsen"
    assert "qüllen" not in pattern_de.verbs


# --- lists in code ----------------------------------------------------------------


def test_lists_in_code_without_mistakes():
    import code_lists

    assert code_lists.check() == []


@pytest.mark.parametrize(
    ("module", "name", "value", "finding"),
    [
        ("de", "ABBREVIATIONS", {"Dr.", " S."}, "abbreviation with a space at its start or end"),
        ("de", "ABBREVIATIONS", {"Dr.", "usw"}, "without its full stop: 'usw'"),
        (
            "inflect",
            "plural_inflections",
            [("rau", "raün"), ("aal", "äle")],
            "ue, ae or oe was wrongly made an umlaut: raün",
        ),
        (
            "inflect",
            "plural_inflections",
            [("rau", "rauen"), ("frau", "frauen")],
            "plural rule that never applies: frau (after rau)",
        ),
        (
            "inflect",
            "singular_inflections",
            [("en", ""), ("innen", "in")],
            "singular rule that never applies: innen (after en)",
        ),
        ("inflect", "gender_neuter", ("chen", "ung"), "gender ending listed twice: ung"),
        ("inflect", "prefix_separable", ("ab", "weg", "weg"), "verb prefix listed twice: weg"),
    ],
)
def test_mistakes_in_the_lists_in_code_are_found(monkeypatch, module, name, value, finding):
    import code_lists

    from textblob_de.ext._pattern.text import de
    from textblob_de.ext._pattern.text.de import inflect

    monkeypatch.setattr({"de": de, "inflect": inflect}[module], name, value)
    findings = code_lists.check()
    assert any(finding in message for message in findings), findings


def test_a_gender_ending_behind_a_shorter_one_is_found(monkeypatch):
    """The state before 0.5.0: the lists were tried one after the other."""
    import code_lists

    from textblob_de.ext._pattern.text.de import inflect

    def in_order(word, pos="NN"):
        for gender, endings in (
            ("m", inflect.gender_masculine),
            ("f", inflect.gender_feminine),
            ("n", inflect.gender_neuter),
        ):
            if word.endswith(endings):
                return gender
        return None

    monkeypatch.setattr(inflect, "gender", in_order)
    assert code_lists.check() == [
        "gender ending that never applies (gender() does not return its gender): lein (n), ma (n)"
    ]


def test_an_emoticon_in_two_classes_and_a_negation_twice_are_found(monkeypatch):
    import code_lists

    from textblob_de.ext._pattern import text as pattern
    from textblob_de.sentiments import sentiment

    monkeypatch.setitem(pattern.EMOTICONS, ("again", 0.5), {":-)"})
    monkeypatch.setattr(sentiment, "negations", ("nicht", "kein", "nicht", "Nie"))
    assert code_lists.check() == [
        "emoticon in two classes: :-)",
        "negation listed twice or not in lower case: nicht, Nie",
    ]


def test_mistakes_in_the_emoji_table_and_the_negations_of_the_lexicon_analyzer_are_found(
    monkeypatch,
):
    import code_lists

    from textblob_de import lexicon_sentiment

    monkeypatch.setattr(
        lexicon_sentiment, "_EMOJI_POSITIVE", "\U0001f600\u2764\ufe0f\U0001f44d\U0001f3fdx"
    )
    monkeypatch.setattr(lexicon_sentiment, "_EMOJI_NEGATIVE", "\U0001f61e\U0001f600")
    monkeypatch.setattr(lexicon_sentiment, "NEGATIONS", frozenset({"nicht", "Kein", "gar nicht"}))
    assert code_lists.check() == [
        "emoji listed twice or in two classes: \U0001f600",
        "entry of the emoji table that is not one sign (a letter, a modifier, a variation "
        "selector): U+FE0F, U+1F3FD, U+0078",
        "negation of the lexicon analyzer that is not a word in lower case: Kein, gar nicht",
    ]
