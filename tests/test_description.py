# -*- coding: utf-8 -*-
"""The description on PyPI is ``README.md`` followed by ``HISTORY.md``.

Both are Markdown copies of the ``.rst`` files (``make docs`` generates them).
These tests fail when a ``.rst`` file was edited and its copy was not: the two
files of a pair must consist of the same words, and have the same number of
headings, code blocks, literal blocks, list items and images.

The structure is counted line by line, without a parser. Known limit: a
literal block (``::``) inside a list is counted in the ``.rst`` file only, so
the comparison fails for it. Use ``.. code-block::`` there. A line of a code
sample that looks like a list item or a heading can be counted as one.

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
# The title of a note or warning: pandoc writes it, the source does not have
# it. "Note" up to pandoc 3.1, "> [!NOTE]" in later versions.
ADMONITION = re.compile(r"^(?:Note|Warning|> \[!(?:NOTE|WARNING)\])$")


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
        if ADMONITION.match(line.strip()):
            continue
        words.extend(WORD.findall(html.unescape(line)))
    return words


# Any punctuation character can underline a heading in reStructuredText,
# "=" and "-" can in Markdown.
RST_UNDERLINE = re.compile(r"^([!-/:-@\[-`{-~])\1{2,}\s*$")
MD_UNDERLINE = re.compile(r"^(=+|-+)\s*$")
BULLET = re.compile(r"^(\s*)[*+-] ")
RST_NUMBER = re.compile(r"^(\s*)(?:\d+|#)[.)] ")
MD_NUMBER = re.compile(r"^(\s*)\d+[.)] ")
FENCED = re.compile(r"^\s*```.*?^\s*```[^\n]*$", re.M | re.S)


def indent(line):
    return len(line) - len(line.lstrip())


def underlined(lines, underline):
    """Number of lines that have an underline below them: headings."""
    return sum(1 for above, line in zip(lines, lines[1:])
               if underline.match(line) and above.strip()
               and not underline.match(above))


def items(lines, marker, after_text=False):
    """Number of lines that start a list item.

    A wrapped line of a paragraph can start with "- " or "2. " too. The line
    above tells them apart: a list item follows an empty line, another item,
    or a line that is indented more than its marker.

    ``after_text=True`` counts every line with a marker. That is the rule for
    bullets in Markdown, where an item can follow a line of text directly
    (pandoc writes a nested list like this, and escapes other "-").

    """
    count = 0
    for above, line in zip([""] + lines, lines):
        match = marker.match(line)
        if match and (after_text or not above.strip() or marker.match(above)
                      or indent(above) > len(match.group(1))):
            count += 1
    return count


def indented_blocks(lines):
    """Number of indented code blocks in Markdown that are not part of a list.

    An indented block starts after an empty line. If the last line that is
    not indented is a list item, the indented lines belong to that item.

    """
    count, inside, in_list = 0, False, False
    for above, line in zip([""] + lines, lines):
        if not line.strip():
            continue
        if indent(line) >= 4:
            if not inside and not in_list and not above.strip():
                count += 1
            inside = True
        else:
            inside = False
            in_list = bool(BULLET.match(line) or MD_NUMBER.match(line))
    return count


def rst_structure(text):
    lines = text.splitlines()
    return {
        "headings": underlined(lines, RST_UNDERLINE),
        "code blocks": len(re.findall(
            r"^\s*\.\. (?:code-block|code|sourcecode)::", text, re.M)),
        # "::" at the end of a line that is not a directive
        "literal blocks": len(re.findall(r"^(?!\s*\.\. ).*::\s*$", text, re.M)),
        "bullet items": items(lines, BULLET),
        "numbered items": items(lines, RST_NUMBER),
        "images": len(re.findall(r"^\s*\.\. (?:image|figure)::", text, re.M)),
    }


def md_structure(text):
    fences = re.findall(r"^\s*```", text, re.M)
    if len(fences) % 2:
        raise AssertionError("a code fence has no partner: all text after it "
                             "would be shown as code")
    lines = text.splitlines()
    prose = FENCED.sub("", text).splitlines()
    return {
        "headings": (sum(1 for line in prose if re.match(r"#{1,6} ", line))
                     + underlined(prose, MD_UNDERLINE)),
        "code blocks": len(fences) // 2,
        "literal blocks": indented_blocks(prose),
        "bullet items": items(lines, BULLET, after_text=True),
        "numbered items": items(lines, MD_NUMBER),
        "images": len(re.findall(r"!\[", text)),
    }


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

    def test_same_structure(self):
        # Same words are not enough: a heading, list or code block that lost
        # its markup would still have them.
        for name in ("README", "HISTORY"):
            rst = rst_structure(read(name + ".rst"))
            assert_true(rst["headings"] > 0 and rst["bullet items"] > 0)
            assert_equal(md_structure(read(name + ".md")), rst, name)

    def test_structure_counters(self):
        rst = "\n".join([
            "Title", "~~~~~", "",
            "A sentence that ends in the year", "2014. It is not a list.", "",
            "1. one", "   wrapped", "2. two", "#. three", "",
            "* a", "+ b", "- c", "  wrapped", "",
            "  - nested, after an empty line", "",
            "Shell::", "", "    $ make docs", "",
            ".. code:: python", "", "    pass", "",
            ".. figure:: a.png", ".. image:: b.png", ""])
        assert_equal(rst_structure(rst), {
            "headings": 1, "code blocks": 1, "literal blocks": 1,
            "bullet items": 4, "numbered items": 3, "images": 2})
        md = "\n".join([
            "Title", "-----", "",
            "A sentence that ends in the year", "2014. It is not a list.", "",
            "1.  one", "    wrapped", "2.  two", "3.  three", "",
            "<!-- -->", "",
            "-   a", "",
            "    second paragraph of a, not code", "",
            "*   b", "+   c", "    wrapped",
            "    -   nested, directly after text", "",
            "Shell:", "", "    $ make docs", "",
            "``` python", "pass", "", "    # not a heading, not a block", "```", "",
            "![a](a.png) ![b](b.png)", ""])
        assert_equal(md_structure(md), rst_structure(rst))
        assert_raises(AssertionError, md_structure, md + "\n```\n")

    def test_package_version_has_a_changelog_entry(self):
        release = re.match(r"\d+\.\d+\.\d+", textblob_de.__version__).group(0)
        headings = re.findall(r"^## (\S+) \(", read("HISTORY.md"), re.M)
        assert_in(release, headings)


if __name__ == '__main__':
    unittest.main()
