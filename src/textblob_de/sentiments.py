# Code adapted from ``textblob-fr`` sample extension.
#
# :repo: `https://github.com/sloria/textblob-fr`_
# :source: textblob_fr/sentiments.py
# :version: 2013-10-28 (a88e86a76a)
#
# :modified: 2014-08-04 <m.killer@langui.ch>
#
"""German sentiment analysis implementations.

Main resource for ``de-sentiment.xml``:

* `German Polarity Lexicon <http://bics.sentimental.li/index.php/downloads>`_
* See xml comment section in ``de-sentiment.xml`` for details

.. todo::

       enhance German Polarity Lexicon, using publicly available resources.

       Missing values:

       * Subjectivity
       * (Intensity)

       Possible sources:

       * `Pattern Project <http://www.clips.ua.ac.be/pages/pattern>`_

           * fr-sentiment.xml / en-sentiment.xml / nl-sentiment.xml

       * `IGGSA <https://sites.google.com/site/iggsahome/>`_

    :param tokenizer: (optional) A tokenizer instance. If ``None``, defaults to
        :class:`PatternTokenizer() <textblob_de.tokenizers.PatternTokenizer>`.

"""

from collections import namedtuple
from pathlib import Path
from typing import Any

from textblob_de import lexicon_sentiment
from textblob_de.base import CONTINUOUS, BaseSentimentAnalyzer
from textblob_de.lemmatizers import PatternParserLemmatizer
from textblob_de.packages import pattern_de, pattern_text
from textblob_de.tokenizers import PatternTokenizer

#################### PATTERN ANALYZER ####################################

# adapted from 'textblob_fr.fr.py'
#################### PATTERN SENTIMENT DETECTION #########################
_LEXICON = Path(__file__).resolve().parent / "data" / "de-sentiment.xml"

_Sentiment = pattern_text.Sentiment
EMOTICONS = pattern_text.EMOTICONS
IRONY = pattern_text.IRONY
MOOD = pattern_text.MOOD
PUNCTUATION = pattern_text.PUNCTUATION
RE_SYNSET = pattern_text.RE_SYNSET


