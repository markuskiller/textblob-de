"""Test cases for np extractors."""

from textblob_de import NLTKPunktTokenizer, PatternParserNPExtractor


class TestPatternParserNPExtractor:
    def setup_method(self):
        self.extractor = PatternParserNPExtractor(tokenizer=NLTKPunktTokenizer())
        self.text = (
            "Peter hat ein schönes Auto. Er wohnt in Zürich. "
            "Seine zwei Katzen heissen Tim und Struppi."
        )

        self.parsed_sentences_expected = [
            "Peter/NNP/B-NP/O hat/VB/B-VP/O ein/DT/B-NP/O "
            "schönes/JJ/I-NP/O Auto/NN/I-NP/O ././O/O",
            "Er/PRP/B-NP/O wohnt/VB/B-VP/O in/IN/B-PP/B-PNP Zürich/NNP/B-NP/I-PNP ././O/O",
            "Seine/PRP$/B-NP/O "
            "zwei/CD/I-NP/O Katzen/NNS/I-NP/O heissen/VB/B-VP/O "
            "Tim/NNP/B-NP/O und/CC/I-NP/O Struppi/NNP/I-NP/O ././O/O",
        ]

    def test_parse_text(self):
        assert self.extractor._parse_text(self.text) == self.parsed_sentences_expected

    def test_extract(self):
        noun_phrases = self.extractor.extract(self.text)
        assert "Peter" in noun_phrases
        assert "schönes Auto" in noun_phrases
        # only words tagged as nouns are capitalized other words are normalised
        assert "er" in noun_phrases
        assert "Zürich" in noun_phrases
        # added 'und'/'oder' to noun phrase splitters and insignificant
        assert "Tim und Struppi" not in noun_phrases
