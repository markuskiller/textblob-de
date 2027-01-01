"""Check the content of the built sdist and wheel in ``dist/``.

The wheel must hold exactly the files listed below: the package's modules,
the bundled pattern code, the data files and the licence files, under one
``.dist-info`` directory.

The sdist must hold exactly the files that git tracks under the paths of
``[tool.hatch.build.targets.sdist]`` in ``pyproject.toml``, plus the files the
build backend always adds. So a file that is missing, a file that is not
tracked and anything from ``benchmarks/`` or ``.local/`` is an error. Outside
a git checkout only a list of required and forbidden files can be checked;
the script says so. Run after ``uv build`` (or ``python -m build``)::

    python tools/check_dist.py
"""

import subprocess
import sys
import tarfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"

WHEEL_PACKAGE_FILES = {
    "textblob_de/__init__.py",
    "textblob_de/_sentences.py",
    "textblob_de/base.py",
    "textblob_de/blob.py",
    "textblob_de/classifiers.py",
    "textblob_de/lemmatizers.py",
    "textblob_de/lexicon_sentiment.py",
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

# [tool.hatch.build.targets.sdist] include, and what hatchling always adds.
SDIST_INCLUDED_DIRECTORIES = ("src/", "tests/", "docs/", "tools/")
SDIST_INCLUDED_FILES = {"README.md", "CHANGELOG.md", "AUTHORS.md", "CONTRIBUTING.md", "AGENTS.md"}
SDIST_ALWAYS = {
    ".gitignore",
    "LICENSE",
    "LICENSES/Apache-2.0.txt",
    "NOTICE",
    "PKG-INFO",
    "pyproject.toml",
}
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
    "docs/conf.py",
    "docs/build.py",
    "docs/casts.json",
    "docs/en/index.md",
    "tools/record_casts.py",
    "tools/check_handbook.py",
}
SDIST_FORBIDDEN_TOP = {"benchmarks", ".local", ".venv", "dist", ".github"}
MAX_WHEEL_BYTES = 5 * 1024 * 1024


def check_wheel(path):
    errors = []
    with zipfile.ZipFile(path) as wheel:
        listed = [name for name in wheel.namelist() if not name.endswith("/")]
    names = set(listed)
    if len(listed) != len(names):
        errors.append(f"files listed twice: {sorted(n for n in names if listed.count(n) > 1)}")
    package = {name for name in names if name.startswith("textblob_de/")}
    roots = sorted({name.split("/")[0] for name in names if ".dist-info/" in name})
    if package != WHEEL_PACKAGE_FILES:
        errors.append(
            f"package files: missing {sorted(WHEEL_PACKAGE_FILES - package)}, "
            f"unexpected {sorted(package - WHEEL_PACKAGE_FILES)}"
        )
    if len(roots) != 1:
        errors.append(f"expected one .dist-info directory, found {roots}")
    expected = {
        f"{root}/{name}"
        for root in roots[:1]
        for name in WHEEL_LICENSE_FILES | WHEEL_METADATA_FILES
    }
    dist_info = {name for name in names if ".dist-info/" in name}
    if dist_info != expected:
        errors.append(
            f"dist-info files: missing {sorted(expected - dist_info)}, "
            f"unexpected {sorted(dist_info - expected)}"
        )
    other = names - package - dist_info
    if other:
        errors.append(f"files outside the package: {sorted(other)}")
    if path.stat().st_size > MAX_WHEEL_BYTES:
        errors.append(f"wheel is larger than 5 MB: {path.stat().st_size} bytes")
    return errors


def tracked_files():
    """The files git tracks, or None outside a git checkout."""
    try:
        result = subprocess.run(
            ["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, check=True, text=True
        )
    except (OSError, subprocess.CalledProcessError):
        return None
    return {name for name in result.stdout.split("\0") if name}


def expected_sdist_files(tracked):
    return SDIST_ALWAYS | {
        name
        for name in tracked
        if name.startswith(SDIST_INCLUDED_DIRECTORIES) or name in SDIST_INCLUDED_FILES
    }


def check_sdist(path, tracked):
    errors = []
    with tarfile.open(path) as sdist:
        members = [member.name for member in sdist.getmembers() if member.isfile()]
    roots = sorted({name.split("/")[0] for name in members})
    if len(roots) != 1:
        errors.append(f"expected one top directory in the sdist, found {roots}")
    listed = [name.split("/", 1)[1] for name in members if "/" in name]
    names = set(listed)
    if len(listed) != len(names):
        errors.append(f"files listed twice: {sorted(n for n in names if listed.count(n) > 1)}")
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
    if tracked is not None:
        expected = expected_sdist_files(tracked)
        if names != expected:
            errors.append(
                f"sdist differs from the tracked files: missing {sorted(expected - names)[:10]}, "
                f"unexpected {sorted(names - expected)[:10]}"
            )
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
    tracked = tracked_files()
    if tracked is None:
        print("NOTE not a git checkout: the sdist is checked against the short list only")
    for sdist in sdists:
        errors += [f"{sdist.name}: {e}" for e in check_sdist(sdist, tracked)]
    for error in errors:
        print("ERROR " + error)
    if not errors:
        print(f"OK: {wheels[0].name} ({wheels[0].stat().st_size} bytes), {sdists[0].name}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
