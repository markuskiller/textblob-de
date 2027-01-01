"""Consistency checks of the German word lists that are written in the code.

The bundled pattern code has its abbreviations, emoticons, gender endings,
plural and singular rules and verb prefixes as Python literals,
``textblob_de/sentiments.py`` has the negations, and
``textblob_de/lexicon_sentiment.py`` has its own negations and a table of
emoji. A mistake of form in such a list does not raise an error: the entry just
never applies (`` S.`` with a space, a rule behind another rule that catches
the same words).

Whether a rule is a good rule is not checked: the plural and gender rules are
learned endings with many exceptions.
"""

import unicodedata
from collections import Counter
from collections.abc import Iterable, Sequence

from common import Findings, damaged_umlaut

FILE = "lists in code (abbreviations, emoticons, inflection rules, negations)"


def twice(items: Iterable[str]) -> list[str]:
    return sorted(item for item, n in Counter(items).items() if n > 1)


def never_applies(endings: Sequence[str]) -> list[str]:
    """Endings that an earlier ending of the list catches: the first match is used."""
    return [
        f"{ending} (after {earlier})"
        for index, ending in enumerate(endings)
        for earlier in endings[:index]
        if ending.endswith(earlier)
    ][:50]


def check() -> list[str]:
    from textblob_de import lexicon_sentiment
    from textblob_de.ext._pattern import text as pattern
    from textblob_de.ext._pattern.text import de
    from textblob_de.ext._pattern.text.de import inflect
    from textblob_de.sentiments import sentiment

    findings = Findings()
    abbreviations = sorted(de.ABBREVIATIONS)
    findings.add(
        "abbreviation with a space at its start or end, or without its full stop",
        [repr(a) for a in abbreviations if a != a.strip() or not a.endswith(".")],
    )
    findings.add(
        "emoticon in two classes",
        twice(emoticon for members in pattern.EMOTICONS.values() for emoticon in members),
    )
    plural = [ending for ending, _ in inflect.plural_inflections]
    singular = [ending for ending, _ in inflect.singular_inflections]
    findings.add("plural rule that never applies", never_applies(plural))
    findings.add("singular rule that never applies", never_applies(singular))
    genders = {
        "m": inflect.gender_masculine,
        "f": inflect.gender_feminine,
        "n": inflect.gender_neuter,
    }
    findings.add(
        "gender ending listed twice",
        twice(ending for endings in genders.values() for ending in endings)
        + twice(e for endings in inflect.gender_majority_vote.values() for e in endings),
    )
    findings.add(
        "gender ending that never applies (gender() does not return its gender)",
        [
            f"{ending} ({gender})"
            for gender, endings in genders.items()
            for ending in endings
            if (inflect.gender("x" + ending) or "?")[:1] != gender
        ],
    )
    findings.add(
        "verb prefix listed twice",
        twice(inflect.prefix_inseparable) + twice(inflect.prefix_separable),
    )
    findings.add(
        "negation listed twice or not in lower case",
        twice(sentiment.negations) + [n for n in sentiment.negations if n != n.lower()],
    )
    emoji = lexicon_sentiment._EMOJI_POSITIVE + lexicon_sentiment._EMOJI_NEGATIVE
    findings.add("emoji listed twice or in two classes", twice(emoji))
    findings.add(
        "entry of the emoji table that is not one sign (a letter, a modifier, a variation selector)",
        [
            f"U+{ord(sign):04X}"
            for sign in emoji
            if unicodedata.category(sign) != "So" or sign.isascii()
        ],
    )
    findings.add(
        "negation of the lexicon analyzer that is not a word in lower case",
        sorted(n for n in lexicon_sentiment.NEGATIONS if n != n.lower() or not n.isalpha()),
    )
    words = [
        *abbreviations,
        *(part for rule in inflect.plural_inflections for part in rule),
        *(part for rule in inflect.singular_inflections for part in rule),
        *(ending for endings in genders.values() for ending in endings),
        *inflect.prefixes,
        *sentiment.negations,
        *lexicon_sentiment.NEGATIONS,
    ]
    findings.add(
        "entry in which ue, ae or oe was wrongly made an umlaut",
        sorted({word for word in words if damaged_umlaut(word)}),
    )
    return findings.messages
