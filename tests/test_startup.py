"""Start-up and per-blob cost.

``import textblob_de`` imports neither NLTK nor TextBlob, no data file is read
before it is needed, and nothing is read or built a second time for a second
blob.
"""

import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest

import textblob_de
from textblob_de import TextBlobDE
from textblob_de._sentences import _punkt
from textblob_de.packages import pattern_de, pattern_text

TEXT = "Das ist ein schönes Auto. Heute ist der 3. Mai 2014 und Dr. Meier feiert."

# Prints the package's data files that are opened while the code in WORK runs,
# each as often as it is opened.
AUDIT = """
import sys
opened = []
def hook(event, args):
    if event == "open" and isinstance(args[0], str):
        name = args[0].replace("\\\\", "/")
        if "/textblob_de/" in name and name.endswith((".txt", ".xml")):
            opened.append(name.rsplit("/", 1)[1])
PREPARE
sys.addaudithook(hook)
WORK
print(",".join(sorted(opened)))
"""


def run(code):
    result = subprocess.run(
        [sys.executable, "-W", "error", "-c", code],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=None,
    )
    assert result.returncode == 0, result.stderr
    return result.stdout.strip()


def opened_files(work, prepare=""):
    out = run(AUDIT.replace("PREPARE", prepare).replace("WORK", work))
    return out.splitlines()[-1].split(",") if out else []


@pytest.mark.subprocess
def test_import_does_not_import_nltk_or_textblob():
    out = run(
        "import sys, textblob_de\n"
        "print(sorted(m for m in sys.modules if m.split('.')[0] in ('nltk', 'textblob')))\n"
        "print(sorted(m for m in sys.modules if m.startswith('textblob_de')))\n"
        "print(textblob_de.__version__)"
    )
    heavy, own, version = out.splitlines()
    assert heavy == "[]"
    assert own == "['textblob_de']"
    assert version == textblob_de.__version__


@pytest.mark.subprocess
def test_bundled_pattern_functions_need_neither_nltk_nor_textblob():
    out = run(
        "import sys\n"
        "from textblob_de.packages import pattern_de\n"
        "print(pattern_de.conjugate('sein', pattern_de.PRESENT, 2, pattern_de.SINGULAR))\n"
        "print(sorted(m for m in sys.modules if m.split('.')[0] in ('nltk', 'textblob')))"
    )
    assert out.splitlines() == ["bist", "[]"]


def test_every_public_name_is_imported_on_first_use():
    for name in textblob_de.__all__:
        value = getattr(textblob_de, name)
        assert value.__name__ == name
        assert value.__module__ == textblob_de._EXPORTS[name]
    assert sorted(textblob_de._EXPORTS) == sorted(textblob_de.__all__)
    assert set(textblob_de.__all__) <= set(dir(textblob_de))


@pytest.mark.subprocess
def test_from_import_and_star_import():
    out = run(
        "from textblob_de import TextBlobDE, PatternTagger\n"
        "from textblob_de import *\n"
        "print(TextBlobDE.__module__, PatternTagger.__module__, BlobberDE.__name__, "
        "len([n for n in dir() if not n.startswith('_')]))"
    )
    assert out == "textblob_de.blob textblob_de.taggers BlobberDE 13"


@pytest.mark.subprocess
def test_submodules_are_attributes_of_the_package():
    # As before 0.5.0, when the package imported all of them at once.
    out = run(
        "import textblob_de\n"
        "print(textblob_de.blob.TextBlobDE.__name__, textblob_de.tokenizers.__name__, "
        "textblob_de.classifiers.__name__, textblob_de.packages.pattern_de.__name__)"
    )
    assert out == (
        "TextBlobDE textblob_de.tokenizers textblob_de.classifiers textblob_de.ext._pattern.text.de"
    )


def test_an_error_inside_a_dependency_is_not_reported_as_a_missing_name(monkeypatch):
    """Seen in Pyodide 0.27: NLTK failed with an AttributeError while it was imported, and
    ``from textblob_de import TextBlobDE`` said "cannot import name 'TextBlobDE'"."""

    def broken(module):
        raise AttributeError("module 'http.client' has no attribute 'HTTPSConnection'")

    monkeypatch.setattr(textblob_de, "import_module", broken)
    monkeypatch.delitem(vars(textblob_de), "TextBlobDE", raising=False)
    monkeypatch.delitem(vars(textblob_de), "blob", raising=False)
    with pytest.raises(ImportError, match="cannot import textblob_de.blob: module 'http.client'"):
        textblob_de.TextBlobDE  # noqa: B018
    with pytest.raises(ImportError, match="cannot import textblob_de.blob: module 'http.client'"):
        textblob_de.blob  # noqa: B018


def test_unknown_attribute():
    with pytest.raises(AttributeError, match="has no attribute 'nothing'"):
        textblob_de.nothing  # noqa: B018


def test_lazy_modules_list_names_the_modules_of_the_public_names():
    assert sorted(textblob_de.__lazy_modules__) == sorted(set(textblob_de._EXPORTS.values()))


@pytest.mark.subprocess
def test_no_data_file_is_read_at_import():
    assert opened_files("import textblob_de.blob, textblob_de.classifiers") == []


