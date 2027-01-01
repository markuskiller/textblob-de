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
   entry counts. The spelling decides which base forms are tried: a word that
   the tagger lexicon knows as a noun and that is written as a noun is looked
   up as a noun (``Wunder`` is not ``wund``, ``Weine`` is not ``weinen``), and
   a word in lower case is looked up as a noun only if it is no other German
   word (``kriege`` is a form of ``kriegen``, not ``Krieg``).

An entry with polarity 0 counts as an unknown word. A negation (``nicht``,
``kein``, ``ohne`` ...) reverses the value of a word among the three tokens
after it, unless a comma, a full stop or a bracket stands between them.

Before the look-up, character references are resolved (``&lt;3`` is ``<3``),
soft hyphens (U+00AD) are removed and the text is brought into the composed
form of Unicode (NFC).

What the module does not do:

* It knows no irony, no comparison (``besser als nichts``) and no word outside
  the lexicon.
* A negation after the word is not seen (``Ich mag das nicht.``), and a double
  negation is not resolved (``nicht ohne Erfolg``).
* The base form is found without a tag. ``bitte`` (the particle) is
  ``bitten``, ``heissen`` (the verb) is found as ``heiss``, and the singular
  is a guess: ``Note`` is found as ``Not``. In a text without capital letters
  ``wunder`` is the adjective ``wund``.
* ``<3`` is a heart, also in ``Kinder <3 Jahre``.
* The subjectivity is 0.0 for every word of the lexicon that has a polarity;
  only emoticons and emoji have the value 1.0.
