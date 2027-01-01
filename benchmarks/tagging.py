"""Part-of-speech tags and lemmas of textblob-de on German treebank text.

The tagger receives the gold tokens of three Universal Dependencies test files
(fetched by ``fetch_ud.py``, not part of this repository). Punctuation is not
scored. A multiword token (``im``, ``zum``) is given as one surface token with
the gold tag ``APPRART`` and without a gold lemma.

* **STTS**: the tag is the gold STTS tag, after the tags that the bundled
  lexicon writes differently are mapped (``ARTDEF`` is ``ART`` ...).
* **coarse**: the tag is in the same of eleven classes (noun, verb, adjective,
  adverb, determiner, adposition, conjunction, number, particle, pronoun, other).
* **lemma**: lemma of nouns, verbs and adjectives, compared without case.
  *unchanged* is the share of these words whose form is already the lemma.

    python benchmarks/tagging.py                # table for the installed version
    python benchmarks/tagging.py --confusion    # most frequent coarse confusions
    python benchmarks/tagging.py --json out.json

The test files are used to measure. Entries of the bundled lexicons are not
taken from them (they are licensed CC BY-SA).
"""

import argparse
import json
import os
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UD = Path(os.environ.get("UD_DIR", ROOT / "benchmarks" / "data" / "ud"))

Token = tuple[str, str, str | None]

SAME_TAG = {
    "NNA": "NN",
    "NNI": "NN",
    "NNS": "NN",
    "ARTDEF": "ART",
    "ARTIND": "ART",
    "CARDNUM": "CARD",
    "LINUM": "ADJA",
    "PIDAT": "PIAT",
    "PROAV": "PAV",
    "PROP": "PAV",
    "PPOS": "PPOSS",
    "ADJ": "ADJA",
    "KONS": "KON",
    "PTKREL": "PRELS",
    "PWREL": "PWS",
    "PWAVREL": "PWAV",
}
CONTENT = ("NN", "ADJA", "ADJD", "VV", "VA", "VM")


def read_conllu(path: Path, limit: int | None = None) -> list[list[Token]]:
    """Sentences as lists of (form, STTS tag, lemma)."""
    sentences: list[list[Token]] = []
    current: list[Token] = []
    skip_until = 0
    with open(path, encoding="utf-8") as lines:
        for line in lines:
            line = line.rstrip("\n")
            if not line:
                if current:
                    sentences.append(current)
                    current = []
                skip_until = 0
                if limit and len(sentences) >= limit:
                    break
                continue
            if line.startswith("#"):
                continue
            columns = line.split("\t")
            if "." in columns[0]:
                continue
            if "-" in columns[0]:
                skip_until = int(columns[0].split("-")[1])
                current.append((columns[1].replace(" ", "_"), "APPRART", None))
                continue
            if int(columns[0]) <= skip_until:
                continue
            current.append((columns[1].replace(" ", "_"), columns[4], columns[2]))
    if current:
        sentences.append(current)
    return sentences


def norm(tag: str) -> str:
    tag = tag.replace("(", "").replace(")", "")
    return SAME_TAG.get(tag, tag)


def coarse(tag: str) -> str:
    tag = norm(tag)
    if tag in ("NN", "NE"):
        return "NOUN"
    if tag[:2] in ("VV", "VA", "VM"):
        return "VERB"
    if tag in ("ADJA", "ADJD"):
        return "ADJ"
    if tag in ("ADV", "PAV", "PWAV", "PTKA"):
        return "ADV"
    if tag == "ART":
        return "DET"
    if tag.startswith("AP"):
        return "ADP"
    if tag.startswith("KO"):
        return "CONJ"
    if tag == "CARD":
        return "NUM"
    if tag.startswith("PTK"):
        return "PART"
    if tag[:1] == "P":
        return "PRON"
    return "OTHER"


def tag_and_lemmatize(tokens: list[str]) -> list[tuple[str, str]]:
    """(STTS tag, lemma) for each token, from the bundled pattern parser."""
    from textblob_de.packages import pattern_de

    text = " ".join(token.replace("/", "&slash;") for token in tokens)
    options = {"tokenize": False, "tags": True, "chunks": False, "lemmata": True}
    # parse() returns a TaggedString. Its split() is not str.split(): it gives a
    # list of sentences, each a list of [word, tag, lemma] lists.
    tagged = [w for s in pattern_de.parse(text, tagset="stts", **options).split() for w in s]
    if len(tagged) != len(tokens):
        return [("XY", token) for token in tokens]
    # The lemma depends on the tag in the default tag set, so it needs a second pass.
    lemmatized = [w for s in pattern_de.parse(text, **options).split() for w in s]
    if len(lemmatized) != len(tokens):
        lemmatized = tagged
    return [(a[1], b[-1]) for a, b in zip(tagged, lemmatized)]


def test_sets() -> dict[str, list[list[Token]]]:
    return {
        "GSD": read_conllu(UD / "de_gsd-ud-test.conllu"),
        "HDT": read_conllu(UD / "de_hdt-ud-test.conllu", limit=2000),
        "LIT": read_conllu(UD / "de_lit-ud-test.conllu"),
    }


def measure(sentences: list[list[Token]], confusion: Counter[tuple[str, str]]) -> dict[str, float]:
    scored = fine = rough = content = lemma_right = unchanged = tokens = 0
    start = time.perf_counter()
    for sentence in sentences:
        forms = [form for form, _, _ in sentence]
        tokens += len(forms)
        for (form, gold, gold_lemma), (tag, lemma) in zip(sentence, tag_and_lemmatize(forms)):
            if gold.startswith("$"):
                continue
            scored += 1
            fine += norm(tag) == norm(gold)
            if coarse(tag) == coarse(gold):
                rough += 1
            else:
                confusion[(coarse(gold), coarse(tag))] += 1
            if gold_lemma not in (None, "_") and norm(gold).startswith(CONTENT):
                assert gold_lemma is not None
                content += 1
                lemma_right += lemma.lower() == gold_lemma.lower()
                unchanged += form.lower() == gold_lemma.lower()
    seconds = time.perf_counter() - start
    return {
        "tokens": scored,
        "stts": round(100 * fine / scored, 1),
        "coarse": round(100 * rough / scored, 1),
        "content_words": content,
        "lemma": round(100 * lemma_right / content, 1),
        "unchanged": round(100 * unchanged / content, 1),
        "tokens_per_second": round(tokens / seconds),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--confusion", action="store_true", help="list coarse confusions")
    parser.add_argument("--json", metavar="FILE", help="write the results to FILE")
    args = parser.parse_args()

    import textblob_de

    results: dict[str, dict[str, float]] = {}
    confusion: Counter[tuple[str, str]] = Counter()
    print(f"textblob-de {textblob_de.__version__}")
    print(f"{'set':<5} {'tokens':>7} {'STTS':>6} {'coarse':>7} {'lemma':>6} {'unchanged':>10}")
    for name, sentences in test_sets().items():
        row = results[name] = measure(sentences, confusion)
        print(
            f"{name:<5} {row['tokens']:>7} {row['stts']:>6} {row['coarse']:>7} "
            f"{row['lemma']:>6} {row['unchanged']:>10}"
        )
    if args.confusion:
        print("\ngold class -> predicted class (all sets)")
        for (gold, predicted), count in confusion.most_common(25):
            print(f"{count:>6}  {gold} -> {predicted}")
    if args.json:
        record = {"version": textblob_de.__version__, "sets": results}
        Path(args.json).write_text(
            json.dumps(record, indent=1) + "\n", encoding="utf-8", newline="\n"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
