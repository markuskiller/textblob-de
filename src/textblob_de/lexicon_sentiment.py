"""Sentiment of a German text by looking words up in the bundled lexicon.

No sentence is parsed and no word is tagged: a text is cut into tokens, each
word is looked up in ``data/de-sentiment.xml``, emoticons and emoji are looked
up in a table of this module, and the values are added. This takes a fraction
of a millisecond per text.

The functions are plain functions. The module imports neither TextBlob nor
NLTK; :class:`textblob_de.sentiments.LexiconAnalyzer` wraps it for TextBlob.

>>> from textblob_de.lexicon_sentiment import assessments, sentiment
>>> sentiment("Das war ein schöner Abend :-)")
(1.0, 0.5)
>>> assessments("Das war ein schöner Abend :-)")
[(['schöner'], 1.0, 0.0, None), ([':-)'], 1.0, 1.0, 'mood')]
>>> assessments("Das Essen war nicht gut.")
[(['nicht', 'gut'], -1.0, 0.0, None)]

How a word is looked up:

1. As it is written, with the rules for German nouns of
   :class:`textblob_de.sentiments.Sentiment` (``Erfolg`` inside a sentence is
   the noun, ``erfolg`` in a text without capital letters is found too,
   ``sucht`` is not ``Sucht``). The lexicon is written without ``ß``, so
   ``Spaß`` is looked up as ``Spass``.
2. If the form has no entry and ``lemmatize`` is true: by its base form. The
   base form comes from the functions of the bundled ``pattern`` code that
   need no tag: the verb table (``enttäuschte`` → ``enttäuschen``), the
   adjective without its ending (``grossartigen`` → ``grossartig``) and the
   singular of a noun (``Erfolge`` → ``Erfolg``). The first base form with an
   entry counts. A word in lower case is looked up as a noun only if it is no
   other German word: ``kriege`` is a form of ``kriegen``, not ``Krieg``.

An entry with polarity 0 counts as an unknown word. A negation (``nicht``,
``kein``, ``ohne`` ...) reverses the value of a word among the three tokens
after it, unless a comma, a full stop or a bracket stands between them.

What the module does not do: it knows no irony, no comparison (``besser als
nichts``) and no word outside the lexicon, and it does not tell ``bitte`` (the
particle) from ``bitten``. The subjectivity is 0.0 for every word of the
lexicon that has a polarity; only emoticons and emoji have the value 1.0.
"""

import re
import threading
import xml.etree.ElementTree as ET
from functools import lru_cache
from pathlib import Path

LEXICON_FILE = Path(__file__).resolve().parent / "data" / "de-sentiment.xml"

#: A sum of values inside ``-THRESHOLD .. +THRESHOLD`` is reported as 0.0
#: (neutral). The values of the lexicon are -1.0, -0.7, 0.7 and 1.0: with the
#: threshold 0.7 one weak word alone does not make a text positive or negative.
#: The value was chosen on the training part of SB10k, on no other text.
THRESHOLD = 0.7

#: Label of an assessment that comes from an emoticon or an emoji.
MOOD = "mood"

Assessment = tuple[list[str], float, float, str | None]

# Emoji, written for this project. Only signs with one plain reading are
# listed: a face that can be glad or embarrassed, folded hands, fire and the
# like are left out.
_EMOJI_POSITIVE = (
    "😀😃😄😁😆😊🙂☺😉😇😌"  # smiling faces
    "😍🥰😘😗😙😚🤩🥳🤗😋😎"  # love, joy, delight
    "😂🤣😹😸😺😻😽"  # laughing, cats
    "😛😜😝🤪"  # tongue out: a joke
    "👍👏🙌👌💪✌🤞🤝🤟"  # hands
    "❤♥♡🧡💛💚💙💜🤍💕💖💗💓💞💘💝💟"  # hearts
    "🎉🎊✨🌟⭐🏆🥇💯🌞"  # celebration
)
_EMOJI_NEGATIVE = (
    "😞😔😟😕🙁☹😣😖😫😩"  # sad, tired of it
    "😢😭😥😓😿"  # tears
    "😤😠😡🤬😾👿"  # anger
    "😰😨😱😧😦🙀"  # fear
    "😒🙄😑"  # displeasure
    "🤢🤮🤒🤕"  # sick
    "💔👎💩🖕"  # signs
)
EMOJI: dict[str, float] = {
    **dict.fromkeys(_EMOJI_POSITIVE, 1.0),
    **dict.fromkeys(_EMOJI_NEGATIVE, -1.0),
}

