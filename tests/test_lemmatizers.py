"""Test cases for np extractors."""

from textblob_de import NLTKPunktTokenizer, PatternParserLemmatizer, PatternTokenizer


class TestPatternParserLemmatizer:
    def setup_method(self):
        self.text = "Peter hat ein schönes Auto."
        self.expected_lemmata = [
            ("Peter", "NNP"),
            ("haben", "VB"),
            ("ein", "DT"),
            ("schön", "JJ"),
            ("Auto", "NN"),
        ]

    def test_lemmatize_nltk_tok(self):
        _lemmatizer = PatternParserLemmatizer(tokenizer=NLTKPunktTokenizer())
        lemmata = _lemmatizer.lemmatize(self.text)
        assert lemmata == self.expected_lemmata

    def test_lemmatize_pattern_tok(self):
        _lemmatizer = PatternParserLemmatizer(tokenizer=PatternTokenizer())
        lemmata = _lemmatizer.lemmatize(self.text)
        assert lemmata == self.expected_lemmata
