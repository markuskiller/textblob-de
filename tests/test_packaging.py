"""The installed distribution holds its data files and its licence files."""

import re
from importlib import metadata
from pathlib import Path

import pytest

import textblob_de

PACKAGE = Path(textblob_de.__file__).resolve().parent

DATA_FILES = [
    "data/de-abbreviations.txt",
    "data/de-sentiment.xml",
    "data/LICENSES.md",
    "ext/_pattern/text/de/de-context.txt",
    "ext/_pattern/text/de/de-frequency.txt",
    "ext/_pattern/text/de/de-lexicon.txt",
    "ext/_pattern/text/de/de-morphology.txt",
    "ext/_pattern/text/de/de-verbs.txt",
]


def distribution_files():
    return {str(path).replace("\\", "/") for path in metadata.files("textblob-de")}


def test_data_files_are_installed():
    for name in DATA_FILES:
        path = PACKAGE / name
        assert path.is_file(), name
        assert path.stat().st_size > 1000, name


def test_every_data_file_is_listed_in_licenses_md():
    listed = (PACKAGE / "data" / "LICENSES.md").read_text(encoding="utf-8")
    found = sorted(
        path.relative_to(PACKAGE).as_posix()
        for path in PACKAGE.rglob("*")
        if path.suffix in (".txt", ".xml", ".json", ".tsv", ".csv")
    )
    assert found == sorted(name for name in DATA_FILES if not name.endswith(".md"))
    for name in found:
        assert f"`{name}`" in listed, name


def test_licence_files_are_installed():
    files = distribution_files()
    for name in ("LICENSE", "NOTICE", "LICENSES/Apache-2.0.txt"):
        assert any(f.endswith(".dist-info/licenses/" + name) for f in files), name


def test_licence_metadata():
    meta = metadata.metadata("textblob-de")
    assert meta["License-Expression"] == "MIT AND BSD-3-Clause AND Apache-2.0"
    assert sorted(meta.get_all("License-File")) == ["LICENSE", "LICENSES/Apache-2.0.txt", "NOTICE"]
    assert meta["Requires-Python"] == ">=3.10"


def test_the_only_dependency_is_textblob():
    requires = metadata.requires("textblob-de") or []
    runtime = [r for r in requires if "extra ==" not in r]
    assert len(runtime) == 1
    assert re.match(r"textblob\b", runtime[0])


def test_version_is_the_single_source():
    assert metadata.version("textblob-de") == textblob_de.__version__


def test_typed_marker_is_installed():
    assert (PACKAGE / "py.typed").is_file()


@pytest.mark.subprocess
def test_import_leaves_sys_path_and_top_level_modules_alone():
    import subprocess
    import sys

    code = (
        "import sys; before = list(sys.path); import textblob_de; "
        "assert sys.path == before, 'sys.path was changed'; "
        "bad = [m for m in sys.modules if m.split('.')[0] in ('_pattern', 'pattern')]; "
        "assert not bad, bad"
    )
    subprocess.run([sys.executable, "-W", "error", "-c", code], check=True)
