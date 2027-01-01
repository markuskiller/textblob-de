"""Tests for the blob classes: ``TextBlobDE``, ``Sentence``, ``Word``, ``WordList``.

Adapted from the tests of the main TextBlob library
(https://github.com/sloria/TextBlob, tests/test_blob.py).
"""

import json

import pytest

import textblob_de as tb
from textblob_de.classifiers import NaiveBayesClassifier
from textblob_de.np_extractors import PatternParserNPExtractor
from textblob_de.parsers import PatternParser
from textblob_de.sentiments import PatternAnalyzer
from textblob_de.taggers import PatternTagger
from textblob_de.tokenizers import NLTKPunktTokenizer, PatternTokenizer, SentenceTokenizer

TRAIN = [
    ("Ich liebe dieses Sandwich.", "pos"),
    ("Dieser Ort ist wunderbar!", "pos"),
    ("Was für ein grossartiges Abendessen.", "pos"),
    ("Ich mag dieses Bier wirklich gut.", "pos"),
    ("Das ist meine beste Leistung bisher.", "pos"),
    ("Was für ein Ausblick!", "pos"),
    ("Ich mag dieses Restaurant nicht.", "neg"),
    ("Ich habe diese Angelegenheit satt!", "neg"),
    ("Ich kann nicht damit umgehen.", "neg"),
    ("Er ist mein Erzfeind!", "neg"),
    ("Mein Vorgesetzter ist schrecklich.", "neg"),
]


@pytest.fixture(scope="module")
def classifier():
    return NaiveBayesClassifier(TRAIN)


class TestWordList:
    def setup_method(self):
        self.words = "Schön ist besser als hässlich".split()
        self.mixed = ["Hund", "Hunde", "bellen", "Blob", "Text"]

    def test_len(self):
        wl = tb.WordList(["Schön", "ist", "besser"])
        assert len(wl) == 3

    def test_slicing(self):
        wl = tb.WordList(self.words)
        first = wl[0]
        assert isinstance(first, tb.Word)
        assert first == "Schön"

        dogs = wl[0:2]
        assert isinstance(dogs, tb.WordList)
        assert dogs == tb.WordList(["Schön", "ist"])

    def test_repr(self):
        wl = tb.WordList(["Schön", "ist", "besser"])
        assert repr(wl) == "WordList(['Schön', 'ist', 'besser'])"

    def test_slice_repr(self):
        wl = tb.WordList(["Schön", "ist", "besser"])
        assert repr(wl[:2]) == "WordList(['Schön', 'ist'])"

    def test_str(self):
        wl = tb.WordList(self.words)
        assert str(wl) == str(self.words)

    def test_singularize(self):
        wl = tb.WordList(
            [
                "Hunde",
                "Katzen",
                "Büffel",
                # 'Menschen', 'Mäuse' not processed correctly
            ]
        )
        # 'Mensch', 'Maus' processed as 'Menschen', 'Mäus'
        assert wl.singularize() == tb.WordList(["Hund", "Katze", "Büffel"])

    def test_pluralize(self):
        wl = tb.WordList(["Hund", "Katze", "Büffel"])
        assert wl.pluralize() == tb.WordList(["Hunde", "Katzen", "Büffel"])

    @pytest.mark.xfail(
        strict=True,
        raises=AssertionError,  # any other exception is a real failure
        reason="lemma quality: plural nouns are not reduced to the singular "
        "('Hunde' stays 'Hunde'); a better lemmatiser is planned after 0.5.0",
    )
    def test_lemmatize(self):
        wl = tb.WordList(["Katze", "Hunde", "Ochsen"])
        assert wl.lemmatize() == tb.WordList(["Katze", "Hund", "Ochse"])

    def test_upper(self):
        wl = tb.WordList(self.words)
        assert wl.upper() == tb.WordList([w.upper() for w in self.words])

    def test_lower(self):
        wl = tb.WordList(["Philosophie", "voN", "PYTHON"])
        assert wl.lower() == tb.WordList(["philosophie", "von", "python"])

    def test_count(self):
        wl = tb.WordList(["monty", "python", "Python", "Monty"])
        assert wl.count("monty") == 2
        assert wl.count("monty", case_sensitive=True) == 1
        assert wl.count("mon") == 0

    def test_convert_to_list(self):
        wl = tb.WordList(self.words)
        assert list(wl) == self.words

    def test_append(self):
        wl = tb.WordList(["Hund"])
        wl.append("Katze")
        assert isinstance(wl[1], tb.Word)
        wl.append(("ein", "Tupel"))
        assert isinstance(wl[2], tuple)

    def test_extend(self):
        wl = tb.WordList(["Hunde", "Katzen"])
        wl.extend(["Büffel", 4])
        assert isinstance(wl[2], tb.Word)
        assert isinstance(wl[3], int)


