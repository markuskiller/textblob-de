=======
LICENSE
=======

``textblob-de`` is distributed under the SPDX licence expression
``MIT AND BSD-3-Clause AND Apache-2.0``. All three licences are permissive.

- **MIT**: the package's own code. The text is in the file ``LICENSE`` below.
- **BSD-3-Clause**: the bundled ``pattern`` code and its German data files
  (``textblob_de/ext/_pattern``). The text is in the file ``NOTICE`` below.
- **Apache-2.0**: the German Polarity Lexicon (``textblob_de/data/de-sentiment.xml``).
  ``NOTICE`` names the source and states that the file was modified; the text of the
  licence is in `LICENSES/Apache-2.0.txt
  <https://github.com/markuskiller/textblob-de/blob/dev/LICENSES/Apache-2.0.txt>`_.

Every bundled data file is listed with source, licence and modifications in
`textblob_de/data/LICENSES.md
<https://github.com/markuskiller/textblob-de/blob/dev/src/textblob_de/data/LICENSES.md>`_.
The three files ``LICENSE``, ``NOTICE`` and ``LICENSES/Apache-2.0.txt`` are part of
the sdist and of the wheel (``*.dist-info/licenses/``).

File ``LICENSE``
================

.. include:: ../../LICENSE
     :literal:

File ``NOTICE``
===============

.. include:: ../../NOTICE
     :literal:
