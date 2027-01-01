"""Golden file: the output of textblob-de on a fixed German text.

``tests/data/golden.json`` holds what the library returns for the texts in
``tests/data``: sentences, tokens, tags, lemmas, noun phrases, parse output
and sentiment, plus the bundled inflection functions on a fixed word list.
``tests/test_golden.py`` compares the current output with that file.

The file was first written with release 0.4.4 as installed from PyPI. A change
that is meant to alter output regenerates the file in the same pull request
and reports what changed::

    python tests/golden.py --write     # regenerate tests/data/golden.json
    python tests/golden.py             # compare, list the differences

Input texts (all written for this project, see the header of each file):
``dialogue1_de.txt`` and ``dialogue2_de.txt`` hold one sentence per line and
are read in blocks of ten sentences; ``golden_extra_de.txt`` holds one
paragraph per line.
"""

import argparse
import json
import os
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
GOLDEN = DATA / "golden.json"

DIALOGUES = ("dialogue1_de.txt", "dialogue2_de.txt")
EXTRA = "golden_extra_de.txt"
BLOCK = 10  # dialogue sentences per text

NOUNS = (
    "Hund",
    "Katze",
    "Haus",
    "Kind",
    "Mann",
    "Frau",
    "Buch",
    "Auto",
    "Stadt",
    "Apfel",
    "Garten",
    "Zeitung",
    "Mädchen",
    "Lehrer",
    "Schule",
    "Baum",
    "Freundschaft",
    "Museum",
    "Universität",
    "Erfolg",
    "Fluss",
    "Wort",
)
PLURALS = (
    "Hunde",
    "Katzen",
    "Häuser",
    "Kinder",
    "Männer",
    "Frauen",
    "Bücher",
    "Autos",
    "Städte",
    "Äpfel",
    "Gärten",
    "Zeitungen",
    "Lehrer",
    "Schulen",
    "Bäume",
    "Museen",
    "Erfolge",
    "Flüsse",
    "Wörter",
)
VERBS = (
    "sein",
    "haben",
    "werden",
    "gehen",
    "machen",
    "sehen",
    "geben",
    "nehmen",
    "wissen",
    "wollen",
    "sollen",
    "können",
    "kaufen",
    "arbeiten",
    "fahren",
    "aufstehen",
    "entscheiden",
    "lesen",
)
VERB_FORMS = (
    "bist",
    "seid",
    "hast",
    "habt",
    "wirst",
    "ging",
    "gegangen",
    "machte",
    "gesehen",
    "gibst",
    "nimmst",
    "weißt",
    "willst",
    "kaufte",
    "gearbeitet",
    "fuhr",
    "entschieden",
    "gelesen",
    "war",
    "gewesen",
)
ADJECTIVES = (
    "schön",
    "gut",
    "klein",
    "groß",
    "alt",
    "neu",
    "hässlich",
    "teuer",
    "dunkel",
    "hoch",
    "schnell",
    "freundlich",
)
ATTRIBUTIVES = (
    "schönen",
    "gutes",
    "kleiner",
    "große",
    "altem",
    "neues",
    "hässliches",
    "teure",
    "dunklen",
    "hohen",
    "schnelle",
    "freundlicher",
)


def read_texts():
    """Return the input as a list of ``(name, text)`` pairs."""
    texts = []
    for filename in DIALOGUES:
        lines = (DATA / filename).read_text(encoding="utf-8").splitlines()
        lines = [line.strip() for line in lines if line.strip()]
        stem = filename.split("_")[0]
        for start in range(0, len(lines), BLOCK):
            name = f"{stem}-{start // BLOCK + 1:02d}"
            texts.append((name, " ".join(lines[start : start + BLOCK])))
    number = 0
    for line in (DATA / EXTRA).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        number += 1
        texts.append((f"extra-{number:02d}", line.replace("\\u00ad", "\u00ad")))
    return texts


def analyse(text):
    """Return everything the golden file records for one text."""
    from textblob_de import (
        LexiconAnalyzer,
        PatternParser,
        PatternTagger,
        PatternTokenizer,
        TextBlobDE,
    )

    blob = TextBlobDE(text)
    pattern_blob = TextBlobDE(text, tokenizer=PatternTokenizer())
    return {
        "text": text,
        "sentences": [str(s) for s in blob.sentences],
        "tokens": [str(t) for t in blob.tokens],
        "words": [str(w) for w in blob.words],
        "tags": [[str(w), str(t)] for w, t in blob.tags],
        "lemmas": [str(w) for w in blob.words.lemmatize()],
        "noun_phrases": [str(np) for np in blob.noun_phrases],
        "parse": str(blob.parse()),
        "sentiment": list(blob.sentiment),
        "sentence_sentiments": [list(s.sentiment) for s in blob.sentences],
        "lexicon_sentiment": list(LexiconAnalyzer().analyze(text)),
        "lexicon_assessments": LexiconAnalyzer().assessments(text),
        "pattern_sentences": [str(s) for s in pattern_blob.sentences],
        "pattern_tokens": [str(t) for t in pattern_blob.tokens],
        "tags_stts": [
            [str(w), str(t)] for w, t in PatternTagger(tagset="stts", include_punc=True).tag(text)
        ],
        "tags_universal": [
            [str(w), str(t)] for w, t in PatternTagger(tagset="universal").tag(text)
        ],
        "parse_lemmata": str(PatternParser(lemmata=True, relations=True).parse(text)),
        "parse_stts": str(PatternParser(lemmata=True, tagset="stts").parse(text)),
    }


