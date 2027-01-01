"""Rule-only sentence splitting for German.

The code of NLTK's Punkt sentence tokenizer runs here with *empty* parameters:
no trained model is loaded and no NLTK data is needed. What a model would
contribute is replaced by

* a list of abbreviations (``data/de-abbreviations.txt``), which can be
  extended at run time, and
* the rules R1 to R8 below, for quotation marks, ordinal numbers, dates,
  page numbers, ellipses and words that start a sentence.

The language settings (which characters can end a sentence, which closing
quotation marks belong to the sentence before them) are fixed in this module,
so the result does not depend on the installed NLTK version.

This module is internal. The public interface is
:class:`textblob_de.tokenizers.NLTKPunktTokenizer`.
"""

import re
import threading
from collections.abc import Iterable, Iterator
from functools import lru_cache
from pathlib import Path
from typing import Any

ABBREVIATIONS_FILE = Path(__file__).resolve().parent / "data" / "de-abbreviations.txt"

#: The soft hyphen marks a place where a word may be broken at the end of a
#: line. It is invisible and not part of the word: the tokenizers remove it
#: from words, and the sentence splitter does not see it.
SOFT_HYPHEN = "\u00ad"

#: Values of the parameter ``newlines``.
NEWLINES = ("space", "auto", "break")

# Quotation marks. German texts use »...« or „...“, Swiss texts «...»; the
# guillemets are therefore openers and closers.
_CLOSING = '«»“”"’'
_OPENING = '»«„"‚'
_LOWER = "a-zäöüß"
_UPPER = "A-ZÄÖÜ"

_MONTHS = (
    "Januar|Jänner|Februar|März|April|Mai|Juni|Juli|August|September|Oktober|November|"
    "Dezember|Jan|Feb|Mrz|Apr|Jun|Jul|Aug|Sept?|Okt|Nov|Dez"
)
# Words after which a number with a full stop is an ordinal: determiners
# ("die 8. Klasse", "ein 2. Versuch", "die 1000. Ausgabe") and, unless the
# number looks like a year, prepositions and "und" ("im 3. Stock", "am 4. und
# 5. Tag", but "seit 1990." ends a sentence).
_DETERMINERS = (
    "der|die|das|den|dem|des|jede[rnms]?|diese[rnms]?|(?:[mds]?ein|ihr|unser|euer)(?:e[rnms]?)?"
)
_PREPOSITIONS = "am|im|zum|zur|vom|beim|ins|bis|ab|seit|und"
_NOT_A_YEAR = r"(?!(?:1\d|20)\d\d\.)"
_BEFORE_ORDINAL = (
    rf"(?:^|[\s(»«„])(?:(?:{_DETERMINERS})\s\d+|(?:{_PREPOSITIONS})\s{_NOT_A_YEAR}\d+)\."
)

# R8: words that start a sentence when they are capitalised after an
# abbreviation or an ellipsis ("... Brot usw. Dann ging er."): articles,
# pronouns, prepositions, conjunctions and frequent adverbs. In the middle of
# a sentence these words are written in lower case. Not in the list: the
# pronouns of address, which are capitalised inside a sentence, too ("Bitte
# senden Sie ggf. Ihre Unterlagen"; "Du" and "Dein" in letters).
SENTENCE_STARTERS = frozenset(
    # articles
    "der die das den dem des ein eine einem einen einer eines "
    "kein keine keinem keinen keiner keines "
    # pronouns
    "ich er es wir man dies diese diesem diesen dieser dieses "
    "jene jenem jenen jener jenes jede jedem jeden jeder jedes alle viele einige manche "
    "mein meine meinem meinen meiner meines unser unsere unserem unseren unserer unseres "
    # prepositions
    "in im an am auf aus bei beim mit nach von vom vor zu zum zur für um über unter "
    "seit bis durch gegen ohne "
    # conjunctions and adverbs
    "und aber doch oder denn wenn als da dann so auch nun noch wie was wer wo "
    "damit dabei dazu nur nicht ob dass heute jetzt hier dort danach deshalb trotzdem "
    "außerdem jedoch allerdings dafür daher darum später zuerst zudem weil während "
    "obwohl nachdem bevor sobald falls warum wann".split()
)
# After an ordinal number ("im 3.") the pronouns of address start a sentence, too.
_NOT_AFTER_ORDINAL = "|".join(
    sorted(
        word.capitalize()
        for word in SENTENCE_STARTERS
        | frozenset(
            "du dir dich dein deine deinem deinen deiner deines sie ihr ihm ihn ihnen "
            "ihre ihrem ihren ihrer ihres mir mich uns euch euer eure eurem euren eurer".split()
        )
    )
)

