"""Tests for the bundled ``pattern.text.de`` code in ``textblob_de/ext/_pattern``.

The tests import the bundled module directly (``textblob_de.packages`` exports
the same module as ``pattern_de``).
"""

from textblob_de.ext._pattern.text import de as pattern_de


class TestTenses:
    def test_participle_that_is_also_a_finite_form(self):
        # Issue #23: raised TypeError on Python 3 (None compared with int).
        tenses = list(pattern_de.tenses("entschieden"))
        assert len(tenses) == 5
        assert tenses[0] == ("past", None, None, "indicative", "progressive")
        assert ("past", 1, "plural", "indicative", "imperfective") in tenses
        assert ("past", 3, "plural", "subjunctive", "imperfective") in tenses

    def test_other_forms_that_used_to_fail(self):
        for verb in ("begriffen", "behoben", "belogen", "beschlossen", "beschnitten"):
            assert len(pattern_de.tenses(verb)) > 1, verb

    def test_unambiguous_forms_are_unchanged(self):
        assert list(pattern_de.tenses("bist")) == [
            ("present", 2, "singular", "indicative", "imperfective")
        ]
        assert list(pattern_de.tenses("gewesen")) == [
            ("past", None, None, "indicative", "progressive")
        ]