def inflection():
    """Return the output of the bundled inflection functions."""
    from textblob_de.packages import pattern_de as de

    def tenses(form):
        return [list(t) for t in de.tenses(form)]

    return {
        "gender": {w: de.gender(w) for w in NOUNS},
        "pluralize": {w: de.pluralize(w) for w in NOUNS},
        "singularize": {w: de.singularize(w) for w in PLURALS},
        "article": {w: de.article(w, gender=de.gender(w) or de.MALE) for w in NOUNS},
        "lexeme": {w: list(de.lexeme(w)) for w in VERBS},
        "conjugate_past_3sg": {w: de.conjugate(w, de.PAST, 3, de.SINGULAR) for w in VERBS},
        "lemma": {w: de.lemma(w) for w in VERB_FORMS},
        "tenses": {w: tenses(w) for w in VERB_FORMS},
        "predicative": {w: de.predicative(w) for w in ATTRIBUTIVES},
        "attributive": {w: de.attributive(w, gender=de.FEMALE) for w in ADJECTIVES},
        "comparative": {w: de.comparative(w) for w in ADJECTIVES},
        "superlative": {w: de.superlative(w) for w in ADJECTIVES},
    }


def build():
    """Return the complete golden structure for the installed package."""
    data = {
        "texts": {name: analyse(text) for name, text in read_texts()},
        "inflection": inflection(),
    }
    # Through JSON and back: tuples become lists, as in the stored file.
    return json.loads(json.dumps(data))


def dumps(data):
    """Serialise with one line per field, so that a diff shows what changed."""
    lines = ["{"]
    sections = sorted(data)
    for section in sections:
        lines.append(f" {json.dumps(section)}: {{")
        names = sorted(data[section])
        for name in names:
            if section == "inflection":
                value = json.dumps(data[section][name], ensure_ascii=False, sort_keys=True)
                comma = "," if name != names[-1] else ""
                lines.append(f"  {json.dumps(name)}: {value}{comma}")
                continue
            lines.append(f"  {json.dumps(name)}: {{")
            fields = sorted(data[section][name])
            for field in fields:
                value = json.dumps(data[section][name][field], ensure_ascii=False)
                comma = "," if field != fields[-1] else ""
                lines.append(f"   {json.dumps(field)}: {value}{comma}")
            lines.append("  }," if name != names[-1] else "  }")
        lines.append(" }," if section != sections[-1] else " }")
    lines.append("}")
    return "\n".join(lines) + "\n"


def load():
    return json.loads(GOLDEN.read_text(encoding="utf-8"))


_MISSING = "<missing>"


def differences(expected, current):
    """Return a list of ``(section, name, field, expected, current)``.

    Every top-level section is compared. A key that one side lacks is
    reported with the value ``"<missing>"`` on that side.
    """
    found = []
    for section in sorted(set(expected) | set(current)):
        old, new = expected.get(section, {}), current.get(section, {})
        for name in sorted(set(old) | set(new)):
            a, b = old.get(name, _MISSING), new.get(name, _MISSING)
            if not (isinstance(a, dict) and isinstance(b, dict)):
                if a != b:
                    found.append((section, name, "", a, b))
                continue
            for field in sorted(set(a) | set(b)):
                x, y = a.get(field, _MISSING), b.get(field, _MISSING)
                if x != y:
                    found.append((section, name, field, x, y))
    return found


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--write", action="store_true", help="write tests/data/golden.json")
    args = parser.parse_args(argv)

    import textblob_de

    current = build()
    sentences = sum(len(t["sentences"]) for t in current["texts"].values())
    print(
        f"textblob-de {textblob_de.__version__} ({Path(textblob_de.__file__).parent}): "
        f"{len(current['texts'])} texts, {sentences} sentences"
    )
    if args.write:
        # Written next to the file and moved into place, so that an
        # interrupted run cannot leave half a golden file behind.
        temporary = GOLDEN.with_suffix(".json.tmp")
        with open(temporary, "w", encoding="utf-8", newline="\n") as fp:
            fp.write(dumps(current))
        os.replace(temporary, GOLDEN)
        print(f"written: {GOLDEN}")
        return 0
    found = differences(load(), current)
    for section, name, field, old, new in found:
        print(f"{section} / {name} / {field}\n  golden:  {old!r}\n  current: {new!r}")
    print(f"{len(found)} difference(s)")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
