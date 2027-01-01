"""Sentence splitting of textblob-de on German test sets.

Gold sentences are joined with single spaces in blocks of 20. Only the
boundaries inside a block are scored, by character offset: a *false split* is
a predicted boundary that is not a gold boundary, a *missed* boundary is a gold
boundary that was not predicted.

Test sets: the test files of four Universal Dependencies treebanks (fetched by
``fetch_ud.py``, not part of this repository) and the two dialogue texts of the
test suite, each in two quotation styles (» « and „ “).

    python benchmarks/sentences.py                # table for the installed version
    python benchmarks/sentences.py --errors GSD   # list the errors of one set
    python benchmarks/sentences.py --heldout      # totals on the held-out part only
    python benchmarks/sentences.py --json out.json

The UD test files are *development data*: their errors may be read when a rule
is written. The held-out part is drawn from UD training files; only its totals
are looked at (see CONTRIBUTING.md, "Sentence rules").
"""

import argparse
import json
import os
import time
from collections.abc import Callable, Iterable, Iterator
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UD = Path(os.environ.get("UD_DIR", ROOT / "benchmarks" / "data" / "ud"))
BLOCK = 20

Splitter = Callable[[str], list[str]]


def conllu_sentences(path: Path, first: int = 0, limit: int | None = None) -> list[str]:
    prefix = "# text = "
    with open(path, encoding="utf-8") as lines:
        found = [line[len(prefix) :].rstrip("\n") for line in lines if line.startswith(prefix)]
    return found[first : first + limit if limit else None]


