# -*- coding: utf-8 -*-
"""Regression baseline for release 0.4.4.

The values below are the output of the ``dev`` branch (0.4.4a1, commit e04c59e)
before the 0.4.4 changes. The release must not change them.

Usage: ::

    python tests/check_baseline.py

"""
from __future__ import print_function, unicode_literals

import sys

from textblob_de import PatternTagger, TextBlobDE

TEXT = ("Heute ist der 3. Mai 2014 und Dr. Meier feiert seinen 43. Geburtstag. "
        "Das ist ein hässliches Auto.")


def main():
    blob = TextBlobDE(TEXT)
    checks = [
        ("number of sentences", len(blob.sentences), 2),
        ("first eight tags", blob.tags[:8],
         [("Heute", "RB"), ("ist", "VB"), ("der", "DT"), ("3.", "LS"),
          ("Mai", "NN"), ("2014", "CD"), ("und", "CC"), ("Dr.", "NN")]),
        ("noun phrases", list(blob.noun_phrases),
         ["Mai 2014", "Dr. Meier", "seinen 43. Geburtstag", "hässliches Auto"]),
        ("sentiment (whole text)", tuple(blob.sentiment), (-0.5, 0.0)),
        ("sentiment (sentence 2)", tuple(blob.sentences[1].sentiment), (-1.0, 0.0)),
        ("PatternTagger", PatternTagger().tag("Das ist ein schönes Auto."),
         [("Das", "DT"), ("ist", "VB"), ("ein", "DT"), ("schönes", "JJ"),
          ("Auto", "NN")]),
    ]
    failed = 0
    for name, got, expected in checks:
        ok = got == expected
        failed += not ok
        print("%-24s %s" % (name, "ok" if ok else "CHANGED"))
        if not ok:
            print("    expected: %r\n    got:      %r" % (expected, got))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
