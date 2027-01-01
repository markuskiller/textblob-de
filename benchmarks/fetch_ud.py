"""Download the Universal Dependencies German files used by the benchmarks.

The files are data for measuring. They are licensed CC BY-SA 4.0 (GSD, PUD,
LIT) and CC BY-SA 4.0 (HDT) and are *not* part of this repository or of the
package: they go to ``benchmarks/data/ud`` (ignored by git), or to the
directory named in the environment variable ``UD_DIR``. Nothing from them is
copied into the bundled data.

    python benchmarks/fetch_ud.py
"""

import os
import urllib.request
from pathlib import Path

BASE = "https://raw.githubusercontent.com/UniversalDependencies"
FILES = [
    "UD_German-GSD/master/de_gsd-ud-test.conllu",
    "UD_German-GSD/master/de_gsd-ud-train.conllu",
    "UD_German-HDT/master/de_hdt-ud-test.conllu",
    "UD_German-HDT/master/de_hdt-ud-train-a-1.conllu",
    "UD_German-PUD/master/de_pud-ud-test.conllu",
    "UD_German-LIT/master/de_lit-ud-test.conllu",
]


def main() -> int:
    default = Path(__file__).resolve().parent / "data" / "ud"
    target = Path(os.environ.get("UD_DIR", default))
    target.mkdir(parents=True, exist_ok=True)
    for name in FILES:
        destination = target / name.rsplit("/", 1)[1]
        if destination.is_file():
            print(f"present  {destination.name}")
            continue
        print(f"fetching {destination.name}")
        with urllib.request.urlopen(f"{BASE}/{name}") as response:  # noqa: S310
            destination.write_bytes(response.read())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
