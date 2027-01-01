# Code adapted from the main `TextBlob`_ library.
#
# :repo: `https://github.com/sloria/TextBlob`_
# :source: tests/test_tokenizers.py
# :version: 2013-12-27 (73bbcaa693)
#
# :modified: 2014-08-29 <m.killer@langui.ch>
#
"""Test cases for tokenziers."""

from textblob_de import NLTKPunktTokenizer, PatternTokenizer
from textblob_de.tokenizers import WordTokenizer, word_tokenize


def is_generator(obj):
    return hasattr(obj, "__next__")


class TestNLTKPunktTokenizer:
    def setup_method(self):
        self.tokenizer = NLTKPunktTokenizer()
        self.text = (
            "Heute ist der 3. Mai 2014 und Dr. Meier feiert seinen 43. "
            "Geburtstag. Ich muss unbedingt daran denken, Mehl, usw. für "
            "einen Kuchen einzukaufen. Aber leider habe ich nur noch "
            "EUR 3.50 in meiner Brieftasche."
        )
        self.snt1 = "Heute ist der 3. Mai 2014 und Dr. Meier feiert seinen 43. Geburtstag."

    def teardown_method(self):
        pass

    def test_tokenize(self):
        assert self.tokenizer.tokenize(self.text) == [
            "Heute",
            "ist",
            "der",
            "3.",
            "Mai",
            "2014",
            "und",
            "Dr.",
            "Meier",
            "feiert",
            "seinen",
            "43.",
            "Geburtstag",
            ".",
            "Ich",
            "muss",
            "unbedingt",
            "daran",
            "denken",
            ",",
            "Mehl",
            ",",
            "usw.",
            "für",
            "einen",
            "Kuchen",
            "einzukaufen",
            ".",
            "Aber",
            "leider",
            "habe",
            "ich",
            "nur",
            "noch",
            "EUR",
            "3.50",
            "in",
            "meiner",
            "Brieftasche",
            ".",
        ]

    def test_exclude_punc(self):
        assert self.tokenizer.tokenize(self.text, include_punc=False) == [
            "Heute",
            "ist",
            "der",
            "3",
            "Mai",
            "2014",
            "und",
            "Dr",
            "Meier",
            "feiert",
            "seinen",
            "43",
            "Geburtstag",
            "Ich",
            "muss",
            "unbedingt",
            "daran",
            "denken",
            "Mehl",
            "usw",
            "für",
            "einen",
            "Kuchen",
            "einzukaufen",
            "Aber",
            "leider",
            "habe",
            "ich",
            "nur",
            "noch",
            "EUR",
            "3.50",
            "in",
            "meiner",
            "Brieftasche",
        ]

    def test_tokenize_nested(self):
        assert self.tokenizer.tokenize(self.text, nested=True) == [
            [
                "Heute",
                "ist",
                "der",
                "3.",
                "Mai",
                "2014",
                "und",
                "Dr.",
                "Meier",
                "feiert",
                "seinen",
                "43.",
                "Geburtstag",
                ".",
            ],
            [
                "Ich",
                "muss",
                "unbedingt",
                "daran",
                "denken",
                ",",
                "Mehl",
                ",",
                "usw.",
                "für",
                "einen",
                "Kuchen",
                "einzukaufen",
                ".",
            ],
            [
                "Aber",
                "leider",
                "habe",
                "ich",
                "nur",
                "noch",
                "EUR",
                "3.50",
                "in",
                "meiner",
                "Brieftasche",
                ".",
            ],
        ]

    def test_itokenize(self):
        gen = self.tokenizer.itokenize(self.text)
        assert is_generator(gen)
        assert next(gen) == "Heute"
        assert next(gen) == "ist"

    def test_sent_tokenize(self):
        assert self.tokenizer.sent_tokenize(self.text) == [
            "Heute ist der 3. Mai 2014 und Dr. Meier feiert seinen 43. Geburtstag.",
            "Ich muss unbedingt daran denken, Mehl, usw. für einen Kuchen einzukaufen.",
            "Aber leider habe ich nur noch EUR 3.50 in meiner Brieftasche.",
        ]

    def test_word_tokenize(self):
        tokens = self.tokenizer.word_tokenize(self.snt1)
        assert tokens == [
            "Heute",
            "ist",
            "der",
            "3.",
            "Mai",
            "2014",
            "und",
            "Dr.",
            "Meier",
            "feiert",
            "seinen",
            "43.",
            "Geburtstag",
            ".",
        ]


