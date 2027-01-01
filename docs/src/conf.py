"""Sphinx configuration of the textblob-de documentation.

The pages about the project (README, changelog, authors, contributing) are
included from the Markdown files in the repository root through MyST.
"""
import datetime

import textblob_de

project = "textblob-de"
author = "Markus Killer"
# The year of publication is computed: no hand-written end year.
copyright = "2014-%d, Markus Killer (https://langui.ch)" % datetime.date.today().year
version = release = textblob_de.__version__

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.intersphinx",
    "sphinx.ext.todo",
    "sphinx.ext.viewcode",
    "myst_parser",
]
exclude_patterns = ["_build"]
master_doc = "index"

html_theme = "sphinx_rtd_theme"
htmlhelp_basename = "textblobdedoc"