def text_lines(path: Path) -> list[str]:
    return [line for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def other_quotes(sentences: list[str]) -> list[str]:
    return [s.replace("»", "\u201e").replace("«", "\u201c") for s in sentences]


def swiss_quotes(sentences: list[str]) -> list[str]:
    """» « becomes « » (the guillemets point outwards in Swiss texts)."""
    swap = str.maketrans("»«", "«»")
    return [s.translate(swap) for s in sentences]


def development_sets() -> dict[str, list[str]]:
    dialogue1 = text_lines(ROOT / "tests" / "data" / "dialogue1_de.txt")
    dialogue2 = text_lines(ROOT / "tests" / "data" / "dialogue2_de.txt")
    return {
        "GSD": conllu_sentences(UD / "de_gsd-ud-test.conllu"),
        "HDT": conllu_sentences(UD / "de_hdt-ud-test.conllu", limit=2000),
        "PUD": conllu_sentences(UD / "de_pud-ud-test.conllu"),
        "LIT": conllu_sentences(UD / "de_lit-ud-test.conllu"),
        "Dialogue 1 » «": dialogue1,
        "Dialogue 1 „ “": other_quotes(dialogue1),
        "Dialogue 2 » «": dialogue2,
        "Dialogue 2 „ “": other_quotes(dialogue2),
    }


def extra_sets() -> dict[str, list[str]]:
    """Further sets, reported but not part of the totals (they are not in the hand-off table)."""
    return {
        "Dialogue 1 « »": swiss_quotes(text_lines(ROOT / "tests" / "data" / "dialogue1_de.txt")),
        "Dialogue 2 « »": swiss_quotes(text_lines(ROOT / "tests" / "data" / "dialogue2_de.txt")),
    }


def heldout_sets() -> dict[str, list[str]]:
    """Sentences that no rule was written on: parts of two UD training files."""
    return {
        "GSD train (first 6,000)": conllu_sentences(UD / "de_gsd-ud-train.conllu", limit=6000),
        "HDT train a-1 (first 6,000)": conllu_sentences(
            UD / "de_hdt-ud-train-a-1.conllu", limit=6000
        ),
    }


def blocks(sentences: list[str]) -> Iterator[tuple[str, set[int]]]:
    for start in range(0, len(sentences), BLOCK):
        text, ends = "", []
        for number, sentence in enumerate(sentences[start : start + BLOCK]):
            text += (" " if number else "") + sentence
            ends.append(len(text))
        yield text, set(ends[:-1])


def ends_of(text: str, pieces: list[str]) -> set[int]:
    ends, position = set(), 0
    for piece in pieces:
        piece = piece.strip()
        if not piece:
            continue
        found = text.find(piece, position)
        position = (found if found >= 0 else position) + len(piece)
        ends.add(position)
    ends.discard(len(text))
    return ends


def score(split: Splitter, sentences: list[str], errors: list[str] | None = None) -> dict:
    gold_total = false_splits = missed = characters = 0
    started = time.perf_counter()
    for text, gold in blocks(sentences):
        predicted = ends_of(text, split(text))
        characters += len(text)
        gold_total += len(gold)
        false_splits += len(predicted - gold)
        missed += len(gold - predicted)
        if errors is not None:
            for end in sorted(predicted - gold):
                errors.append(
                    f"FALSE SPLIT  …{text[max(0, end - 40) : end]} ‖ {text[end : end + 30]}"
                )
            for end in sorted(gold - predicted):
                errors.append(
                    f"MISSED       …{text[max(0, end - 40) : end]} ‖ {text[end : end + 30]}"
                )
    seconds = time.perf_counter() - started
    found = gold_total - missed
    precision = found / (found + false_splits) if found + false_splits else 0.0
    recall = found / gold_total if gold_total else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {
        "sentences": len(sentences),
        "gold": gold_total,
        "false_splits": false_splits,
        "missed": missed,
        "f1": round(f1, 3),
        "characters_per_second": round(characters / seconds) if seconds else 0,
    }


RULES = {
    "R1": ["_R1_NEXT"],
    "R2": ["_R2_PREVIOUS"],
    "R3": ["_R3_PREVIOUS"],
    "R5": ["_R5"],
    "R6": ["_R6_PREVIOUS"],
    "R7": ["_R7_PREVIOUS"],
    "R8": [],  # the sentence starters, emptied in rules_switched_off()
}


def installed_splitter(without_abbreviations: Iterable[str] = ()) -> Splitter:
    """The default tokenizer of the installed version.

    ``without_abbreviations`` removes abbreviations from this tokenizer only,
    to measure what they contribute (0.5.0 and later).
    """
    from textblob_de.tokenizers import NLTKPunktTokenizer

    tokenizer = NLTKPunktTokenizer()
    removed = {name.lower().rstrip(".") for name in without_abbreviations}
    if removed:
        tokenizer.sent_tok.abbreviations -= removed
    return tokenizer.sent_tokenize


@contextmanager
def rules_switched_off(names: Iterable[str]) -> Iterator[None]:
    """Switch rules off (``R1``, ``R2``, ``R3``, ``R5``, ``R6``, ``R7``, ``R8``) inside the block.

    The rules are module-level patterns of ``textblob_de._sentences``, and R8
    is a word list that each cached Punkt tokenizer copies. Both are put back
    when the block ends, and the cache is emptied on entry and on exit, so
    that no splitter made outside the block is affected. Only for 0.5.0 and
    later.
    """
    import re

    from textblob_de import _sentences

    names = list(names)
    unknown = [name for name in names if name not in RULES]
    if unknown:
        raise ValueError(f"unknown rules: {unknown}")
    patterns = [pattern for name in names for pattern in RULES[name]]
    saved = {pattern: getattr(_sentences, pattern) for pattern in patterns}
    starters = _sentences.SENTENCE_STARTERS
    try:
        for pattern in patterns:
            setattr(_sentences, pattern, re.compile(r"(?!)"))
        if "R8" in names:
            _sentences.SENTENCE_STARTERS = frozenset()
        _sentences._punkt.cache_clear()
        yield
    finally:
        for pattern, value in saved.items():
            setattr(_sentences, pattern, value)
        _sentences.SENTENCE_STARTERS = starters
        _sentences._punkt.cache_clear()


def report(results: dict[str, dict]) -> str:
    lines = ["| Test set | Sentences | F1 | False splits | Missed |", "|---|---|---|---|---|"]
    for name, r in results.items():
        lines.append(
            f"| {name} | {r['sentences']} | {r['f1']:.3f} | {r['false_splits']} | {r['missed']} |"
        )
    return "\n".join(lines)


def summary(results: dict[str, dict]) -> dict:
    """Totals as in the hand-off: mean F1 over all sets, errors with each dialogue once."""
    once = [r for name, r in results.items() if "„" not in name]
    return {
        "mean_f1": round(sum(r["f1"] for r in results.values()) / len(results), 3),
        "gold": sum(r["gold"] for r in once),
        "false_splits": sum(r["false_splits"] for r in once),
        "missed": sum(r["missed"] for r in once),
        "false_splits_all_sets": sum(r["false_splits"] for r in results.values()),
        "characters_per_second": min(r["characters_per_second"] for r in results.values()),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--errors", metavar="SET", help="list the errors of one development set")
    parser.add_argument("--heldout", action="store_true", help="totals on the held-out part")
    parser.add_argument("--json", metavar="FILE", help="write the results to FILE")
    parser.add_argument(
        "--without",
        metavar="NAMES",
        default="",
        help="comma-separated rules (R1,R2,R3,R5,R6,R7,R8) or abbreviations to switch off",
    )
    args = parser.parse_args(argv)
    without = [name for name in args.without.split(",") if name]
    with rules_switched_off(name for name in without if name in RULES):
        return measure(args, installed_splitter(name for name in without if name not in RULES))


def measure(args: argparse.Namespace, split: Splitter) -> int:
    import textblob_de

    sets = heldout_sets() if args.heldout else development_sets()
    print(f"textblob-de {textblob_de.__version__}")
    if args.errors:
        errors: list[str] = []
        score(split, {**sets, **extra_sets()}[args.errors], errors)
        print("\n".join(errors))
        return 0
    results = {name: score(split, sentences) for name, sentences in sets.items()}
    totals = summary(results)
    if args.heldout:
        # Only totals: the errors of this part are never read.
        print(json.dumps({k: totals[k] for k in ("gold", "false_splits", "missed")}))
    else:
        print(report(results))
        print(json.dumps(totals))
        extra = {name: score(split, sentences) for name, sentences in extra_sets().items()}
        print("\nNot in the totals:\n" + report(extra))
        results.update(extra)
    if args.json:
        # Without the speed, which depends on the machine.
        for values in [*results.values(), totals]:
            values.pop("characters_per_second", None)
        payload = {"version": textblob_de.__version__, "sets": results, "totals": totals}
        Path(args.json).write_text(
            json.dumps(payload, indent=1, ensure_ascii=False) + "\n",
            encoding="utf-8",
            newline="\n",
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
