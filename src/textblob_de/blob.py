# Code adapted from the main `TextBlob`_ library.
#
# :repo: `https://github.com/sloria/TextBlob`_
# :source: textblob/blob.py
# :version: 2013-10-21 (a88e86a76a)
#
# :modified: 2014-09-17 <m.killer@langui.ch>
#
"""Wrappers for various units of text.

This includes the main :class:`TextBlobDE <textblob_de.blob.TextBlobDE>`,
:class:`Word <textblob_de.blob.Word>`, and :class:`WordList <textblob_de.blob.WordList>` classes.

Whenever possible, classes are inherited from the main `TextBlob`_ library, but in many
cases, the models for German have to be initialised here in :py:mod:`textblob_de.blob`, resulting
in a lot of duplicate code. The main reason are the :class:`Word <textblob_de.blob.Word>` objects.
If they are generated from an inherited class, they will use the English models
(e.g. for ``pluralize``/``singularize``) used in the main library.

Example usage: ::

    >>> from textblob_de import TextBlobDE
    >>> b = TextBlobDE("Einfach ist besser als kompliziert.")
    >>> b.tags
    [('Einfach', 'RB'), ('ist', 'VB'), ('besser', 'RB'), ('als', 'IN'), ('kompliziert', 'JJ')]
    >>> b.noun_phrases
    WordList([])
    >>> b.words
    WordList(['Einfach', 'ist', 'besser', 'als', 'kompliziert'])

.. _TextBlob: http://textblob.readthedocs.org/

"""

import json
import sys
from collections import defaultdict, namedtuple
from collections.abc import Iterable, Iterator
from typing import Any

from textblob.blob import _initialize_models
from textblob.decorators import cached_property, requires_nltk_corpus
from textblob.utils import lowerstrip

from textblob_de.base import BaseBlob as _BaseBlob
from textblob_de.lemmatizers import PatternParserLemmatizer
from textblob_de.np_extractors import PatternParserNPExtractor
from textblob_de.packages import pattern_de
from textblob_de.parsers import PatternParser
from textblob_de.sentiments import PatternAnalyzer
from textblob_de.taggers import PatternTagger
from textblob_de.tokenizers import NLTKPunktTokenizer, sent_tokenize, word_tokenize

_singularize = pattern_de.inflect.singularize
_pluralize = pattern_de.inflect.pluralize

_NO_TRANSLATION = (
    "translate() and detect_language() were removed in textblob-de 0.4.4, "
    "because TextBlob 0.18 removed the translation service they used.")


