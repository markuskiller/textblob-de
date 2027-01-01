# Code adapted from the main `TextBlob`_ library.
#
# :repo: `https://github.com/sloria/TextBlob`_
# :source: textblob/tokenizers.py
# :version: 2013-12-27 (fbdcaf2709)
#
# :modified: 2014-10-02 <m.killer@langui.ch>
#
"""Various tokenizer implementations."""

import string
from collections.abc import Iterable, Iterator
from itertools import chain
from typing import Any

import nltk
from textblob.base import BaseTokenizer
from textblob.utils import strip_punc

from textblob_de._sentences import (
    SOFT_HYPHEN,
    SentenceSplitter,
    protect_ordinals,
    restore_ordinals,
)
from textblob_de.packages import pattern_de, pattern_text

find_sentences = pattern_text.find_tokens
replacements = pattern_text.replacements
PUNCTUATION = string.punctuation
ABBREVIATIONS_DE = pattern_de.ABBREVIATIONS


class NLTKPunktTokenizer(BaseTokenizer):
    """The default tokenizer of ``textblob-de``.

    Sentences are found by the code of NLTK's Punkt tokenizer, used *without*
    a trained model: a list of German abbreviations and a set of rules for
    quotation marks, ordinal numbers, dates and ellipses take its place. No
    NLTK data has to be downloaded. Words are split by NLTK's Treebank
    tokenizer.

    Abbreviations of your own texts can be added::

        >>> from textblob_de import TextBlobDE
        >>> from textblob_de.tokenizers import NLTKPunktTokenizer
        >>> tokenizer = NLTKPunktTokenizer(abbreviations=["Abschn.", "lfd."])
        >>> blob = TextBlobDE("Siehe Abschn. Drei der lfd. Ausgabe.", tokenizer=tokenizer)
        >>> len(blob.sentences)
        1

    :param abbreviations: (optional) abbreviations in addition to the bundled
        list (``textblob_de/data/de-abbreviations.txt``). Upper or lower case,
        with or without the final full stop: ``"Abschn."``, ``"i.d.R."``.
    :param newlines: (optional) what a single line break means.
        ``"space"`` (default): nothing, it counts as a space; only a blank
        line ends a sentence.
        ``"break"``: every line break ends a sentence (one sentence or
        heading per line).
        ``"auto"``: a line break ends a sentence if the line has no final
        punctuation, does not end in a comma or a hyphen and is clearly
        shorter than a full line. For headings and lists in running text;
        not suitable for narrow columns.

    **Limits:**

    * a sentence without final punctuation (a heading, for example) is only
      found at a blank line, or with ``newlines="break"`` or ``"auto"``
    * after an abbreviation of the list, a new sentence is only found if it
      starts with an article, pronoun, preposition, conjunction or adverb
      (``... Brot usw. Dann geht er.``), not if it starts with a noun or a
      name (``... Brot usw. Peter wartet.`` stays one sentence)

    .. versionchanged:: 0.5.0
        Rule-only sentence splitting; the NLTK resource ``punkt_tab`` is no
        longer used. New parameters ``abbreviations`` and ``newlines``.

    """

    def __init__(
        self, abbreviations: Iterable[str] | str | None = None, newlines: str = "space"
    ) -> None:
        self.tokens: list[Any] = []
        self.sent_tok = SentenceSplitter(abbreviations=abbreviations, newlines=newlines)
        self.word_tok = nltk.tokenize.TreebankWordTokenizer()

    def tokenize(self, text: str, include_punc: bool = True, nested: bool = False) -> list[Any]:
        """Return a list of word tokens.

        :param text: string of text.
        :param include_punc: (optional) whether to include punctuation as separate
            tokens. Default to True.
        :param nested: (optional) whether to return tokens as nested lists of
            sentences. Default to False.

        """
        self.tokens = [
            w for w in (self.word_tokenize(s, include_punc) for s in self.sent_tokenize(text))
        ]
        if nested:
            return self.tokens
        else:
            return list(chain.from_iterable(self.tokens))

    def sent_tokenize(self, text: str, **kwargs: Any) -> list[str]:
        """Return the sentences of the text as a list of strings.

        Every sentence is a part of the text, unchanged.

        :param realign_boundaries: (optional) closing quotation marks and
            brackets after the end of a sentence belong to that sentence.
            Default: True.

        """
        return self.sent_tok.tokenize(
            text, realign_boundaries=kwargs.get("realign_boundaries", True)
        )

    def word_tokenize(self, text: str, include_punc: bool = True) -> list[str]:
        """The Treebank tokenizer uses regular expressions to tokenize text as
        in Penn Treebank.

        It assumes that the text has already been segmented into sentences,
        e.g. using ``self.sent_tokenize()``.

        This tokenizer performs the following steps:

        - split standard contractions, e.g. ``don't`` -> ``do n't`` and ``they'll`` -> ``they 'll``
        - treat most punctuation characters as separate tokens
        - split off commas and single quotes, when followed by whitespace
        - separate periods that appear at the end of line

        Source: NLTK's docstring of ``TreebankWordTokenizer`` (accessed: 02/10/2014)

        """
        #: Soft hyphens are not part of a word (Issue #15)
        text = text.replace(SOFT_HYPHEN, "")
        #: Do not process empty strings (Issue #3)
        if text.strip() == "":
            return []
        _tokens = self.word_tok.tokenize(text)
        #: Handle strings consisting of a single punctuation mark seperately (Issue #4)
        if len(_tokens) == 1:
            if _tokens[0] in PUNCTUATION:
                if include_punc:
                    return _tokens
                else:
                    return []
        if include_punc:
            return _tokens
        else:
            # Return each word token
            # Strips punctuation unless the word comes from a contraction
            # e.g. "gibt's" => ["gibt", "'s"] in "Heute gibt's viel zu tun!"
            # e.g. "hat's" => ["hat", "'s"]
            # e.g. "home." => ['home']
            words = [
                word if word.startswith("'") else strip_punc(word, all=False)
                for word in _tokens
                if strip_punc(word, all=False)
            ]
            return list(words)


