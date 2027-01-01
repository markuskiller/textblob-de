# Code adapted from the main `TextBlob`_ library.
#
# :repo: `https://github.com/sloria/TextBlob`_
# :source: tests/test_taggers.py
# :version: 2013-09-18 (1a8438b5ea)
#
# :modified: 2014-08-29 <m.killer@langui.ch>
#
"""Test cases for taggers."""

import logging

from textblob_de import NLTKPunktTokenizer, PatternTagger, PatternTokenizer
from textblob_de import TextBlobDE as TextBlob


class TestPatternTagger:
    def setup_method(self):
        self.text = "Das ist ein schönes Auto."

    def test_tag_nltk_tok(self):
        _tagger = PatternTagger(tokenizer=NLTKPunktTokenizer())
        tags = _tagger.tag(self.text)
        logging.debug(f"tags: {tags}")
        words = ["Das", "ist", "ein", "schönes", "Auto"]
        for i, word_tag in enumerate(tags):
            assert word_tag[0] == words[i]

    def test_tag_blob_defaults(self):
        blob = TextBlob(self.text)
        tags = blob.tags
        logging.debug(f"tags: {tags}")
        words = ["Das", "ist", "ein", "schönes", "Auto"]
        for i, word_tag in enumerate(tags):
            assert word_tag[0] == words[i]
        assert tags[-1][0] == "Auto"

    def test_tag_blob_nltk_tok_include_punc(self):
        blob = TextBlob(
            self.text, tokenizer=NLTKPunktTokenizer(), pos_tagger=PatternTagger(include_punc=True)
        )
        tags = blob.tags
        logging.debug(f"tags: {tags}")
        words = ["Das", "ist", "ein", "schönes", "Auto", "."]
        for i, word_tag in enumerate(tags):
            assert word_tag[0] == words[i]
        assert tags[-1][0] == "."

    def test_tag_pattern_defaults(self):
        _tagger = PatternTagger()
        tags = _tagger.tag(self.text)
        logging.debug(f"tags: {tags}")
        words = ["Das", "ist", "ein", "schönes", "Auto"]
        for i, word_tag in enumerate(tags):
            assert word_tag[0] == words[i]

    def test_tag_blob_pattern_tok(self):
        blob = TextBlob(self.text, tokenizer=PatternTokenizer(), pos_tagger=PatternTagger())
        tags = blob.tags
        logging.debug(f"tags: {tags}")
        words = ["Das", "ist", "ein", "schönes", "Auto"]
        for i, word_tag in enumerate(tags):
            assert word_tag[0] == words[i]

    def test_tag_blob_pattern_tok_include_punc(self):
        blob = TextBlob(
            self.text, tokenizer=PatternTokenizer(), pos_tagger=PatternTagger(include_punc=True)
        )
        tags = blob.tags
        logging.debug(f"tags: {tags}")
        words = ["Das", "ist", "ein", "schönes", "Auto", "."]
        for i, word_tag in enumerate(tags):
            assert word_tag[0] == words[i]

    def test_tag_blob_nltk_tok_include_punc_stts(self):
        blob = TextBlob(
            self.text,
            tokenizer=NLTKPunktTokenizer(),
            pos_tagger=PatternTagger(include_punc=True, tagset="stts"),
        )
        tags = blob.tags
        logging.debug(f"tags: {tags}")
        words = ["Das", "ist", "ein", "schönes", "Auto", "."]
        stts_tags = ["PDS", "VVFIN", "ARTIND", "ADJA", "NN", "S"]
        for i, word_tag in enumerate(tags):
            assert word_tag[0] == words[i]
            assert word_tag[1] == stts_tags[i]
        assert tags[-1][0] == "."
