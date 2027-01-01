"""Shared helpers of the audit scripts."""

import re
from importlib.util import find_spec
from pathlib import Path

# A word in which "ue", "ae" or "oe" was wrongly made an umlaut has a "q" without "u"
# (Qülle, beqüm) or an "ü" after a vowel (Feür, Maür). The lexicon and the verb table
# of pattern had 45 entries and 57 forms of this kind.
DAMAGED_UMLAUT = re.compile(r"[Qq](?!u)|[aeiouäöüAEIOUÄÖÜ]ü")
# Words that are written like this.
DAMAGED_UMLAUT_ACCEPTED = {"Waqf", "ausgeübt", "ausgeübte", "geübt", "reüssieren", "speiübel"}


def damaged_umlaut(form: str) -> bool:
    return bool(DAMAGED_UMLAUT.search(form)) and form not in DAMAGED_UMLAUT_ACCEPTED


def package_directory() -> Path:
    """The directory of the installed ``textblob_de`` (the checkout or a wheel)."""
    spec = find_spec("textblob_de")
    if spec is None or spec.origin is None:
        raise SystemExit("textblob_de is not installed")
    return Path(spec.origin).parent


class Findings:
    """Collects the findings of one check; at most ``limit`` examples are kept."""

    def __init__(self, limit: int = 10) -> None:
        self.limit = limit
        self.messages: list[str] = []

    def add(self, rule: str, examples: list[str]) -> None:
        if examples:
            shown = ", ".join(examples[: self.limit])
            more = f" and {len(examples) - self.limit} more" if len(examples) > self.limit else ""
            self.messages.append(f"{rule}: {shown}{more}")