class PatternTokenizer(BaseTokenizer):
    """Tokenizer included in ``pattern.de`` package.

    **PROs:**

    * handling of emoticons
    * flexible implementations of abbreviations
    * can be adapted very easily

    **CONs:**

    * indices of Sentence() objects cannot be computed

    Numbers with a full stop are treated by the same rules as in
    :class:`NLTKPunktTokenizer`: an ordinal inside a sentence (``der 3. Mai``,
    ``im 2. Stock``, ``am 3. und 4. Mai``) does not end it, a number at the
    end of a sentence (``Er ist 3. Sie ist 4.``) does.

    .. versionchanged:: 0.5.0
        Ordinals are recognised by rule. In 0.4.4 the numbers ``0.`` to
        ``31.`` never ended a sentence.

    """

    def __init__(self) -> None:
        self.tokens: list[Any] = []

    def tokenize(self, text: str, include_punc: bool = True, nested: bool = False) -> list[Any]:
        """Return a list of word tokens.

        :param text: string of text.
        :param include_punc: (optional) whether to include punctuation as separate
            tokens. Default to True.

        """
        self.tokens = [
            w for w in (self.word_tokenize(s, include_punc) for s in self.sent_tokenize(text))
        ]
        if nested:
            return self.tokens
        else:
            return list(chain.from_iterable(self.tokens))

    def sent_tokenize(self, text: str, **kwargs: Any) -> list[str]:
        """Returns a list of sentences.

        Each sentence is a space-separated string of tokens (words).
        Handles common cases of abbreviations (e.g., etc., ...).
        Punctuation marks are split from other words. Periods (or ?!) mark the end of a sentence.
        Headings without an ending period are inferred by line breaks.

        """

        protected, mark = protect_ordinals(text.replace(SOFT_HYPHEN, ""))
        sentences = find_sentences(
            protected,
            punctuation=kwargs.get("punctuation", PUNCTUATION),
            abbreviations=kwargs.get("abbreviations", ABBREVIATIONS_DE),
            replace=kwargs.get("replace", replacements),
            linebreak=r"\n{2,}",
        )
        return restore_ordinals(sentences, mark)

    def word_tokenize(self, sentences: str, include_punc: bool = True) -> list[str]:
        #: Soft hyphens are not part of a word (Issue #15)
        sentences = sentences.replace(SOFT_HYPHEN, "")
        #: Do not process empty strings (Issue #3)
        if sentences.strip() == "":
            return []
        _tokens = sentences.split(" ")
        #: Handle strings consisting of a single punctuation mark seperately (Issue #4)
        if len(_tokens) == 1:
            if _tokens[0] in PUNCTUATION:
                if include_punc:
                    return _tokens
                else:
                    return []
        if include_punc:
            last_word = _tokens[-1]
            # Make sure that you do not separate '.' tokens into ['', '.']
            # (Issue #5)
            if last_word.endswith(".") and len(last_word) > 1:
                _tokens = _tokens[:-1] + [last_word[:-1], "."]
            return _tokens
        else:
            # Return each word token
            # Strips punctuation unless the word comes from a contraction
            # e.g. "gibt's" => ["gibt", "'s"] in "Heute gibt's viel zu tun!"
            # e.g. "hat's" => ["hat", "'s"]
            # e.g. "home." => ['home']
            words = [
                word if word.startswith("'") else strip_punc(word, all=False)
                for word in _tokens
                if strip_punc(word, all=False)
            ]
            return list(words)


