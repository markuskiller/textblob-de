# -*- coding: utf-8 -*-
"""The description on PyPI is ``README.md`` followed by ``HISTORY.md``.

Both are Markdown copies of the ``.rst`` files (``make docs`` generates them).
These tests fail when a ``.rst`` file was edited and its copy was not: the two
files of a pair must consist of the same words.

"""
import collections
import html
import io
import os
import re
import unittest

from nose.tools import *  # PEP8 asserts

import textblob_de

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir)
WORD = re.compile(r"[^\W_]+")


def read(name):
    with io.open(os.path.join(ROOT, name), encoding="utf-8") as fp:
        return fp.read()


def rst_words(text):
    """The words of a reStructuredText file, without directive and option names."""
    words = []
    for line in text.splitlines():
        line = re.sub(r"^\s*\.\. [a-z-]+::", "", line)  # ".. image::"
        line = re.sub(r"^\s*:[a-z]+:", "", line)        # ":target:"
        words.extend(WORD.findall(line))
    return words


def md_words(text):
    """The words of a Markdown file, without the titles of notes and warnings."""
    words = []
    for line in text.splitlines():
        if line.strip() in ("Note", "Warning"):  # written by pandoc, not in the source
            continue
        words.extend(WORD.findall(html.unescape(line)))
    return words


def only_in_first(first, second):
    """Words that the first list has more often than the second."""
    return sorted((collections.Counter(first) - collections.Counter(second)).elements())


@unittest.skipUnless(os.path.isfile(os.path.join(ROOT, "HISTORY.md")),
                     "needs the source tree")
class TestMarkdownCopies(unittest.TestCase):

    def test_changelog_has_the_same_words_in_the_same_order(self):
        rst, md = rst_words(read("HISTORY.rst")), md_words(read("HISTORY.md"))
        assert_equal(only_in_first(rst, md), [], "only in HISTORY.rst")
        assert_equal(only_in_first(md, rst), [], "only in HISTORY.md")
        assert_equal(md, rst)

    def test_readme_has_the_same_words(self):
        # Not in the same order: a badge is written "image, target, text" in
        # reStructuredText and "text, image, target" in Markdown.
        rst, md = rst_words(read("README.rst")), md_words(read("README.md"))
        assert_equal(only_in_first(rst, md), [], "only in README.rst")
        assert_equal(only_in_first(md, rst), [], "only in README.md")

    def test_package_version_has_a_changelog_entry(self):
        release = re.match(r"\d+\.\d+\.\d+", textblob_de.__version__).group(0)
        headings = re.findall(r"^## (\S+) \(", read("HISTORY.md"), re.M)
        assert_in(release, headings)


if __name__ == '__main__':
    unittest.main()
