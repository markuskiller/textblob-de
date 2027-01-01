"""The sentiment by look-up: ``textblob_de.lexicon_sentiment`` and ``LexiconAnalyzer``."""

import json
import subprocess
import sys
import time
import unicodedata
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
    @pytest.mark.subprocess
    def test_it_needs_neither_nltk_nor_textblob(self):
        out = run(
            "import sys\n"
            "from textblob_de.lexicon_sentiment import sentiment\n"
            "print(sentiment('Das war ein schöner Abend.'))\n"
            "print(sorted(m for m in sys.modules if m.split('.')[0] in ('nltk', 'textblob')))"
        )
        assert out.splitlines() == ["(1.0, 0.0)", "[]"]

    @pytest.mark.subprocess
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

    def test_a_file_is_read_as_by_the_pattern_code(self, tmp_path):
        """The mean for each part of speech, then the mean of these; no entry without a form."""
        from textblob_de.sentiments import Sentiment

        path = tmp_path / "sentiment.xml"
        path.write_text(
            '<sentiment language="de">'
            '<word form="gut" pos="JJ" polarity="1.0" subjectivity="1.0" />'
            '<word form="gut" pos="JJ" polarity="0.0" subjectivity="0.0" />'
            '<word form="gut" pos="NN" polarity="-1.0" subjectivity="0.0" />'
            '<word form="schöne" pos="JJ" polarity="0.0" subjectivity="0.0" />'
            '<word form="schön" pos="JJ" polarity="1.0" subjectivity="0.0" />'
            '<word pos="JJ" polarity="1.0" subjectivity="0.0" />'
            "</sentiment>",
            encoding="utf-8",
        )
        lexicon = lexicon_sentiment._Lexicon(path)
        assert lexicon.values == {"gut": (-0.25, 0.25), "schöne": (0.0, 0.0), "schön": (1.0, 0.0)}
        pattern = Sentiment(path=str(path), language="de")
        pattern.load()
        assert {form: tuple(pattern[form][None][:2]) for form in pattern} == lexicon.values
        # An entry with polarity 0 is an entry: its base form is not looked up.
        assert lexicon.look_up("schönen", False, True) == (1.0, 0.0)
        assert lexicon.look_up("schöne", False, True) == (0.0, 0.0)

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

    def test_addresses_and_names_are_one_token(self):
        text = "@Glück_1 schreibt an gut@example.org: HTTPS://example.org/gut, www.gut.de. #Glück"
        assert tokenize(text) == [
            *("@Glück_1", "schreibt", "an", "gut@example.org", ":"),
            *("HTTPS://example.org/gut", ",", "www.gut.de", ".", "#", "Glück"),
        ]
        assert polarities(text) == [(["Glück"], 1.0)]

    def test_the_signs_after_an_address_are_not_part_of_it(self):
        assert tokenize("(siehe https://example.org/a?b=1&c=2).") == [
            *("(", "siehe", "https://example.org/a?b=1&c=2", ")", "."),
        ]
        assert tokenize("https://example.org/gut :)") == ["https://example.org/gut", ":)"]

    def test_character_references_are_resolved(self):
        assert tokenize("Dich &lt;3, Tom &amp; Anna &#38; &#x26; &gt;.&lt;") == [
            *("Dich", "<3", ",", "Tom", "&", "Anna", "&", "&", ">.<"),
        ]
        assert polarities("&lt;3 und &gt;.&lt;") == [(["<3"], 1.0), ([">.<"], -1.0)]
        # A reference without a meaning stays one token and is not looked up.
        assert tokenize("&gut; AT&T &gut") == ["&gut;", "AT", "&", "T", "&", "gut"]
        assert polarities("&gut;") == []

    def test_letters_written_with_combining_marks(self):
        text = unicodedata.normalize("NFD", "Das war schön.")
        assert len(text) == len("Das war schön.") + 1
        assert tokenize(text) == ["Das", "war", "schön", "."]
        assert polarities(text) == [(["schön"], 1.0)]

    def test_empty_text_and_white_space(self):
        assert tokenize("") == []
        assert tokenize(" \n\t ") == []


