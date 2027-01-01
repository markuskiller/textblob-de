"""Download the Universal Dependencies German files used by the benchmarks.

The files are data for measuring. They are licensed CC BY-SA 4.0 (GSD, PUD,
LIT) and CC BY-SA 4.0 (HDT) and are *not* part of this repository or of the
package: they go to ``benchmarks/data/ud`` (ignored by git), or to the
directory named in the environment variable ``UD_DIR``. Nothing from them is
copied into the bundled data.

The files are those of release 2.19 of Universal Dependencies (tag ``r2.19``
of each treebank repository). Each file is compared with the SHA-256 value
below, after a download and when it is already there, so that the figures in
``benchmarks/results`` always belong to the same text (see ``_download.py``).

    python benchmarks/fetch_ud.py
"""

import os
from pathlib import Path

from _download import fetch

BASE = "https://raw.githubusercontent.com/UniversalDependencies"
RELEASE = "r2.19"
FILES = {
    "UD_German-GSD/de_gsd-ud-test.conllu": (
        "595070aa50b706a91dc66f17c296f7a9a25cbc75269f177c27680fb1c21528ab"
    ),
    "UD_German-GSD/de_gsd-ud-train.conllu": (
        "6cb1b600029292fb7bf60531a1d6d7824544791d732c0f7abae8102a2ac337bf"
    ),
    "UD_German-HDT/de_hdt-ud-test.conllu": (
        "ebfc12668fdd968cc470169443216417364b1111abf6a79f2ba36df5a9976ada"
    ),
    "UD_German-HDT/de_hdt-ud-train-a-1.conllu": (
        "e247ee17f5dc48f8e1cee652419838f278c3bbe77ade475711e688ba6e7c0921"
    ),
    "UD_German-PUD/de_pud-ud-test.conllu": (
        "ddb5869a9ea750fffcc1f8f4ce1fbddc4ab51d5c200443b7be066b984db43338"
    ),
    "UD_German-LIT/de_lit-ud-test.conllu": (
        "2c022e52dfb80a6e596ce473039e336dad5f6fdf59e52004b6afb53fc4451137"
    ),
}


def main() -> int:
    default = Path(__file__).resolve().parent / "data" / "ud"
    files = []
    for name, value in FILES.items():
        repository, file_name = name.split("/")
        files.append((file_name, f"{BASE}/{repository}/{RELEASE}/{file_name}", value))
    return fetch(files, Path(os.environ.get("UD_DIR", default)))


if __name__ == "__main__":
    raise SystemExit(main())
