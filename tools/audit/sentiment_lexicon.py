"""Consistency checks of ``textblob_de/data/de-sentiment.xml``.

The checks find mistakes of form. Whether a polarity fits the meaning of a word
cannot be checked by a script: the entries were read for 0.5.0, and the changes
are listed in the comment at the top of the file.
"""

import re
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict

from common import Findings, package_directory

FILE = "data/de-sentiment.xml"
ATTRIBUTES = {"confidence", "form", "intensity", "polarity", "pos", "subjectivity"}
PARTS_OF_SPEECH = {"NN", "JJ", "VB", "RB"}
POLARITIES = {-1.0, -0.7, 0.0, 0.7, 1.0}
# Letters, with a hyphen inside compounds and an underscore between the words
# of an entry of several words. The lexicon uses Swiss spelling ("ss", no "ß"),
# and the lemmatiser writes the lemmas it looks up in the same way.
FORM = re.compile(r"[A-Za-zÄÖÜäöüéèêàçñ]+([-_]+[A-Za-zÄÖÜäöüéèêàçñ]+)*")

# Spellings that differ only in case and have opposite signs. Not corrected,
# because the word is not in common use and its meaning is unclear: the
# lower-case entry is used for the lower-case word, the noun for the noun.
OPPOSITE_SIGNS_ACCEPTED = {"geiern"}


def check() -> list[str]:
    findings = Findings()
    root = ET.parse(package_directory() / FILE).getroot()
    words = root.findall("word")

    findings.add(
        "root element is not <sentiment language='de'>",
        [root.tag for _ in [0] if root.tag != "sentiment" or root.get("language") != "de"],
    )
    findings.add("elements other than <word>", sorted({e.tag for e in root if e.tag != "word"}))
    findings.add(
        "entry without exactly the six attributes",
        [str(w.get("form")) for w in words if set(w.attrib) != ATTRIBUTES],
    )
    words = [w for w in words if set(w.attrib) == ATTRIBUTES]
    entries = [(w.attrib["form"], w.attrib["pos"], w.attrib) for w in words]

    findings.add(
        "part of speech is not NN, JJ, VB or RB",
        [f"{form} ({pos})" for form, pos, _ in entries if pos not in PARTS_OF_SPEECH],
    )
    findings.add(
        "form is not a word", [repr(form) for form, _, _ in entries if not FORM.fullmatch(form)]
    )
    findings.add(
        "polarity is not one of -1, -0.7, 0, 0.7, 1",
        [
            f"{form} ({a['polarity']})"
            for form, _, a in entries
            if _number(a["polarity"]) not in POLARITIES
        ],
    )
    findings.add(
        "confidence is not a number above 0 and at most 1",
        [form for form, _, a in entries if not 0 < _number(a["confidence"], 0) <= 1],
    )
    findings.add(
        "subjectivity is not between 0 and 1",
        [form for form, _, a in entries if not 0 <= _number(a["subjectivity"], -1) <= 1],
    )
    findings.add(
        "intensity is not above 0",
        [form for form, _, a in entries if not _number(a["intensity"], 0) > 0],
    )
    findings.add(
        "intensity other than 1 on an entry that is not an adverb with polarity 0",
        [
            form
            for form, pos, a in entries
            if _number(a["intensity"]) != 1 and (pos != "RB" or _number(a["polarity"]) != 0)
        ],
    )
    counted = Counter((form, pos) for form, pos, _ in entries)
    findings.add(
        "entry listed twice",
        sorted(f"{form} ({pos})" for (form, pos), n in counted.items() if n > 1),
    )
    findings.add(
        "noun without a capital letter",
        [form for form, pos, _ in entries if pos == "NN" and not form[:1].isupper()],
    )
    findings.add(
        "capital letter on an entry of one word that is not a noun",
        [
            form
            for form, pos, _ in entries
            if pos != "NN" and "_" not in form and form != form.lower()
        ],
    )
    signs = defaultdict(set)
    for form, _, attributes in entries:
        polarity = _number(attributes["polarity"])
        if polarity:
            signs[form.lower()].add(polarity > 0)
    findings.add(
        "spellings that differ only in case have opposite signs",
        sorted(
            form
            for form, found in signs.items()
            if len(found) > 1 and form not in OPPOSITE_SIGNS_ACCEPTED
        ),
    )
    findings.add(
        "accepted exception that is no longer an exception",
        sorted(form for form in OPPOSITE_SIGNS_ACCEPTED if len(signs.get(form, ())) < 2),
    )
    return findings.messages


def _number(text: str, default: float = float("nan")) -> float:
    try:
        return float(text)
    except ValueError:
        return default
