"""The measuring scripts in ``benchmarks/`` (not part of the sdist or the wheel)."""

import importlib.util
from pathlib import Path

import pytest

from textblob_de import _sentences
from textblob_de.tokenizers import NLTKPunktTokenizer

SCRIPT = Path(__file__).resolve().parent.parent / "benchmarks" / "sentences.py"

pytestmark = pytest.mark.skipif(
    not SCRIPT.is_file(), reason="benchmarks/ is only in a checkout, not in the sdist"
)


@pytest.fixture(scope="module")
def benchmark():
    spec = importlib.util.spec_from_file_location("benchmark_sentences", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_rules_switched_off_only_inside_the_block(benchmark):
    ordinal = "Sie geht in die 8. Klasse."
    starter = "Wir kaufen Brot, Käse usw. Der Laden ist klein."
    before = (_sentences._R3_PREVIOUS, _sentences.SENTENCE_STARTERS)
    assert NLTKPunktTokenizer().sent_tokenize(ordinal) == [ordinal]
    assert len(NLTKPunktTokenizer().sent_tokenize(starter)) == 2

    with benchmark.rules_switched_off(["R3", "R8"]):
        assert len(NLTKPunktTokenizer().sent_tokenize(ordinal)) == 2
        assert NLTKPunktTokenizer().sent_tokenize(starter) == [starter]

    assert (_sentences._R3_PREVIOUS, _sentences.SENTENCE_STARTERS) == before
    assert NLTKPunktTokenizer().sent_tokenize(ordinal) == [ordinal]
    assert len(NLTKPunktTokenizer().sent_tokenize(starter)) == 2


def test_rules_are_put_back_after_an_error(benchmark):
    before = (_sentences._R3_PREVIOUS, _sentences.SENTENCE_STARTERS)
    with pytest.raises(RuntimeError), benchmark.rules_switched_off(["R3", "R8"]):
        raise RuntimeError("measurement failed")
    assert (_sentences._R3_PREVIOUS, _sentences.SENTENCE_STARTERS) == before


def test_unknown_rule(benchmark):
    with pytest.raises(ValueError, match="unknown rules"), benchmark.rules_switched_off(["R9"]):
        pass


def test_sentiment_benchmark_passes_options_to_the_analyzer(monkeypatch):
    monkeypatch.syspath_prepend(str(SCRIPT.parent))
    spec = importlib.util.spec_from_file_location(
        "benchmark_sentiment", SCRIPT.parent / "sentiment.py"
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert module.parse_options([]) == {}
    assert module.parse_options(["lemmatize=false", "threshold=0.5"]) == {
        "lemmatize": False,
        "threshold": 0.5,
    }
    assert module.polarity_function("LexiconAnalyzer")("Das ist nicht gut.") == -1.0
    assert module.polarity_function("LexiconAnalyzer", {"negation": False})("nicht gut") == 1.0
    assert module.polarity_function("pattern")("Das ist gut.") == 1.0


@pytest.fixture(scope="module")
def words():
    spec = importlib.util.spec_from_file_location("benchmark_words", SCRIPT.parent / "words.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


CONLLU = """# sent_id = 1
# text = Er geht zum Haus.
1\tEr\ter\tPRON\tPPER\t_\t2\tnsubj\t_\t_
2\tgeht\tgehen\tVERB\tVVFIN\t_\t0\troot\t_\t_
3-4\tzum\t_\t_\t_\t_\t_\t_\t_\t_
3\tzu\tzu\tADP\tAPPR\t_\t5\tcase\t_\t_
4\tdem\tder\tDET\tART\t_\t5\tdet\t_\t_
5\tHaus\tHaus\tNOUN\tNN\t_\t2\tobl\t_\tSpaceAfter=No
5.1\tist\tsein\tAUX\tVAFIN\t_\t_\t_\t_\t_
6\t.\t.\tPUNCT\t$.\t_\t2\tpunct\t_\t_

# sent_id = 2
# text = Ja!
1\tJa\tja\tPART\tPTKANT\t_\t0\troot\t_\tSpaceAfter=No
2\t!\t!\tPUNCT\t$.\t_\t1\tpunct\t_\t_

"""


def test_word_benchmark_reads_tokens_as_written(words, tmp_path):
    path = tmp_path / "test.conllu"
    path.write_text(CONLLU, encoding="utf-8")
    # The multiword token is one token; its parts and the empty node are left out.
    assert words.read_conllu(path) == [
        ("Er geht zum Haus.", ["Er", "geht", "zum", "Haus", "."]),
        ("Ja!", ["Ja", "!"]),
    ]
    assert words.read_conllu(path, limit=1) == [
        ("Er geht zum Haus.", ["Er", "geht", "zum", "Haus", "."])
    ]


def test_word_benchmark_compares_positions(words):
    text = "Er geht zum Haus."
    gold = ["Er", "geht", "zum", "Haus", "."]
    assert words.spans(text, gold) == {(0, 2), (3, 7), (8, 11), (12, 16), (16, 17)}
    # The same word twice is found at its two places, in order.
    assert words.spans("da da", ["da", "da"]) == {(0, 2), (3, 5)}

    perfect = words.score(lambda text: gold, [(text, gold)])
    assert (perfect["f1"], perfect["extra"], perfect["missed"], perfect["tokens"]) == (
        1.0,
        0,
        0,
        5,
    )
    # "Haus." in one piece: two gold tokens are missed, one token is extra.
    glued = words.score(lambda text: text.split(), [(text, gold)])
    assert (glued["extra"], glued["missed"]) == (1, 2)
    assert glued["f1"] == round(2 * (3 / 4) * (3 / 5) / (3 / 4 + 3 / 5), 4)


def test_word_benchmark_of_the_default_tokenizer(words):
    from textblob_de.tokenizers import NLTKPunktTokenizer

    tokenizer = NLTKPunktTokenizer()
    text = "Er geht zum Haus."
    result = words.score(
        lambda text: list(tokenizer.tokenize(text)), [(text, ["Er", "geht", "zum", "Haus", "."])]
    )
    assert result["f1"] == 1.0