class Sentiment(_Sentiment):  # type: ignore[misc, valid-type]
    """The lexicon of :class:`PatternAnalyzer`, with rules for German nouns.

    The bundled ``pattern`` code lower-cases a text before it looks a word up.
    German nouns are written with a capital letter, in the lexicon too, so
    that no noun was ever found (0.4.4 and earlier). Four rules differ here:

    * A word is looked up as it is written. A word with a capital letter
      inside a sentence is a noun (``ein Erfolg``); other words are looked up
      in lower case first (``erfolgreich``, and ``Schön`` at the start of a
      sentence).
    * A word in lower case is also found as a noun (``erfolg`` in a text
      without capital letters), unless its lower-case spelling is another
      German word: ``sucht`` is not ``Sucht``, ``trotz`` is not ``Trotz``,
      ``nichts`` is not ``das Nichts``. The other words are the lower-case
      words of the tagger lexicon and the forms of the verb table.
    * An entry with polarity 0 (``Auto``, ``Hund``) counts as an unknown word:
      it neither lowers the mean nor replaces the value of a word before it.
      An entry with polarity 0 and an intensity (``viel``, ``kaum``) still
      changes the value of the word that follows, and counts for nothing when
      no known word follows. It never replaces the value of the word before
      it (``gut, viel besser``).
    * An adjective before a noun keeps its own value: ``ein hässliches
      Ereignis`` is two values, not the value of the noun alone.
    """

    def load(self, path: str | None = None) -> None:
        _Sentiment.load(self, path)
        other_words = pattern_de.lexicon
        verb_forms = pattern_de.inflect.verbs.inflections
        # Lower-case spelling of each noun -> the noun, and the nouns whose
        # lower-case spelling is another word.
        self._nouns: dict[str, str] = {}
        self._not_in_lower_case: set[str] = set()
        forms: list[str] = list(dict.keys(self))
        for form in forms:
            lower = form.lower()
            if form != lower and "_" not in form:
                self._nouns.setdefault(lower, form)
                if lower in other_words or lower in verb_forms:
                    self._not_in_lower_case.add(lower)

    def key(self, word: str, initial: bool = False) -> str:
        """Return the entry for a word as it is written in a text.

        The result is the word in lower case if the lexicon has no entry.

        :param word: The word, with its capital letters.
        :param initial: The word is the first of a sentence, where a capital
            letter does not mark a noun.
        """
        self._ensure()
        lower = word.lower()
        written_as_noun = word[:1].isupper() and not initial
        if written_as_noun and dict.__contains__(self, word):
            return word
        if dict.__contains__(self, lower):
            return lower
        noun = self._nouns.get(lower)
        if noun is not None and (written_as_noun or lower not in self._not_in_lower_case):
            return noun
        return lower

    def __call__(self, s: Any, negation: bool = True, **kwargs: Any) -> Any:
        """Return a (polarity, subjectivity) tuple with the assessments.

        A string is tokenized and each word is looked up as it is written (see
        the class). Other kinds of input are handled by the bundled code.
        """
        if isinstance(s, bytes):
            s = s.decode("utf-8")
        if isinstance(s, str) and not RE_SYNSET.match(s):
            s = [
                self.key(word, initial=position == 0)
                for sentence in self.tokenizer(s)
                for position, word in enumerate(sentence.split())
            ]
        return _Sentiment.__call__(self, s, negation, **kwargs)

    def _is_noun(self, word: str) -> bool:
        return all(pos in (None, "NN") for pos in self[word])

    def _is_adjective(self, word: str) -> bool:
        return "JJ" in self[word]

    def assessments(self, words: Any = (), negation: bool = True) -> list[Any]:
        """Return a list of (words, polarity, subjectivity, label) tuples.

        The algorithm of ``pattern.text.Sentiment.assessments`` (BSD licence,
        see ``NOTICE``) with the rules described in the class.
        """
        found: list[dict[str, Any]] = []
        modifier = None  # the preceding known adverb or adjective
        negator = None  # the preceding negation
        for w, pos in words:
            if w is None:
                continue
            known = w in self and pos in self[w]
            if known:
                p, s, i = self[w][pos]
                known = p != 0 or i != 1
            if known:
                negated_before = bool(found) and found[-1]["n"] < 0
                label = self.labeler.get(w)
                if modifier is None:
                    found.append({"w": [w], "p": p, "s": s, "i": i, "n": 1, "x": label})
                elif self._is_noun(w) and self._is_adjective(modifier):
                    # "kein schöner Erfolg": the negation covers the noun too.
                    found.append(
                        {
                            "w": [w],
                            "p": p,
                            "s": s,
                            "i": i,
                            "n": -1 if negated_before else 1,
                            "x": label,
                        }
                    )
                elif p == 0 and found[-1]["p"] != 0:
                    # "gut, viel ...": an intensity word does not take the value
                    # of the word before it; it belongs to the word that follows.
                    found.append({"w": [w], "p": p, "s": s, "i": i, "n": 1, "x": label})
                else:
                    found[-1]["w"].append(w)
                    found[-1]["p"] = max(-1.0, min(p * found[-1]["i"], +1.0))
                    found[-1]["s"] = max(-1.0, min(s * found[-1]["i"], +1.0))
                    found[-1]["i"] = i
                    found[-1]["x"] = label
                if negator is not None:
                    found[-1]["w"].insert(0, negator)
                    found[-1]["i"] = 1.0 / found[-1]["i"]
                    found[-1]["n"] = -1
                modifier = None
                negator = None
                if pos and pos in self.modifiers or any(m in self[w] for m in self.modifiers):
                    modifier = w
                if negation and w in self.negations:
                    negator = w
            else:
                if negation and w in self.negations:
                    negator = w
                elif negator and len(w.strip("'")) > 1:
                    negator = None
                if (
                    negator is not None
                    and modifier is not None
                    and (pos in self.modifiers or self.modifier(modifier))
                ):
                    found[-1]["w"].append(negator)
                    found[-1]["n"] = -1
                    negator = None
                elif modifier and len(w) > 2:
                    modifier = None
                if w == "!" and found:
                    found[-1]["w"].append("!")
                    found[-1]["p"] = max(-1.0, min(found[-1]["p"] * 1.25, +1.0))
                if w == "(!)":
                    found.append({"w": [w], "p": 0.0, "s": 1.0, "i": 1.0, "n": 1, "x": IRONY})
                if not w.isalpha() and len(w) <= 5 and w not in PUNCTUATION:
                    for (_, polarity), emoticons in EMOTICONS.items():
                        if w in (emoticon.lower() for emoticon in emoticons):
                            found.append(
                                {"w": [w], "p": polarity, "s": 1.0, "i": 1.0, "n": 1, "x": MOOD}
                            )
                            break
        return [
            (a["w"], a["p"] * -0.5 if a["n"] < 0 else a["p"], a["s"], a.get("x"))
            for a in found
            # An intensity word that no known word followed ("viel").
            if not self._only_intensity(a)
        ]

    def _only_intensity(self, assessment: dict[str, Any]) -> bool:
        if assessment.get("x") is not None or assessment["p"] != 0:
            return False
        # The words of an assessment are entries, negations and "!".
        return all(
            w in self.negations or w not in self or self[w][None][0] == 0 for w in assessment["w"]
        )