class TestSentence:
    def setup_method(self):
        self.empty_sentence = tb.Sentence(" ")
        self.single_period = tb.Sentence(" .")
        self.single_comma = tb.Sentence(" ,")
        self.text_space_period = tb.Sentence("A .")
        self.single_exclamation_mark = tb.Sentence(" !  ")
        self.raw_sentence = "Peter mag Restaurants, die belgisches Bier servieren."
        self.sentence = tb.Sentence(self.raw_sentence)

    def test_empty_sentence(self):
        assert self.empty_sentence.tags == []
        assert self.empty_sentence.tokens == tb.WordList([])
        assert self.empty_sentence.words == tb.WordList([])
        assert self.empty_sentence.noun_phrases == tb.WordList([])
        assert self.empty_sentence.np_counts == {}
        assert self.empty_sentence.word_counts == {}
        assert self.empty_sentence.ngrams() == []
        assert self.empty_sentence.parse() == ""

    def test_single_punctuation(self):
        assert self.single_period.tags == []
        assert self.single_period.parse() == "././O/O"
        assert self.single_comma.parse() == ",/,/O/O"
        assert self.single_exclamation_mark.parse() == "!/./O/O"

    def test_text_space_period(self):
        assert self.text_space_period.tokens == ["A", "."]

    def test_repr(self):
        assert repr(self.sentence) == f'Sentence("{self.raw_sentence}")'

    def test_stripped_sentence(self):
        assert self.sentence.stripped == "peter mag restaurants die belgisches bier servieren"

    def test_len(self):
        assert len(self.sentence) == len(self.raw_sentence)

    @pytest.mark.slow
    def test_dict(self):
        sentence_dict = self.sentence.dict
        assert sentence_dict == {
            "raw": self.raw_sentence,
            "start_index": 0,
            "polarity": 1.0,
            "subjectivity": 0.0,
            "end_index": len(self.raw_sentence) - 1,
            "stripped": "peter mag restaurants die belgisches bier servieren",
            "noun_phrases": self.sentence.noun_phrases,
        }

    def test_pos_tags(self):
        tagged = self.sentence.pos_tags
        # The tags are computed once and stored on the blob.
        assert self.sentence.pos_tags is tagged
        assert tagged == [
            ("Peter", "NNP"),
            ("mag", "VB"),
            ("Restaurants", "NN"),
            ("die", "DT"),
            ("belgisches", "JJ"),
            ("Bier", "NN"),
            ("servieren", "VB"),
        ]

    @pytest.mark.slow
    def test_noun_phrases(self):
        nps = self.sentence.noun_phrases
        assert nps == ["belgisches Bier"]

    def test_words_are_word_objects(self):
        words = self.sentence.words
        assert isinstance(words[0], tb.Word)

    def test_string_equality(self):
        assert self.sentence == "Peter mag Restaurants, die belgisches Bier servieren."

    def test_correct(self):
        # Spelling correction is not available for German.
        with pytest.raises(NotImplementedError):
            tb.Sentence("Meinne Reschtschreibung ist schrrecklich.").correct()


