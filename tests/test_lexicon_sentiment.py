"""The sentiment by look-up: ``textblob_de.lexicon_sentiment`` and ``LexiconAnalyzer``."""

import json
import subprocess
import sys
import time
from pathlib import Path

import pytest

from textblob_de import BlobberDE, LexiconAnalyzer, PatternAnalyzer, TextBlobDE, lexicon_sentiment
from textblob_de.lexicon_sentiment import EMOJI, MOOD, THRESHOLD, assessments, sentiment, tokenize
from textblob_de.sentiments import sentiment as pattern_lexicon

GOLDEN = Path(__file__).parent / "data" / "golden.json"


def polarities(text, **options):
    return [(words, polarity) for words, polarity, _, _ in assessments(text, **options)]


def run(code):
    result = subprocess.run(
        [sys.executable, "-W", "error", "-c", code],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert result.returncode == 0, result.stderr
    return result.stdout.strip()


class TestModule:
    def test_it_needs_neither_nltk_nor_textblob(self):
        out = run(
            "import sys\n"
            "from textblob_de.lexicon_sentiment import sentiment\n"
            "print(sentiment('Das war ein schöner Abend.'))\n"
            "print(sorted(m for m in sys.modules if m.split('.')[0] in ('nltk', 'textblob')))"
        )
        assert out.splitlines() == ["(1.0, 0.0)", "[]"]

    def test_no_file_is_read_at_import_and_each_file_once(self):
        out = run(
            "import sys, threading\n"
            "opened = []\n"
            "def hook(event, args):\n"
            "    if event == 'open' and isinstance(args[0], str):\n"
            "        name = args[0].replace('\\\\', '/')\n"
            "        if '/textblob_de/' in name and name.endswith(('.txt', '.xml')):\n"
            "            opened.append(name.rsplit('/', 1)[1])\n"
            "sys.addaudithook(hook)\n"
            "from textblob_de import lexicon_sentiment\n"
            "print(opened)\n"
            "start = threading.Barrier(8)\n"
            "def job():\n"
            "    start.wait()\n"
            "    lexicon_sentiment.sentiment('Die Erfolge waren schön, die Kriege nicht.')\n"
            "threads = [threading.Thread(target=job) for _ in range(8)]\n"
            "for thread in threads: thread.start()\n"
            "for thread in threads: thread.join()\n"
            "print(sorted(opened))"
        )
        assert out.splitlines() == ["[]", "['de-lexicon.txt', 'de-sentiment.xml', 'de-verbs.txt']"]

    def test_a_text_takes_less_than_a_millisecond(self):
        """Measured: 0.03 ms. The fastest of many calls counts (see test_startup)."""
        text = "Das Essen war nicht gut, aber die Bedienung war freundlich und schnell :-)"
        sentiment(text)
        fastest = float("inf")
        for _ in range(2000):
            start = time.perf_counter()
            sentiment(text)
            fastest = min(fastest, time.perf_counter() - start)
            if fastest < 0.001:
                break
        assert fastest < 0.001

    def test_the_values_are_those_of_the_lexicon_file(self):
        lexicon = lexicon_sentiment._lexicon()
        assert len(lexicon.values) == len(pattern_lexicon)
        for form, (polarity, subjectivity) in lexicon.values.items():
            assert [polarity, subjectivity] == list(pattern_lexicon[form][None][:2]), form
        assert {polarity for polarity, _ in lexicon.values.values()} == {-1.0, -0.7, 0.0, 0.7, 1.0}

    def test_a_word_is_found_under_the_same_entry_as_by_the_pattern_analyzer(self):
        """``key`` is written twice (this module imports no TextBlob): both must agree."""
        lexicon = lexicon_sentiment._lexicon()
        golden = json.loads(GOLDEN.read_text(encoding="utf-8"))
        words = {word for text in golden["texts"].values() for word in tokenize(text["text"])}
        words |= set(lexicon.values)
        assert len(words) > 8000
        for word in words:
            for spelling in (word, word.lower(), word.capitalize(), word.upper()):
                for initial in (False, True):
                    assert lexicon.key(spelling, initial) == pattern_lexicon.key(
                        spelling, initial
                    ), (spelling, initial)


class TestTokenize:
    def test_words_numbers_and_signs(self):
        assert tokenize("Super-Sache, oder? Um 8.30 Uhr für 3,50 Fr.!") == [
            *("Super", "-", "Sache", ",", "oder", "?"),
            *("Um", "8.30", "Uhr", "für", "3,50", "Fr", ".", "!"),
        ]

    def test_addresses_names_and_character_references_are_one_token(self):
        text = "@Glück_1 schreibt: https://example.org/gut:) www.gut.de &amp;) &#38; #Glück"
        assert tokenize(text) == [
            *("@Glück_1", "schreibt", ":", "https://example.org/gut:)", "www.gut.de"),
            *("&amp;", ")", "&#38;", "#", "Glück"),
        ]
        assert polarities(text) == [(["Glück"], 1.0)]

    def test_empty_text_and_white_space(self):
        assert tokenize("") == []
        assert tokenize(" \n\t ") == []


POSITIVE = ":) :-) :)) :-))) ;) ;-) =) :] :} :D :-D :DD ;D =D :P :-P :p ;-p :* :-* :') :'D :o) :^)"
POSITIVE += " ^^ ^_^ ^.^ <3 <333 xD XD xDDD *-* *_* *.* \\o/"
NEGATIVE = (
    ":( :-( :(( :-((( ;( =( :[ :-[ :{ :/ :-/ =/ :\\ :-\\ :| :-| :'( :'-( </3 -.- -_- >.< >_<"
)
NEGATIVE += " T_T T.T ;_; ;.;"


class TestEmoticons:
    @pytest.mark.parametrize("emoticon", POSITIVE.split())
    def test_positive(self, emoticon):
        assert assessments(f"Bis morgen {emoticon}") == [([emoticon], 1.0, 1.0, MOOD)]
        assert assessments(f"{emoticon} bis morgen") == [([emoticon], 1.0, 1.0, MOOD)]

    @pytest.mark.parametrize("emoticon", NEGATIVE.split())
    def test_negative(self, emoticon):
        assert assessments(f"Bis morgen {emoticon}") == [([emoticon], -1.0, 1.0, MOOD)]
        assert assessments(f"{emoticon} bis morgen") == [([emoticon], -1.0, 1.0, MOOD)]

    def test_after_a_word_and_before_punctuation(self):
        assert polarities("Bis morgen:) Oder übermorgen:-(.") == [([":)"], 1.0), ([":-("], -1.0)]

    @pytest.mark.parametrize(
        "text",
        [
            "Titel:(Untertitel)",
            "Meier (2014): Die Arbeit",
            "(siehe Kapitel 8)",
            "Es steht 2:3 und dann 3:3.",
            "Um 8:30 Uhr",
            "Re:Das Protokoll",
            "C:/Temp und C:\\Temp",
            "ftp://example.org",
            "weniger als <3% oder <3.5 oder <30",
            "Das Taxi, der Taxdienst, xDrive und TAXD",
            "(: gedreht und ): auch",
            "D: Hallo!",
            "a-.b und 1-_-2",
            "f(x)=(a+b)",
        ],
    )
    def test_signs_in_plain_text_are_no_emoticons(self, text):
        assert assessments(text) == []

    def test_an_emoticon_is_not_negated(self):
        assert polarities("Nicht :)") == [([":)"], 1.0)]


class TestEmoji:
    @pytest.mark.parametrize("emoji", "😀😊😂😍👍❤♥🎉")
    def test_positive(self, emoji):
        assert assessments(f"Bis morgen {emoji}") == [([emoji], 1.0, 1.0, MOOD)]

    @pytest.mark.parametrize("emoji", "😞😢😭😡👎💔🤮")
    def test_negative(self, emoji):
        assert assessments(f"Bis morgen{emoji}") == [([emoji], -1.0, 1.0, MOOD)]

    def test_each_emoji_counts(self):
        assert sentiment("😂😂😂") == (1.0, 1.0)
        assert len(assessments("😂😂😂")) == 3
        assert sentiment("😂😭") == (0.0, 1.0)

    def test_variation_selector_and_skin_tone_do_not_matter(self):
        assert polarities("\u2764\ufe0f") == [(["\u2764"], 1.0)]
        assert polarities("Toll \U0001f44d\U0001f3fd") == [(["Toll"], 1.0), (["\U0001f44d"], 1.0)]

    def test_an_emoji_with_more_than_one_reading_has_no_value(self):
        for emoji in "🙏😅😏🔥🙈🤔😳":
            assert emoji not in EMOJI
            assert assessments(emoji) == []

    def test_the_table(self):
        assert len(EMOJI) > 100
        assert set(EMOJI.values()) == {-1.0, 1.0}
        assert all(len(emoji) == 1 for emoji in EMOJI)


class TestWords:
    def test_noun_inside_a_sentence(self):
        assert polarities("Das war ein Erfolg.") == [(["Erfolg"], 1.0)]
        assert polarities("Die Sucht bleibt.") == [(["Sucht"], -1.0)]

    def test_verb_form_is_not_the_noun(self):
        assert assessments("Er sucht den Hund trotz allem.") == []
        assert assessments("Sucht er den Hund? Nichts da.") == []
        assert assessments("Sucht er den Hund? Nichts da.", lemmatize=False) == []

    def test_noun_in_lower_case_and_in_capitals(self):
        assert polarities("was für ein erfolg") == [(["erfolg"], 1.0)]
        assert polarities("WAS FÜR EIN ERFOLG") == [(["ERFOLG"], 1.0)]

    def test_first_word_of_a_sentence(self):
        assert polarities("Schön war es. Gut auch! Schlecht nie?") == [
            (["Schön"], 1.0),
            (["Gut"], 1.0),
            (["Schlecht"], -1.0),
        ]
        assert polarities("Er sagte: «Schön war es.»") == [(["Schön"], 1.0)]

    @pytest.mark.parametrize("word", ["Spaß", "Spass", "spaß", "SPASS", "Fleiß", "süß"])
    def test_eszett_and_ss(self, word):
        assert polarities(f"Das ist {word}.") == [([word], 1.0 if word != "süß" else 0.7)]

    def test_entry_with_polarity_zero_has_no_value(self):
        assert assessments("Das Auto, der Hund, viel und kaum.") == []

    def test_unknown_words(self):
        assert assessments("Der Zug fährt um acht Uhr nach Bern.") == []
        assert sentiment("Der Zug fährt um acht Uhr nach Bern.") == (0.0, 0.0)

    def test_hashtag_and_hyphen(self):
        assert polarities("#Erfolg mit der Super-Idee") == [(["Erfolg"], 1.0), (["Super"], 1.0)]


class TestBaseForms:
    @pytest.mark.parametrize(
        ("word", "polarity"),
        [
            ("schönen", 1.0),
            ("schöneren", 1.0),
            ("tolles", 1.0),
            ("grossartigen", 1.0),
            ("großartige", 1.0),
            ("schlechter", -1.0),
            ("Gutes", 1.0),
            ("enttäuschte", -1.0),
            ("lachte", 1.0),
            ("gelacht", 1.0),
            ("hilft", 0.7),
            ("half", 0.7),
            ("gewann", 1.0),
            ("hasst", -1.0),
            ("haßt", -1.0),
            ("weint", -1.0),
            ("Erfolge", 1.0),
            ("Erfolgen", 1.0),
            ("Probleme", -1.0),
            ("Problemen", -1.0),
            ("Kriege", -1.0),
            ("Kopfschmerzen", -1.0),
            ("kopfschmerzen", -1.0),
        ],
    )
    def test_found_by_the_base_form(self, word, polarity):
        assert polarities(f"Das {word} dort.") == [([word], polarity)]
        assert assessments(f"Das {word} dort.", lemmatize=False) == []

    def test_a_verb_form_in_lower_case_is_not_a_noun(self):
        # "kriege" is a form of "kriegen"; "Kriege" is the plural of "Krieg".
        assert assessments("Ich kriege das hin.") == []
        assert assessments("Die Züge erfolgen stündlich, sie erfolgten immer.") == []

    def test_at_the_start_of_a_sentence_a_capital_letter_may_be_a_noun(self):
        assert polarities("Erfolge sind selten.") == [(["Erfolge"], 1.0)]

    def test_a_form_with_an_entry_is_not_reduced(self):
        lexicon = lexicon_sentiment._lexicon()
        # "enttäuscht" has its own entry; the entry of a form wins over the infinitive.
        assert "enttäuscht" in lexicon.values and "enttäuschen" in lexicon.values
        assert polarities("Ich bin enttäuscht.", lemmatize=False) == [(["enttäuscht"], -1.0)]

    def test_forms_that_are_not_found(self):
        # Limits of the bundled functions: no superlative, no irregular
        # comparison, no plural with an umlaut.
        assert assessments("Am schönsten und besser, die Ängste.") == []

    def test_any_token_can_be_looked_up(self):
        for text in ("a", "ß", "ẞ", "Ä", "I", "x" * 500, "e en er es", "İstanbul", "ǅ", "ﬁn"):
            assert isinstance(assessments(text), list)


class TestNegation:
    @pytest.mark.parametrize(
        ("text", "expected"),
        [
            ("Das Essen war nicht gut.", [(["nicht", "gut"], -1.0)]),
            ("Nicht schlecht, Herr Specht!", [(["Nicht", "schlecht"], 1.0)]),
            ("Das ist kein Problem.", [(["kein", "Problem"], 1.0)]),
            ("Keine schlechte Idee", [(["Keine", "schlechte"], 1.0)]),
            ("ohne Erfolg", [(["ohne", "Erfolg"], -1.0)]),
            ("Das war nie ein Erfolg.", [(["nie", "Erfolg"], -1.0)]),
            ("nicht einmal ansatzweise gut", [(["nicht", "gut"], -1.0)]),
            (
                "Das ist nicht so richtig gut.",
                [(["nicht", "richtig"], -1.0), (["nicht", "gut"], -1.0)],
            ),
            (
                "Das war weder gut noch schön.",
                [(["weder", "gut"], -1.0), (["weder", "schön"], -1.0)],
            ),
        ],
    )
    def test_the_value_of_the_following_words_is_reversed(self, text, expected):
        assert polarities(text) == expected

    @pytest.mark.parametrize(
        "text",
        [
            "Nicht, dass es gut wäre.",
            "Das geht nicht. Gut so!",
            "Ich weiss es nicht (gut so).",
            "Das ist nicht mehr so, wie es einmal gut war.",
            "nicht eins zwei drei gut",
        ],
    )
    def test_not_beyond_a_comma_a_full_stop_a_bracket_or_three_tokens(self, text):
        assert [(words[0].lower(), polarity) for words, polarity in polarities(text)] == [
            ("gut", 1.0)
        ]

    def test_a_negation_alone_has_no_value(self):
        assert assessments("Nie wieder! Nichts da. Nein.") == []

    def test_switched_off(self):
        assert polarities("Das Essen war nicht gut.", negation=False) == [(["gut"], 1.0)]
        assert sentiment("Das Essen war nicht gut.", negation=False) == (1.0, 0.0)

    def test_the_negations_are_lower_case_words(self):
        assert all(word == word.lower() and word.isalpha() for word in lexicon_sentiment.NEGATIONS)
        assert {"nicht", "kein", "keine", "nie", "ohne"} <= lexicon_sentiment.NEGATIONS


class TestSentiment:
    def test_sum_of_the_values(self):
        assert sentiment("Gut, schön und toll.") == (1.0, 0.0)
        assert sentiment("gut schlecht gut") == (1.0, 0.0)
        assert sentiment("gut schlecht") == (0.0, 0.0)
        assert sentiment("Schlecht, schlimm und hässlich.") == (-1.0, 0.0)

    def test_one_weak_word_is_inside_the_threshold(self):
        assert THRESHOLD == 0.7
        assert polarities("Das ist einfach.") == [(["einfach"], 0.7)]
        assert sentiment("Das ist einfach.") == (0.0, 0.0)
        assert sentiment("Das ist einfach.", threshold=0.0) == (0.7, 0.0)
        assert sentiment("Das ist einfach und schnell.") == (1.0, 0.0)
        assert sentiment("Das ist langsam.") == (0.0, 0.0)
        assert sentiment("Das ist langsam.", threshold=0.5) == (-0.7, 0.0)

    def test_the_sum_is_rounded_before_it_is_compared(self):
        # 1.0 + 1.0 + 0.7 - 1.0 - 1.0 is 0.7000000000000002 when the numbers
        # are added one after the other (sum() before Python 3.12).
        assert [p for _, p in polarities("gut schön einfach schlecht schlimm")] == [
            *(1.0, 1.0, 0.7, -1.0, -1.0)
        ]
        assert sentiment("gut schön einfach schlecht schlimm") == (0.0, 0.0)
        assert sentiment("gut schön einfach schlecht schlimm langsam", threshold=0.0) == (0.0, 0.0)
        assert lexicon_sentiment.summarize([(["x"], 0.7000000000000002, 0.0, None)]) == (0.0, 0.0)

    def test_subjectivity_is_the_mean(self):
        assert sentiment("Das war ein schöner Abend :-)") == (1.0, 0.5)
        assert sentiment(":-)") == (1.0, 1.0)

    def test_empty_text(self):
        assert sentiment("") == (0.0, 0.0)
        assert sentiment("...") == (0.0, 0.0)
        assert assessments("") == []

    def test_summarize(self):
        assert lexicon_sentiment.summarize([]) == (0.0, 0.0)
        found = [(["a"], 0.7, 0.0, None), (["b"], 0.7, 1.0, None), (["c"], 1.0, 0.5, None)]
        assert lexicon_sentiment.summarize(found) == (1.0, 0.5)
        assert lexicon_sentiment.summarize(found[:1]) == (0.0, 0.0)
        assert lexicon_sentiment.summarize(found[:1], threshold=0.0) == (0.7, 0.0)
        assert lexicon_sentiment.summarize(found, threshold=5) == (0.0, 0.5)

    def test_docstring_examples(self):
        import doctest

        assert doctest.testmod(lexicon_sentiment).failed == 0


class TestLexiconAnalyzer:
    def test_returns_polarity_and_subjectivity(self):
        result = LexiconAnalyzer().analyze("Das war ein schöner Abend :-)")
        assert result == (1.0, 0.5)
        assert (result.polarity, result.subjectivity) == (1.0, 0.5)
        assert type(result).__name__ == "Sentiment"
        assert type(result)._fields == PatternAnalyzer.RETURN_TYPE._fields

    def test_keep_assessments(self):
        result = LexiconAnalyzer().analyze("Kein Problem, alles gut :)", keep_assessments=True)
        assert result.polarity == 1.0
        assert result.assessments == [
            (["Kein", "Problem"], 1.0, 0.0, None),
            (["gut"], 1.0, 0.0, None),
            ([":)"], 1.0, 1.0, MOOD),
        ]
        assert result.assessments == LexiconAnalyzer().assessments("Kein Problem, alles gut :)")

    def test_options(self):
        assert LexiconAnalyzer().analyze("Das ist einfach.").polarity == 0.0
        assert LexiconAnalyzer(threshold=0.0).analyze("Das ist einfach.").polarity == 0.7
        assert LexiconAnalyzer().analyze("Ein tolles Haus").polarity == 1.0
        assert LexiconAnalyzer(lemmatize=False).analyze("Ein tolles Haus").polarity == 0.0
        assert LexiconAnalyzer().analyze("Das ist nicht gut.").polarity == -1.0
        assert LexiconAnalyzer(negation=False).analyze("Das ist nicht gut.").polarity == 1.0
        assert LexiconAnalyzer(negation=False).assessments("nicht gut") == [
            (["gut"], 1.0, 0.0, None)
        ]

    def test_in_a_blob_the_sentiment_is_the_mean_of_the_sentences(self):
        blob = TextBlobDE(
            "Das Essen war gut. Die Musik war schlecht. Toll!", analyzer=LexiconAnalyzer()
        )
        assert [sentence.sentiment.polarity for sentence in blob.sentences] == [1.0, -1.0, 1.0]
        assert blob.sentiment.polarity == pytest.approx(1 / 3)
        assert blob.polarity == blob.sentiment[0]
        assert blob.sentences[0].analyzer is blob.analyzer

    def test_with_the_blobber(self):
        blobber = BlobberDE(analyzer=LexiconAnalyzer())
        assert blobber("Das ist nicht gut.").sentiment == (-1.0, 0.0)
        assert "analyzer=LexiconAnalyzer()" in repr(blobber)

    def test_it_is_not_the_default(self):
        assert isinstance(TextBlobDE("Gut.").analyzer, PatternAnalyzer)
        assert isinstance(BlobberDE().analyzer, PatternAnalyzer)

    def test_kind_and_base_class(self):
        from textblob.base import CONTINUOUS, BaseSentimentAnalyzer

        assert LexiconAnalyzer.kind == CONTINUOUS
        assert isinstance(LexiconAnalyzer(), BaseSentimentAnalyzer)

    def test_the_golden_texts(self):
        """Every text of the golden file gets a value in the allowed range."""
        golden = json.loads(GOLDEN.read_text(encoding="utf-8"))
        analyzer = LexiconAnalyzer()
        for text in golden["texts"].values():
            polarity, subjectivity = analyzer.analyze(text["text"])
            assert -1.0 <= polarity <= 1.0
            assert 0.0 <= subjectivity <= 1.0
            assert polarity == 0.0 or abs(polarity) > THRESHOLD
