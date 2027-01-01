"""Rule-only sentence splitting (``textblob_de/_sentences.py``).

All sentences were written for these tests.
"""

import os
import subprocess
import sys

import pytest

from textblob_de import BlobberDE, TextBlobDE
from textblob_de._sentences import (
    ABBREVIATIONS_FILE,
    SentenceSplitter,
    bundled_abbreviations,
    normalize_abbreviations,
    protect_ordinals,
    restore_ordinals,
)
from textblob_de.ext._pattern.text import de as pattern_de
from textblob_de.tokenizers import NLTKPunktTokenizer, PatternTokenizer

# Words that often end a sentence. An abbreviation never ends a sentence, so
# these must not be in the list although they are abbreviations, too.
NEVER_AN_ABBREVIATION = ["max", "art", "so", "do", "mi", "di", "mo", "dir", "mag", "jan"]


@pytest.fixture(scope="module")
def split():
    return NLTKPunktTokenizer().sent_tokenize


# --- the issues ---------------------------------------------------------------


def test_issue_8_ordinals_do_not_end_a_sentence(split):
    text = (
        "Heute ist der 1. des Monats und mein Geld ist noch nicht auf dem Konto. "
        "Mein 1. Hauptfach war doof mein 2. Versuch war etwas besser."
    )
    assert split(text) == [
        "Heute ist der 1. des Monats und mein Geld ist noch nicht auf dem Konto.",
        "Mein 1. Hauptfach war doof mein 2. Versuch war etwas besser.",
    ]


@pytest.mark.parametrize("possessive", ["mein", "Mein", "deine", "seinem", "ihren", "unserer"])
def test_issue_8_possessives_before_ordinals(split, possessive):
    text = f"Das war {possessive} 2. Versuch. Er gelang."
    assert split(text) == [f"Das war {possessive} 2. Versuch.", "Er gelang."]


@pytest.mark.parametrize(
    "opening, closing", [("»", "«"), ("„", "“"), ("«", "»"), ('"', '"'), ("“", "”")]
)
def test_issue_14_split_after_the_closing_quotation_mark(split, opening, closing):
    text = (
        f"Niemand glaubte ihm. {opening}Das Wetter wird schlecht. Wir bleiben "
        f"besser hier.{closing} Das hatte der Bergführer am Morgen gesagt."
    )
    assert split(text) == [
        "Niemand glaubte ihm.",
        f"{opening}Das Wetter wird schlecht.",
        f"Wir bleiben besser hier.{closing}",
        "Das hatte der Bergführer am Morgen gesagt.",
    ]


def test_issue_20_common_abbreviations_do_not_split(split):
    text = (
        "Wir treffen uns ggf. am Bahnhof. Das gilt i.d.R. für alle. "
        "Siehe Abb. 3 und Abschn. 2 im Anhang."
    )
    assert split(text) == [
        "Wir treffen uns ggf. am Bahnhof.",
        "Das gilt i.d.R. für alle.",
        "Siehe Abb. 3 und Abschn. 2 im Anhang.",
    ]
    assert split("Ich möchte ggf. wachsen.") == ["Ich möchte ggf. wachsen."]


def test_issue_20_own_abbreviations():
    text = "Das Gerät ist lt. Hst. Angabe wartungsfrei. Es läuft seit Jahren."
    assert NLTKPunktTokenizer().sent_tokenize(text) == [
        "Das Gerät ist lt. Hst.",
        "Angabe wartungsfrei.",
        "Es läuft seit Jahren.",
    ]
    expected = ["Das Gerät ist lt. Hst. Angabe wartungsfrei.", "Es läuft seit Jahren."]
    for spelling in ("Hst.", "hst", "HST.", " Hst. "):
        assert NLTKPunktTokenizer(abbreviations=[spelling]).sent_tokenize(text) == expected
    # a single string is one abbreviation, not a list of letters
    assert NLTKPunktTokenizer(abbreviations="Hst.").sent_tokenize(text) == expected


def test_issue_20_own_abbreviations_with_textblobde_and_blobberde():
    text = "Das Gerät ist lt. Hst. Angabe wartungsfrei. Es läuft seit Jahren."
    tokenizer = NLTKPunktTokenizer(abbreviations=["Hst."])
    assert len(TextBlobDE(text).sentences) == 3
    assert len(TextBlobDE(text, tokenizer=tokenizer).sentences) == 2
    blobber = BlobberDE(tokenizer=tokenizer)
    assert [str(s) for s in blobber(text).sentences] == [
        "Das Gerät ist lt. Hst. Angabe wartungsfrei.",
        "Es läuft seit Jahren.",
    ]
    # the tokens come from the same tokenizer
    assert "Hst." in blobber(text).tokens