class TestWord:
    def setup_method(self):
        self.cat = tb.Word("Katze")
        self.cats = tb.Word("Katzen")

    def test_init(self):
        tb.Word("Katze")
        assert isinstance(self.cat, tb.Word)
        word = tb.Word("Katze", "NN")
        assert word.pos_tag == "NN"

    def test_singularize(self):
        singular = self.cats.singularize()
        assert singular == "Katze"
        # Error in pattern.de.inflect (correct: 'Katze')
        assert self.cat.singularize() == "Katz"
        assert isinstance(self.cat.singularize(), tb.Word)

    def test_pluralize(self):
        plural = self.cat.pluralize()
        assert self.cat.pluralize() == "Katzen"
        assert isinstance(plural, tb.Word)

    def test_repr(self):
        assert repr(self.cat) == repr("Katze")

    def test_str(self):
        assert str(self.cat) == "Katze"

    def test_has_str_methods(self):
        assert self.cat.upper() == "KATZE"
        assert self.cat.lower() == "katze"
        assert self.cat[0:2] == "Ka"

    def test_translate_and_detect_language_are_removed(self):
        # Removed in 0.4.4. The call must fail on every TextBlob version:
        # TextBlob < 0.18 has its own translate(), and str has one, too.
        blob = tb.TextBlobDE("Das ist ein Satz. Das ist noch ein Satz.")
        for obj in (blob, blob.sentences[0], self.cat):
            with pytest.raises(NotImplementedError):
                obj.detect_language()
            with pytest.raises(NotImplementedError):
                obj.translate()
            with pytest.raises(NotImplementedError):
                obj.translate("en")
            with pytest.raises(NotImplementedError):
                obj.translate(to="en")
            with pytest.raises(NotImplementedError):
                obj.translate(from_lang="de", to="en")

    def test_translate_accepts_str_translation_table(self):
        assert self.cat.translate(str.maketrans("K", "T")) == "Tatze"
        assert self.cat.translate({ord("e"): None}) == "Katz"

    # Spelling correction and the WordNet methods of TextBlob's ``Word`` are
    # not available for German: each raises NotImplementedError.

    def test_spellcheck(self):
        with pytest.raises(NotImplementedError):
            tb.Word("Reschtschreibung").spellcheck()

    def test_spellcheck_special_cases(self):
        for word in ("!", "42", "12.34", "I", "a"):
            with pytest.raises(NotImplementedError):
                tb.Word(word).spellcheck()

    def test_correct(self):
        with pytest.raises(NotImplementedError):
            tb.Word("Reschtschreibung").correct()

    def test_lemmatize(self):
        with pytest.raises(NotImplementedError):
            tb.Word("Autos").lemmatize()
        with pytest.raises(NotImplementedError):
            tb.Word("ging").lemmatize("v")

    def test_lemma(self):
        with pytest.raises(NotImplementedError):
            tb.Word("Häuser").lemma
        with pytest.raises(NotImplementedError):
            tb.Word("ging", "VBD").lemma

    def test_synsets(self):
        with pytest.raises(NotImplementedError):
            tb.Word("Fahrrad").synsets

    def test_synsets_with_pos_argument(self):
        with pytest.raises(NotImplementedError):
            tb.Word("Arbeit").get_synsets(pos="n")

    def test_definitions(self):
        with pytest.raises(NotImplementedError):
            tb.Word("Krake").definitions

    def test_define(self):
        with pytest.raises(NotImplementedError):
            tb.Word("Gewinn").define("n")