class Word(str):

    """A simple word representation.

    Includes methods for inflection and WordNet
    integration.

    """

    def __new__(cls, string: str, pos_tag: str | None = None) -> "Word":
        """Return a new instance of the class.

        It is necessary to override this method in order to handle the
        extra pos_tag argument in the constructor.

        """
        return super().__new__(cls, string)

    def __init__(self, string: str, pos_tag: str | None = None) -> None:
        self.string = string
        self.pos_tag = pos_tag

    def __repr__(self) -> str:
        return repr(self.string)

    def __str__(self) -> str:
        return self.string

    def singularize(self) -> "Word":
        """Return the singular version of the word as a string."""
        return Word(_singularize(self.string))

    def pluralize(self) -> "Word":
        """Return the plural version of the word as a string."""
        return Word(_pluralize(self.string))

    def translate(self, *args: Any, **kwargs: Any) -> str:
        """Removed in 0.4.4: raises ``NotImplementedError``.

        Without this method, ``Word("Haus").translate("en")`` would call
        :meth:`str.translate` and return the word unchanged. A translation
        table, as for :meth:`str.translate`, is still accepted.

        """
        if len(args) == 1 and not kwargs and not isinstance(args[0], str):
            return super().translate(args[0])
        raise NotImplementedError(_NO_TRANSLATION)

    def detect_language(self) -> str:
        """Removed in 0.4.4: raises ``NotImplementedError``."""
        raise NotImplementedError(_NO_TRANSLATION)

    def spellcheck(self) -> list[tuple[str, float]]:
        """Return a list of (word, confidence) tuples of spelling corrections.

        Based on: Peter Norvig, "How to Write a Spelling Corrector"
        (http://norvig.com/spell-correct.html) as implemented in the pattern
        library.

        .. versionadded:: 0.6.0 (``textblob``)

        """
        # return suggest(self.string)
        raise NotImplementedError

    def correct(self) -> "Word":
        """Correct the spelling of the word. Returns the word with the highest
        confidence using the spelling corrector.

        .. versionadded:: 0.6.0 (``textblob``)

        """
        # return Word(self.spellcheck()[0][0])
        raise NotImplementedError

    @cached_property
    def lemma(self) -> str:
        """Return the lemma of this word using Wordnet's morphy function."""
        #tag = _penn_to_wordnet(self.pos_tag) if (self.pos_tag is not None) else None
        # return self.lemmatize(pos=tag)
        raise NotImplementedError

    @requires_nltk_corpus
    def lemmatize(self, pos: str | None = None) -> str:
        """Return the lemma for a word using WordNet's morphy function.

        :param pos: Part of speech to filter upon. If `None`, defaults to
            ``_wordnet.NOUN``.

        .. versionadded:: 0.8.1 (``textblob``)

        """
        # if pos is None:
        #pos = _wordnet.NOUN
        #lemmatizer = nltk.stem.WordNetLemmatizer()
        # return lemmatizer.lemmatize(self.string, pos)
        raise NotImplementedError

    @cached_property
    def synsets(self) -> list[Any]:
        """The list of Synset objects for this Word.

        :rtype: list of Synsets

        .. versionadded:: 0.7.0 (``textblob``)

        """
        # return self.get_synsets(pos=None)
        raise NotImplementedError

    @cached_property
    def definitions(self) -> list[str]:
        """The list of definitions for this word. Each definition corresponds
        to a synset.

        .. versionadded:: 0.7.0 (``textblob``)

        """
        # return self.define(pos=None)
        raise NotImplementedError

    def get_synsets(self, pos: str | None = None) -> list[Any]:
        """Return a list of Synset objects for this word.

        :param pos: A part-of-speech tag to filter upon. If ``None``, all
            synsets for all parts of speech will be loaded.

        :rtype: list of Synsets

        .. versionadded:: 0.7.0 (``textblob``)

        """
        # return _wordnet.synsets(self.string, pos)
        raise NotImplementedError

    def define(self, pos: str | None = None) -> list[str]:
        """Return a list of definitions for this word. Each definition
        corresponds to a synset for this word.

        :param pos: A part-of-speech tag to filter upon. If ``None``, definitions
            for all parts of speech will be loaded.
        :rtype: List of strings

        .. versionadded:: 0.7.0 (``textblob``)

        """
        # return [syn.definition for syn in self.get_synsets(pos=pos)]
        raise NotImplementedError


# Cannot inherit from textblob.blob.WordList, otherwise the
# properties of Word() will use the English models
class WordList(list):

    """A list-like collection of words."""

    def __init__(self, collection: Iterable[str]) -> None:
        """Initialize a WordList.

        Takes a collection of strings as its only argument.

        """
        self._collection = [Word(w) for w in collection]
        super().__init__(self._collection)

    def __str__(self) -> str:
        return str(self._collection)

    def __repr__(self) -> str:
        """Returns a string representation for debugging."""
        class_name = self.__class__.__name__
        return f'{class_name}({self._collection!r})'

    def __getitem__(self, key: Any) -> Any:
        """Returns a string at the given index."""
        if isinstance(key, slice):
            return self.__class__(self._collection[key])
        else:
            return self._collection[key]

    def __iter__(self) -> Iterator[Word]:
        return iter(self._collection)

    def count(
        self, strg: str, case_sensitive: bool = False, *args: Any, **kwargs: Any
    ) -> int:
        """Get the count of a word or phrase `s` within this WordList.

        :param strg: The string to count.
        :param case_sensitive: A boolean, whether or not the search is case-sensitive.

        """
        if not case_sensitive:
            return [word.lower() for word in self].count(strg.lower(), *args,
                                                         **kwargs)
        return self._collection.count(strg, *args, **kwargs)  # type: ignore[arg-type]

    def append(self, obj: Any) -> None:
        """Append an object to end. If the object is a string, appends a.

        :class:`Word <Word>` object.

        """
        if isinstance(obj, str):
            self._collection.append(Word(obj))
        else:
            self._collection.append(obj)

    def extend(self, iterable: Iterable[Any]) -> "WordList":  # type: ignore[override]
        """Extend WordList by appending elements from ``iterable``.

        If an element
        is a string, appends a :class:`Word <Word>` object.

        """
        for e in iterable:
            self._collection.append(Word(e) if isinstance(e, str) else e)
        return self

    def upper(self) -> "WordList":
        """Return a new WordList with each word upper-cased."""
        return self.__class__([word.upper() for word in self])

    def lower(self) -> "WordList":
        """Return a new WordList with each word lower-cased."""
        return self.__class__([word.lower() for word in self])

    def singularize(self) -> "WordList":
        """Return the single version of each word in this WordList."""
        return self.__class__([word.singularize() for word in self])

    def pluralize(self) -> "WordList":
        """Return the plural version of each word in this WordList."""
        return self.__class__([word.pluralize() for word in self])

    def lemmatize(self) -> "WordList":
        """Return the lemma of each word in this WordList.

        Currently using NLTKPunktTokenizer() for all lemmatization
        tasks. This might cause slightly different tokenization results
        compared to the TextBlob.words property.

        """
        _lemmatizer = PatternParserLemmatizer(tokenizer=NLTKPunktTokenizer())
        # WordList object --> Sentence.string
        # add a period (improves parser accuracy)
        _raw = " ".join(self) + "."
        _lemmas = _lemmatizer.lemmatize(_raw)
        return self.__class__([Word(lemma, tag) for lemma, tag in _lemmas])


