"""What should a single line break mean? The parameter ``newlines`` on simulated layouts.

The sentences of three treebank test files are laid out as a page: sentences
without final punctuation (headings) become lines of their own, the others
flow into paragraphs of five sentences. The page is then measured three
times: one paragraph per line, and hard-wrapped at 62 and at 38 characters.
Reported are false splits / missed boundaries for ``newlines="space"``,
``"auto"`` and ``"break"``.

The layouts are simulated; they are not scanned or typeset text.

    python benchmarks/newlines.py
"""

import re
import textwrap

from sentences import development_sets

FINAL = '.!?…"»«“”’)'
LAYOUTS = [("one paragraph per line", None), ("wrapped at 62", 62), ("wrapped at 38", 38)]
POLICIES = ["space", "auto", "break"]


def page(sentences: list[str], width: int | None) -> str:
    blocks: list[str] = []
    paragraph: list[str] = []

    def flush() -> None:
        if paragraph:
            blocks.append(" ".join(paragraph))
            paragraph.clear()

    for sentence in sentences:
        if sentence[-1] in FINAL:
            paragraph.append(sentence)
            if len(paragraph) == 5:
                flush()
        else:
            flush()
            blocks.append(sentence)
    flush()
    lines: list[str] = []
    for block in blocks:
        if width:
            lines.extend(
                textwrap.wrap(block, width, break_long_words=False, break_on_hyphens=False)
            )
        else:
            lines.append(block)
    return "\n".join(lines)


def cuts(pieces: list[str]) -> set[int]:
    """Sentence ends, counted in characters that are not white space."""
    ends, position = set(), 0
    for piece in pieces:
        position += len(re.sub(r"\s", "", piece))
        ends.add(position)
    ends.discard(position)
    return ends


def main() -> int:
    from textblob_de.tokenizers import NLTKPunktTokenizer

    sets = development_sets()
    print("| Test set | Layout | " + " | ".join(POLICIES) + " |")
    print("|---|---|" + "---|" * len(POLICIES))
    for name in ("GSD", "HDT", "LIT"):
        gold = cuts(sets[name])
        for label, width in LAYOUTS:
            text = page(sets[name], width)
            cells = []
            for policy in POLICIES:
                found = cuts(NLTKPunktTokenizer(newlines=policy).sent_tokenize(text))
                cells.append(f"{len(found - gold)} / {len(gold - found)}")
            print(f"| {name} | {label} | " + " | ".join(cells) + " |")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
