"""Consistency checks of the tagger lexicon ``de-lexicon.txt``.

A line is ``form TAG`` or ``form TAG TAG ...``; the tagger uses the first tag.
The checks find mistakes of form and contradictions with the code and with
the verb table. Whether a tag fits a word cannot be checked by a script: the
changes made for 0.5.0 are listed in the pull request that made them.
"""

from collections import Counter
from pathlib import Path

from common import Findings, package_directory

FILE = "ext/_pattern/text/de/de-lexicon.txt"
VERBS = "ext/_pattern/text/de/de-verbs.txt"
COMMENT = ";;;"

# Tags of the lexicon that the tag map of the code (``stts``) does not have.
# TRUNC is an STTS tag without a Penn Treebank counterpart ("Ein- und Ausgang"),
# "-" is the tag of the hyphen.
TAGS_WITHOUT_MAPPING = {"TRUNC", "-"}
NOUN_TAGS = {"NN", "NNS", "NE"}

# Nouns and names in lower case that are written like this, and a few tokens of
# the corpus the lexicon was made from (never looked up as words of a sentence,
# harmless).
LOWER_CASE_NOUNS_ACCEPTED = {
    "a-Moll", "a-Schwa", "c.", "clausus", "iMac", "iPad", "iPhone", "iPod", "km", "t",
    "uni", "uniagenda", "unipressedienstes", "unitip", "unizürich", "upd", "vdf-Reihe",
    "www-Servers", "produkte", "rixig", "seiten",
}  # fmt: skip

# The present participle is an adjective in STTS and is not listed as a verb form.
PRESENT_PARTICIPLE = 6


def tag_set() -> set[str]:
    from textblob_de.ext._pattern.text.de import stts

    return set(stts) | TAGS_WITHOUT_MAPPING


def check() -> list[str]:
    findings = Findings()
    directory = package_directory()
    data = (directory / FILE).read_bytes()

    findings.add("file does not start with its comment", [COMMENT] if data[:3] != b";;;" else [])
    findings.add("carriage return in the file", ["\\r"] if b"\r" in data else [])
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as error:
        return [f"file is not UTF-8: {error}"]
    lines = [line for line in text.split("\n") if not line.startswith(COMMENT)]

    entries: list[tuple[str, list[str]]] = []
    malformed = []
    for line in lines:
        fields = line.removesuffix(" ").split(" ")
        if len(fields) < 2 or "" in fields or "\t" in line:
            malformed.append(repr(line))
        else:
            entries.append((fields[0], fields[1:]))
    findings.add("line is not a form and its tags, separated by single spaces", malformed)

    tags = tag_set()
    findings.add(
        "tag that the code does not know",
        [f"{form} ({tag})" for form, listed in entries for tag in listed if tag not in tags],
    )
    findings.add(
        "same tag twice in one entry",
        [form for form, listed in entries if len(set(listed)) < len(listed)],
    )
    counted = Counter(form for form, _ in entries)
    findings.add("form listed twice", sorted(form for form, n in counted.items() if n > 1))
    forms = [form for form, _ in entries]
    findings.add(
        "entries are not sorted by code point",
        [b for a, b in zip(forms, forms[1:]) if b < a],
    )
    findings.add(
        "form with ß (the tagger looks every word up with ss)",
        [form for form in forms if "ß" in form],
    )
    findings.add(
        "form with a character that is not printable or was wrongly decoded",
        [
            repr(form)
            for form in forms
            if not form.isprintable() or "\ufffd" in form or "Ã" in form
        ],
    )
    lower_case_nouns = {
        form for form, listed in entries if listed[0] in NOUN_TAGS and form[:1].islower()
    }
    findings.add(
        "noun without a capital letter",
        sorted(lower_case_nouns - LOWER_CASE_NOUNS_ACCEPTED),
    )
    findings.add(
        "accepted exception that is no longer an exception",
        sorted(LOWER_CASE_NOUNS_ACCEPTED - lower_case_nouns),
    )

    first = {form: listed[0] for form, listed in entries}
    findings.add(
        "form of an auxiliary or modal verb that is missing or not tagged as a verb",
        sorted(form for form in _auxiliaries() if not first.get(form, "").startswith("V")),
    )
    known = {form.lower() for form in forms}
    findings.add(
        "form of the verb table that is not in the lexicon",
        sorted(_verb_forms(directory) - known),
    )
    return findings.messages


def _auxiliaries() -> set[str]:
    from textblob_de.ext._pattern.text.de import AUXILIARY_FORMS, MODAL_FORMS

    return set(AUXILIARY_FORMS | MODAL_FORMS)


def _verb_forms(directory: Path) -> set[str]:
    """The forms of ``de-verbs.txt`` of one word, without the present participles."""
    forms = set()
    for line in (directory / VERBS).read_text(encoding="utf-8").split("\n"):
        if not line or line.startswith(COMMENT):
            continue
        for index, form in enumerate(line.split(",")):
            form = form.replace("ß", "ss")
            if form and index != PRESENT_PARTICIPLE and " " not in form and form.islower():
                forms.add(form)
    return forms