# Emoticons, written for this project. The mouth decides: ":-)" and "=D" are
# positive, ":'(" and ":/" negative. An emoticon is not followed by a letter or
# a digit ("Titel:(Untertitel)", "C:/Temp" and "2:3" are no emoticons), and
# forms that occur in plain text are left out ("):" in "(2014): ...", "8)").
_EYES = r"[:;=]"
_NOSE = r"(?:'-?|[-^o])?"
_EMOTICON_POSITIVE = (
    rf"{_EYES}{_NOSE}(?:\)+|\]+|\}}+|D+|[pP]|\*)(?![\w/])"
    r"|\^[_.]?\^"
    r"|<3+(?![\w%]|[.,]\d)"
    r"|(?<!\w)[xX]D+(?!\w)"
    r"|\*[_.-]\*"
    r"|\\o/"
)
_EMOTICON_NEGATIVE = (
    rf"{_EYES}{_NOSE}(?:\(+|\[+|\{{+|/|\\|\|)(?![\w/\\])"
    r"|</3"
    r"|(?<!\w)-[_.]-(?!\w)"
    r"|>[_.]<"
    r"|(?<!\w)T[_.]T(?!\w)"
    r"|;[_.];"
)
_TOKEN = re.compile(
    rf"""
      (?P<address>(?:https?://|www\.)\S+)     # web address
    | (?P<reference>&\#?\w+;)                 # character reference left in a text
    | (?P<mention>@\w+)                       # user name
    | (?P<positive>{_EMOTICON_POSITIVE})
    | (?P<negative>{_EMOTICON_NEGATIVE})
    | (?P<word>[^\W\d_]+)                     # letters
    | (?P<number>\d+(?:[.,]\d+)*)
    | (?P<other>\S)                           # punctuation, emoji, any other sign
    """,
    re.VERBOSE,
)

# After these tokens a capital letter does not mark a noun.
_SENTENCE_END = frozenset(".!?…")
# Tokens between the end of a sentence and the first word of the next one.
_BEFORE_FIRST_WORD = frozenset("\"'„“”»«‚‘’(-–—")

#: Words that reverse the value of the word after them.
NEGATIONS = frozenset(
    {
        "nicht",
        "nie",
        "niemals",
        "kein",
        "keine",
        "keinen",
        "keinem",
        "keiner",
        "keines",
        "nichts",
        "ohne",
        "weder",
    }
)
# A negation reaches this many tokens, and not beyond one of the signs below.
_NEGATION_REACH = 3
_CLAUSE_END = frozenset(".,;:!?…()")


def tokenize(text: str) -> list[str]:
    """Return the tokens of a text: words, numbers, emoticons and single signs.

    >>> tokenize("Super-Sache, oder? :-) https://example.org")
    ['Super', '-', 'Sache', ',', 'oder', '?', ':-)', 'https://example.org']
    """
    return [match.group() for match in _TOKEN.finditer(text)]


class _Lexicon:
    """The entries of ``de-sentiment.xml`` and the rules for German nouns."""

    def __init__(self, path: Path) -> None:
        from textblob_de.packages import pattern_de

        self.pattern = pattern_de
        entries: dict[str, list[tuple[float, float]]] = {}
        for word in ET.parse(path).getroot().iter("word"):
            entries.setdefault(word.attrib["form"], []).append(
                (
                    float(word.attrib.get("polarity", 0.0)),
                    float(word.attrib.get("subjectivity", 0.0)),
                )
            )
        # form -> (polarity, subjectivity); the mean if a form has an entry for
        # more than one part of speech.
        self.values: dict[str, tuple[float, float]] = {
            form: (
                sum(polarity for polarity, _ in rows) / len(rows),
                sum(subjectivity for _, subjectivity in rows) / len(rows),
            )
            for form, rows in entries.items()
        }
        # Lower-case spelling of each noun -> the noun, and the nouns whose
        # lower-case spelling is another word (see sentiments.Sentiment).
        other_words = pattern_de.lexicon
        verb_forms = pattern_de.inflect.verbs.inflections
        self.nouns: dict[str, str] = {}
        self.not_in_lower_case: set[str] = set()
        for form in self.values:
            lower = form.lower()
            if form != lower and "_" not in form:
                self.nouns.setdefault(lower, form)
                if lower in other_words or lower in verb_forms:
                    self.not_in_lower_case.add(lower)

    def key(self, word: str, initial: bool = False) -> str:
        """The entry for a word as it is written (``Sentiment.key``)."""
        lower = word.lower()
        written_as_noun = word[:1].isupper() and not initial
        if written_as_noun and word in self.values:
            return word
        if lower in self.values:
            return lower
        noun = self.nouns.get(lower)
        if noun is not None and (written_as_noun or lower not in self.not_in_lower_case):
            return noun
        return lower

    def base_forms(self, word: str, initial: bool) -> list[str]:
        """Entries under which a word without an entry may be found, best first.

        The functions of the bundled pattern code that need no tag give the
        candidates: the infinitive of a form of the verb table, the adjective
        without its ending, the singular of a noun. A word that is written as
        a noun is looked up as a noun first. A word in lower case is looked up
        as a noun only if it is no other German word: ``kriege`` is a form of
        ``kriegen`` and not ``Krieg``, ``kopfschmerzen`` is ``Kopfschmerz``.
        """
        lower = word.lower()
        verbs = self.pattern.inflect.verbs
        adjective = self.pattern.predicative(lower)
        nouns = [self.pattern.singularize(lower.capitalize()), adjective.capitalize()]
        other = [verbs.lemma(lower, parse=False) or "", adjective]
        if word[:1].isupper() and not initial:
            return [*nouns, *other]
        if word[:1].isupper() or not (lower in self.pattern.lexicon or lower in verbs.inflections):
            # Not the word itself as a noun: key() has decided against it.
            return [*other, *(noun for noun in nouns if noun.lower() != lower)]
        return other

    @lru_cache(maxsize=65536)  # noqa: B019 (one instance, kept for the process)
    def look_up(self, word: str, initial: bool, lemmatize: bool) -> tuple[float, float]:
        """(polarity, subjectivity) of a word; (0.0, 0.0) if it has no entry."""
        word = word.replace("ß", "ss")
        value = self.values.get(self.key(word, initial))
        if value is None and lemmatize:
            for base in self.base_forms(word, initial):
                value = self.values.get(base)
                if value is not None:
                    break
        return value if value is not None else (0.0, 0.0)


