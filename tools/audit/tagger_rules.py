"""Consistency checks of the tagger rules ``de-context.txt`` and ``de-morphology.txt``.

A contextual rule is ``TAG NEWTAG COMMAND argument [argument]``: a word tagged
TAG becomes NEWTAG if the command holds for its neighbours. A rule with a
misspelt tag or with a command that the code does not implement never applies,
without any message; these checks find such rules. Whether a rule is a good
rule cannot be checked by a script (see ``benchmarks/tagging.py``).

The same rule may be listed twice. That is not reported: the rules are applied
in the order of the file, and a later copy can apply again after another rule.
"""

from common import Findings, package_directory

CONTEXT = "ext/_pattern/text/de/de-context.txt"
MORPHOLOGY = "ext/_pattern/text/de/de-morphology.txt"
FILE = f"{CONTEXT}, {MORPHOLOGY.rsplit('/', 1)[1]}"

# Command of a contextual rule: what its arguments are ("t" a tag, "w" a word).
# ``tests/test_audit.py`` checks that the code implements each of them.
CONTEXT_COMMANDS = {
    "prevtag": "t",
    "nexttag": "t",
    "prev2tag": "t",
    "next2tag": "t",
    "prev1or2tag": "t",
    "next1or2tag": "t",
    "prev1or2or3tag": "t",
    "next1or2or3tag": "t",
    "surroundtag": "tt",
    "curwd": "w",
    "prevwd": "w",
    "nextwd": "w",
    "prev1or2wd": "w",
    "next1or2wd": "w",
    "prev1or2or3wd": "w",
    "next1or2or3wd": "w",
    "prevwdtag": "wt",
    "nextwdtag": "wt",
    "wdprevtag": "tw",
    "wdnexttag": "wt",
    "wdand2aft": "ww",
    "wdand2tagbfr": "tw",
    "wdand2tagaft": "wt",
    "lbigram": "ww",
    "rbigram": "ww",
    "prevbigram": "tt",
    "nextbigram": "tt",
}
MORPHOLOGY_COMMANDS = {
    "word", "char", "haspref", "hassuf", "addpref", "addsuf", "deletepref", "deletesuf",
    "goodleft", "goodright",
}  # fmt: skip
# Not tags of words: any tag, and the place before and after the sentence.
ANY, OUTSIDE = "*", "STAART"


def tag_set() -> set[str]:
    from tagger_lexicon import tag_set

    return tag_set()


def check() -> list[str]:
    findings = Findings()
    directory = package_directory()
    tags = tag_set()
    _context((directory / CONTEXT).read_text(encoding="utf-8"), tags, findings)
    _morphology((directory / MORPHOLOGY).read_text(encoding="utf-8"), tags, findings)
    return findings.messages


def _rules(text: str) -> list[tuple[int, list[str]]]:
    lines = text.split("\n")
    return [
        (number, line.split(" "))
        for number, line in enumerate(lines, 1)
        if line and not line.startswith(";;;")
    ]


def _context(text: str, tags: set[str], findings: Findings) -> None:
    malformed, commands, unknown = [], [], []
    for number, rule in _rules(text):
        where = f"line {number} ({' '.join(rule)})"
        if len(rule) < 4 or "" in rule:
            malformed.append(where)
            continue
        arguments = CONTEXT_COMMANDS.get(rule[2].lower())
        if arguments is None:
            commands.append(where)
            continue
        if len(rule) != 3 + len(arguments):
            malformed.append(where)
            continue
        used = [rule[0], rule[1]] + [a for a, kind in zip(rule[3:], arguments) if kind == "t"]
        allowed = [tags | {ANY}, tags] + [tags | {OUTSIDE}] * len(arguments)
        if any(tag not in known for tag, known in zip(used, allowed)):
            unknown.append(where)
    findings.add("file has no rules", [] if _rules(text) else [CONTEXT.rsplit("/", 1)[1]])
    findings.add("contextual rule without a command and its arguments", malformed)
    findings.add("contextual rule with a command that the code does not implement", commands)
    findings.add("contextual rule with a tag that the code does not know", unknown)


def _morphology(text: str, tags: set[str], findings: Findings) -> None:
    malformed, unknown = [], []
    for number, rule in _rules(text):
        where = f"line {number} ({' '.join(rule)})"
        # "x hassuf 1 TAG score", or "TAG x fhassuf 1 NEWTAG score" for a word tagged TAG.
        # The code compares the command of a morphological rule as it is written: in
        # capital letters it is not found (and the rule before it is applied again).
        plain = len(rule) > 3 and rule[1] in MORPHOLOGY_COMMANDS
        tagged = len(rule) > 4 and rule[2].removeprefix("f") in MORPHOLOGY_COMMANDS
        if "" in rule or plain == tagged or not _is_number(rule[-1]):
            malformed.append(where)
        elif rule[-2] not in tags or (tagged and rule[0] not in tags):
            unknown.append(where)
    findings.add("file has no rules", [] if _rules(text) else [MORPHOLOGY.rsplit("/", 1)[1]])
    findings.add("morphological rule without a command, a tag and a score", malformed)
    findings.add("morphological rule with a tag that the code does not know", unknown)


def _is_number(text: str) -> bool:
    try:
        float(text)
    except ValueError:
        return False
    return True
