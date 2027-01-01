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
