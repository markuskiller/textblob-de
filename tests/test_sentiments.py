# Code adapted from the main `TextBlob`_ library.
#
# :repo: `https://github.com/sloria/TextBlob`_
# :source: tests/test_sentiments.py
# :version: 2013-09-18 (1a8438b5ea)
#
# :modified: 2015-05-02 <m.killer@langui.ch>
#
"""Test cases for sentiment analyzers."""

import pytest

from textblob_de import NLTKPunktTokenizer, PatternTokenizer
from textblob_de import PatternAnalyzer as DeAnalyzer
from textblob_de import TextBlobDE as TextBlob
from textblob_de.sentiments import Sentiment
from textblob_de.sentiments import sentiment as sentiment_lexicon


class TestPatternAnalyzer:
    def setup_method(self):
        self.neg1 = "Das ist ein hässliches Auto."
        self.pos1 = "Dieses Auto ist schön."
        # Make sure lemmatizer does not break on ``/`` (Issue #1)
        self.pos2 = "Das ist keine böse Katze/Raubkatze."
        # Make sure that ``PatternAnalyzer`` does not break on
        # subsequent ocurrences of the same (word, tag) pair
        # here: ("schön", None). See comments to Pull Request #11.
        self.neg2 = "Dieses Auto ist nicht schön."

    def test_analyze_nltk_tok(self):
        _analyzer = DeAnalyzer(tokenizer=NLTKPunktTokenizer())
        pos_sentiment = _analyzer.analyze(self.pos1)
        assert pos_sentiment[0] > 0.0
        neg_sentiment = _analyzer.analyze(self.neg1)
        assert neg_sentiment[0] < 0.0

    def test_blob_analyze_nltk_tok(self):
        _analyzer = DeAnalyzer(tokenizer=NLTKPunktTokenizer())
        pos_blob = TextBlob(self.pos2, analyzer=_analyzer)
        assert pos_blob.sentiment[0] > 0.0
        neg_blob = TextBlob(self.neg2, analyzer=_analyzer)
        assert neg_blob.sentiment[0] < 0.0

    def test_analyze_pattern_tok(self):
        _analyzer = DeAnalyzer(tokenizer=PatternTokenizer())
        pos_sentiment = _analyzer.analyze(self.pos1)
        assert pos_sentiment[0] > 0.0
        neg_sentiment = _analyzer.analyze(self.neg1)
        assert neg_sentiment[0] < 0.0

    def test_blob_analyze_pattern_tok(self):
        _analyzer = DeAnalyzer(tokenizer=PatternTokenizer())
        pos_blob = TextBlob(self.pos2, analyzer=_analyzer)
        assert pos_blob.sentiment[0] > 0.0
        neg_blob = TextBlob(self.neg2, analyzer=_analyzer)
        assert neg_blob.sentiment[0] < 0.0


# --- nouns (issue #22) ------------------------------------------------------------
#
# All sentences were written for these tests.


@pytest.fixture(scope="module", params=[PatternTokenizer, NLTKPunktTokenizer])
def polarity(request):
    analyzer = DeAnalyzer(tokenizer=request.param())
    return lambda text: analyzer.analyze(text).polarity


def test_issue_22_nouns_are_found(polarity):
    assert polarity("Das ist ein Erfolg") == 1.0
    assert polarity("Sie hat Angst.") == -1.0
    assert polarity("Der Krieg brachte Leid und Zerstörung.") == -1.0
    # at the start of a sentence, too
    assert polarity("Erfolg ist alles.") == 1.0


def test_negated_noun(polarity):
    assert polarity("Das war kein Erfolg") == -0.5


def test_adjective_keeps_its_value_before_a_neutral_noun(polarity):
    """``Auto`` is an entry with polarity 0: it must not replace the adjective."""
    assert polarity("Das ist ein hässliches Auto.") == -1.0
    assert polarity("Sie fährt ein grünes Auto") == 0.0


def test_adjective_and_noun_both_count(polarity):
    assert polarity("Das war ein schöner Erfolg.") == 1.0
    assert polarity("Das war ein hässliches Ereignis.") == -1.0
    # the negation covers the adjective and the noun
    assert polarity("Das war kein schöner Erfolg.") == -0.5


def test_adjective_at_the_start_of_a_sentence(polarity):
    assert polarity("Schön ist es hier.") == 1.0


def test_noun_in_a_text_without_capital_letters(polarity):
    assert polarity("das war ein erfolg") == 1.0


def test_lower_case_word_is_not_taken_for_a_noun(polarity):
    """``sucht`` (verb) is not ``Sucht``, ``trotz`` (preposition) is not ``Trotz``."""
    assert polarity("Er sucht seinen Hund.") == 0.0
    assert polarity("Die Sucht ist schlimm.") == -1.0
    assert polarity("Trotz des Regens gingen wir hinaus.") == 0.0


def test_key_of_a_word_as_written():
    key = sentiment_lexicon.key
    assert key("Erfolg") == "Erfolg"
    assert key("erfolg") == "Erfolg"
    assert key("Erfolg", initial=True) == "Erfolg"
    assert key("Sucht") == "Sucht"
    assert key("sucht") == "sucht"
    assert key("Sucht", initial=True) == "sucht"
    assert key("Schön") == "schön"
    assert key("Nichts") == "Nichts"
    assert key("nichts") == "nichts"
    assert key("Unbekanntes") == "unbekanntes"