# R1: the next segment starts with a closing quotation mark that is followed
# by a comma or a lower-case word: the quotation is part of a longer sentence.
_R1_NEXT = re.compile(rf"[{_CLOSING}]\s*,|[«“”\"’]\s*[{_LOWER}]|»\s+[{_LOWER}]")
# R2: the next segment starts with a lower-case letter and the previous one
# ends in ! ? or an ellipsis, with or without a closing quotation mark.
_R2_NEXT = re.compile(rf"[{_LOWER}]")
_R2_PREVIOUS = re.compile(rf"(?:[!?…]|\.\.\.)[{_CLOSING}]?$")
# R3: the previous segment ends in determiner or preposition plus ordinal
# ("die 8.", "im 1.", "mein 2.") and the next one starts with a capitalised
# word or an acronym ("die 3. UN-Resolution") that can follow an ordinal, i.e.
# not with an article, pronoun or preposition. (Without this restriction R3
# missed more boundaries on held-out text than it repaired.)
_R3_PREVIOUS = re.compile(rf"{_BEFORE_ORDINAL}$", re.IGNORECASE)
_R3_NEXT = re.compile(rf"(?!(?:{_NOT_AFTER_ORDINAL})\b)[{_UPPER}][{_LOWER}{_UPPER}]")
# R4: a segment that is nothing but a closing quotation mark.
# R5: split after an ellipsis (with or without closing quotation mark) when
# white space and a capital letter or an opening quotation mark follow.
_R5 = re.compile(rf"(?:\.\.\.|…)[{_CLOSING}]?(\s+)(?=[{_OPENING}]?[{_UPPER}])")
# R6: no split between a day number and the name of a month ("5. Juli").
_R6_PREVIOUS = re.compile(r"(?:^|[\s(])\d{1,2}\.$")
_R6_NEXT = re.compile(rf"(?:{_MONTHS})\b")
# R7: no split between "S." (Seite) and a number.
_R7_PREVIOUS = re.compile(r"(?:^|[\s(])S\.$")
_R7_NEXT = re.compile(r"\d")

# How much of a segment the rules look at.
_TAIL = 24
_HEAD = 16

# Final punctuation of a line (parameter newlines="auto"). A line that ends
# in a colon or a semicolon counts as a line without final punctuation.
_LINE_END = ".!?…" + _CLOSING + ")"


def normalize_abbreviations(entries: Iterable[str] | str | None) -> frozenset[str]:
    """Return abbreviations in the form the splitter compares with.

    Lower case, without white space and without the final full stop; inner
    full stops are kept: ``"i.d.R."`` becomes ``"i.d.r"``. The parts of an
    entry that is written with spaces are added as well, because they are
    separate words in a text: ``"Dipl. Ing."`` gives ``dipl.ing``, ``dipl``
    and ``ing``.
    """
    if entries is None:
        return frozenset()
    if isinstance(entries, str):
        entries = [entries]
    found = set()
    for entry in entries:
        if not isinstance(entry, str):
            raise TypeError(f"an abbreviation must be a string, not {type(entry).__name__}")
        parts = entry.split()
        for part in ["".join(parts)] + (parts if len(parts) > 1 else []):
            part = part.lower().rstrip(".")
            if part:
                found.add(part)
    return frozenset(found)


# One thread at a time reads the file and builds a Punkt tokenizer: lru_cache
# alone lets two threads that start together do the work twice.
_LOCK = threading.RLock()
_bundled_abbreviations: frozenset[str] | None = None


def bundled_abbreviations() -> frozenset[str]:
    """The abbreviations of ``data/de-abbreviations.txt``, read once per process."""
    global _bundled_abbreviations
    if _bundled_abbreviations is None:
        with _LOCK:
            if _bundled_abbreviations is None:
                lines = ABBREVIATIONS_FILE.read_text(encoding="utf-8").splitlines()
                _bundled_abbreviations = normalize_abbreviations(
                    line for line in lines if line.strip() and not line.startswith("#")
                )
    return _bundled_abbreviations