# --- abbreviations ------------------------------------------------------------


def test_abbreviation_file_is_well_formed():
    lines = ABBREVIATIONS_FILE.read_text(encoding="utf-8").splitlines()
    entries = [line for line in lines if not line.startswith("#")]
    assert len(entries) > 150
    assert entries == sorted(set(entries)), "sorted, no duplicates, no empty lines"
    for entry in entries:
        assert entry == entry.lower().strip(), entry
        assert not entry.endswith("."), entry
        assert " " not in entry, entry
        assert not entry.isdigit(), entry
    assert bundled_abbreviations() == frozenset(entries)


def test_words_that_end_sentences_are_not_abbreviations(split):
    assert not bundled_abbreviations() & set(NEVER_AN_ABBREVIATION)
    assert split("Das ist Max. Er hilft dir. Sie weiß, was er mag. Das ist Jan. Er lacht.") == [
        "Das ist Max.",
        "Er hilft dir.",
        "Sie weiß, was er mag.",
        "Das ist Jan.",
        "Er lacht.",
    ]


def test_normalize_abbreviations():
    assert normalize_abbreviations(["Abschn.", "i.d.R.", " ggf ", "USW."]) == {
        "abschn",
        "i.d.r",
        "ggf",
        "usw",
    }
    # the parts of a spaced abbreviation are words of their own in a text
    assert normalize_abbreviations(["Dipl. Ing."]) == {"dipl.ing", "dipl", "ing"}
    assert normalize_abbreviations(["z. B."]) == {"z.b", "z", "b"}
    assert normalize_abbreviations(["", ".", "..."]) == frozenset()
    assert normalize_abbreviations(None) == frozenset()
    assert normalize_abbreviations("Nr.") == {"nr"}
    with pytest.raises(TypeError):
        normalize_abbreviations([3])


def test_abbreviations_in_context(split):
    assert split(
        "Das kostet ca. 5 Mio. Euro, inkl. Transport usw. und ist z.B. für Dr. Keller."
    ) == ["Das kostet ca. 5 Mio. Euro, inkl. Transport usw. und ist z.B. für Dr. Keller."]
    assert split("Prof. Dr. Dipl.-Ing. Huber sprach z. B. über Brücken. Alle hörten zu.") == [
        "Prof. Dr. Dipl.-Ing. Huber sprach z. B. über Brücken.",
        "Alle hörten zu.",
    ]
    assert split("Die Muster AG & Co. KG und die Beispiel Inc. Holding wachsen.") == [
        "Die Muster AG & Co. KG und die Beispiel Inc. Holding wachsen."
    ]


def test_r8_sentence_starter_after_an_abbreviation(split):
    # An article, pronoun, preposition, conjunction or adverb with a capital
    # letter starts a new sentence.
    assert split(
        "Er kauft Obst, Brot usw. Dann geht er. Sie mag Äpfel, Birnen etc. Das reicht."
    ) == [
        "Er kauft Obst, Brot usw.",
        "Dann geht er.",
        "Sie mag Äpfel, Birnen etc.",
        "Das reicht.",
    ]
    # The pronouns of address are capitalised inside a sentence.
    assert split("Bitte senden Sie ggf. Ihre Unterlagen an Dr. Keller. Danke.") == [
        "Bitte senden Sie ggf. Ihre Unterlagen an Dr. Keller.",
        "Danke.",
    ]


def test_limit_abbreviation_before_a_noun_or_name(split):
    # Documented limit of splitting by rule: nouns and names are always
    # capitalised, so they do not show where a sentence starts.
    assert split("Er kauft Obst, Brot usw. Peter wartet draussen.") == [
        "Er kauft Obst, Brot usw. Peter wartet draussen."
    ]


# --- the rules ------------------------------------------------------------------


def test_r1_quotation_continues_after_the_closing_mark(split):
    assert split("»Komm sofort her!«, rief die Mutter. »Warum?«, fragte das Kind.") == [
        "»Komm sofort her!«, rief die Mutter.",
        "»Warum?«, fragte das Kind.",
    ]
    assert split("„Das reicht!“, sagte er. «Wirklich?», fragte sie.") == [
        "„Das reicht!“, sagte er.",
        "«Wirklich?», fragte sie.",
    ]


def test_r2_lower_case_after_exclamation_or_question(split):
    assert split("»Wo bist du?« fragte sie leise. »Hier!« rief er.") == [
        "»Wo bist du?« fragte sie leise.",
        "»Hier!« rief er.",
    ]
    assert split("Hurra! rief das Kind und rannte los.") == [
        "Hurra! rief das Kind und rannte los."
    ]


