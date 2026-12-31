# -*- coding: utf-8 -*-
"""The description on PyPI is ``README.md`` followed by ``HISTORY.md``.

``HISTORY.md`` is generated from ``HISTORY.rst`` (``make docs``). These tests
fail when the changelog was edited and the Markdown file was not generated
again.

"""
import io
import os
import re
import unittest

from nose.tools import *  # PEP8 asserts

import textblob_de

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir)
VERSION_RST = re.compile(r"^(\d+\.\d+\.\d+\S*) \(.*\)$", re.M)
VERSION_MD = re.compile(r"^## (\d+\.\d+\.\d+\S*) \(.*\)$", re.M)


def read(name):
    with io.open(os.path.join(ROOT, name), encoding="utf-8") as fp:
        return fp.read()


def newest_section(text, pattern):
    """The text between the first and the second version heading."""
    first, second = list(pattern.finditer(text))[:2]
    return text[first.end():second.start()]


@unittest.skipUnless(os.path.isfile(os.path.join(ROOT, "HISTORY.md")),
                     "needs the source tree")
class TestChangelogFiles(unittest.TestCase):

    def setUp(self):
        self.rst = read("HISTORY.rst")
        self.md = read("HISTORY.md")

    def test_same_versions(self):
        assert_equal(VERSION_MD.findall(self.md), VERSION_RST.findall(self.rst))

    def test_same_number_of_entries_for_newest_version(self):
        rst = re.findall(r"^\* ", newest_section(self.rst, VERSION_RST), re.M)
        md = re.findall(r"^- ", newest_section(self.md, VERSION_MD), re.M)
        assert_true(len(rst) > 0)
        assert_equal(len(md), len(rst))

    def test_package_version_has_an_entry(self):
        release = re.match(r"\d+\.\d+\.\d+", textblob_de.__version__).group(0)
        assert_in(release, VERSION_MD.findall(self.md))


if __name__ == '__main__':
    unittest.main()
