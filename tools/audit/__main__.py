"""Audit of the word lists and lexicons that the package bundles.

    python tools/audit

Each module checks one file or one group of lists and returns its findings.
The exit status is 1 if there is any finding. The checks run in the test suite
(``tests/test_audit.py``) and so in CI, on the files of the installed package.
"""

import sys

import code_lists
import sentiment_lexicon
import tagger_lexicon
import tagger_rules
import verb_table

CHECKS = {
    sentiment_lexicon.FILE: sentiment_lexicon.check,
    tagger_lexicon.FILE: tagger_lexicon.check,
    tagger_rules.FILE: tagger_rules.check,
    verb_table.FILE: verb_table.check,
    code_lists.FILE: code_lists.check,
}


def main() -> int:
    failed = 0
    for name, check in CHECKS.items():
        findings = check()
        failed += bool(findings)
        print(f"{'FINDINGS' if findings else 'ok':<8} {name}")
        for finding in findings:
            print(f"    {finding}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
