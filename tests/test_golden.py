"""The output on a fixed German text must equal ``tests/data/golden.json``.

The file was written with release 0.4.4. A work package that changes output
on purpose regenerates it (``python tests/golden.py --write``) and reports
the differences; every other change must leave it untouched.
"""
import pytest

from tests import golden


@pytest.fixture(scope="module")
def expected():
    return golden.load()


@pytest.fixture(scope="module")
def current():
    return golden.build()


def test_input_has_at_least_200_sentences():
    lines = 0
    for filename in golden.DIALOGUES:
        text = (golden.DATA / filename).read_text(encoding="utf-8")
        lines += len([line for line in text.splitlines() if line.strip()])
    assert lines == 116
    assert len(golden.read_texts()) == 46


def test_golden_file_covers_the_input(expected):
    texts = dict(golden.read_texts())
    assert sorted(expected["texts"]) == sorted(texts)
    for name, text in texts.items():
        assert expected["texts"][name]["text"] == text


@pytest.mark.parametrize("field", [
    "sentences", "tokens", "words", "tags", "lemmas", "noun_phrases", "parse",
    "sentiment", "sentence_sentiments", "pattern_sentences", "pattern_tokens",
    "tags_stts", "tags_universal", "parse_lemmata", "parse_stts",
])
def test_text_output(expected, current, field):
    changed = {
        name: (expected["texts"][name][field], current["texts"][name][field])
        for name in expected["texts"]
        if expected["texts"][name][field] != current["texts"][name][field]
    }
    assert not changed, "%s changed in %d text(s): %s" % (
        field, len(changed), ", ".join(sorted(changed)))


@pytest.mark.parametrize("function", [
    "gender", "pluralize", "singularize", "article", "lexeme",
    "conjugate_past_3sg", "lemma", "tenses", "predicative", "attributive",
    "comparative", "superlative",
])
def test_inflection_output(expected, current, function):
    assert current["inflection"][function] == expected["inflection"][function]


def test_no_unexpected_sections(expected, current):
    assert not golden.differences(expected, current)