@lru_cache(maxsize=16)
def _punkt(abbreviations: frozenset[str]) -> Any:
    """NLTK's Punkt tokenizer with empty parameters and the given abbreviations."""
    from nltk.tokenize.punkt import PunktLanguageVars, PunktParameters, PunktSentenceTokenizer

    class GermanLanguageVars(PunktLanguageVars):
        # Fixed here: NLTK 3.10 and earlier releases differ in these values.
        sent_end_chars = (".", "?", "!")
        # Closing quotation marks and brackets after the end of a sentence
        # belong to that sentence.
        re_boundary_realignment = re.compile(
            r'["\')\]}\u2018\u2019\u201c\u201d\xab\xbb]+?(?:\s+|(?=--)|$)', re.MULTILINE
        )
        # A full stop directly before one of these can end a sentence.
        _re_non_word_chars = r"(?:[)\";}\]\*:@\'\({\[\u2018\u2019\u201c\u201d\xab\xbb!?])"

    parameters = PunktParameters()
    parameters.abbrev_types.update(abbreviations)
    parameters.sent_starters.update(SENTENCE_STARTERS)  # R8
    return PunktSentenceTokenizer(parameters, lang_vars=GermanLanguageVars())


def _belongs_to_previous(
    text: str, previous: tuple[int, int], segment: tuple[int, int], realign: bool = True
) -> bool:
    """Rules R1 to R4, R6 and R7: is the segment the rest of the previous sentence?

    ``realign`` is the caller's ``realign_boundaries``: without it, a closing
    quotation mark on its own stays a segment of its own (R4 is off).
    """
    start, end = segment
    if _R1_NEXT.match(text, start, end):
        return True
    cut = max(previous[0], previous[1] - _TAIL)
    tail = text[cut : previous[1]]
    if cut > previous[0]:
        # The tail starts inside the segment, perhaps inside a word: "^" in
        # the rules must not match there.
        tail = "x" + tail
    if _R2_NEXT.match(text, start, end) and _R2_PREVIOUS.search(tail):
        return True
    if tail.endswith("."):
        if _R3_NEXT.match(text, start, end) and _R3_PREVIOUS.search(tail):
            return True
        if _R6_PREVIOUS.search(tail) and _R6_NEXT.match(text, start, min(end, start + _HEAD)):
            return True
        if _R7_NEXT.match(text, start, end) and _R7_PREVIOUS.search(tail):
            return True
    return realign and end - start <= 3 and text[start:end].strip() in tuple(_CLOSING)


def _repair(
    text: str, spans: Iterable[tuple[int, int]], realign: bool = True
) -> Iterator[tuple[int, int]]:
    merged: list[tuple[int, int]] = []
    for span in spans:
        if merged and _belongs_to_previous(text, merged[-1], span, realign):
            merged[-1] = (merged[-1][0], span[1])
        else:
            merged.append(span)
    for start, end in merged:
        for match in _R5.finditer(text, start, end):
            yield start, match.start(1)
            start = match.end(1)
        yield start, end


# Unix, Windows and old Macintosh line ends.
_LINE_BREAK = re.compile(r"\r\n|\n|\r")


def _paragraphs(text: str, newlines: str) -> Iterator[tuple[int, int]]:
    """Spans of the parts of the text that are split independently of each other."""
    if "\n" not in text and "\r" not in text:
        yield 0, len(text)
        return
    lines = []  # (start, end) of every line, without its line break
    position = 0
    for line_break in _LINE_BREAK.finditer(text):
        lines.append((position, line_break.start()))
        position = line_break.end()
    lines.append((position, len(text)))
    limit = 0.0
    if newlines == "auto":
        lengths = sorted(len(text[a:b].strip()) for a, b in lines if text[a:b].strip())
        # 70% of the length of a full line (90th percentile of the line lengths)
        limit = 0.7 * lengths[min(len(lengths) - 1, int(0.9 * len(lengths)))] if lengths else 0.0
    first = None
    for number, (start, end) in enumerate(lines):
        line = text[start:end].strip()
        if not line:
            continue
        if first is None:
            first = start
        following = text[slice(*lines[number + 1])].strip() if number + 1 < len(lines) else ""
        if not following or newlines == "break":
            boundary = True
        elif newlines == "auto":
            boundary = (
                line[-1] not in _LINE_END and not line.endswith((",", "-")) and len(line) < limit
            )
        else:
            boundary = False
        if boundary:
            yield first, end
            first = None


