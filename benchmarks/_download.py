"""Fetch benchmark files: fixed addresses, SHA-256 values, safe writes.

Used by ``fetch_ud.py`` and ``fetch_sentiment.py``. A file is written to a
temporary file in the target directory first and moved to its name only after
its SHA-256 value matches, so an interrupted or altered download never becomes
a benchmark file. A server that stops answering ends the command after a time
limit. A file that is already there is checked against the same
value.
"""

import hashlib
import os
import tempfile
import urllib.error
import urllib.request
from collections.abc import Iterable
from pathlib import Path

TIMEOUT = 60  # seconds without an answer, when connecting and for each block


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
        try:
            with (
                os.fdopen(handle, "wb") as file,
                urllib.request.urlopen(url, timeout=TIMEOUT) as response,  # noqa: S310
            ):
                for block in iter(lambda: response.read(1 << 20), b""):
                    file.write(block)
        except TimeoutError as error:
            raise SystemExit(
                f"{destination.name}: no answer from the server for {TIMEOUT} seconds; "
                "nothing was written, run the command again"
            ) from error
        except (urllib.error.URLError, OSError) as error:
            raise SystemExit(f"{destination.name}: download failed ({error})") from error
        found = sha256(temporary)
        if found != expected:
            raise SystemExit(f"{destination.name}: SHA-256 is {found}, expected {expected}")
        os.replace(temporary, destination)
    finally:
        temporary.unlink(missing_ok=True)


def fetch(files: Iterable[tuple[str, str, str]], target: Path) -> int:
    """Fetch ``(name, url, sha256)`` into ``target``; 1 if a present file differs."""
    status = 0
    for name, url, expected in files:
        destination = target / name
        if destination.is_file():
            if sha256(destination) == expected:
                print(f"present  {name}")
            else:
                print(f"DIFFERS  {name}: not the expected file; remove it and run again")
                status = 1
            continue
        print(f"fetching {name}")
        destination.parent.mkdir(parents=True, exist_ok=True)
        download(url, destination, expected)
    return status