def test_r3_ordinal_after_determiner_or_preposition(split):
    assert split("Sie geht in die 8. Klasse. Er wohnt im 1. Stock.") == [
        "Sie geht in die 8. Klasse.",
        "Er wohnt im 1. Stock.",
    ]
    assert split("Das ist die 100. Ausgabe der Zeitung.") == [
        "Das ist die 100. Ausgabe der Zeitung."
    ]


@pytest.mark.parametrize("article", ["ein", "eine", "einem", "einen", "einer", "eines", "Ein"])
def test_r3_ordinal_after_the_indefinite_article(split, article):
    text = f"Das war {article} 2. Versuch. Er gelang."
    assert split(text) == [f"Das war {article} 2. Versuch.", "Er gelang."]


def test_r3_ordinal_with_more_than_three_digits(split):
    assert split("Das ist die 1000. Ausgabe der Zeitung. Sie ist dick.") == [
        "Das ist die 1000. Ausgabe der Zeitung.",
        "Sie ist dick.",
    ]
    assert split("Sie feiern den 12345. Besucher. Er bekommt Blumen.") == [
        "Sie feiern den 12345. Besucher.",
        "Er bekommt Blumen.",
    ]


def test_r3_year_after_a_preposition_ends_the_sentence(split):
    assert split("Das gilt seit 1990. Deutschland ist seither vereint.") == [
        "Das gilt seit 1990.",
        "Deutschland ist seither vereint.",
    ]
    assert split("Der Vertrag läuft bis 2030. Verlängerungen sind möglich.") == [
        "Der Vertrag läuft bis 2030.",
        "Verlängerungen sind möglich.",
    ]


def test_r3_ordinal_before_an_acronym(split):
    assert split("Die 3. UN-Resolution kam spät. Niemand hielt sich daran.") == [
        "Die 3. UN-Resolution kam spät.",
        "Niemand hielt sich daran.",
    ]
    assert split("Das ist der 2. EU-Gipfel in diesem Jahr.") == [
        "Das ist der 2. EU-Gipfel in diesem Jahr."
    ]


def test_r3_not_before_article_pronoun_or_preposition(split):
    assert split("Sie wohnt im 3. Der Lift ist defekt.") == [
        "Sie wohnt im 3.",
        "Der Lift ist defekt.",
    ]
    assert split("Von fünf Versuchen gelang der 4. Wir waren froh.") == [
        "Von fünf Versuchen gelang der 4.",
        "Wir waren froh.",
    ]
    assert split("Ich hatte eine 2. Mein Bruder hatte eine 5.") == [
        "Ich hatte eine 2.",
        "Mein Bruder hatte eine 5.",
    ]


def test_sentence_final_number(split):
    assert split("Er ist 3. Sie ist 4.") == ["Er ist 3.", "Sie ist 4."]


def test_r4_closing_mark_alone(split):
    assert split("»Geh jetzt. « Er ging.") == ["»Geh jetzt. «", "Er ging."]


def test_r4_only_when_boundaries_are_realigned():
    text = "»Geh jetzt. « Er ging."
    splitter = SentenceSplitter()
    assert splitter.tokenize(text, realign_boundaries=False) == ["»Geh jetzt.", "« Er ging."]
    assert list(splitter.span_tokenize(text, realign_boundaries=False)) == [(0, 11), (12, 22)]
    assert list(splitter.span_tokenize(text)) == [(0, 13), (14, 22)]


def test_r5_split_after_ellipsis(split):
    assert split("Er wartete ... Dann ging er. Sie zögerte… »Komm«, sagte er.") == [
        "Er wartete ...",
        "Dann ging er.",
        "Sie zögerte…",
        "»Komm«, sagte er.",
    ]
    # no split when the sentence goes on in lower case
    assert split("Er wartete ... und wartete.") == ["Er wartete ... und wartete."]


def test_r6_day_and_month(split):
    assert split(
        "Das Fest ist am Samstag, 5. Juli, im Garten. Ostern, 5. April 2015, war kalt."
    ) == [
        "Das Fest ist am Samstag, 5. Juli, im Garten.",
        "Ostern, 5. April 2015, war kalt.",
    ]
    assert split("Heute ist der 3. Mai 2014.") == ["Heute ist der 3. Mai 2014."]


def test_r7_page_number(split):
    assert split("Die Lösung steht auf S. 12 im Buch. Lies auch S. 40.") == [
        "Die Lösung steht auf S. 12 im Buch.",
        "Lies auch S. 40.",
    ]