class SentenceSplitter:
    """Splits German text into sentences, without a trained model.

    :param abbreviations: abbreviations in addition to the bundled list, in
        any spelling (``"Abschn."``, ``"i.d.R."``).
    :param newlines: what a single line break means. ``"space"``: nothing, it
        is white space; only a blank line ends a sentence. ``"break"``: every
        line break ends a sentence. ``"auto"``: a line break ends a sentence
        if the line has no final punctuation, does not end in a comma or a
        hyphen and is clearly shorter than a full line.
    """

    def __init__(
        self, abbreviations: Iterable[str] | str | None = None, newlines: str = "space"
    ) -> None:
        if newlines not in NEWLINES:
            raise ValueError(f"newlines must be one of {NEWLINES}, not {newlines!r}")
        self.newlines = newlines
        self.abbreviations = bundled_abbreviations() | normalize_abbreviations(abbreviations)

    def span_tokenize(self, text: str, realign_boundaries: bool = True) -> list[tuple[int, int]]:
        """Return the (start, end) positions of the sentences in the text.

        Soft hyphens (U+00AD) have no influence on the result: the sentences
        are found in the text without them, and the positions are those of the
        text as it was given.
        """
        if SOFT_HYPHEN not in text:
            return self._spans(text, realign_boundaries)
        # Position in the text of every character that is not a soft hyphen.
        positions = [index for index, character in enumerate(text) if character != SOFT_HYPHEN]
        spans = self._spans(text.replace(SOFT_HYPHEN, ""), realign_boundaries)
        return [(positions[start], positions[end - 1] + 1) for start, end in spans]

    def _spans(self, text: str, realign_boundaries: bool) -> list[tuple[int, int]]:
        with _LOCK:
            punkt = _punkt(self.abbreviations)
        spans: list[tuple[int, int]] = []
        for start, end in _paragraphs(text, self.newlines):
            part = text[start:end].rstrip()
            # A sentence does not start with white space.
            start += len(part) - len(part.lstrip())
            part = part.lstrip()
            if not part:
                continue
            found = punkt.span_tokenize(part, realign_boundaries=realign_boundaries)
            shifted = ((a + start, b + start) for a, b in found if b > a)
            spans.extend(_repair(text, shifted, realign_boundaries))
        return spans

    def tokenize(self, text: str, realign_boundaries: bool = True) -> list[str]:
        """Return the sentences of the text. Each one is a part of the text, unchanged
        (with its soft hyphens, if it has any)."""
        return [text[a:b] for a, b in self.span_tokenize(text, realign_boundaries)]


# --- ordinal numbers in the pattern tokenizer -------------------------------

# A private-use character stands for the full stop of an ordinal number while
# pattern's tokenizer runs: the first one that the text does not contain.
_PRIVATE_USE = range(0xE000, 0xF900)
_NUMBER = re.compile(r"(?<![\w.,:/-])\d+\.(?=\s+(\S{1,16}))")
_ORDINAL_AFTER_MONTH = re.compile(rf"(?:{_MONTHS})\b")
_ORDINAL_AFTER_LOWER = re.compile(rf"[{_LOWER}]")


def _unused_character(text: str) -> str:
    """A private-use character that is not in the text ("" if there is none)."""
    used = {character for character in text if ord(character) in _PRIVATE_USE}
    return next((chr(code) for code in _PRIVATE_USE if chr(code) not in used), "")


def protect_ordinals(text: str) -> tuple[str, str]:
    """Mark the full stop of numbers that do not end a sentence.

    pattern's tokenizer splits a sentence after every number with a full
    stop. The same rules as in :class:`SentenceSplitter` decide here which
    numbers are ordinals inside a sentence: a number after a determiner or
    preposition and before a capitalised word (R3), a day before the name of
    a month (R6), and a number before a lower-case word.

    :returns: the text with the marks, and the character used as mark. It is a
        character that the text does not contain, so :func:`restore_ordinals`
        changes nothing but the marks. Pass both to that function. The mark
        is ``""`` if nothing was marked.
    """
    if "." not in text:
        return text, ""
    mark_character = _unused_character(text)
    if not mark_character:
        return text, ""

    def mark(match: re.Match[str]) -> str:
        number, following = match.group(0), match.group(1)
        short = len(number) <= 4  # up to three digits and the full stop
        keep = (
            (short and _ORDINAL_AFTER_LOWER.match(following))
            or (len(number) <= 3 and _ORDINAL_AFTER_MONTH.match(following))
            or (
                _R3_NEXT.match(following)
                and _R3_PREVIOUS.search(text, max(0, match.start() - _TAIL), match.end())
            )
        )
        return number[:-1] + mark_character if keep else number

    protected = _NUMBER.sub(mark, text)
    return protected, mark_character if protected != text else ""


def restore_ordinals(sentences: list[str], mark: str) -> list[str]:
    """Undo :func:`protect_ordinals` in the sentences that pattern's tokenizer returned."""
    if not mark:
        return sentences
    return [sentence.replace(mark, ".") for sentence in sentences]
