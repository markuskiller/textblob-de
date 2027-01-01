"""Soft hyphens (U+00AD) are not part of a word (first part of issue #15)."""

import pytest

from textblob_de import (
    LexiconAnalyzer,
    NLTKPunktTokenizer,
    PatternAnalyzer,
    PatternParser,
    PatternParserLemmatizer,
    PatternParserNPExtractor,
    PatternTagger,
    PatternTokenizer,
    TextBlobDE,
)
from textblob_de._sentences import SOFT_HYPHEN, SentenceSplitter
from textblob_de.lexicon_sentiment import assessments, tokenize
from textblob_de.packages import pattern_de

# The sentences of issue #15, as a browser copies them from a web page.
TEXT = "Ver\u00adsprich mehr, als du hal\u00adten kannst! Das ist ein schö\u00adner Er\u00adfolg."
PLAIN = TEXT.replace(SOFT_HYPHEN, "")

TOKENIZERS = [NLTKPunktTokenizer, PatternTokenizer]


def test_the_constant_is_the_soft_hyphen():
    assert SOFT_HYPHEN == "\N{SOFT HYPHEN}"
    assert SOFT_HYPHEN in TEXT and SOFT_HYPHEN not in PLAIN


@pytest.mark.parametrize("tokenizer", TOKENIZERS)
def test_a_blob_gives_the_same_words_tags_and_lemmas_as_without_soft_hyphens(tokenizer):
    blob = TextBlobDE(TEXT, tokenizer=tokenizer())
    plain = TextBlobDE(PLAIN, tokenizer=tokenizer())
    assert "Versprich" in blob.tokens and "halten" in blob.words and "Erfolg" in blob.words
    assert blob.tokens == plain.tokens
    assert blob.words == plain.words
    assert blob.tags == plain.tags
    assert blob.words.lemmatize() == plain.words.lemmatize()
    assert blob.noun_phrases == plain.noun_phrases
    assert blob.parse() == plain.parse()
    assert blob.sentiment == plain.sentiment
    assert blob.word_counts == plain.word_counts
    for output in (blob.tokens, blob.tags, blob.noun_phrases, blob.parse(), blob.to_json()):
        assert SOFT_HYPHEN not in str(output) or output == blob.to_json()


def test_the_text_of_the_blob_and_its_sentences_is_not_changed():
    blob = TextBlobDE(TEXT)
    assert blob.raw == TEXT and str(blob) == TEXT
    assert [str(sentence) for sentence in blob.sentences] == [
        "Ver\u00adsprich mehr, als du hal\u00adten kannst!",
        "Das ist ein schö\u00adner Er\u00adfolg.",
    ]
    for sentence in blob.sentences:
        assert TEXT[sentence.start : sentence.end] == sentence.raw
        assert SOFT_HYPHEN not in "".join(sentence.words)


def test_the_pattern_tokenizer_returns_sentences_without_soft_hyphens():
    assert PatternTokenizer().sent_tokenize(TEXT) == [
        "Versprich mehr , als du halten kannst !",
        "Das ist ein schöner Erfolg .",
    ]


@pytest.mark.parametrize("tokenizer", TOKENIZERS)
def test_tokenizers(tokenizer):
    assert tokenizer().tokenize(TEXT) == tokenizer().tokenize(PLAIN)
    assert tokenizer().word_tokenize("hal\u00adten") == ["halten"]
    assert tokenizer().word_tokenize("hal\u00adten", include_punc=False) == ["halten"]
    assert tokenizer().tokenize(SOFT_HYPHEN) == []
    assert tokenizer().word_tokenize(SOFT_HYPHEN) == []
    assert tokenizer().sent_tokenize(SOFT_HYPHEN) == []


@pytest.mark.parametrize("tokenizer", TOKENIZERS)
def test_tagger_parser_lemmatizer_and_extractor_on_their_own(tokenizer):
    assert PatternTagger(tokenizer=tokenizer()).tag(TEXT) == PatternTagger(
        tokenizer=tokenizer()
    ).tag(PLAIN)
    assert PatternParser(tokenizer=tokenizer()).parse(TEXT) == PatternParser(
        tokenizer=tokenizer()
    ).parse(PLAIN)
    assert PatternParserLemmatizer(tokenizer=tokenizer()).lemmatize(
        TEXT
    ) == PatternParserLemmatizer(tokenizer=tokenizer()).lemmatize(PLAIN)
    assert PatternParserNPExtractor(tokenizer=tokenizer()).extract(
        TEXT
    ) == PatternParserNPExtractor(tokenizer=tokenizer()).extract(PLAIN)


