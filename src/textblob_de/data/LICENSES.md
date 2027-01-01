# Licences of the bundled data files

Every data file in the `textblob-de` wheel, with its source, its licence and whether it differs from that source. Paths are relative to the package directory `textblob_de/`. The licence texts are in the distribution's licence files: `LICENSE` (MIT), `NOTICE` (BSD-3-Clause text of pattern) and `LICENSES/Apache-2.0.txt`.

| File | Content | Source | Licence | Modified |
|---|---|---|---|---|
| `data/de-abbreviations.txt` | German abbreviations that do not end a sentence, 173 entries | Written for textblob-de. The entries come from the abbreviation list of the bundled pattern code (`ext/_pattern/text/de/__init__.py`) and from the maintainers' own knowledge of German; nothing is copied from another lexicon | MIT | Not applicable |
| `data/de-sentiment.xml` | Polarity lexicon, 7,958 entries | German Polarity Lexicon 1.1 (2010-08-01) by Manfred Klenner, Simon Clematide, Martin Wiegand and Ronny Peters, University of Zurich | Apache-2.0 | Yes. Converted to the XML format of pattern by Markus Killer (2014): part-of-speech tags assigned by rule, seven adverbs added, subjectivity set to 0.0. Corrected for textblob-de 0.5.0 (2027): the polarity sign of 41 entries reversed, the spelling of 22 entries corrected, 6 entries removed. The header of the file lists every changed entry |
| `ext/_pattern/text/de/de-lexicon.txt` | Tagger lexicon (word form, STTS tags), 55,348 forms | [pattern](https://github.com/clips/pattern), `pattern/text/de`, commit `eb98cd7` (2014-05-10). Based on the language model of Schneider & Volk (1998) | BSD-3-Clause | Yes. Corrected and extended for textblob-de 0.5.0 (2027): forms listed twice merged into one entry, entries with `ß` written with `ss`, the tag `VB` replaced by STTS tags, modal verbs tagged `VM..`, 25 entries with a wrong part of speech corrected, 45 entries with a wrong umlaut (`ü` for `ue`) corrected or removed, the missing forms of the auxiliary and modal verbs and 16,995 forms of `de-verbs.txt` added, 20 forms of adjectives added, further possible tags added to verb forms and to capitalised entries. The header of the file describes the changes |
| `ext/_pattern/text/de/de-context.txt` | Contextual tagger rules | as above | BSD-3-Clause | Yes. For textblob-de 0.5.0 (2027): six rules removed, one misspelt tag corrected, three rules added. The header of the file lists them |
| `ext/_pattern/text/de/de-morphology.txt` | Morphological tagger rules | as above | BSD-3-Clause | No |
| `ext/_pattern/text/de/de-frequency.txt` | Relative word frequencies, 12,535 words | as above | BSD-3-Clause | No |
| `ext/_pattern/text/de/de-verbs.txt` | Verb table, 2,007 lines | as above | BSD-3-Clause | Yes. For textblob-de 0.5.0 (2027): 57 forms of seven verbs in which `ue` had been turned into `ü` corrected (`überqueren`, `quellen`, `bequemen`, `quetschen`, `tun`, `kundtun`, `brauen`), one form with a capital letter corrected. The header of the file names them |

The table of emoji, the emoticon patterns and the list of negations in `lexicon_sentiment.py` are part of the code (MIT). They were written for textblob-de from the maintainers' own knowledge; nothing is copied from another lexicon or emoji list.

Schneider, G. & Volk, M. (1998). Adding Manual Constraints and Lexical Look-up to a Brill-Tagger for German. Proceedings of the ESSLLI workshop on recent advances in corpus annotation. Saarbrücken, Germany.

The Python code under `ext/_pattern/` is a copy of parts of pattern (BSD-3-Clause, Copyright (c) 2011-2013 University of Antwerp, Belgium) with modifications by Markus Killer; each file names its upstream commit. All other code is part of textblob-de (MIT).