class BaseBlob(_BaseBlob):

    '''``BaseBlob`` class initialised with German default models:


    An abstract base class that all textblob classes will inherit from.
    Includes words, POS tag, NP, and word count properties. Also includes
    basic dunder and string methods for making objects like Python strings.

    :param str text: A string.
    :param tokenizer: (optional) A tokenizer instance. If ``None``, defaults to
        :class:`NLTKPunktTokenizer() <textblob_de.tokenizers.NLTKPunktTokenizer>`.
    :param np_extractor: (optional) An NPExtractor instance. If ``None``,
        defaults to :class:`PatternParserNPExtractor()
        <textblob_de.np_extractors.PatternParserNPExtractor>`.
    :param pos_tagger: (optional) A Tagger instance. If ``None``, defaults to
        :class:`PatternTagger <textblob_de.taggers.PatternTagger>`.
    :param analyzer: (optional) A sentiment analyzer. If ``None``, defaults to
        :class:`PatternAnalyzer <textblob_de.sentiments.PatternAnalyzer>`.
    :param classifier: (optional) A classifier.

    .. versionchanged:: 0.6.0
        ``clean_html`` parameter deprecated, as it was in NLTK.
    '''

    def __init__(
        self,
        text: str,
        tokenizer: Any = None,
        pos_tagger: Any = None,
        np_extractor: Any = None,
        analyzer: Any = None,
        parser: Any = None,
        classifier: Any = None,
        clean_html: bool = False,
    ) -> None:

        self.tokenizer = tokenizer if tokenizer is not None else NLTKPunktTokenizer()
        self.pos_tagger = pos_tagger if pos_tagger is not None else PatternTagger(
            tokenizer=self.tokenizer)
        self.np_extractor = np_extractor if np_extractor is not None \
            else PatternParserNPExtractor(tokenizer=self.tokenizer)
        self.analyzer = analyzer if analyzer is not None \
            else PatternAnalyzer(tokenizer=self.tokenizer)
        self.parser = parser if parser is not None \
            else PatternParser(tokenizer=self.tokenizer)
        self.classifier = classifier

        if not isinstance(text, str):
            raise TypeError('The `text` argument passed to `__init__(text)` '
                            f'must be a string, not {type(text)}')
        if clean_html:
            raise NotImplementedError(
                "clean_html has been deprecated. "
                "To remove HTML markup, use BeautifulSoup's "
                "get_text() function")
        self.raw = self.string = text
        self.stripped = lowerstrip(self.raw, all=True)
        _initialize_models(
            self,
            self.tokenizer,
            self.pos_tagger,
            self.np_extractor,
            self.analyzer,
            self.parser,
            self.classifier)

    @cached_property
    def words(self) -> "WordList":
        """Return a list of word tokens. This excludes punctuation characters.
        If you want to include punctuation characters, access the ``tokens``
        property.

        :returns: A :class:`WordList <WordList>` of word tokens.

        """
        return WordList(
            word_tokenize(
                self.raw,
                tokenizer=self.tokenizer,
                include_punc=False))

    @cached_property
    def tokens(self) -> "WordList":
        '''Return a list of tokens, using this blob's tokenizer object
        (defaults to :class:`WordTokenizer <textblob.tokenizers.WordTokenizer>`).
        '''
        return WordList(self.tokenizer.tokenize(self.raw))

    def tokenize(self, tokenizer: Any = None) -> "WordList":
        """Return a list of tokens, using ``tokenizer``.

        :param tokenizer: (optional) A tokenizer object. If None, defaults to
            this blob's default tokenizer.

        """
        t = tokenizer if tokenizer is not None else self.tokenizer
        return WordList(t.tokenize(self.raw))

    @cached_property
    def sentiment(self) -> Any:
        """Return a tuple of form (polarity, subjectivity ) where polarity
        is a float within the range [-1.0, 1.0] and subjectivity is a float
        within the range [0.0, 1.0] where 0.0 is very objective and 1.0 is
        very subjective.

        :rtype: namedtuple of the form ``Sentiment(polarity, subjectivity)``
        """
        return self.analyzer.analyze(self.raw)

    @cached_property
    def sentiment_assessments(self) -> Any:
        """Return a tuple of form (polarity, subjectivity, assessments ) where
        polarity is a float within the range [-1.0, 1.0], subjectivity is a
        float within the range [0.0, 1.0] where 0.0 is very objective and 1.0
        is very subjective, and assessments is a list of polarity and
        subjectivity scores for the assessed tokens.
        
        :rtype: namedtuple of the form ``Sentiment(polarity, subjectivity, assessments)``
        """
        raise NotImplementedError

    @cached_property
    def polarity(self) -> float:
        """Return the polarity score as a float within the range [-1.0, 1.0]

        :rtype: float
        """
        polarity: float = self.sentiment[0]
        return polarity

    @cached_property
    def subjectivity(self) -> float:
        '''Return the subjectivity score as a float within the range [0.0, 1.0]
        where 0.0 is very objective and 1.0 is very subjective.

        :rtype: float
        '''
        subjectivity: float = self.sentiment[1]
        return subjectivity

    @cached_property
    def noun_phrases(self) -> "WordList":
        """Returns a list of noun phrases for this blob."""
        return WordList([phrase.strip()
                         for phrase in self.np_extractor.extract(self.raw)
                         if len(phrase.split()) > 1])

    @cached_property
    def pos_tags(self) -> list[tuple[Word, str]]:
        """Returns an list of tuples of the form (word, POS tag).

        Example:
        ::

            [('At', 'IN'), ('eight', 'CD'), ("o'clock", 'JJ'), ('on', 'IN'),
                    ('Thursday', 'NNP'), ('morning', 'NN')]

        :rtype: list of tuples

        """
        return [(Word(word, pos_tag=t), str(t))
                for word, t in self.pos_tagger.tag(self.raw)
                # new keyword PatternTagger(include_punc=False)
                ]

    tags = pos_tags

    @cached_property
    def word_counts(self) -> defaultdict[str, int]:
        """Dictionary of word frequencies in this text."""
        counts: defaultdict[str, int] = defaultdict(int)
        stripped_words = [lowerstrip(word) for word in self.words]
        for word in stripped_words:
            counts[word] += 1
        return counts

    @cached_property
    def np_counts(self) -> defaultdict[str, int]:
        """Dictionary of noun phrase frequencies in this text."""
        counts: defaultdict[str, int] = defaultdict(int)
        for phrase in self.noun_phrases:
            counts[phrase] += 1
        return counts

    def translate(self, *args: Any, **kwargs: Any) -> "BaseBlob":
        """Removed in 0.4.4: raises ``NotImplementedError``.

        Without this method, ``TextBlob`` versions before 0.18 would supply
        their own ``translate()``, which sends the text to Google.

        """
        raise NotImplementedError(_NO_TRANSLATION)

    def detect_language(self) -> str:
        """Removed in 0.4.4: raises ``NotImplementedError``.

        See :meth:`translate`.

        """
        raise NotImplementedError(_NO_TRANSLATION)

    def correct(self) -> "BaseBlob":
        """Attempt to correct the spelling of a blob.

        .. versionadded:: 0.6.0 (``textblob``)

        :rtype: :class:`BaseBlob <BaseBlob>`

        """
        # regex matches: contraction or word or punctuation or whitespace
        #tokens = nltk.tokenize.regexp_tokenize(self.raw, "\w*('\w*)+|\w+|[^\w\s]|\s")
        #corrected = (Word(w).correct() for w in tokens)
        #ret = ''.join(corrected)
        # return self.__class__(ret)
        raise NotImplementedError

    def _cmpkey(self) -> str:
        """Key used by ComparableMixin to implement all rich comparison
        operators."""
        raw: str = self.raw
        return raw

    def _strkey(self) -> str:
        """Key used by StringlikeMixin to implement string methods."""
        raw: str = self.raw
        return raw

    def __hash__(self) -> int:
        return hash(self._cmpkey())

    def __add__(self, other: Any) -> "BaseBlob":
        """Concatenates two text objects the same way Python strings are
        concatenated.

        Arguments:
        - `other`: a string or a text object

        """
        if isinstance(other, str):
            return self.__class__(self.raw + other)
        elif isinstance(other, BaseBlob):
            return self.__class__(self.raw + other.raw)
        else:
            raise TypeError('Operands must be either strings or '
                            f'{self.__class__.__name__} objects')

    def split(self, sep: str | None = None, maxsplit: int = sys.maxsize) -> "WordList":
        """Behaves like the built-in str.split() except returns a
        WordList.

        :rtype: :class:`WordList <WordList>`
        """
        return WordList(self._strkey().split(sep, maxsplit))


