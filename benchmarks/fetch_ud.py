"""Download the Universal Dependencies German files used by the benchmarks.

The files are data for measuring. They are licensed CC BY-SA 4.0 (GSD, PUD,
LIT) and CC BY-SA 4.0 (HDT) and are *not* part of this repository or of the
package: they go to ``benchmarks/data/ud`` (ignored by git), or to the
directory named in the environment variable ``UD_DIR``. Nothing from them is
copied into the bundled data.

The files are those of release 2.19 of Universal Dependencies (tag ``r2.19``
of each treebank repository). Each file is compared with the SHA-256 value
below, after a download and when it is already there, so that the figures in
``benchmarks/results`` always belong to the same text. A download is written
to a temporary file first and only then moved to its place.

    python benchmarks/fetch_ud.py
"""

import hashlib
import os
import tempfile
import urllib.request
from pathlib import Path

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


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as file:
        for block in iter(lambda: file.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def download(url: str, destination: Path, expected: str) -> None:
    """Fetch to a temporary file in the same directory, check it, then move it."""
    handle, name = tempfile.mkstemp(dir=destination.parent, suffix=".part")
    temporary = Path(name)
    try:
        with os.fdopen(handle, "wb") as file, urllib.request.urlopen(url) as response:  # noqa: S310
            for block in iter(lambda: response.read(1 << 20), b""):
                file.write(block)
        found = sha256(temporary)
        if found != expected:
            raise SystemExit(f"{destination.name}: SHA-256 is {found}, expected {expected}")
        os.replace(temporary, destination)
    finally:
        temporary.unlink(missing_ok=True)


def main() -> int:
    default = Path(__file__).resolve().parent / "data" / "ud"
    target = Path(os.environ.get("UD_DIR", default))
    target.mkdir(parents=True, exist_ok=True)
    status = 0
    for name, expected in FILES.items():
        repository, file_name = name.split("/")
        destination = target / file_name
        if destination.is_file():
            if sha256(destination) == expected:
                print(f"present  {file_name}")
            else:
                print(f"DIFFERS  {file_name}: not the file of release {RELEASE}; remove it")
                status = 1
            continue
        print(f"fetching {file_name}")
        download(f"{BASE}/{repository}/{RELEASE}/{file_name}", destination, expected)
    return status


if __name__ == "__main__":
    raise SystemExit(main())
