"""Import context for the bundled parts of the ``pattern`` library.

textblob-de always uses its own copy of ``pattern.text.de`` under
``textblob_de/ext/_pattern``. An installed package named ``pattern`` is never
imported, and ``sys.path`` is not touched.

>>> from textblob_de.packages import pattern_de
>>> pattern_de.conjugate("sein", pattern_de.PRESENT, 2, pattern_de.SINGULAR)
'bist'
"""

from textblob_de.ext._pattern import text as pattern_text
from textblob_de.ext._pattern.text import de as pattern_de
from textblob_de.ext._pattern.text import tree as pattern_tree

__all__ = ["pattern_de", "pattern_text", "pattern_tree"]