class TestBlobber:
    def setup_method(self):
        self.blobber = tb.BlobberDE()  # The default blobber

    def test_creates_blobs(self):
        blob1 = self.blobber("Das ist ein Blob")
        assert isinstance(blob1, tb.TextBlobDE)
        blob2 = self.blobber("ein anderer Blob")
        assert blob1.pos_tagger == blob2.pos_tagger

    def test_default_tagger(self):
        blob = self.blobber("Etwas Text")
        assert isinstance(blob.pos_tagger, PatternTagger)

    def test_default_np_extractor(self):
        blob = self.blobber("Etwas Text")
        assert isinstance(blob.np_extractor, PatternParserNPExtractor)

    def test_default_tokenizer(self):
        blob = self.blobber("Etwas Text")
        assert isinstance(blob.tokenizer, NLTKPunktTokenizer)

    def test_str_and_repr(self):
        expected = "Blobber(tokenizer=NLTKPunktTokenizer(), pos_tagger=PatternTagger(), np_extractor=PatternParserNPExtractor(), analyzer=PatternAnalyzer(), parser=PatternParser(), classifier=None)"
        assert repr(self.blobber) == expected
        assert str(self.blobber) == repr(self.blobber)

    def test_overrides(self):
        b = tb.BlobberDE(tokenizer=SentenceTokenizer())
        blob = b("Was nun? Dumme Kuh?")
        assert isinstance(blob.tokenizer, SentenceTokenizer)
        assert blob.tokens == tb.WordList(["Was nun?", "Dumme Kuh?"])
        blob2 = b("Ein anderer Blob")
        # blobs have the same tokenizer
        assert blob.tokenizer is blob2.tokenizer
        # but aren't the same object
        assert blob != blob2

    def test_override_analyzer(self):
        analyzer = PatternAnalyzer(lemmatize=False)
        b = tb.BlobberDE(analyzer=analyzer)
        blob = b("Wie geht es?")
        blob2 = b("Das ist schön.")
        assert blob.analyzer is analyzer
        assert blob.analyzer is blob2.analyzer

    def test_overrider_classifier(self, classifier):
        b = tb.BlobberDE(classifier=classifier)
        blob = b("Ich liebe dieses wunderbare Sandwich.")
        assert blob.classify() == "pos"