class Sentence(BaseBlob):

    '''A sentence within a TextBlob. Inherits from :class:`BaseBlob <BaseBlob>`.

    :param sentence: A string, the raw sentence.
    :param start_index: An int, the index where this sentence begins
                        in a TextBlob. If not given, defaults to 0.
    :param end_index: An int, the index where this sentence ends in
                        a TextBlob. If not given, defaults to the
                        length of the sentence - 1.
    '''

    def __init__(
        self,
        sentence: str,
        start_index: int | None = 0,
        end_index: int | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        super().__init__(sentence, *args, **kwargs)
        #: The start index within a TextBlob
        self.start = self.start_index = start_index
        #: The end index within a textBlob
        self.end = self.end_index = end_index or len(sentence) - 1

    #@cached_property
    # def sentiment(self):
        #"""Return a tuple of form (polarity, subjectivity ) where polarity
        # is a float within the range [-1.0, 1.0] and subjectivity is a float
        # within the range [0.0, 1.0] where 0.0 is very objective and 1.0 is
        # very subjective.

        #:rtype: tuple of the form ``(polarity, subjectivity)``
        #"""
        #_wl = self.words
        #_lemmas = _wl.lemmatize()
        #_string = " ".join(_lemmas)
        # return self.analyzer.analyze(_string)

    #@cached_property
    # def polarity(self):
        #"""Return the polarity score as a float within the range [-1.0, 1.0]

        #:rtype: float
        #"""
        # return self.sentiment[0]

    #@cached_property
    # def subjectivity(self):
        #'''Return the subjectivity score as a float within the range [0.0, 1.0]
        # where 0.0 is very objective and 1.0 is very subjective.

        #:rtype: float
        #'''
        # return self.sentiment[1]

    @property
    def dict(self) -> Any:
        """The dict representation of this sentence."""
        return {
            'raw': self.raw,
            'start_index': self.start_index,
            'end_index': self.end_index,
            'stripped': self.stripped,
            'noun_phrases': self.noun_phrases,
            'polarity': self.polarity,
            'subjectivity': self.subjectivity,
        }


class TextBlobDE(BaseBlob):

    '''``TextBlob`` class initialised with German default models:

    :param str text: A string.
    :param tokenizer: (optional) A tokenizer instance. If ``None``, defaults to
        :class:`NLTKPunktTokenizer() <textblob_de.tokenizers.NLTKPunktTokenizer>`.
    :param np_extractor: (optional) An NPExtractor instance. If ``None``,
        defaults to :class:`PatternParserNPExtractor()
        <textblob_de.np_extractors.PatternParserNPExtractor>`.
    :param pos_tagger: (optional) A Tagger instance. If ``None``, defaults to
        :class:`PatternTagger <textblob_de.taggers.PatternTagger>`.
    :param analyzer: (optional) A sentiment analyzer. If ``None``, defaults to
        :class:`PatternAnalyzer <textblob_de.sentiments.PatternAnalyzer>`.
    :param classifier: (optional) A classifier.

    '''
    @cached_property
    def sentences(self) -> list[Sentence]:
        """Return list of :class:`Sentence <Sentence>` objects."""
        return self._create_sentence_objects()

    @cached_property
    def words(self) -> "WordList":
        """Return a list of word tokens. This excludes punctuation characters.
        If you want to include punctuation characters, access the ``tokens``
        property.

        :returns: A :class:`WordList <WordList>` of word tokens.

        """
        return WordList(
            word_tokenize(self.raw, self.tokenizer, include_punc=False))

    @property
    def raw_sentences(self) -> list[str]:
        """List of strings, the raw sentences in the blob."""
        return [sentence.raw for sentence in self.sentences]

    @cached_property
    def sentiment(self) -> Any:
        """Return a tuple of form (polarity, subjectivity ) where polarity
        is a float within the range [-1.0, 1.0] and subjectivity is a float
        within the range [0.0, 1.0] where 0.0 is very objective and 1.0 is
        very subjective.

        :rtype: named tuple of the form ``Sentiment(polarity=0.0, subjectivity=0.0)``
        """
        #: Enhancement Issue #2
        #: adapted from 'textblob.en.sentiments.py'
        #: Return type declaration
        _RETURN_TYPE = namedtuple(  # type: ignore[name-match]
            'Sentiment', ['polarity', 'subjectivity'])
        _polarity = 0.0
        _subjectivity = 0.0
        for s in self.sentences:
            _polarity += s.polarity
            _subjectivity += s.subjectivity
        try:
            polarity = _polarity / len(self.sentences)
        except ZeroDivisionError:
            polarity = 0.0
        try:
            subjectivity = _subjectivity / len(self.sentences)
        except ZeroDivisionError:
            subjectivity = 0.0
        return _RETURN_TYPE(polarity, subjectivity)

    @cached_property
    def sentiment_assessments(self) -> Any:
        """Return a tuple of form (polarity, subjectivity, assessments ) where
        polarity is a float within the range [-1.0, 1.0], subjectivity is a
        float within the range [0.0, 1.0] where 0.0 is very objective and 1.0
        is very subjective, and assessments is a list of polarity and
        subjectivity scores for the assessed tokens.
        
        :rtype: namedtuple of the form ``Sentiment(polarity, subjectivity, assessments)``
        """
        raise NotImplementedError

    @cached_property
    def polarity(self) -> float:
        """Return the polarity score as a float within the range [-1.0, 1.0]

        :rtype: float
        """
        polarity: float = self.sentiment[0]
        return polarity

    @cached_property
    def subjectivity(self) -> float:
        '''Return the subjectivity score as a float within the range [0.0, 1.0]
        where 0.0 is very objective and 1.0 is very subjective.

        :rtype: float
        '''
        subjectivity: float = self.sentiment[1]
        return subjectivity

    @property
    def serialized(self) -> list[dict[str, Any]]:
        """Returns a list of each sentence's dict representation."""
        return [sentence.dict for sentence in self.sentences]

    def to_json(self, *args: Any, **kwargs: Any) -> str:
        """Return a json representation (str) of this blob. Takes the same
        arguments as json.dumps.

        .. versionadded:: 0.5.1 (``textblob``)

        """
        return json.dumps(self.serialized, *args, **kwargs)

    @property
    def json(self) -> str:
        """The json representation of this blob.

        .. versionchanged:: 0.5.1
            Made ``json`` a property instead of a method to restore backwards
            compatibility that was broken after version 0.4.0.

        """
        return self.to_json()

    def _create_sentence_objects(self) -> list[Sentence]:
        """Returns a list of Sentence objects from the raw text."""
        sentence_objects = []
        sentences = sent_tokenize(self.raw, tokenizer=self.tokenizer)
        char_index = 0  # Keeps track of character index within the blob
        for sent in sentences:
            # Compute the start and end indices of the sentence
            # within the blob. This only works if the sentence splitter
            # does not perform any character replacements or changes to
            # white space.
            # Working: NLTKPunktTokenizer
            # Not working: PatternTokenizer
            start_index: int | None
            end_index: int | None
            try:
                start_index = self.raw.index(sent, char_index)
                char_index += len(sent)
                end_index = start_index + len(sent)
            except ValueError:
                start_index = None
                end_index = None
            # Sentences share the same models as their parent blob
            s = Sentence(
                sent,
                start_index=start_index,
                end_index=end_index,
                tokenizer=self.tokenizer,
                np_extractor=self.np_extractor,
                pos_tagger=self.pos_tagger,
                analyzer=self.analyzer,
                parser=self.parser,
                classifier=self.classifier)
            sentence_objects.append(s)
        return sentence_objects


class BlobberDE:

    """A factory for TextBlobs that all share the same tagger, tokenizer,
    parser, classifier, and np_extractor.

    Usage:

        >>> from textblob_de import BlobberDE
        >>> from textblob_de.taggers import PatternTagger
        >>> from textblob.tokenizers import PatternTokenizer
        >>> tb = Blobber(pos_tagger=PatternTagger(), tokenizer=PatternTokenizer())
        >>> blob1 = tb("Das ist ein Blob.")
        >>> blob2 = tb("Dieser Blob benutzt die selben Tagger und Tokenizer.")
        >>> blob1.pos_tagger is blob2.pos_tagger
        True

    :param str text: A string.
    :param tokenizer: (optional) A tokenizer instance. If ``None``, defaults to
        :class:`NLTKPunktTokenizer() <textblob_de.tokenizers.NLTKPunktTokenizer>`.
    :param np_extractor: (optional) An NPExtractor instance. If ``None``,
        defaults to :class:`PatternParserNPExtractor()
        <textblob_de.np_extractors.PatternParserNPExtractor>`.
    :param pos_tagger: (optional) A Tagger instance. If ``None``, defaults to
        :class:`PatternTagger <textblob_de.taggers.PatternTagger>`.
    :param analyzer: (optional) A sentiment analyzer. If ``None``, defaults to
        :class:`PatternAnalyzer <textblob_de.sentiments.PatternAnalyzer>`.
    :param classifier: (optional) A classifier.

    .. versionadded:: 0.4.0 (``textblob``)

    """

    def __init__(
        self,
        tokenizer: Any = None,
        pos_tagger: Any = None,
        np_extractor: Any = None,
        analyzer: Any = None,
        parser: Any = None,
        classifier: Any = None,
    ) -> None:

        self.tokenizer = tokenizer if tokenizer is not None else NLTKPunktTokenizer()
        self.pos_tagger = pos_tagger if pos_tagger is not None \
            else PatternTagger(tokenizer=self.tokenizer)
        self.np_extractor = np_extractor if np_extractor is not None \
            else PatternParserNPExtractor(tokenizer=self.tokenizer)
        self.analyzer = analyzer if analyzer is not None \
            else PatternAnalyzer(tokenizer=self.tokenizer)
        self.parser = parser if parser is not None \
            else PatternParser(tokenizer=self.tokenizer)
        self.classifier = classifier

        _initialize_models(
            self,
            self.tokenizer,
            self.pos_tagger,
            self.np_extractor,
            self.analyzer,
            self.parser,
            self.classifier)

    def __call__(self, text: str) -> TextBlobDE:
        """Return a new TextBlob object with this Blobber's ``np_extractor``,
        ``pos_tagger``, ``tokenizer``, ``analyzer``, and ``classifier``.

        :returns: A new :class:`TextBlob <TextBlob>`.

        """
        return TextBlobDE(
            text,
            tokenizer=self.tokenizer,
            pos_tagger=self.pos_tagger,
            np_extractor=self.np_extractor,
            analyzer=self.analyzer,
            parser=self.parser,
            classifier=self.classifier)

    def __repr__(self) -> str:
        classifier_name = self.classifier.__class__.__name__ + \
            "()" if self.classifier else "None"
        return (
            f"Blobber(tokenizer={self.tokenizer.__class__.__name__}(), "
            f"pos_tagger={self.pos_tagger.__class__.__name__}(), "
            f"np_extractor={self.np_extractor.__class__.__name__}(), "
            f"analyzer={self.analyzer.__class__.__name__}(), "
            f"parser={self.parser.__class__.__name__}(), classifier={classifier_name})")

    __str__ = __repr__