sentiment = Sentiment(
    path=str(_LEXICON),
    synset=None,
    negations=("nicht", "ohne", "nie", "nein", "kein", "keiner", "keine", "nichts"),
    modifiers=("RB", "JJ"),
    modifier=lambda w: w.endswith("lich"),
    # tokenizer = _tokenizer,
    language="de",
)


def pattern_sentiment(text: str) -> Any:
    return sentiment(text)


#################### END SENTIMENT DETECTION ##################################


class PatternAnalyzer(BaseSentimentAnalyzer):
    """Sentiment analyzer that uses the same implementation as the
    pattern library. Returns results as a tuple of the form:

    ``(polarity, subjectivity)``
    """

    #: Enhancement Issue #2
    #: adapted from 'textblob.en.sentiments.py'
    kind = CONTINUOUS
    #: Return type declaration
    RETURN_TYPE = namedtuple(  # type: ignore[name-match]
        "Sentiment", ["polarity", "subjectivity"]
    )

    def __init__(
        self, tokenizer: Any = None, lemmatizer: Any = None, lemmatize: bool = True
    ) -> None:
        self.tokenizer = tokenizer if tokenizer is not None else PatternTokenizer()
        self.lemmatize = lemmatize
        if self.lemmatize:
            self.lemmatizer = (
                lemmatizer
                if lemmatizer is not None
                else PatternParserLemmatizer(tokenizer=self.tokenizer)
            )

    def analyze(self, text: str) -> Any:
        """Return the sentiment as a tuple of the form:
        ``(polarity, subjectivity)``

        :param str text: A string.

        .. todo::

            Figure out best format to be passed to the analyzer.
            There might be a better format than a string of space separated
            lemmas (e.g. with pos tags) but the parsing/tagging
            results look rather inaccurate and a wrong pos
            might prevent the lexicon lookup of an otherwise correctly
            lemmatized word form (or would it not?) - further checks needed.

        """
        if self.lemmatize:
            text = self._lemmatize(text)
        return self.RETURN_TYPE(*pattern_sentiment(text))

    def _lemmatize(self, raw: str) -> str:
        # returns a list of [(lemma1, tag1), (lemma2, tag2), ...]
        _lemmas = self.lemmatizer.lemmatize(raw)
        # pass to analyzer as a string
        return " ".join([lemma for lemma, t in _lemmas])


