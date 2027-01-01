"""Shared helpers of the audit scripts."""

from importlib.util import find_spec
from pathlib import Path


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