@pytest.mark.subprocess
def test_data_files_are_read_on_first_use_and_only_once():
    work = (
        f"b = TextBlobDE({TEXT!r})\n"
        "_ = b.sentences, b.tokens, b.words, b.tags, b.noun_phrases, b.sentiment, b.parse()\n"
        "_ = b.words.lemmatize()\n"
    )
    first = opened_files("from textblob_de import TextBlobDE\n" + work)
    assert first == [
        "de-abbreviations.txt",
        "de-context.txt",
        "de-lexicon.txt",
        "de-morphology.txt",
        "de-sentiment.xml",
        "de-verbs.txt",
    ]
    # a second and third blob, after the first one did all of the above
    second = opened_files(work + work, prepare="from textblob_de import TextBlobDE\n" + work)
    assert second == []


@pytest.mark.subprocess
def test_data_files_are_read_once_when_threads_start_together():
    work = (
        "import threading\n"
        "from textblob_de import TextBlobDE\n"
        "start = threading.Barrier(8)\n"
        "results = []\n"
        "def job():\n"
        "    start.wait()\n"
        f"    b = TextBlobDE({TEXT!r})\n"
        "    results.append((b.tags, b.noun_phrases, b.sentiment, b.words.lemmatize()))\n"
        "threads = [threading.Thread(target=job) for _ in range(8)]\n"
        "for thread in threads: thread.start()\n"
        "for thread in threads: thread.join()\n"
        "assert len(results) == 8 and all(r == results[0] for r in results), results\n"
    )
    assert opened_files(work) == [
        "de-abbreviations.txt",
        "de-context.txt",
        "de-lexicon.txt",
        "de-morphology.txt",
        "de-sentiment.xml",
        "de-verbs.txt",
    ]


def test_tokenizer_and_verb_table_are_shared():
    one, two = TextBlobDE(TEXT), TextBlobDE(TEXT)
    assert _punkt(one.tokenizer.sent_tok.abbreviations) is _punkt(
        two.tokenizer.sent_tok.abbreviations
    )
    assert _punkt.cache_info().currsize >= 1
    assert one.np_extractor.verb_morphology is pattern_de.inflect.verbs
    assert two.np_extractor.verb_morphology is pattern_de.inflect.verbs


def test_verb_forms_of_the_extractor_come_from_the_shared_table():
    """Every line of the verb file counts, also a second line for the same infinitive."""
    from textblob_de.np_extractors import _get_verb_lexicon

    lexicon = _get_verb_lexicon()
    assert lexicon is _get_verb_lexicon()
    rows = pattern_de.inflect.verbs.rows
    assert len(rows) > len(pattern_de.inflect.verbs)
    assert sum(len(forms) for forms in lexicon.values()) > 20000
    assert "ging" in lexicon["g"] and "gegangen" in lexicon["g"]


def test_a_second_blob_costs_less_than_a_millisecond():
    """The acceptance value of work package 5 (measured: 0.02 ms).

    The fastest of many single calls counts, and the test stops at the first
    call under the limit, so that a busy machine does not fail it.
    """
    TextBlobDE(TEXT).sentences  # noqa: B018  (everything is loaded now)
    fastest = float("inf")
    for _ in range(2000):
        start = time.perf_counter()
        TextBlobDE(TEXT)
        fastest = min(fastest, time.perf_counter() - start)
        if fastest < 0.001:
            break
    assert fastest < 0.001


def test_every_module_of_the_package_is_an_attribute():
    directory = Path(textblob_de.__file__).parent
    modules = {path.stem for path in directory.glob("*.py")} - {"__init__"}
    packages = {path.parent.name for path in directory.glob("*/__init__.py")}
    assert modules | packages == set(textblob_de._SUBMODULES)
    assert textblob_de._sentences.SentenceSplitter.__name__ == "SentenceSplitter"


# --- lazy containers of the bundled pattern code ---------------------------------------


class SlowTable(pattern_text.lazydict):
    """A table that takes a while to load and counts how often it is loaded."""

    def __init__(self, fail=0):
        self.loads = 0
        self.fail = fail

    def load(self):
        self.loads += 1
        dict.__setitem__(self, "first", 1)
        time.sleep(0.05)
        if self.loads <= self.fail:
            raise OSError("cannot read")
        dict.__setitem__(self, "last", 2)


class SlowList(pattern_text.lazylist):
    def __init__(self):
        self.loads = 0

    def load(self):
        self.loads += 1
        list.append(self, "first")
        time.sleep(0.05)
        list.append(self, "last")


@pytest.mark.threads
@pytest.mark.parametrize("container", [SlowTable, SlowList])
def test_lazy_container_is_complete_for_every_thread(container):
    table = container()
    start = threading.Barrier(6)
    seen = []

    def job():
        start.wait()
        seen.append(("last" in table, len(table)))

    threads = [threading.Thread(target=job) for _ in range(6)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert seen == [(True, 2)] * 6
    assert table.loads == 1


def test_lazy_container_loads_again_after_a_failed_load():
    table = SlowTable(fail=1)
    with pytest.raises(OSError, match="cannot read"):
        len(table)
    assert dict.__len__(table) == 0
    assert len(table) == 2
    assert table.loads == 2
