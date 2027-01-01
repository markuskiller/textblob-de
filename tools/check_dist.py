"""Check the content of the built sdist and wheel in ``dist/``.

The wheel must hold exactly the files listed below: the package's modules,
the bundled pattern code, the data files and the licence files. The sdist
must hold the sources, tests and docs, and nothing from ``benchmarks/`` or
``.local/``. Run after ``uv build`` (or ``python -m build``)::

    python tools/check_dist.py
"""

import sys
import tarfile
import zipfile
from pathlib import Path

DIST = Path(__file__).resolve().parent.parent / "dist"

WHEEL_PACKAGE_FILES = {
    "textblob_de/__init__.py",
    "textblob_de/_sentences.py",
    "textblob_de/base.py",
    "textblob_de/blob.py",
    "textblob_de/classifiers.py",
    "textblob_de/lemmatizers.py",
    "textblob_de/np_extractors.py",
    "textblob_de/packages.py",
    "textblob_de/parsers.py",
    "textblob_de/py.typed",
    "textblob_de/sentiments.py",
    "textblob_de/taggers.py",
    "textblob_de/tokenizers.py",
    "textblob_de/data/LICENSES.md",
    "textblob_de/data/de-abbreviations.txt",
    "textblob_de/data/de-sentiment.xml",
    "textblob_de/ext/__init__.py",
    "textblob_de/ext/_pattern/__init__.py",
    "textblob_de/ext/_pattern/text/__init__.py",
    "textblob_de/ext/_pattern/text/tree.py",
    "textblob_de/ext/_pattern/text/de/__init__.py",
    "textblob_de/ext/_pattern/text/de/__main__.py",
    "textblob_de/ext/_pattern/text/de/inflect.py",
    "textblob_de/ext/_pattern/text/de/de-context.txt",
    "textblob_de/ext/_pattern/text/de/de-frequency.txt",
    "textblob_de/ext/_pattern/text/de/de-lexicon.txt",
    "textblob_de/ext/_pattern/text/de/de-morphology.txt",
    "textblob_de/ext/_pattern/text/de/de-verbs.txt",
}
WHEEL_LICENSE_FILES = {"licenses/LICENSE", "licenses/NOTICE", "licenses/LICENSES/Apache-2.0.txt"}
WHEEL_METADATA_FILES = {"METADATA", "WHEEL", "RECORD"}

SDIST_REQUIRED = {
    "pyproject.toml",
    "README.md",
    "CHANGELOG.md",
    "LICENSE",
    "NOTICE",
    "LICENSES/Apache-2.0.txt",
    "src/textblob_de/__init__.py",
    "src/textblob_de/data/de-sentiment.xml",
    "tests/test_golden.py",
    "tests/data/golden.json",
    "docs/src/conf.py",
}
SDIST_FORBIDDEN_TOP = {"benchmarks", ".local", ".venv", "dist", ".github"}
MAX_WHEEL_BYTES = 5 * 1024 * 1024


def check_wheel(path):
    errors = []
    with zipfile.ZipFile(path) as wheel:
        names = {name for name in wheel.namelist() if not name.endswith("/")}
    package = {name for name in names if name.startswith("textblob_de/")}
    dist_info = {name.split("/", 1)[1] for name in names if ".dist-info/" in name}
    if package != WHEEL_PACKAGE_FILES:
        errors.append(
            f"package files: missing {sorted(WHEEL_PACKAGE_FILES - package)}, unexpected {sorted(package - WHEEL_PACKAGE_FILES)}"
        )
    expected = WHEEL_LICENSE_FILES | WHEEL_METADATA_FILES
    if dist_info != expected:
        errors.append(
            f"dist-info files: missing {sorted(expected - dist_info)}, unexpected {sorted(dist_info - expected)}"
        )
    other = names - package - {name for name in names if ".dist-info/" in name}
    if other:
        errors.append(f"files outside the package: {sorted(other)}")
    if path.stat().st_size > MAX_WHEEL_BYTES:
        errors.append(f"wheel is larger than 5 MB: {path.stat().st_size} bytes")
    return errors


def check_sdist(path):
    errors = []
    with tarfile.open(path) as sdist:
        names = {
            member.name.split("/", 1)[1]
            for member in sdist.getmembers()
            if member.isfile() and "/" in member.name
        }
    missing = SDIST_REQUIRED - names
    if missing:
        errors.append(f"missing in sdist: {sorted(missing)}")
    forbidden = sorted(
        name
        for name in names
        if name.split("/")[0] in SDIST_FORBIDDEN_TOP
        or "__pycache__" in name
        or name.endswith(".pyc")
    )
    if forbidden:
        errors.append(f"must not be in sdist: {forbidden[:10]}")
    return errors


def main():
    wheels, sdists = sorted(DIST.glob("*.whl")), sorted(DIST.glob("*.tar.gz"))
    errors = []
    if len(wheels) != 1 or len(sdists) != 1:
        errors.append(
            f"expected one wheel and one sdist in dist/, found {len(wheels)} and {len(sdists)}"
        )
    for wheel in wheels:
        errors += [f"{wheel.name}: {e}" for e in check_wheel(wheel)]
    for sdist in sdists:
        errors += [f"{sdist.name}: {e}" for e in check_sdist(sdist)]
    for error in errors:
        print("ERROR " + error)
    if not errors:
        print(f"OK: {wheels[0].name} ({wheels[0].stat().st_size} bytes), {sdists[0].name}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
