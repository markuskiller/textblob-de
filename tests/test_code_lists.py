"""Corrections of the German word lists that are written in the code (0.5.0)."""

import pytest

from textblob_de import PatternParser, Word
from textblob_de.ext._pattern.text import de as pattern_de
from textblob_de.ext._pattern.text.de import inflect


class TestPluralAndSingular:
    """The rule for "-rau" was written "raün"."""

    @pytest.mark.parametrize(
        ("singular", "plural"),
        [("Frau", "Frauen"), ("Hausfrau", "Hausfrauen"), ("Ehefrau", "Ehefrauen")],
    )
    def test_plural_of_frau(self, singular, plural):
        assert pattern_de.pluralize(singular) == plural
        assert Word(singular).pluralize() == plural
        assert pattern_de.singularize(plural) == singular

    def test_no_rule_has_the_damaged_ending(self):
        rules = inflect.plural_inflections + inflect.singular_inflections
        assert not [rule for rule in rules if "ü" in "".join(rule) and "aü" in "".join(rule)]
        assert ("rau", "rauen") in inflect.plural_inflections
        assert ("rauen", "rau") in inflect.singular_inflections
        assert ("hauen", "hau") in inflect.singular_inflections

    def test_other_words_in_au_keep_their_plural(self):
        assert pattern_de.pluralize("Bau") == "Bau"
        assert pattern_de.pluralize("Haus") == "Häuser"


class TestGender:
    """The longest ending decides; "lein" and "ma" never applied."""

    @pytest.mark.parametrize(
        ("word", "gender"),
        [
            ("Fräulein", "neuter"),
            ("Büchlein", "neuter"),
            ("Thema", "neuter"),
            ("Klima", "neuter"),
            ("Drama", "neuter"),
            # unchanged
            ("Lehrerin", "feminine"),
            ("Pizza", "feminine"),
            ("Freiheit", "feminine"),
            ("Nation", "feminine"),
            ("Mädchen", "neuter"),
            ("Lehrling", "masculine"),
            ("Optimismus", "masculine"),
        ],
    )
    def test_gender(self, word, gender):
        assert pattern_de.gender(word) == getattr(pattern_de, gender.upper())

    def test_every_ending_of_the_three_lists_applies(self):
        for gender, endings in (
            (pattern_de.MASCULINE, inflect.gender_masculine),
            (pattern_de.FEMININE, inflect.gender_feminine),
            (pattern_de.NEUTER, inflect.gender_neuter),
        ):
            for ending in endings:
                assert pattern_de.gender("x" + ending) == gender, ending

    def test_a_word_that_is_not_a_noun_has_no_gender(self):
        assert pattern_de.gender("Thema", pos="VB") is None


class TestAbbreviations:
    def test_no_entry_has_a_space_around_it(self):
        assert not [a for a in pattern_de.ABBREVIATIONS if a != a.strip()]
        assert "S." in pattern_de.ABBREVIATIONS

    def test_page_reference_does_not_end_the_sentence(self):
        assert pattern_de.tokenize("Siehe S. 12 im Buch. Dann weiter.") == [
            "Siehe S. 12 im Buch .",
            "Dann weiter .",
        ]


class TestPrefixes:
    def test_no_prefix_is_listed_twice(self):
        assert len(set(inflect.prefixes)) == len(inflect.prefixes)
        assert "weg" in inflect.prefix_separable


def test_parsetree_prints_nothing(capsys):
    tree = PatternParser().parsetree("Das ist ein Test.")
    assert capsys.readouterr().out == ""
    assert [word.string for word in tree.words] == ["Das", "ist", "ein", "Test", "."]
