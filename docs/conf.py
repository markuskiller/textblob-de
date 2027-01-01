"""Sphinx configuration of the textblob-de handbook.

One configuration for both editions: English (``docs/en``) and German
(``docs/de``, built with ``-D language=de``). ``docs/build.py`` builds both;
see there for the layout of the result.
"""

import datetime
import sys
from pathlib import Path

from sphinx.application import Sphinx
from sphinx.config import Config

import textblob_de

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "_ext"))

project = "textblob-de"
author = "Markus Killer"
# The year of publication is computed: no hand-written end year.
copyright = f"2014-{datetime.date.today().year}, Markus Killer"
version = release = textblob_de.__version__
language = "en"

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.todo",  # notes for developers in docstrings; not shown
    "sphinx.ext.viewcode",
    "myst_parser",
    "casts",
]
myst_heading_anchors = 3
# The included files of the repository (README, changelog) link to each other
# with addresses that a reader of the handbook does not need checked.
suppress_warnings = ["myst.xref_missing"]
smartquotes = False

html_theme = "shibuya"
html_title = "textblob-de"
html_static_path = [str(HERE / "_static")]
templates_path = [str(HERE / "_templates")]
html_css_files = ["handbook.css"]
# The console installs the wheel that docs/build.py builds from this source
# tree and puts into "_static": the version that the handbook describes.
WHEEL = f"textblob_de-{release}-py3-none-any.whl"
html_js_files = ["handbook.js", ("console.js", {"data-wheel": WHEEL})]
# The page for the classroom is one file that works on its own; it is copied
# as it is, next to the pages of the handbook.
html_extra_path = [str(HERE / "browser")]
html_show_sourcelink = False
html_copy_source = False
html_use_index = False
html_sidebars = {"**": ["sidebars/localtoc.html"]}
html_theme_options = {
    "accent_color": "teal",
    "color_mode": "auto",
    "show_ai_links": False,
    "globaltoc_expand_depth": 1,
    "nav_links": [
        {"title": "Quick-start", "url": "quickstart"},
        {"title": "In the browser", "url": "browser"},
        {"title": "What it can do", "url": "limits"},
        {"title": "GitHub", "url": "https://github.com/markuskiller/textblob-de"},
    ],
}
GERMAN_NAV = {"Quick-start": "Schnellstart", "In the browser": "Im Browser"}
GERMAN_NAV["What it can do"] = "Was sie kann"


def german_edition(app: Sphinx, config: Config) -> None:
    """The words of the theme's header in the German edition."""
    if config.language == "de":
        for link in config.html_theme_options["nav_links"]:
            link["title"] = GERMAN_NAV.get(link["title"], link["title"])


def setup(app: Sphinx) -> None:
    app.connect("config-inited", german_edition)
