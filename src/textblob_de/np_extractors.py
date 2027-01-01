"""Various noun phrase extractor implementations.

# :class:`PatternParserNPExtractor() <textblob_de.np_extractors.PatternParserNPExtractor>`.

"""

import threading
from collections import defaultdict
from typing import Any

from textblob.base import BaseNPExtractor

from textblob_de.packages import pattern_de
from textblob_de.tokenizers import PatternTokenizer, sent_tokenize

pattern_parse = pattern_de.parse
Verbs = pattern_de.inflect.Verbs
verbs = pattern_de.inflect.verbs

_VERB_LEXICON: defaultdict[str, set[str]] | None = None
_VERB_LEXICON_LOCK = threading.Lock()

INSIGNIFICANT = [
    "der",
    "die",
    "das",
    "des",
    "dem",
    "ein",
    "eine",
    "einer",
    "einen",
    "einem",
    "eines",
    "welcher",
    "welche",
    "welches",
    "und",
    "oder",
    "mich",
    "dich",
    "sich",
    "uns",
    "euch",
    "ihnen",
]

START_NEW_NP = ["der", "des", "und", "oder"]


def _get_verb_lexicon() -> defaultdict[str, set[str]]:
    """Return the forms of all verbs, by the first letter of the infinitive.

    Built once per process from the rows of the verb table that the bundled
    parser has loaded (``de-verbs.txt`` is not read a second time).
    """
    global _VERB_LEXICON
    if _VERB_LEXICON is None:
        with _VERB_LEXICON_LOCK:
            if _VERB_LEXICON is None:
                verb_lexicon: defaultdict[str, set[str]] = defaultdict(set)
                for row in verbs.rows:
                    verb_lexicon[row[0][0].lower()].update(row)
                _VERB_LEXICON = verb_lexicon
    return _VERB_LEXICON


class PatternParserNPExtractor(BaseNPExtractor):
    """Extract noun phrases (NP) from PatternParser() output.

    Very naïve and resource hungry approach:

    * get parser output
    * try to correct as many obvious parser errors as you can (e.g. eliminate wrongly tagged verbs)
    * filter insignificant words

    :param tokenizer: (optional) A tokenizer instance. If ``None``, defaults to
        :class:`PatternTokenizer() <textblob_de.tokenizers.PatternTokenizer>`.

    """

    def __init__(self, tokenizer: Any = None) -> None:
        self.tokenizer = tokenizer if tokenizer is not None else PatternTokenizer()
        # The verb table that the bundled parser has loaded already: a new
        # Verbs() would read the file again for every extractor, i.e. every blob.
        # It is shared with the parser and all other extractors: to use other
        # verbs in one extractor, assign a Verbs() of your own to this attribute
        # instead of changing the table.
        self.verb_morphology = verbs

    def extract(self, text: str) -> list[str]:
        """Return a list of noun phrases (strings) for a body of text.

        :param str text: A string.

        """
        _extracted: list[str] = []
        if text.strip() == "":
            return _extracted
        parsed_sentences = self._parse_text(text)
        for s in parsed_sentences:
            tokens = s.split()
            new_np: list[str] = []
            for t in tokens:
                w, tag, phrase, role = t.split("/")
                # exclude some parser errors (e.g. VB within NP),
                # extend startswith tuple if necessary
                if "NP" in phrase and not self._is_verb(w, tag):
                    if len(new_np) > 0 and w.lower() in START_NEW_NP:
                        _extracted.append(" ".join(new_np))
                        new_np = [w]
                    else:
                        # normalize capitalisation of sentence starters, except
                        # for nouns
                        new_np.append(
                            w.lower() if tokens[0].startswith(w) and not tag.startswith("N") else w
                        )
                else:
                    if len(new_np) > 0:
                        _extracted.append(" ".join(new_np))
                    new_np = []
        return self._filter_extracted(_extracted)

    def _filter_extracted(self, extracted_list: list[str]) -> list[str]:
        """Filter insignificant words for key noun phrase extraction.

        determiners, relative pronouns, reflexive pronouns
        In general, pronouns are not useful, as you need context to know what they refer to.
        Most of the pronouns, however, are filtered out by blob.noun_phrase method's
        np length (>1) filter

        :param list extracted_list: A list of noun phrases extracted from parser output.

        """
        _filtered = []
        for np in extracted_list:
            _np = np.split()
            if _np[0] in INSIGNIFICANT:
                _np.pop(0)
            try:
                if _np[-1] in INSIGNIFICANT:
                    _np.pop(-1)
                # e.g. 'welcher die ...'
                if _np[0] in INSIGNIFICANT:
                    _np.pop(0)
            except IndexError:
                _np = []
            if len(_np) > 0:
                _filtered.append(" ".join(_np))
        return _filtered

    def _parse_text(self, text: str) -> list[str]:
        """Parse text (string) and return list of parsed sentences (strings).

        Each sentence consists of space separated token elements and the
        token format returned by the PatternParser is WORD/TAG/PHRASE/ROLE/(LEMMA)
        (separated by a forward slash '/')

        :param str text: A string.

        """
        if isinstance(self.tokenizer, PatternTokenizer):
            parsed_text = pattern_parse(text, tokenize=True, lemmata=False)
        else:
            _tokenized = []
            _sentences = sent_tokenize(text, tokenizer=self.tokenizer)
            for s in _sentences:
                _tokenized.append(" ".join(self.tokenizer.tokenize(s)))
            parsed_text = pattern_parse(_tokenized, tokenize=False, lemmata=False)
        parsed: list[str] = parsed_text.split("\n")
        return parsed

    def _is_verb(self, word_form: str, tag: str) -> bool:
        # Morphological analysis leads to too many false positives for
        # Nouns (e.g. ein schönes Haus, -->hausen<--)
        if word_form[0].isupper():
            return False
        # Morphological analysis leads to too many false positives for
        # adjectives (e.g. an einem -->steilen<-- Hang)
        if tag in ("JJ"):
            return False
        # Does not yet catch cases such as e.g. 'ausgenutzt/NN/B-NP/O'
        infinitive = self.verb_morphology.find_lemma(word_form)
        if infinitive in verbs:
            return True
        else:
            if self._is_in_verb_lexicon(word_form):
                return True
            else:
                return False

    def _is_in_verb_lexicon(self, word_form: str) -> bool:
        return word_form in _get_verb_lexicon().get(word_form[0].lower(), ())