def test_sentences_are_unchanged_parts_of_the_text():
    text = "  »Halt!«, rief er.  Niemand   hörte ihn ...  Dann war es still.\n\nEnde."
    splitter = SentenceSplitter()
    spans = splitter.span_tokenize(text)
    assert [text[a:b] for a, b in spans] == splitter.tokenize(text)
    assert splitter.tokenize(text) == [
        "»Halt!«, rief er.",
        "Niemand   hörte ihn ...",
        "Dann war es still.",
        "Ende.",
    ]
    blob = TextBlobDE(text)
    for sentence in blob.sentences:
        assert text[sentence.start_index : sentence.end_index] == str(sentence)


def test_empty_and_blank_text(split):
    assert split("") == []
    assert split("   \n\n  ") == []
    assert split("Ein Satz") == ["Ein Satz"]


# --- line breaks ------------------------------------------------------------------

LAYOUT = (
    "Der Ausflug\n"
    "\n"
    "Am Morgen fuhren wir mit dem Zug in die Berge. Es war kalt,\n"
    "aber die Sonne schien schon über den Gipfeln der Alpen.\n"
    "Einkaufsliste\n"
    "Brot und Käse für alle\n"
    "Wir wanderten drei Stunden bis zur Hütte am kleinen See."
)


def test_newlines_space_is_the_default():
    assert NLTKPunktTokenizer().sent_tokenize(LAYOUT) == [
        "Der Ausflug",
        "Am Morgen fuhren wir mit dem Zug in die Berge.",
        "Es war kalt,\naber die Sonne schien schon über den Gipfeln der Alpen.",
        "Einkaufsliste\nBrot und Käse für alle\nWir wanderten drei Stunden bis zur Hütte am kleinen See.",
    ]
    assert NLTKPunktTokenizer(newlines="space").sent_tokenize(
        LAYOUT
    ) == NLTKPunktTokenizer().sent_tokenize(LAYOUT)


def test_newlines_break():
    assert NLTKPunktTokenizer(newlines="break").sent_tokenize(LAYOUT) == [
        "Der Ausflug",
        "Am Morgen fuhren wir mit dem Zug in die Berge.",
        "Es war kalt,",
        "aber die Sonne schien schon über den Gipfeln der Alpen.",
        "Einkaufsliste",
        "Brot und Käse für alle",
        "Wir wanderten drei Stunden bis zur Hütte am kleinen See.",
    ]


def test_newlines_auto():
    assert NLTKPunktTokenizer(newlines="auto").sent_tokenize(LAYOUT) == [
        "Der Ausflug",
        "Am Morgen fuhren wir mit dem Zug in die Berge.",
        "Es war kalt,\naber die Sonne schien schon über den Gipfeln der Alpen.",
        "Einkaufsliste",
        "Brot und Käse für alle",
        "Wir wanderten drei Stunden bis zur Hütte am kleinen See.",
    ]


def test_newlines_auto_keeps_wrapped_lines_together():
    text = (
        "Die Klasse besuchte am Dienstag das neue Museum\n"
        "in der Stadt und blieb dort bis zum späten Abend\n"
        "ohne Pause"
    )
    assert NLTKPunktTokenizer(newlines="auto").sent_tokenize(text) == [text]
    # a short line that ends in a comma or a hyphen goes on in the next line
    assert NLTKPunktTokenizer(newlines="auto").sent_tokenize(
        "Wir kauften Brot,\nKäse und Obst für die lange Wanderung am See\n"
        "Danach gingen wir langsam zurück zum alten Bahn-\nhof"
    ) == [
        "Wir kauften Brot,\nKäse und Obst für die lange Wanderung am See\n"
        "Danach gingen wir langsam zurück zum alten Bahn-\nhof"
    ]


def test_newlines_windows_line_ends():
    text = "Titel\r\n\r\nErster Satz. Zweiter\r\nSatz."
    assert NLTKPunktTokenizer().sent_tokenize(text) == [
        "Titel",
        "Erster Satz.",
        "Zweiter\r\nSatz.",
    ]
    assert NLTKPunktTokenizer(newlines="break").sent_tokenize(text) == [
        "Titel",
        "Erster Satz.",
        "Zweiter",
        "Satz.",
    ]


def test_newlines_old_mac_line_ends():
    text = "Titel\r\rErster Satz. Zweiter\rSatz."
    assert NLTKPunktTokenizer().sent_tokenize(text) == [
        "Titel",
        "Erster Satz.",
        "Zweiter\rSatz.",
    ]
    assert NLTKPunktTokenizer(newlines="break").sent_tokenize(text) == [
        "Titel",
        "Erster Satz.",
        "Zweiter",
        "Satz.",
    ]