class WordTokenizer(BaseTokenizer):
    """Generic word tokenization class, using tokenizer specified in
    TextBlobDE() instance.

    You can also submit the tokenizer as keyword argument:
    ``WordTokenizer(tokenizer=NLTKPunktTokenizer())``

    Enables WordTokenizer().itokenize generator that would be lost otherwise.

    Default: NLTKPunktTokenizer().word_tokenize(text, include_punc=True)

    Aim: Not to break core API of the main `TextBlob`_ library.

    :param tokenizer: (optional) A tokenizer instance. If ``None``, defaults to
        :class:`NLTKPunktTokenizer() <textblob_de.tokenizers.NLTKPunktTokenizer>`.

    .. _TextBlob: http://textblob.readthedocs.org/

    """

    def __init__(self, tokenizer: Any = None, *args: Any, **kwargs: Any) -> None:
        # make sure that tokenizer is not referring to this class
        self.tokenizer = (
            tokenizer
            if tokenizer is not None and not isinstance(tokenizer, WordTokenizer)
            else NLTKPunktTokenizer()
        )

    def tokenize(self, text: str, include_punc: bool = True, **kwargs: Any) -> list[str]:
        """Return a list of word tokens.

        :param text: string of text.
        :param include_punc: (optional) whether to include punctuation as separate
            tokens. Default to True.

        """
        return self.tokenizer.word_tokenize(text, include_punc, **kwargs)

    def word_tokenize(self, text: str, include_punc: bool = True) -> list[str]:
        """Compatibility method to tokenizers included in ``textblob-de``"""
        return self.tokenize(text, include_punc)


class SentenceTokenizer(BaseTokenizer):
    """Generic sentence tokenization class, using tokenizer specified in
    TextBlobDE() instance.

    Enables SentenceTokenizer().itokenize generator that would be lost otherwise.

    Aim: Not to break core API of the main `TextBlob`_ library.

    :param tokenizer: (optional) A tokenizer instance. If ``None``, defaults to
        :class:`NLTKPunktTokenizer() <textblob_de.tokenizers.NLTKPunktTokenizer>`.

    .. _TextBlob: http://textblob.readthedocs.org/

    """

    def __init__(self, tokenizer: Any = None, *args: Any, **kwargs: Any) -> None:
        # make sure that tokenizer is not referring to this class
        self.tokenizer = (
            tokenizer
            if tokenizer is not None and not isinstance(tokenizer, SentenceTokenizer)
            else NLTKPunktTokenizer()
        )

    def tokenize(self, text: str, **kwargs: Any) -> list[str]:
        """Return a list of sentences.

        :param text: string of text.

        """
        return self.tokenizer.sent_tokenize(text, **kwargs)

    def sent_tokenize(self, text: str, **kwargs: Any) -> list[str]:
        """Compatibility method to tokenizers included in ``textblob-de``"""
        return self.tokenize(text, **kwargs)


def sent_tokenize(text: str, tokenizer: Any = None) -> Iterator[str]:
    """Convenience function for tokenizing sentences (not iterable).

    If tokenizer is not specified, the default tokenizer NLTKPunktTokenizer()
    is used (same behaviour as in the main `TextBlob`_ library).

    This function returns the sentences as a generator object.

    .. _TextBlob: http://textblob.readthedocs.org/

    """
    _tokenizer = tokenizer if tokenizer is not None else NLTKPunktTokenizer()
    return SentenceTokenizer(tokenizer=_tokenizer).itokenize(text)


def word_tokenize(
    text: str, tokenizer: Any = None, include_punc: bool = True, *args: Any, **kwargs: Any
) -> Iterator[str]:
    """Convenience function for tokenizing text into words.

    NOTE: NLTK's word tokenizer expects sentences as input, so the text will be
    tokenized to sentences before being tokenized to words.

    This function returns an itertools chain object (generator).

    """
    _tokenizer = tokenizer if tokenizer is not None else NLTKPunktTokenizer()
    words = chain.from_iterable(
        WordTokenizer(tokenizer=_tokenizer).itokenize(sentence, include_punc, *args, **kwargs)
        for sentence in sent_tokenize(text, tokenizer=_tokenizer)
    )
    return words