class TestPatternTokenizer:
    def setup_method(self):
        self.tokenizer = PatternTokenizer()
        self.text = (
            "Heute ist der 3. Mai 2014 und Dr. Meier feiert seinen 43. "
            "Geburtstag. Er wünscht sich z. B. einen Pullover von Frau v. Stein."
        )
        self.snt1 = "Heute ist der 3 ."

    def teardown_method(self):
        pass

    def test_tokenize(self):
        assert self.tokenizer.tokenize(self.text) == [
            "Heute",
            "ist",
            "der",
            "3.",
            "Mai",
            "2014",
            "und",
            "Dr.",
            "Meier",
            "feiert",
            "seinen",
            "43.",
            "Geburtstag",
            ".",
            "Er",
            "wünscht",
            "sich",
            "z.",
            "B.",
            "einen",
            "Pullover",
            "von",
            "Frau",
            "v.",
            "Stein",
            ".",
        ]

    def test_exclude_punc(self):
        assert self.tokenizer.tokenize(self.text, include_punc=False) == [
            "Heute",
            "ist",
            "der",
            "3",
            "Mai",
            "2014",
            "und",
            "Dr",
            "Meier",
            "feiert",
            "seinen",
            "43",
            "Geburtstag",
            "Er",
            "wünscht",
            "sich",
            "z",
            "B",
            "einen",
            "Pullover",
            "von",
            "Frau",
            "v",
            "Stein",
        ]

    def test_tokenize_nested(self):
        assert self.tokenizer.tokenize(self.text, nested=True) == [
            [
                "Heute",
                "ist",
                "der",
                "3.",
                "Mai",
                "2014",
                "und",
                "Dr.",
                "Meier",
                "feiert",
                "seinen",
                "43.",
                "Geburtstag",
                ".",
            ],
            [
                "Er",
                "wünscht",
                "sich",
                "z.",
                "B.",
                "einen",
                "Pullover",
                "von",
                "Frau",
                "v.",
                "Stein",
                ".",
            ],
        ]

    def test_itokenize(self):
        gen = self.tokenizer.itokenize(self.text)
        assert is_generator(gen)
        assert next(gen) == "Heute"
        assert next(gen) == "ist"

    def test_sent_tokenize(self):
        sents = self.tokenizer.sent_tokenize(self.text)
        assert sents == [
            "Heute ist der 3. Mai 2014 und Dr. Meier feiert seinen 43. Geburtstag .",
            "Er wünscht sich z. B. einen Pullover von Frau v. Stein .",
        ]

    def test_ordinals_and_dates_do_not_end_a_sentence(self):
        # 0.4.3 split after every number with a full stop, 0.4.4 never after
        # "0." to "31."; since 0.5.0 rules decide (see textblob_de/_sentences.py).
        assert self.tokenizer.sent_tokenize("Heute ist der 3. Mai 2014.") == [
            "Heute ist der 3. Mai 2014 ."
        ]
        assert self.tokenizer.sent_tokenize("Er wohnt im 2. Stock. Sie auch.") == [
            "Er wohnt im 2. Stock .",
            "Sie auch .",
        ]

    def test_sentence_final_number_ends_the_sentence(self):
        # In 0.4.4 a sentence that ended in a number from 0 to 31 ran into
        # the next one.
        assert self.tokenizer.sent_tokenize("Er ist 3. Sie ist 4.") == [
            "Er ist 3 .",
            "Sie ist 4 .",
        ]
        assert self.tokenizer.sent_tokenize("Er ist 32. Sie ist 40.") == [
            "Er ist 32 .",
            "Sie ist 40 .",
        ]

    def test_ordinals_by_rule(self):
        one = self.tokenizer.sent_tokenize
        # any number, not only up to 31, after determiner or preposition
        assert one("Sie feiert ihren 43. Geburtstag.") == ["Sie feiert ihren 43. Geburtstag ."]
        assert one("Das ist die 100. Ausgabe.") == ["Das ist die 100. Ausgabe ."]
        # day and month, also without a determiner
        assert one("Ostern, 5. April 2015, war kalt.") == ["Ostern , 5. April 2015 , war kalt ."]
        # a lower-case word follows
        assert one("Er kommt am 3. und am 4. Mai.") == ["Er kommt am 3. und am 4. Mai ."]
        # issue 8
        assert one("Mein 1. Hauptfach war doof mein 2. Versuch war etwas besser.") == [
            "Mein 1. Hauptfach war doof mein 2. Versuch war etwas besser ."
        ]
        # an article or a pronoun after the number starts a new sentence
        assert one("Sie wohnt im 3. Der Lift ist defekt.") == [
            "Sie wohnt im 3 .",
            "Der Lift ist defekt .",
        ]

    def test_legal_abbreviation_at_sentence_end_is_not_split(self):
        # Same limitation for the abbreviations added in 0.4.4, e.g. "BGBl.".
        assert self.tokenizer.sent_tokenize("Das steht im BGBl. Es gilt.") == [
            "Das steht im BGBl. Es gilt ."
        ]
        assert self.tokenizer.sent_tokenize("Das steht im Gesetz. Es gilt.") == [
            "Das steht im Gesetz .",
            "Es gilt .",
        ]

    def test_word_tokenize(self):
        tokens = self.tokenizer.word_tokenize(self.snt1)
        assert tokens == ["Heute", "ist", "der", "3", "."]


class TestWordTokenizer:
    def setup_method(self):
        self.tokenizer = WordTokenizer()
        self.text = (
            "Python ist eine universelle, üblicherweise interpretierte höhere Programmiersprache."
        )

    def teardown_method(self):
        pass

    def test_tokenize(self):
        assert self.tokenizer.tokenize(self.text) == [
            "Python",
            "ist",
            "eine",
            "universelle",
            ",",
            "üblicherweise",
            "interpretierte",
            "höhere",
            "Programmiersprache",
            ".",
        ]

    def test_exclude_punc(self):
        assert self.tokenizer.tokenize(self.text, include_punc=False) == [
            "Python",
            "ist",
            "eine",
            "universelle",
            "üblicherweise",
            "interpretierte",
            "höhere",
            "Programmiersprache",
        ]

    def test_itokenize(self):
        gen = self.tokenizer.itokenize(self.text)
        assert next(gen) == "Python"
        assert next(gen) == "ist"

    def test_word_tokenize(self):
        tokens = word_tokenize(self.text)
        assert is_generator(tokens)
        assert list(tokens) == self.tokenizer.tokenize(self.text)
