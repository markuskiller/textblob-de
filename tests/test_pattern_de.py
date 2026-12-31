# -*- coding: utf-8 -*-
"""Tests for the bundled ``pattern.text.de`` code in ``textblob_de/ext/_pattern``.

``textblob_de.packages`` prefers an installed ``pattern`` package over the
bundled copy, so these tests import the bundled module directly.
"""
from __future__ import unicode_literals

from unittest import TestCase

from textblob_de.ext._pattern.text import de as pattern_de


class TestTenses(TestCase):

    def test_participle_that_is_also_a_finite_form(self):
        # Issue #23: raised TypeError on Python 3 (None compared with int).
        tenses = list(pattern_de.tenses("entschieden"))
        self.assertEqual(len(tenses), 5)
        self.assertEqual(
            tenses[0], ('past', None, None, 'indicative', 'progressive'))
        self.assertIn(
            ('past', 1, 'plural', 'indicative', 'imperfective'), tenses)
        self.assertIn(
            ('past', 3, 'plural', 'subjunctive', 'imperfective'), tenses)

    def test_other_forms_that_used_to_fail(self):
        for verb in ("begriffen", "behoben", "belogen", "beschlossen",
                     "beschnitten"):
            self.assertTrue(len(pattern_de.tenses(verb)) > 1, verb)

    def test_unambiguous_forms_are_unchanged(self):
        self.assertEqual(
            list(pattern_de.tenses("bist")),
            [('present', 2, 'singular', 'indicative', 'imperfective')])
        self.assertEqual(
            list(pattern_de.tenses("gewesen")),
            [('past', None, None, 'indicative', 'progressive')])
