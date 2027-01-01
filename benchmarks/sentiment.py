"""Sentiment of textblob-de on three German test sets, in three classes.

A text is *positive* if the polarity is above 0, *negative* if it is below 0,
and *neutral* otherwise. The score is the macro-F1 over the three classes: the
mean of the three F1 values, so that a class with few texts counts as much as a
large one. A system that always answers "neutral" scores .167, .275 and .174.

Test sets (fetched by ``fetch_sentiment.py``, not part of this repository):
SB10k test (870 tweets), GermEval 2017 development file (2,369 posts about
Deutsche Bahn) and PotTS test (1,514 different tweets). The training part of
SB10k is the only text on which a threshold may be tuned.

    python benchmarks/sentiment.py                  # table for the installed version
    python benchmarks/sentiment.py --set "SB10k train"
    python benchmarks/sentiment.py --json out.json
    python benchmarks/sentiment.py --analyzer LexiconAnalyzer
    python benchmarks/sentiment.py --analyzer LexiconAnalyzer --option lemmatize=false
"""

import argparse
import json
import os
import time
from collections.abc import Callable
from pathlib import Path

from fetch_sentiment import FILES

ROOT = Path(__file__).resolve().parent.parent
DATA = Path(os.environ.get("SENTIMENT_DIR", ROOT / "benchmarks" / "data" / "sentiment"))
LABELS = ("negative", "neutral", "positive")

Example = tuple[str, str]
# The sixteen test files of PotTS, as fetch_sentiment.py names them.
POTTS_FILES = sorted(name for name, _, _ in FILES if name.startswith("potts/"))


def sb10k(*parts: str) -> list[Example]:
    names = {"0": "negative", "1": "neutral", "2": "positive"}
    examples = []
    for part in parts:
        texts = (DATA / "sb10k" / f"{part}_text.txt").read_text(encoding="utf-8").split("\n")
        labels = (DATA / "sb10k" / f"{part}_labels.txt").read_text(encoding="utf-8").split()
        examples += [(text, names[label]) for text, label in zip(texts, labels)]
    return examples


def germeval() -> list[Example]:
    examples = []
    path = DATA / "germeval2017" / "dev-2017-09-15.tsv"
    for line in path.read_text(encoding="utf-8").split("\n"):
        columns = line.split("\t")
        if len(columns) >= 4 and columns[3] in LABELS:
            examples.append((columns[1], columns[3]))
    return examples


def potts() -> list[Example]:
    """The tweets of the test files, each text once."""
    examples, seen = [], set()
    for name in POTTS_FILES:
        path = DATA / name
        for line in path.read_text(encoding="utf-8").split("\n"):
            columns = line.split("\t")
            if len(columns) >= 3 and columns[1] in LABELS and columns[2] not in seen:
                seen.add(columns[2])
                examples.append((columns[2], columns[1]))
    return examples


SETS: dict[str, Callable[[], list[Example]]] = {
    "SB10k": lambda: sb10k("test"),
    "GermEval": germeval,
    "PotTS": potts,
    "SB10k train": lambda: sb10k("train", "val"),
}
TEST_SETS = ("SB10k", "GermEval", "PotTS")
# A set with another number of texts is incomplete or not the pinned version.
TEXTS = {"SB10k": 870, "GermEval": 2369, "PotTS": 1514, "SB10k train": 2163}


def load(name: str) -> list[Example]:
    """The examples of a set; stops if a file is missing or the set is not complete."""
    try:
        examples = SETS[name]()
    except FileNotFoundError as error:
        raise SystemExit(
            f"{name}: {error.filename} is missing; run benchmarks/fetch_sentiment.py"
        ) from error
    if len(examples) != TEXTS[name]:
        raise SystemExit(
            f"{name}: {len(examples)} texts instead of {TEXTS[name]}; "
            "run benchmarks/fetch_sentiment.py"
        )
    return examples


