"""Start-up and per-blob cost.

``import textblob_de`` imports neither NLTK nor TextBlob, no data file is read
before it is needed, and nothing is read or built a second time for a second
blob.
"""

import subprocess
import sys
import timeit

import pytest

import textblob_de
from textblob_de import TextBlobDE
from textblob_de._sentences import _punkt
from textblob_de.packages import pattern_de

TEXT = "Das ist ein schönes Auto. Heute ist der 3. Mai 2014 und Dr. Meier feiert."

# Prints the package's data files that are opened while the code in WORK runs.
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
print(",".join(sorted(set(opened))))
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


def test_from_import_and_star_import():
    out = run(
        "from textblob_de import TextBlobDE, PatternTagger\n"
        "from textblob_de import *\n"
        "print(TextBlobDE.__module__, PatternTagger.__module__, BlobberDE.__name__, "
        "len([n for n in dir() if not n.startswith('_')]))"
    )
    assert out == "textblob_de.blob textblob_de.taggers BlobberDE 12"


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


def test_unknown_attribute():
    with pytest.raises(AttributeError, match="has no attribute 'nothing'"):
        textblob_de.nothing  # noqa: B018


def test_lazy_modules_list_names_the_modules_of_the_public_names():
    assert sorted(textblob_de.__lazy_modules__) == sorted(set(textblob_de._EXPORTS.values()))


def test_no_data_file_is_read_at_import():
    assert opened_files("import textblob_de.blob, textblob_de.classifiers") == []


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


def test_tokenizer_and_verb_table_are_shared():
    one, two = TextBlobDE(TEXT), TextBlobDE(TEXT)
    assert _punkt(one.tokenizer.sent_tok.abbreviations) is _punkt(
        two.tokenizer.sent_tok.abbreviations
    )
    assert _punkt.cache_info().currsize >= 1
    assert one.np_extractor.verb_morphology is pattern_de.inflect.verbs
    assert two.np_extractor.verb_morphology is pattern_de.inflect.verbs


def test_a_second_blob_costs_less_than_a_millisecond():
    TextBlobDE(TEXT).sentences  # noqa: B018  (everything is loaded now)
    seconds = min(timeit.repeat(lambda: TextBlobDE(TEXT), number=200, repeat=5)) / 200
    assert seconds < 0.001