POSITIVE = ":) :-) :)) :-))) ;) ;-) =) :] :} :D :-D :DD ;D =D :P :-P :p ;-p :* :-* :*** :') :'D"
POSITIVE += " :o) :^) (: (; (-: ^^ ^_^ ^.^ ^-^ <3 <333 xD XD xDDD xd *-* *_* \\o/"
NEGATIVE = (
    ":( :-( :(( :-((( ;( =( :[ :-[ :{ :/ :-/ =/ :\\ :-\\ :| :-| :'( :'-( </3 -.- -_- -__- >.< >_<"
)
NEGATIVE += " T_T ;_;"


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
        ("text", "emoticon"),
        [
            ("ok:)", ":)"),
            ("VfB:) Olé", ":)"),
            ("das ist cool:D ich", ":D"),
            ("klappt nicht:/", ":/"),
            ("risch gut;)", ";)"),
            ("im not:((((", ":(((("),
            ("hoffentlich!;)", ";)"),
            ("sein!!:))))", ":))))"),
            ("oder?:DD", ":DD"),
            ("kein bock mehr.:/", ":/"),
            ("trifft nicht..-.-", "-.-"),
            ("am quatschen^^", "^^"),
            ("dankeschön!*-*", "*-*"),
            ("Dich<3", "<3"),
            ("(Das war es :)", ":)"),
            ("(Das war es:-)", ":-)"),
        ],
    )
    def test_directly_after_a_word_or_a_sign(self, text, emoticon):
        assert [words for words, _ in polarities(text) if words == [emoticon]] == [[emoticon]]

    @pytest.mark.parametrize(
        "text",
        [
            "Titel:(Untertitel)",
            "Telefon:(+41 44 000 00 00)",
            "Liste:((a) und (b))",
            "Wert:(-3)",
            'Er sagte:("Nein")',
            "(Fortsetzung folgt:)",
            "(siehe oben;)",
            "(a:) und (b:)",
            "Meier (2014): Die Arbeit",
            "(siehe Kapitel 8)",
            "Es steht 2:3 und dann 3:3.",
            "Um 8:30 Uhr",
            "Re:Das Protokoll",
            "C:/Temp und C:\\Temp",
            "Laufwerk D:\\ und D:/",
            "Gruppe A:D und Teil 3:P",
            "ftp://example.org",
            "weniger als <3% oder <3 % oder <3.5 oder <30",
            "Das Taxi, der Taxdienst, xDrive und TAXD",
            "gedreht ): auch",
            "D: Hallo!",
            "a-.b und 1-_-2 und ---.---",
            "f(x)=(a+b) und y=[1] und z={}",
            "x =(1, 2) und y =[3] und z =/a/",
            "**Hinweis:** Text und *Hinweis:* Text",
            "|:---|:---:|---:|",
            "| :-- | :-: |",
            'a[1:] und b[:-1] und {"a":{}} und s[::2]',
            "for(;;){x;}",
            "alle Dateien *.* und (*.*)",
            "</b>.<br> und <br/>.<p>",
            "T.T. Müller und T.T",
            "a;.;b",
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

    @pytest.mark.parametrize("emoji", "😞😢😩😡👎💔🤮")
    def test_negative(self, emoji):
        assert assessments(f"Bis morgen{emoji}") == [([emoji], -1.0, 1.0, MOOD)]

    def test_each_emoji_counts(self):
        assert sentiment("😂😂😂") == (1.0, 1.0)
        assert len(assessments("😂😂😂")) == 3
        assert sentiment("😂😢") == (0.0, 1.0)

    def test_variation_selector_and_skin_tone_do_not_matter(self):
        assert tokenize("\u2764\ufe0f \U0001f44d\U0001f3fd") == ["\u2764", "\U0001f44d"]
        assert polarities("\u2764\ufe0f") == [(["\u2764"], 1.0)]
        assert polarities("Toll \U0001f44d\U0001f3fd") == [(["Toll"], 1.0), (["\U0001f44d"], 1.0)]
        # They are no tokens: the negation reaches as far as without them.
        assert polarities("nicht \u2764\ufe0f \u2764\ufe0f gut") == [
            (["\u2764"], 1.0),
            (["\u2764"], 1.0),
            (["nicht", "gut"], -1.0),
        ]

    def test_an_emoji_joined_to_another_one_has_no_value(self):
        heart_on_fire = "\u2764\ufe0f\u200d\U0001f525"
        couple = "\U0001f469\u200d\u2764\ufe0f\u200d\U0001f468"
        assert tokenize(f"{heart_on_fire} {couple}") == [heart_on_fire, couple]
        assert assessments(f"{heart_on_fire} {couple}") == []
        assert polarities("\u2764\ufe0f \U0001f525") == [(["\u2764"], 1.0)]

    def test_an_emoji_with_more_than_one_reading_has_no_value(self):
        for emoji in "🙏😅😏🔥🙈🤔😳😭😱🙀⭐🌟🤞🤝😤":
            assert emoji not in EMOJI
            assert assessments(emoji) == []

    def test_the_table(self):
        assert len(EMOJI) == 97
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

    @pytest.mark.parametrize(
        "text",
        [
            "Sucht er noch?",
            "Das war es. Sucht er noch?",
            "„Das war es.“ Sucht er noch?",
            "(Das war es.) Sucht er noch?",
            "Das war es. – Sucht er noch?",
            "Das war es. «Sucht er noch?»",
            "@user Sucht ihr noch?",
            "Das war es! @user @user Sucht ihr noch?",
            "Er fragte: „Sucht er noch?“",
            "Siehe https://example.org. Sucht er noch?",
        ],
    )
    def test_at_the_start_of_a_sentence_a_capital_letter_marks_no_noun(self, text):
        # "Sucht" is the noun (-1.0) inside a sentence and the verb at its start.
        assert assessments(text) == []

    def test_emoticons_and_emoji_stand_before_the_first_word(self):
        assert polarities("Super! :-) Sucht er noch?") == [(["Super"], 1.0), ([":-)"], 1.0)]
        assert polarities("Gut. 😀 Sucht er noch?") == [(["Gut"], 1.0), (["😀"], 1.0)]
        assert polarities(":) Sucht er noch?") == [([":)"], 1.0)]

    @pytest.mark.parametrize(
        "text",
        [
            "Er hat die Sucht.",
            "Fazit: Sucht bleibt.",
            "Er, Sucht, sie",
            "#Sucht bleibt",
            "10 Sucht",
        ],
    )
    def test_inside_a_sentence_a_capital_letter_marks_a_noun(self, text):
        assert polarities(text) == [(["Sucht"], -1.0)]

    @pytest.mark.parametrize("word", ["Spaß", "Spass", "spaß", "SPASS", "SPAẞ", "Fleiß", "süß"])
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
            ("Grossartige", 1.0),
            ("enttäuschte", -1.0),
            ("ENTTÄUSCHTE", -1.0),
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
            ("Erfolges", 1.0),
            ("Probleme", -1.0),
            ("Problemen", -1.0),
            ("Kriege", -1.0),
            ("Kräfte", 0.7),
            ("Unfälle", -1.0),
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

    @pytest.mark.parametrize(
        "word",
        [
            *("Wunder", "Mauer", "Wüste", "Forscher", "Träger", "Tauben", "Dichter", "Schale"),
            *("Weine", "Genossen", "Spinne", "Flucht", "Pflege", "Unterlagen"),
            *("Schauspieler", "Jochen"),
        ],
    )
    def test_a_noun_is_not_another_word_with_an_ending(self, word):
        """``Wunder`` is not ``wund``, ``Weine`` not ``weinen``, ``Jochen`` not ``Joch``."""
        assert assessments(f"Das {word} dort.") == []
        lexicon = lexicon_sentiment._lexicon()
        assert lexicon.pattern.lexicon[word].startswith("N")

    def test_a_noun_at_the_start_of_a_sentence_that_is_no_other_word(self):
        assert assessments("Wunder gibt es. Mauer und Wüste auch. Jochen kommt.") == []

    @pytest.mark.parametrize(
        ("word", "polarity"),
        [
            ("Arbeitslose", -0.7),
            ("Verletzte", -1.0),
            ("Kriminelle", -1.0),
            ("Scheisse", -1.0),
            ("Scheiße", -1.0),
        ],
    )
    def test_a_noun_made_from_a_long_adjective(self, word, polarity):
        lexicon = lexicon_sentiment._lexicon()
        assert lexicon.pattern.lexicon[word.replace("ß", "ss")].startswith("N")
        assert polarities(f"Das {word} dort.") == [([word], polarity)]

    def test_the_spelling_decides_between_the_noun_and_the_other_word(self):
        # "Gewinn" has the value 0.7, "gewinnen" the value 1.0.
        assert polarities("Die Gewinne steigen, ich gewinne.") == [
            (["Gewinne"], 0.7),
            (["gewinne"], 1.0),
        ]
        # In lower case the word is the adjective; in a text without capital
        # letters this is wrong for the noun.
        assert polarities("Ein wunder Punkt in der wüsten Gegend.") == [
            (["wunder"], -1.0),
            (["wüsten"], -1.0),
        ]
        assert polarities("Hoffe auf Gewinne :) Hoffe es klappt") == [
            (["Hoffe"], 0.7),
            (["Gewinne"], 0.7),
            ([":)"], 1.0),
            (["Hoffe"], 0.7),
        ]

    def test_capitals_only_say_nothing_about_the_kind_of_word(self):
        # As in lower case: the verb and the adjective come first.
        assert polarities("ICH WEINE") == [(["WEINE"], -1.0)]
        assert polarities("ich weine") == [(["weine"], -1.0)]
        assert assessments("Er hat Weine") == []

    def test_a_form_with_an_entry_is_not_reduced(self):
        lexicon = lexicon_sentiment._lexicon()
        # The entry of a form wins over the entry of its infinitive.
        assert lexicon.values["gelangweilt"][0] == -0.7
        assert lexicon.values["langweilen"][0] == -1.0
        assert "langweilen" in lexicon.base_forms("gelangweilt", False)
        assert polarities("Ich bin gelangweilt.") == [(["gelangweilt"], -0.7)]
        assert polarities("Es hat mich gelangweilt.", lemmatize=False) == [(["gelangweilt"], -0.7)]

    def test_forms_that_are_not_found(self):
        # Limits of the bundled functions: no superlative, no irregular
        # comparison, not every plural with an umlaut.
        assert assessments("Am schönsten und besser, die Ängste.") == []

    def test_base_forms_that_are_wrong(self):
        # Limits without a tag: the particle is read as the verb, the verb as
        # the adjective, and the singular of a noun is a guess.
        assert polarities("Ja bitte, sie heissen so.") == [(["bitte"], 1.0), (["heissen"], 0.7)]
        assert polarities("Die Note und der Kurs.") == [(["Note"], -1.0), (["Kurs"], 0.7)]

    def test_any_token_can_be_looked_up(self):
        for text in ("a", "ß", "ẞ", "Ä", "I", "x" * 500, "e en er es", "İstanbul", "ǅ", "ﬁn"):
            assert isinstance(assessments(text), list)

    def test_a_very_long_word_is_not_looked_up(self):
        look_up = lexicon_sentiment._lexicon().look_up
        assert polarities("un" * 31 + "gut") == []
        before = look_up.cache_info().currsize
        for length in range(65, 90):
            assert assessments("ä" * length) == []
        assert look_up.cache_info().currsize == before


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

    @pytest.mark.parametrize("sign", [",", ";", ":", ".", "!", "?", "…", " (", ")"])
    def test_not_beyond_the_end_of_a_clause(self, sign):
        assert polarities(f"nicht gut{sign} gut") == [(["nicht", "gut"], -1.0), (["gut"], 1.0)]
        assert polarities(f"nicht{sign} gut") == [(["gut"], 1.0)]
        assert polarities(f"nicht so{sign} gut") == [(["gut"], 1.0)]

    def test_not_beyond_three_tokens(self):
        assert polarities("nicht eins zwei gut") == [(["nicht", "gut"], -1.0)]
        assert polarities("nicht eins zwei drei gut") == [(["gut"], 1.0)]
        # A sign is a token, an emoticon too.
        assert polarities("nicht - - gut") == [(["nicht", "gut"], -1.0)]
        assert polarities("nicht - - - gut") == [(["gut"], 1.0)]
        assert polarities("nicht :) - - gut") == [([":)"], 1.0), (["gut"], 1.0)]
        assert polarities("nicht gut gut gut gut") == [
            (["nicht", "gut"], -1.0),
            (["nicht", "gut"], -1.0),
            (["nicht", "gut"], -1.0),
            (["gut"], 1.0),
        ]

    def test_the_last_negation_counts(self):
        assert polarities("nicht eins zwei nie eins zwei gut") == [(["nie", "gut"], -1.0)]

    def test_what_is_not_seen(self):
        # A negation after the word, and a double negation.
        assert polarities("Das ist gut, nicht?") == [(["gut"], 1.0)]
        assert polarities("Gut ist das nicht.") == [(["Gut"], 1.0)]
        assert polarities("nicht ohne Erfolg") == [(["ohne", "Erfolg"], -1.0)]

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