#################### END PATTERN ANALYZER ################################


class LexiconAnalyzer(BaseSentimentAnalyzer):
    """Sentiment analyzer that looks each word up in the lexicon and adds the
    values. No sentence is parsed: a tweet takes 0.03 to 0.1 ms, where
    :class:`PatternAnalyzer` takes 2 ms (the first call reads the data files
    and takes about 0.1 s). Emoticons, emoji and negations count.
    Returns results as a tuple of the form:

    ``(polarity, subjectivity)``

    The polarity is -1.0 .. 1.0, and 0.0 (neutral) if the sum of the values
    lies inside the threshold. The work is done by the plain functions of
    :mod:`textblob_de.lexicon_sentiment`, where the method is described.

    The analyzer is not the default of :class:`~textblob_de.blob.TextBlobDE`;
    pass it to the blob or use it on its own. A blob with more than one
    sentence returns the mean of its sentences (as with every analyzer), which
    is not the value of ``analyze()`` for the whole text: there the values of
    all sentences are added, and a negation ends only at a sign of
    punctuation::

        >>> from textblob_de import LexiconAnalyzer, TextBlobDE
        >>> LexiconAnalyzer().analyze("Das Essen war nicht gut.")
        Sentiment(polarity=-1.0, subjectivity=0.0)
        >>> TextBlobDE("Das war ein schöner Abend :-)", analyzer=LexiconAnalyzer()).sentiment
        Sentiment(polarity=1.0, subjectivity=0.5)

    :param lemmatize: Look a word that has no entry up by its base form
        (``schönes`` as ``schön``). Default: ``True``.
    :param negation: A negation (``nicht``, ``kein`` ...) reverses the value of
        the word after it. Default: ``True``.
    :param threshold: A sum of values inside ``-threshold .. +threshold`` is
        reported as 0.0. Default:
        :data:`textblob_de.lexicon_sentiment.THRESHOLD`.

    .. versionadded:: 0.5.0
    """

    kind = CONTINUOUS
    #: Return type declaration
    RETURN_TYPE = namedtuple(  # type: ignore[name-match]
        "Sentiment", ["polarity", "subjectivity"]
    )
    #: Return type of ``analyze(text, keep_assessments=True)``
    RETURN_TYPE_ASSESSMENTS = namedtuple(  # type: ignore[name-match]
        "Sentiment", ["polarity", "subjectivity", "assessments"]
    )

    def __init__(
        self,
        lemmatize: bool = True,
        negation: bool = True,
        threshold: float = lexicon_sentiment.THRESHOLD,
    ) -> None:
        self.lemmatize = lemmatize
        self.negation = negation
        self.threshold = threshold

    def analyze(self, text: str, keep_assessments: bool = False) -> Any:
        """Return the sentiment as a named tuple of the form:
        ``Sentiment(polarity, subjectivity)``

        :param str text: A string.
        :param keep_assessments: Return ``Sentiment(polarity, subjectivity,
            assessments)``, where ``assessments`` is the list of
            :meth:`assessments`.
        """
        found = self.assessments(text)
        polarity, subjectivity = lexicon_sentiment.summarize(found, self.threshold)
        if keep_assessments:
            return self.RETURN_TYPE_ASSESSMENTS(polarity, subjectivity, found)
        return self.RETURN_TYPE(polarity, subjectivity)

    def assessments(self, text: str) -> list[lexicon_sentiment.Assessment]:
        """Return a ``(words, polarity, subjectivity, label)`` tuple for every
        word, emoticon and emoji of the text that has a value.

        >>> LexiconAnalyzer().assessments("Kein Problem, alles gut :)")
        [(['Kein', 'Problem'], 1.0, 0.0, None), (['gut'], 1.0, 0.0, None), ([':)'], 1.0, 1.0, 'mood')]
        """
        return lexicon_sentiment.assessments(
            text, lemmatize=self.lemmatize, negation=self.negation
        )