def test_the_lemma_of_issue_15():
    lemmas = dict(
        PatternParserLemmatizer().lemmatize("Ver\u00adsprich mehr, als du hal\u00adten kannst!")
    )
    assert "Ver\u00adSprich" not in lemmas and "hal\u00adten" not in lemmas
    assert all(SOFT_HYPHEN not in lemma for lemma in lemmas)


def test_analyzers():
    assert PatternAnalyzer().analyze(TEXT) == PatternAnalyzer().analyze(PLAIN)
    assert PatternAnalyzer(lemmatize=False).analyze(TEXT) == PatternAnalyzer(
        lemmatize=False
    ).analyze(PLAIN)
    assert PatternAnalyzer(lemmatize=False).analyze("ein Er\u00adfolg").polarity == 1.0
    assert LexiconAnalyzer().analyze(TEXT) == LexiconAnalyzer().analyze(PLAIN) == (1.0, 0.0)
    assert assessments(TEXT) == [(["schöner"], 1.0, 0.0, None), (["Erfolg"], 1.0, 0.0, None)]
    # the tokens of the module are those of the text without soft hyphens,
    # also when the soft hyphen is written as a character reference
    assert tokenize("Er\u00adfolg") == ["Erfolg"]
    assert tokenize("Er&shy;folg und Er&#173;folg") == ["Erfolg", "und", "Erfolg"]
    assert assessments("ein Er&shy;folg") == [(["Erfolg"], 1.0, 0.0, None)]


def test_bundled_pattern_functions():
    assert pattern_de.tokenize(TEXT) == pattern_de.tokenize(PLAIN)
    assert pattern_de.parse(TEXT) == pattern_de.parse(PLAIN)
    assert pattern_de.tag(TEXT) == pattern_de.tag(PLAIN)


class TestSentences:
    """The sentence splitter works as if the text had no soft hyphens."""

    def spans(self, text, **options):
        return SentenceSplitter(**options).span_tokenize(text)

    @pytest.mark.parametrize(
        "text",
        [
            "Er kam am 3. Ja\u00adnuar. Da\u00adnn ging er.",
            "Das Gerät ist lt. Her\u00adsteller wartungsfrei. Es läuft.",
            "Sie sagte: «Komm!» Er kam\u00ad. Dann\u00ad gingen sie.",
            "z.\u00adB. Brot und Kä\u00adse. Das ge\u00adnügt.",
            "\u00adErster Satz.\u00ad \u00adZweiter Satz.\u00ad",
            "Ein Satz\u00ad.\u00ad\u00ad\u00ad Noch einer\u00ad!",
            "Titel\u00ad\n\nEin Ab\u00adsatz. Und ein Satz.",
        ],
    )
    def test_same_sentences_as_without_soft_hyphens(self, text):
        splitter = SentenceSplitter()
        sentences = splitter.tokenize(text)
        plain = splitter.tokenize(text.replace(SOFT_HYPHEN, ""))
        assert len(plain) > 1
        assert [sentence.replace(SOFT_HYPHEN, "") for sentence in sentences] == plain
        for (start, end), sentence in zip(self.spans(text), sentences):
            assert text[start:end] == sentence
            assert not sentence.startswith(SOFT_HYPHEN) and not sentence.endswith(SOFT_HYPHEN)

    def test_newlines_option(self):
        text = "Ein\u00adkaufsliste\nBrot und Kä\u00adse\nWir gehen am Samstag auf den Markt und kaufen dort alles ein."
        assert len(self.spans(text, newlines="auto")) == 3
        assert len(self.spans(text, newlines="break")) == 3
        assert len(self.spans(text)) == 1

    def test_only_soft_hyphens(self):
        assert self.spans(SOFT_HYPHEN) == []
        assert self.spans(SOFT_HYPHEN * 3 + " \n") == []
        assert self.spans("") == []

    def test_a_text_without_soft_hyphens_is_not_copied(self):
        text = "Ein Satz. Noch ein Satz."
        assert self.spans(text) == [(0, 9), (10, 24)]
