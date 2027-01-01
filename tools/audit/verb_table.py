"""Consistency checks of the verb table ``de-verbs.txt``.

A line is one verb: 24 forms separated by commas (infinitive, present, present
participle, past, past participle, imperative, subjunctive), some of them empty
and some of two words ("gehe aus"). The table is written with "ss" for "ß". The
lemma of a verb form and the verb forms of the tagger lexicon come from it, so a
damaged form is a wrong lemma and a wrong entry of the lexicon.

The checks find mistakes of form. That a form belongs to two verbs (kostet:
kosten and kosen) is not a mistake of form and is not reported.
"""

from collections import Counter

from common import Findings, damaged_umlaut, package_directory

FILE = "ext/_pattern/text/de/de-verbs.txt"
COMMENT = ";;;"
FORMS = 24


def check() -> list[str]:
    findings = Findings()
    data = (package_directory() / FILE).read_bytes()
    findings.add("file does not start with its comment", [COMMENT] if data[:3] != b";;;" else [])
    findings.add("carriage return in the file", ["\\r"] if b"\r" in data else [])
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as error:
        return [f"file is not UTF-8: {error}"]
    rows = [
        (number, line.split(","))
        for number, line in enumerate(text.split("\n"), 1)
        if not line.startswith(COMMENT)
    ]
    findings.add("file has no verbs", [] if rows else [FILE])
    findings.add(
        f"line without {FORMS} forms or without an infinitive",
        [f"line {number} ({row[0]})" for number, row in rows if len(row) != FORMS or not row[0]],
    )
    forms = sorted({form for _, row in rows for form in row if form})
    findings.add(
        "form that is not letters in lower case (and one space at most)",
        [
            repr(form)
            for form in forms
            if not form.replace(" ", "", 1).isalpha() or form != form.lower()
        ],
    )
    findings.add("form with ß (the table is written with ss)", [f for f in forms if "ß" in f])
    findings.add(
        "form in which ue, ae or oe was wrongly made an umlaut",
        [form for form in forms if damaged_umlaut(form)],
    )
    counted = Counter(",".join(row) for _, row in rows)
    findings.add(
        "line listed twice",
        sorted(line.split(",")[0] for line, n in counted.items() if n > 1),
    )
    return findings.messages