def test_assessments_of_nouns_and_intensity_words():
    def assess(text):
        words = [
            (sentiment_lexicon.key(word, initial=position == 0), None)
            for position, word in enumerate(text.split())
        ]
        return sentiment_lexicon.assessments(words)

    assert assess("Das war ein schöner Erfolg") == [
        (["schöner"], 1.0, 0.0, None),
        (["Erfolg"], 1.0, 0.0, None),
    ]
    assert assess("Das war kein schöner Erfolg") == [
        (["kein", "schöner"], -0.5, 0.0, None),
        (["Erfolg"], -0.5, 0.0, None),
    ]
    # an entry with polarity 0 is no assessment
    assert assess("Das ist ein Auto") == []
    # an intensity word counts with the word after it, and for nothing alone
    assert assess("Es gibt viel Erfolg") == [(["viel", "Erfolg"], 1.0, 0.0, None)]
    assert assess("Das Auto kostet viel") == []
    # emoticons are still found
    assert assess("Das war eine Freude :-)") == [
        (["Freude"], 1.0, 0.0, None),
        ([":-)"], 0.5, 1.0, "mood"),
    ]


@pytest.mark.parametrize(
    "text", ["Ich will mehr!", "Kaum!", "Das ist viel!", "Versprich mehr, als du halten kannst!"]
)
def test_exclamation_mark_after_an_intensity_word(text):
    """``PatternAnalyzer(lemmatize=False)`` raised ``KeyError: '!'`` (0.5.0 before its release)."""
    assert DeAnalyzer(lemmatize=False).analyze(text) == (0.0, 0.0)
    assert DeAnalyzer().analyze(text) == (0.0, 0.0)
    assert sentiment_lexicon(text).assessments == []


def test_exclamation_mark_after_an_intensity_word_and_a_known_word():
    assert DeAnalyzer(lemmatize=False).analyze("Das ist gut, viel!") == (1.0, 0.0)
    assert DeAnalyzer(lemmatize=False).analyze("Das ist viel schöner!").polarity > 0


def test_assessments_keep_the_label_of_a_word():
    """A word that was annotated with a label gives that label, as in the bundled code."""
    lexicon = Sentiment(path="", language="de", negations=("nicht",), modifiers=("RB", "JJ"))
    lexicon.annotate("verdammt", pos="JJ", polarity=-1.0, label="profanity")
    lexicon.annotate("Mist", pos="NN", polarity=-1.0, label="profanity")
    lexicon.annotate("gut", pos="JJ", polarity=1.0)
    lexicon.annotate("sehr", pos="RB", polarity=0.0, intensity=2.0)
    assert lexicon.assessments([("verdammt", None)]) == [(["verdammt"], -1.0, 0.0, "profanity")]
    assert lexicon.assessments([("gut", None)]) == [(["gut"], 1.0, 0.0, None)]
    # after an intensity word the label is that of the word itself
    assert lexicon.assessments([("sehr", None), ("verdammt", None)]) == [
        (["sehr", "verdammt"], -1.0, 0.0, "profanity")
    ]
    # an adjective and a noun are two assessments, each with its label
    assert lexicon.assessments([("gut", None), ("Mist", None)]) == [
        (["gut"], 1.0, 0.0, None),
        (["Mist"], -1.0, 0.0, "profanity"),
    ]


def test_sentiment_of_a_blob_with_nouns():
    blob = TextBlob("Das war ein Erfolg. Der Krieg brachte Leid. Sie fährt ein Auto.")
    assert [sentence.sentiment.polarity for sentence in blob.sentences] == [1.0, -1.0, 0.0]
    assert blob.sentiment.polarity == 0.0


# --- corrected entries of the lexicon (audit for 0.5.0) -----------------------------


@pytest.mark.parametrize(
    "word, sign",
    [
        ("furchtlos", +1),
        ("schmerzlos", +1),
        ("feinfühlig", +1),
        ("erschüttert", -1),
        ("krisengeschüttelt", -1),
        ("anwidern", -1),
        ("androhen", -1),
        ("Bärendienst", -1),
        ("Schwäche", -1),
        ("Lippenbekenntnis", -1),
        ("Grundrecht", +1),
        ("Staunen", +1),
        ("Zartheit", +1),
    ],
)
def test_corrected_polarity_signs(word, sign):
    value = sentiment_lexicon[word][None][0]
    assert value * sign > 0, (word, value)


@pytest.mark.parametrize(
    "right, wrong",
    [
        ("erquickend", "erqickend"),
        ("Diphtherie", "Diphterie"),
        ("Existenzkrise", "Exitenzkrise"),
        ("Zerrissenheit", "Zerissenheit"),
        ("Katastrophenstimmung", "Katastrofenstimmung"),
    ],
)
def test_corrected_spellings(right, wrong):
    assert right in sentiment_lexicon
    assert wrong not in sentiment_lexicon


def test_the_common_adjective_is_still_there():
    """``schön`` is the example in the header of the file and a real entry."""
    assert sentiment_lexicon["schön"][None][0] == 1.0