class TestTextBlobDE:
    def setup_method(self):
        self.text = "Heute ist Montag. Peter hat einen Hund und eine Katze. Der Hund heisst Bello!"
        self.blob = tb.TextBlobDE(self.text)
        self.short = tb.TextBlobDE("Schön ist besser als hässlich.")

    def test_init(self):
        assert self.blob.raw == self.text
        assert self.blob.string == self.text
        assert len(self.blob.sentences) == 3
        assert self.blob.sentences[1].stripped == "peter hat einen hund und eine katze"

    def test_bad_init(self):
        with pytest.raises(TypeError):
            tb.TextBlobDE(["ungültig"])
        with pytest.raises(TypeError):
            tb.TextBlobDE(42)
        with pytest.raises(TypeError):
            tb.TextBlobDE(b"Bytes sind kein Text.")

    def test_clean_html_is_not_supported(self):
        with pytest.raises(NotImplementedError):
            tb.TextBlobDE("<p>Text</p>", clean_html=True)

    def test_string_equality(self):
        assert self.short == "Schön ist besser als hässlich."
        assert self.short == tb.TextBlobDE("Schön ist besser als hässlich.")
        assert self.short != self.blob

    def test_string_comparison(self):
        blob = tb.TextBlobDE("Birne")
        assert blob < "Zitrone"
        assert blob > "Apfel"
        assert blob <= tb.TextBlobDE("Birne")

    def test_hash(self):
        assert hash(tb.TextBlobDE("Apfel")) == hash("Apfel")
        assert hash(tb.TextBlobDE("Apfel")) == hash(tb.TextBlobDE("Apfel"))
        assert len({tb.TextBlobDE("Apfel"), tb.TextBlobDE("Apfel"), tb.TextBlobDE("Birne")}) == 2

    def test_len(self):
        assert len(self.short) == len("Schön ist besser als hässlich.")

    def test_repr_and_str(self):
        assert repr(tb.TextBlobDE("Hallo Welt")) == 'TextBlobDE("Hallo Welt")'
        assert str(tb.TextBlobDE("Hallo Welt")) == "Hallo Welt"

    def test_in_and_iter(self):
        assert "besser" in self.short
        assert "".join(self.short) == self.short.raw

    def test_getitem_returns_a_blob(self):
        part = self.short[0:5]
        assert isinstance(part, tb.TextBlobDE)
        assert part == "Schön"
        assert self.short[0] == "S"

    def test_str_methods(self):
        blob = tb.TextBlobDE("  Ein Blob  ")
        assert blob.strip() == "Ein Blob"
        assert isinstance(blob.strip(), tb.TextBlobDE)
        assert self.short.upper() == "SCHÖN IST BESSER ALS HÄSSLICH."
        assert self.short.lower() == "schön ist besser als hässlich."
        assert self.short.find("ist") == 6
        assert self.short.rfind("s") == self.short.raw.rfind("s")
        assert self.short.index("besser") == 10
        assert self.short.startswith("Schön")
        assert self.short.endswith(".")
        assert self.short.replace("besser", "schöner") == "Schön ist schöner als hässlich."
        assert tb.TextBlobDE("{0} und {1}").format("Hund", "Katze") == "Hund und Katze"
        assert tb.TextBlobDE(", ").join(["Hund", "Katze"]) == "Hund, Katze"
        assert tb.TextBlobDE("hallo welt").title() == "Hallo Welt"

    def test_split_returns_a_wordlist(self):
        words = tb.TextBlobDE("Hund Katze Maus").split()
        assert isinstance(words, tb.WordList)
        assert words == tb.WordList(["Hund", "Katze", "Maus"])

    def test_add(self):
        both = tb.TextBlobDE("Hallo ") + tb.TextBlobDE("Welt.")
        assert isinstance(both, tb.TextBlobDE)
        assert both == "Hallo Welt."
        assert tb.TextBlobDE("Hallo ") + "Welt." == "Hallo Welt."
        with pytest.raises(TypeError):
            tb.TextBlobDE("Hallo ") + 42

    def test_sentences_after_concatenation(self):
        both = tb.TextBlobDE("Heute ist Montag. ") + tb.TextBlobDE("Morgen ist Dienstag.")
        assert len(both.sentences) == 2

    def test_sentences(self):
        sentences = self.blob.sentences
        assert all(isinstance(s, tb.Sentence) for s in sentences)
        assert [s.raw for s in sentences] == [
            "Heute ist Montag.",
            "Peter hat einen Hund und eine Katze.",
            "Der Hund heisst Bello!",
        ]
        assert self.blob.raw_sentences == [s.raw for s in sentences]

    def test_sentence_indices(self):
        for sentence in self.blob.sentences:
            assert self.text[sentence.start : sentence.end] == sentence.raw
            assert sentence.start_index == sentence.start
            assert sentence.end_index == sentence.end

    def test_blob_without_sentence_end(self):
        blob = tb.TextBlobDE("Kein Punkt am Ende")
        assert len(blob.sentences) == 1
        assert blob.sentences[0].start == 0
        assert blob.sentences[0].end == len("Kein Punkt am Ende")

    def test_empty_blob(self):
        blob = tb.TextBlobDE("")
        assert blob.sentences == []
        assert blob.words == tb.WordList([])
        assert blob.tags == []
        assert blob.noun_phrases == tb.WordList([])
        assert tuple(blob.sentiment) == (0.0, 0.0)

    def test_sentences_share_the_models_of_the_blob(self):
        for sentence in self.blob.sentences:
            assert sentence.tokenizer is self.blob.tokenizer
            assert sentence.pos_tagger is self.blob.pos_tagger
            assert sentence.np_extractor is self.blob.np_extractor
            assert sentence.analyzer is self.blob.analyzer
            assert sentence.parser is self.blob.parser

    def test_words(self):
        assert isinstance(self.short.words, tb.WordList)
        assert self.short.words == tb.WordList(["Schön", "ist", "besser", "als", "hässlich"])
        assert all(isinstance(word, tb.Word) for word in self.short.words)

    def test_tokens_include_punctuation(self):
        assert self.short.tokens == tb.WordList(["Schön", "ist", "besser", "als", "hässlich", "."])

    def test_words_keep_contractions(self):
        blob = tb.TextBlobDE("Heute gibt's viel zu tun!")
        assert blob.words == tb.WordList(["Heute", "gibt", "'s", "viel", "zu", "tun"])

    def test_tokenize_method(self):
        tokens = tb.TextBlobDE("Heute ist Montag. Morgen nicht.").tokenize(SentenceTokenizer())
        assert tokens == tb.WordList(["Heute ist Montag.", "Morgen nicht."])
        assert self.short.tokenize() == self.short.tokens

    def test_tags(self):
        blob = tb.TextBlobDE("Das ist ein schönes Auto.")
        assert blob.tags == [
            ("Das", "DT"),
            ("ist", "VB"),
            ("ein", "DT"),
            ("schönes", "JJ"),
            ("Auto", "NN"),
        ]
        assert blob.pos_tags == blob.tags
        assert isinstance(blob.tags[0][0], tb.Word)
        assert blob.tags[3][0].pos_tag == "JJ"

    def test_tags_with_punctuation(self):
        blob = tb.TextBlobDE(
            "Das Auto ist sehr schön.", pos_tagger=PatternTagger(include_punc=True)
        )
        assert blob.tags[-1] == (".", ".")

    def test_noun_phrases(self):
        blob = tb.TextBlobDE("Das ist ein schönes Auto. Das ist ein hässliches Haus.")
        assert isinstance(blob.noun_phrases, tb.WordList)
        assert blob.noun_phrases == tb.WordList(["schönes Auto", "hässliches Haus"])

    def test_word_counts(self):
        blob = tb.TextBlobDE("Der Hund bellt. Der Hund schläft. Die Katze schläft.")
        assert blob.word_counts["hund"] == 2
        assert blob.word_counts["schläft"] == 2
        assert blob.word_counts["katze"] == 1
        assert blob.word_counts["maus"] == 0
        assert blob.words.count("der") == 2
        assert blob.words.count("der", case_sensitive=True) == 0

    def test_np_counts(self):
        blob = tb.TextBlobDE("Das ist ein schönes Auto. Sie kauft ein schönes Auto.")
        assert blob.np_counts["schönes Auto"] == 2
        assert blob.np_counts["altes Haus"] == 0

    def test_sentiment(self):
        positive = tb.TextBlobDE("Das Auto ist sehr schön.")
        negative = tb.TextBlobDE("Das ist ein hässliches Auto.")
        assert tuple(positive.sentiment) == (1.0, 0.0)
        assert positive.sentiment.polarity == 1.0
        assert positive.polarity == 1.0
        assert positive.subjectivity == 0.0
        assert tuple(negative.sentiment) == (-1.0, 0.0)

    def test_sentiment_is_the_mean_of_the_sentences(self):
        blob = tb.TextBlobDE(
            "Das Auto ist sehr schön. Das ist ein hässliches Auto. Sie fährt ein grünes Auto."
        )
        assert [s.polarity for s in blob.sentences] == [1.0, -1.0, 0.0]
        assert blob.polarity == 0.0

    def test_sentiment_assessments_are_not_available(self):
        with pytest.raises(NotImplementedError):
            self.short.sentiment_assessments

    def test_correct_is_not_available(self):
        with pytest.raises(NotImplementedError):
            self.short.correct()

    def test_parse(self):
        blob = tb.TextBlobDE("Das Auto ist sehr schön.")
        assert blob.parse() == (
            "Das/DT/B-NP/O Auto/NN/I-NP/O ist/VB/B-VP/O sehr/RB/B-ADJP/O schön/JJ/I-ADJP/O ././O/O"
        )

    def test_json(self):
        blob = tb.TextBlobDE("Das Auto ist sehr schön. Das ist ein hässliches Haus.")
        data = json.loads(blob.json)
        assert blob.to_json() == blob.json
        assert isinstance(data, list)
        assert len(data) == 2
        assert data[0]["raw"] == "Das Auto ist sehr schön."
        assert data[0]["start_index"] == 0
        assert data[0]["end_index"] == len("Das Auto ist sehr schön.")
        assert data[0]["polarity"] == 1.0
        assert data[1]["noun_phrases"] == ["hässliches Haus"]
        assert blob.serialized == [s.dict for s in blob.sentences]

    def test_default_models(self):
        assert isinstance(self.blob.tokenizer, NLTKPunktTokenizer)
        assert isinstance(self.blob.pos_tagger, PatternTagger)
        assert isinstance(self.blob.np_extractor, PatternParserNPExtractor)
        assert isinstance(self.blob.analyzer, PatternAnalyzer)
        assert isinstance(self.blob.parser, PatternParser)
        assert self.blob.classifier is None

    def test_models_use_the_tokenizer_of_the_blob(self):
        tokenizer = PatternTokenizer()
        blob = tb.TextBlobDE("Das ist ein Satz.", tokenizer=tokenizer)
        assert blob.pos_tagger.tokenizer is tokenizer
        assert blob.np_extractor.tokenizer is tokenizer
        assert blob.analyzer.tokenizer is tokenizer
        assert blob.parser.tokenizer is tokenizer

    def test_can_pass_models_to_the_constructor(self):
        tagger = PatternTagger(tagset="stts")
        parser = PatternParser(lemmata=True)
        blob = tb.TextBlobDE("Das ist ein Satz.", pos_tagger=tagger, parser=parser)
        assert blob.pos_tagger is tagger
        assert blob.parser is parser
        assert blob.tags[3] == ("Satz", "NN")
        assert "ist/VB/B-VP/O/sein" in blob.parse()

    def test_tags_in_the_universal_tag_set(self):
        # pattern writes the universal tags with two letters: NN (noun), VB
        # (verb), JJ (adjective), DT (determiner), PP (preposition). Unlike
        # the default tag set, it has no tag of its own for names (NNP).
        text = "Das ist ein schönes Auto. Peter wohnt in Zürich."
        blob = tb.TextBlobDE(text, pos_tagger=PatternTagger(tagset="universal"))
        assert blob.tags[:5] == [
            ("Das", "DT"),
            ("ist", "VB"),
            ("ein", "DT"),
            ("schönes", "JJ"),
            ("Auto", "NN"),
        ]
        assert blob.tags[5] == ("Peter", "NN")
        assert blob.tags[7:] == [("in", "PP"), ("Zürich", "NN")]
        default = tb.TextBlobDE(text)
        assert default.tags[5] == ("Peter", "NNP")
        assert default.tags[7:] == [("in", "IN"), ("Zürich", "NNP")]

    def test_classify(self, classifier):
        blob = tb.TextBlobDE(
            "Dieser Ort ist wunderbar! Mein Vorgesetzter ist schrecklich.", classifier=classifier
        )
        assert [s.classify() for s in blob.sentences] == ["pos", "neg"]
        # whole blobs with one clear label each
        assert (
            tb.TextBlobDE("Dieser Ort ist wunderbar!", classifier=classifier).classify() == "pos"
        )
        assert (
            tb.TextBlobDE("Mein Vorgesetzter ist schrecklich.", classifier=classifier).classify()
            == "neg"
        )
        assert tb.TextBlobDE("Ich liebe dieses Auto.", classifier=classifier).classify() == "pos"

    def test_classify_without_classifier(self):
        with pytest.raises(NameError):
            self.short.classify()


def is_blob(obj):
    return isinstance(obj, tb.TextBlobDE)