_loaded: _Lexicon | None = None
_loading = threading.Lock()


def _lexicon() -> _Lexicon:
    """The lexicon, read on first use and once, also when threads start together."""
    global _loaded
    if _loaded is None:
        with _loading:
            if _loaded is None:
                _loaded = _Lexicon(LEXICON_FILE)
    return _loaded


def assessments(text: str, lemmatize: bool = True, negation: bool = True) -> list[Assessment]:
    """Return a ``(words, polarity, subjectivity, label)`` tuple for every
    word, emoticon and emoji of the text that has a value.

    ``words`` holds the token as it is written in the text, after the negation
    that reversed its value, if there is one. ``label`` is ``"mood"`` for an
    emoticon or emoji and ``None`` for a word.

    :param lemmatize: Look a word without an entry up by its base form.
    :param negation: A negation reverses the value of the word after it.
    """
    lexicon = _lexicon()
    found: list[Assessment] = []
    initial = True
    negator, reach = "", 0  # the last negation and how many tokens it still reaches
    for match in _TOKEN.finditer(text):
        token, kind = match.group(), match.lastgroup
        if kind == "positive" or kind == "negative":
            found.append(([token], 1.0 if kind == "positive" else -1.0, 1.0, MOOD))
        elif kind == "other" and token in EMOJI:
            found.append(([token], EMOJI[token], 1.0, MOOD))
        elif kind == "word":
            polarity, subjectivity = lexicon.look_up(token, initial, lemmatize)
            if polarity and reach:
                found.append(([negator, token], -polarity, subjectivity, None))
            elif polarity:
                found.append(([token], polarity, subjectivity, None))
        if negation and kind == "word" and token.lower() in NEGATIONS:
            negator, reach = token, _NEGATION_REACH
        elif reach:
            reach = 0 if token in _CLAUSE_END else reach - 1
        if token in _SENTENCE_END:
            initial = True
        elif not (token in _BEFORE_FIRST_WORD or kind == "mention"):
            initial = False
    return found


def sentiment(
    text: str, lemmatize: bool = True, negation: bool = True, threshold: float = THRESHOLD
) -> tuple[float, float]:
    """Return ``(polarity, subjectivity)`` of a text.

    The polarity is the sum of the values of :func:`assessments`, limited to
    -1.0 .. 1.0, and 0.0 if the sum lies inside ``-threshold .. +threshold``.
    The subjectivity is the mean of the subjectivity values.

    :param lemmatize: Look a word without an entry up by its base form.
    :param negation: A negation reverses the value of the word after it.
    :param threshold: See :data:`THRESHOLD`. With 0.0 every text with a sum
        other than 0 is positive or negative.
    """
    return summarize(assessments(text, lemmatize=lemmatize, negation=negation), threshold)


def summarize(found: list[Assessment], threshold: float = THRESHOLD) -> tuple[float, float]:
    """Return ``(polarity, subjectivity)`` for a list of assessments."""
    if not found:
        return (0.0, 0.0)
    # Rounded: the sum of 0.7, -0.7 and 0.7 is 0.7, not 0.7000000000000001.
    total = round(sum(polarity for _, polarity, _, _ in found), 6)
    polarity = 0.0 if abs(total) <= threshold else max(-1.0, min(total, 1.0))
    subjectivity = sum(subjectivity for _, _, subjectivity, _ in found) / len(found)
    return (polarity, subjectivity)