"""

import html
import re
import threading
import unicodedata
import xml.etree.ElementTree as ET
from collections.abc import Iterator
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
# listed. Left out are, among others: a face that can be glad or embarrassed,
# the face that cries loudly (also used for laughing), the faces of fright
# (also used for surprise), folded hands, crossed fingers, a handshake, fire
# and the stars (one star of five is no praise).
_EMOJI_POSITIVE = (
    "😀😃😄😁😆😊🙂☺😉😇😌"  # smiling faces
    "😍🥰😘😗😙😚🤩🥳🤗😋😎"  # love, joy, delight
    "😂🤣😹😸😺😻😽"  # laughing, cats
    "😛😜😝🤪"  # tongue out: a joke
    "👍👏🙌👌💪✌🤟"  # hands
    "❤♥♡🧡💛💚💙💜💕💖💗💓💞💘💝💟"  # hearts
    "🎉🎊✨🏆🥇💯🌞"  # celebration
)
_EMOJI_NEGATIVE = (
    "😞😔😟😕🙁☹😣😖😫😩"  # sad, tired of it
    "😢😥😓😿"  # tears
    "😠😡🤬😾👿"  # anger
    "😰😨😧😦"  # fear
    "😒🙄😑"  # displeasure
    "🤢🤮🤒🤕"  # sick
    "💔👎💩🖕"  # signs
)
#: The value of each emoji that has one: 1.0 or -1.0. An emoji that is joined
#: to another one (a sequence with U+200D) has no value.
EMOJI: dict[str, float] = {
    **dict.fromkeys(_EMOJI_POSITIVE, 1.0),
    **dict.fromkeys(_EMOJI_NEGATIVE, -1.0),
}

# Emoticons, written for this project. The mouth decides: ":-)" and "=D" are
# positive, ":'(" and ":/" negative. What stands around an emoticon decides
# whether it is one, because the same signs occur in plain text:
#
# - ":)" and ":(" may follow a word ("ok:)"). ":(" is none where a bracket
#   opens ("Titel:(Untertitel)", "Telefon:(+41 ...)"), and ":)" is none where
#   it closes one ("(Fortsetzung folgt:)", see _tokens).
# - ":D", ":P", ":/" and ":\" do not follow a capital letter or a digit
#   ("A:D", "D:\", "C:/Temp"), ":*" does not follow a word ("*Hinweis:*").
# - "=" as eyes needs white space before it ("x=(1, 2)"), the mouths "]", "["
#   "}", "{" and "|" need white space on both sides ("a[1:]", "|:---|"), and so
#   do the faces written from right to left: "(:" and "(;".
# - Forms that occur in plain text are left out: "):" in "(2014): ...", "8)",
#   "D:" in "Gruppe D: ...", "*.*", "T.T".
_NOSE = r"(?:'-?|[-^o])?"
_NOT_AFTER_CAPITAL = r"(?<![A-ZÄÖÜ\d])"
_BRACKET_OPENS = r"""(?![\w/\\(\[{"'„“«»+\-<$€])"""
_EMOTICON_POSITIVE = "|".join(
    (
        rf"[:;]{_NOSE}\)+(?![\w/)])",
        rf"{_NOT_AFTER_CAPITAL}[:;]{_NOSE}(?:D+|[pP])(?![\w/])",
        rf"(?<![\w*])[:;]{_NOSE}\*+(?!\w)",
        rf"(?<!\S)={_NOSE}(?:\)+|D+|[pP])(?![\w/)])",
        rf"(?<!\S)[:;=]{_NOSE}(?:\]+|\}}+)(?!\S)",
        r"(?<!\S)\(-?[:;](?!\S)",
        r"\^[_.-]?\^",
        r"<3+(?![\w%]|[.,]\d|\s%)",
        r"(?<!\w)[xX][dD]+(?!\w)",
        r"(?<![\w(*\\/])\*[_-]\*(?![\w)*])",
        r"(?<!\w)\\o/(?!\w)",
    )
)
_EMOTICON_NEGATIVE = "|".join(
    (
        rf"[:;]{_NOSE}\(+{_BRACKET_OPENS}",
        rf"{_NOT_AFTER_CAPITAL}[:;]{_NOSE}[/\\](?![\w/\\])",
        rf"(?<!\S)={_NOSE}(?:\(+{_BRACKET_OPENS}|[/\\](?![\w/\\]))",
        rf"(?<!\S)[:;=]{_NOSE}(?:\[+|\{{+|\|)(?!\S)",
        r"</3",
        r"(?<![\w-])-(?:_+|\.)-(?![\w-])",
        r"""(?<![\w"'/])>[_.]<(?![\w/!])""",
        r"(?<!\w)T_T(?!\w)",
        r"(?<!\w);_;(?!\w)",
    )
)
_TOKEN = re.compile(
    rf"""
      (?P<address>
          (?i:https?://|www\.)[^\s<>"]*[^\s<>".,;:!?'’“”»)\]}}]  # web address, without
                                                                # the signs after it
        | [\w.+-]+@[\w-]+(?:\.[\w-]+)+                          # e-mail address
      )
    | (?P<reference>&\#?\w+;)                 # character reference without a meaning
    | (?P<mention>@\w+)                       # user name
    | (?P<positive>(?=[:;=(^<xX*\\])(?:{_EMOTICON_POSITIVE}))  # the look-ahead saves
    | (?P<negative>(?=[:;=<>T-])(?:{_EMOTICON_NEGATIVE}))     # time: the first sign
    | (?P<word>[^\W\d_]+)                     # letters
    | (?P<number>\d+(?:[.,]\d+)*)
    | (?P<sequence>\S\uFE0F?(?:\u200D\S\uFE0F?)+)  # emoji joined to one sign
    | (?P<other>\S)[\uFE0F\U0001F3FB-\U0001F3FF]?  # punctuation, emoji, any other
                                              # sign; not the selector or the skin
                                              # colour after an emoji
    """,
    re.VERBOSE,
)
# ":)" directly after a word or a sign closes a bracket that is open.
_CLOSES_BRACKET = frozenset({":)", ";)"})
# A character reference that is resolved before the text is read.
_REFERENCE = re.compile(r"&(?:#\d+|#[xX][0-9a-fA-F]+|[a-zA-Z]\w*);")
# A longer word is not looked up: no word of the lexicon has 40 letters.
_LONGEST_WORD = 64
# A noun of the tagger lexicon is read as an adjective with an ending only if
# the adjective has this many letters: "Arbeitslose" is "arbeitslos", but
# "Wunder" is not "wund", "Mauer" not "mau" and "Wüste" not "wüst". Of the 82
# nouns of the tagger lexicon that get a value in this way, 40 have an
# adjective of seven letters or more, and 38 of these are that adjective.
_LONGEST_UNRELATED_ADJECTIVE = 6

# After these tokens a capital letter does not mark a noun.
_SENTENCE_END = frozenset(".!?…")
# Tokens between the end of a sentence and the first word of the next one.
# Emoticons, emoji and user names are skipped as well.
_BEFORE_FIRST_WORD = frozenset("\"'„“”»«‚‘’()[]-–—")
# A sentence also starts where a quotation follows a colon.
_OPENING_QUOTES = frozenset("\"'„“»«‚‘")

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


def _prepare(text: str) -> str:
    """The text as it is read: character references resolved, no soft hyphen,
    composed letters."""
    if "&" in text:
        text = _REFERENCE.sub(lambda match: html.unescape(match.group()), text)
    if not text.isascii():
        text = text.replace("\u00ad", "")  # a soft hyphen is not part of a word
        if not unicodedata.is_normalized("NFC", text):
            text = unicodedata.normalize("NFC", text)
    return text


def _tokens(text: str) -> Iterator[tuple[str, str]]:
    """The tokens of a prepared text, each with its kind (a group of ``_TOKEN``)."""
    open_brackets = 0
    for match in _TOKEN.finditer(text):
        kind = match.lastgroup or "other"
        token: str = match[kind]
        if kind == "other":
            if token == "(":
                open_brackets += 1
            elif token == ")" and open_brackets:
                open_brackets -= 1
        elif (
            kind == "positive"
            and open_brackets
            and token in _CLOSES_BRACKET
            and not text[match.start() - 1].isspace()
        ):
            # "(Fortsetzung folgt:)": a colon and the end of the bracket.
            open_brackets -= 1
            yield token[0], "other"
            yield ")", "other"
            continue
        yield token, kind


def tokenize(text: str) -> list[str]:
    """Return the tokens of a text: words, numbers, emoticons and single signs.

    >>> tokenize("Super-Sache, oder? :-) https://example.org.")
    ['Super', '-', 'Sache', ',', 'oder', '?', ':-)', 'https://example.org', '.']
    """
    return [token for token, _ in _tokens(_prepare(text))]


class _Lexicon:
    """The entries of ``de-sentiment.xml`` and the rules for German nouns."""

    def __init__(self, path: Path) -> None:
        from textblob_de.packages import pattern_de

        self.pattern = pattern_de
        entries: dict[str, dict[str | None, list[tuple[float, float]]]] = {}
        for word in ET.parse(path).getroot().iter("word"):
            form = word.attrib.get("form")
            if form is None:
                continue
            entries.setdefault(form, {}).setdefault(word.attrib.get("pos"), []).append(
                (
                    float(word.attrib.get("polarity", 0.0)),
                    float(word.attrib.get("subjectivity", 0.0)),
                )
            )
        # form -> (polarity, subjectivity). As in the pattern code: the mean of
        # the entries of one part of speech, then the mean of the parts of
        # speech. The bundled file has one entry for each form.
        self.values: dict[str, tuple[float, float]] = {}
        for form, by_pos in entries.items():
            means = [
                (
                    sum(polarity for polarity, _ in rows) / len(rows),
                    sum(subjectivity for _, subjectivity in rows) / len(rows),
                )
                for rows in by_pos.values()
            ]
            self.values[form] = (
                sum(polarity for polarity, _ in means) / len(means),
                sum(subjectivity for _, subjectivity in means) / len(means),
            )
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
        without its ending, the singular of a noun. The spelling and the
        tagger lexicon decide which of them are tried:

        * A word written as a noun (a capital letter inside a sentence) that
          the tagger lexicon knows as a noun is looked up as a noun: by its
          singular, also without the ``-n`` of the dative and the ``-es`` of
          the genitive. It is read as an adjective only if the adjective is a
          long word (``Arbeitslose``, not ``Wunder``), and never as a verb
          (``Weine`` is not ``weinen``). A name has no base form.
        * Any other word with a capital letter inside a sentence is looked up
          as a noun first, then as a verb and as an adjective.
        * A word in lower case, in capitals only or at the start of a
          sentence is looked up as a verb and as an adjective first. It is
          looked up as a noun only if it has a capital letter or is no other
          German word: ``kriege`` is a form of ``kriegen`` and not ``Krieg``,
          ``kopfschmerzen`` is ``Kopfschmerz``.
        """
        lower = word.lower()
        noun = lower.capitalize()
        verbs = self.pattern.inflect.verbs
        tag = self.pattern.lexicon.get(noun) or ""
        known_noun = tag.startswith("N")
        other_word = lower in self.pattern.lexicon or lower in verbs.inflections
        capital = word[:1].isupper() and not (len(word) > 1 and word.isupper())
        as_noun = capital and (not initial or (known_noun and not other_word))
        if tag == "NE" and (as_noun or not other_word):
            return []
        nouns = [self.pattern.singularize(noun)]
        if noun.endswith("n"):
            nouns.append(self.pattern.singularize(noun[:-1]))
        if noun.endswith("es"):
            nouns.append(noun[:-2])
        lemma = verbs.lemma(lower, parse=False) or ""
        adjective = self.pattern.predicative(lower)
        if as_noun and known_noun:
            if len(adjective) > _LONGEST_UNRELATED_ADJECTIVE:
                nouns.append(adjective)
            return nouns
        if as_noun:
            return [*nouns, lemma, adjective]
        if word[:1].isupper() or not other_word:
            # Not the word itself as a noun: key() has decided against it.
            return [lemma, adjective, *(base for base in nouns if base.lower() != lower)]
        return [lemma, adjective]

    @lru_cache(maxsize=65536)  # noqa: B019 (one instance, kept for the process)
    def look_up(self, word: str, initial: bool, lemmatize: bool) -> tuple[float, float]:
        """(polarity, subjectivity) of a word; (0.0, 0.0) if it has no entry."""
        word = word.replace("ß", "ss").replace("ẞ", "SS")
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
    previous = ""
    negator, reach = "", 0  # the last negation and how many tokens it still reaches
    for token, kind in _tokens(_prepare(text)):
        mood = kind == "positive" or kind == "negative" or (kind == "other" and token in EMOJI)
        if kind == "positive" or kind == "negative":
            found.append(([token], 1.0 if kind == "positive" else -1.0, 1.0, MOOD))
        elif mood:
            found.append(([token], EMOJI[token], 1.0, MOOD))
        elif kind == "word" and len(token) <= _LONGEST_WORD:
            polarity, subjectivity = lexicon.look_up(token, initial, lemmatize)
            if polarity and reach:
                found.append(([negator, token], -polarity, subjectivity, None))
            elif polarity:
                found.append(([token], polarity, subjectivity, None))
        if negation and kind == "word" and token.lower() in NEGATIONS:
            negator, reach = token, _NEGATION_REACH
        elif reach:
            reach = 0 if token in _CLAUSE_END else reach - 1
        if token in _SENTENCE_END or (previous == ":" and token in _OPENING_QUOTES):
            initial = True
        elif not (mood or kind == "mention" or kind == "sequence" or token in _BEFORE_FIRST_WORD):
            initial = False
        previous = token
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