def test_newlines_unknown_value():
    with pytest.raises(ValueError, match="newlines must be one of"):
        NLTKPunktTokenizer(newlines="paragraph")


# --- ordinals for the pattern tokenizer ---------------------------------------------


def test_protect_and_restore_ordinals():
    text = "Am 3. Mai, im 2. Stock, am 4. und 5. Tag. Er ist 3. Sie ist 4."
    protected, mark = protect_ordinals(text)
    assert len(mark) == 1
    assert mark not in text
    assert protected.count(mark) == 4
    assert protected.count(".") == 3  # the full stops of "Tag.", "3." and "4." stay
    assert len(protected) == len(text)
    assert restore_ordinals([protected], mark) == [text]


def test_protect_ordinals_without_an_ordinal():
    assert protect_ordinals("Kein Punkt") == ("Kein Punkt", "")
    text = "Version 3.5 und 12.04.2014 bleiben."
    assert protect_ordinals(text) == (text, "")
    assert restore_ordinals([text], "") == [text]


def test_protect_ordinals_uses_a_character_that_is_not_in_the_text():
    """A private-use character of the text itself is never taken for the mark."""
    text = "Am 3. Mai steht \ue000 neben \ue001."
    protected, mark = protect_ordinals(text)
    assert mark == "\ue002"
    assert protected == "Am 3\ue002 Mai steht \ue000 neben \ue001."
    assert restore_ordinals([protected], mark) == [text]


@pytest.mark.parametrize("tokenizer", [NLTKPunktTokenizer, PatternTokenizer])
def test_private_use_characters_of_the_text_are_kept(tokenizer):
    text = "Das Zeichen \ue000 steht im 2. Absatz. Es bleibt dort."
    sentences = tokenizer().sent_tokenize(text)
    assert len(sentences) == 2
    assert "".join(sentences).count("\ue000") == 1
    assert "2." in sentences[0]


def test_pattern_tokenizer_keeps_ordinals():
    split = PatternTokenizer().sent_tokenize
    assert split("Das war ein 2. Versuch. Er gelang.") == [
        "Das war ein 2. Versuch .",
        "Er gelang .",
    ]
    assert split("Das ist die 1000. Ausgabe der Zeitung. Sie ist dick.") == [
        "Das ist die 1000. Ausgabe der Zeitung .",
        "Sie ist dick .",
    ]
    assert split("Die 3. UN-Resolution kam spät. Niemand hielt sich daran.") == [
        "Die 3. UN-Resolution kam spät .",
        "Niemand hielt sich daran .",
    ]
    assert split("Das gilt seit 1990. Deutschland ist seither vereint.") == [
        "Das gilt seit 1990 .",
        "Deutschland ist seither vereint .",
    ]


@pytest.mark.parametrize("encoding", ["utf-8", "cp1252"])
def test_pattern_parser_takes_bytes(encoding):
    """pattern's parser accepts byte strings; the ordinals in them are protected, too."""
    text = "Der 3. März war schön. Größe zählt."
    expected = ["Der 3. März war schön .", "Größe zählt ."]
    assert pattern_de.parser.find_tokens(text) == expected
    assert pattern_de.parser.find_tokens(text.encode(encoding)) == expected


# --- no NLTK data, no model -----------------------------------------------------------


@pytest.mark.subprocess
def test_quick_start_runs_without_nltk_data(tmp_path):
    """The default pipeline loads no NLTK resource: it works with an empty data directory."""
    code = """
import nltk, nltk.data
nltk.data.path[:] = [DATA]
def refuse(*args, **kwargs):
    raise AssertionError(f"NLTK data requested: {args!r}")
nltk.data.find = nltk.data.load = refuse
from textblob_de import TextBlobDE
blob = TextBlobDE(
    "Heute ist der 3. Mai 2014 und Dr. Meier feiert seinen 43. Geburtstag. "
    "Ich gratuliere ihm herzlich!"
)
assert len(blob.sentences) == 2, blob.sentences
assert blob.tokens[:4] == ["Heute", "ist", "der", "3."], blob.tokens
assert blob.words and blob.tags and blob.noun_phrases is not None
assert blob.sentiment.polarity > 0
assert blob.words.lemmatize()
print("ok")
""".replace("DATA", repr(str(tmp_path)))
    env = dict(os.environ, NLTK_DATA=str(tmp_path), PYTHONUTF8="1")
    result = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, env=env, encoding="utf-8"
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "ok"
