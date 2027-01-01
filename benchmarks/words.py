"""Word tokenisation of textblob-de on German treebank text.

Each sentence of four Universal Dependencies test files (fetched by
``fetch_ud.py``, not part of this repository) is given to the tokenizer as
plain text. The tokens are compared with the gold tokens by their position in
the sentence: a token counts as found when it begins and ends where a gold
token does. A multiword token (``im``, ``zum``) is one gold token, as it is
written. Reported is F1 for the two tokenizers of the package.

    python benchmarks/words.py
    python benchmarks/words.py --json out.json

The test files are used to measure; nothing from them enters the repository.
"""

import argparse
import json
import os
import time
from collections.abc import Callable
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UD = Path(os.environ.get("UD_DIR", ROOT / "benchmarks" / "data" / "ud"))
# Test file and the number of sentences that are read (None: all).
FILES = {
    "GSD": ("de_gsd-ud-test.conllu", None),
    "HDT": ("de_hdt-ud-test.conllu", 2000),
    "PUD": ("de_pud-ud-test.conllu", None),
    "LIT": ("de_lit-ud-test.conllu", None),
}

Sentence = tuple[str, list[str]]


def read_conllu(path: Path, limit: int | None = None) -> list[Sentence]:
    """Sentences as (text, gold tokens as written)."""
    sentences: list[Sentence] = []
    text: str | None = None
    tokens: list[str] = []
    skip_until = 0
    with open(path, encoding="utf-8") as lines:
        for line in lines:
            line = line.rstrip("\n")
            if line.startswith("# text = "):
                text = line[len("# text = ") :]
            elif not line:
                if text is not None:
                    sentences.append((text, tokens))
                text, tokens, skip_until = None, [], 0
                if limit and len(sentences) >= limit:
                    break
            elif not line.startswith("#"):
                columns = line.split("\t")
                if "." in columns[0]:  # an empty node
                    continue
                if "-" in columns[0]:  # a multiword token: its parts follow
                    skip_until = int(columns[0].split("-")[1])
                    tokens.append(columns[1])
                elif int(columns[0]) > skip_until:
                    tokens.append(columns[1])
    return sentences


def spans(text: str, tokens: list[str]) -> set[tuple[int, int]]:
    """Begin and end of each token in the text; a token that is not found is left out."""
    found, position = set(), 0
    for token in tokens:
        start = text.find(token, position)
        if start < 0:
            continue
        position = start + len(token)
        found.add((start, position))
    return found


def score(tokenize: Callable[[str], list[str]], sentences: list[Sentence]) -> dict[str, float]:
    right = extra = missed = count = 0
    started = time.perf_counter()
    for text, gold_tokens in sentences:
        gold = spans(text, gold_tokens)
        predicted = spans(text, tokenize(text))
        right += len(gold & predicted)
        extra += len(predicted - gold)
        missed += len(gold - predicted)
        count += len(gold_tokens)
    seconds = time.perf_counter() - started
    precision = right / (right + extra) if right + extra else 0.0
    recall = right / (right + missed) if right + missed else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {
        "tokens": count,
        "f1": round(f1, 4),
        "extra": extra,
        "missed": missed,
        "tokens_per_second": round(count / seconds) if seconds else 0,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    parser.add_argument("--json", metavar="FILE", help="write the results to FILE")
    args = parser.parse_args()

    import textblob_de
    from textblob_de.tokenizers import NLTKPunktTokenizer, PatternTokenizer

    default, pattern = NLTKPunktTokenizer(), PatternTokenizer()
    systems: dict[str, Callable[[str], list[str]]] = {
        "NLTKPunktTokenizer": lambda text: list(default.tokenize(text)),
        "PatternTokenizer": lambda text: list(pattern.tokenize(text)),
    }
    sets = {name: read_conllu(UD / file, limit) for name, (file, limit) in FILES.items()}
    results: dict[str, dict[str, dict[str, float]]] = {}
    print(f"textblob-de {textblob_de.__version__}")
    print(f"{'tokenizer':<20}" + "".join(f"{name:>9}" for name in sets))
    for system, tokenize in systems.items():
        results[system] = {name: score(tokenize, sentences) for name, sentences in sets.items()}
        print(f"{system:<20}" + "".join(f"{row['f1']:>9.4f}" for row in results[system].values()))
    if args.json:
        record = {"version": textblob_de.__version__, "tokenizers": results}
        Path(args.json).write_text(
            json.dumps(record, indent=1) + "\n", encoding="utf-8", newline="\n"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