def macro_f1(gold: list[str], predicted: list[str]) -> float:
    scores = []
    for label in LABELS:
        true_positive = sum(g == label and p == label for g, p in zip(gold, predicted))
        false_positive = sum(g != label and p == label for g, p in zip(gold, predicted))
        false_negative = sum(g == label and p != label for g, p in zip(gold, predicted))
        precision = true_positive / ((true_positive + false_positive) or 1)
        recall = true_positive / ((true_positive + false_negative) or 1)
        scores.append(2 * precision * recall / ((precision + recall) or 1))
    return sum(scores) / len(LABELS)


def label(polarity: float, threshold: float = 0.0) -> str:
    if polarity > threshold:
        return "positive"
    if polarity < -threshold:
        return "negative"
    return "neutral"


def parse_options(options: list[str]) -> dict[str, object]:
    """``["lemmatize=false", "threshold=0"]`` as keyword arguments (values are JSON)."""
    parsed = {}
    for option in options:
        name, _, value = option.partition("=")
        parsed[name] = json.loads(value)
    return parsed


def polarity_function(
    analyzer: str, options: dict[str, object] | None = None
) -> Callable[[str], float]:
    import textblob_de
    from textblob_de import TextBlobDE

    if analyzer == "pattern":
        return lambda text: TextBlobDE(text).sentiment.polarity
    instance = getattr(textblob_de, analyzer)(**(options or {}))
    return lambda text: instance.analyze(text)[0]


def measure(examples: list[Example], polarity: Callable[[str], float]) -> dict[str, float]:
    start = time.perf_counter()
    predicted, failed = [], 0
    for text, _ in examples:
        try:
            predicted.append(label(polarity(text)))
        except Exception:  # noqa: BLE001 (a crash counts as "neutral" and is reported)
            predicted.append("neutral")
            failed += 1
    seconds = time.perf_counter() - start
    gold = [answer for _, answer in examples]
    return {
        "texts": len(examples),
        "macro_f1": round(macro_f1(gold, predicted), 3),
        "accuracy": round(sum(g == p for g, p in zip(gold, predicted)) / len(gold), 3),
        "not_neutral": sum(p != "neutral" for p in predicted),
        "failed": failed,
        "ms_per_text": round(1000 * seconds / len(examples), 2),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument(
        "--analyzer",
        default="pattern",
        help="'pattern' (the default of TextBlobDE) or the name of an analyzer class of textblob_de",
    )
    parser.add_argument(
        "--option",
        action="append",
        default=[],
        metavar="NAME=VALUE",
        help="keyword argument for the analyzer class, the value as JSON (lemmatize=false)",
    )
    parser.add_argument(
        "--set", action="append", choices=list(SETS), help="default: the three test sets"
    )
    parser.add_argument("--json", metavar="FILE", help="write the results to FILE")
    args = parser.parse_args()

    import textblob_de

    options = parse_options(args.option)
    polarity = polarity_function(args.analyzer, options)
    names = args.set or list(TEST_SETS)
    results = {}
    described = "".join(f", {name}={value!r}" for name, value in options.items())
    print(f"textblob-de {textblob_de.__version__}, analyzer: {args.analyzer}{described}")
    print(
        f"{'set':<12} {'texts':>6} {'macro-F1':>9} {'accuracy':>9} {'not neutral':>12} {'ms/text':>8}"
    )
    for name in names:
        row = results[name] = measure(load(name), polarity)
        print(
            f"{name:<12} {row['texts']:>6} {row['macro_f1']:>9.3f} {row['accuracy']:>9.3f} "
            f"{row['not_neutral']:>12} {row['ms_per_text']:>8}"
        )
    record: dict[str, object] = {
        "version": textblob_de.__version__,
        "analyzer": args.analyzer,
        "options": options,
        "sets": results,
    }
    if all(name in results for name in TEST_SETS):
        mean = sum(results[name]["macro_f1"] for name in TEST_SETS) / len(TEST_SETS)
        record["mean_macro_f1"] = round(mean, 3)
        print(f"{'mean':<12} {'':>6} {mean:>9.3f}")
    if args.json:
        Path(args.json).write_text(
            json.dumps(record, indent=1) + "\n", encoding="utf-8", newline="\n"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
