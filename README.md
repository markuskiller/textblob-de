# textblob-de

[![PyPI](https://img.shields.io/pypi/v/textblob-de.svg)](https://pypi.org/project/textblob-de/)
[![Python versions](https://img.shields.io/pypi/pyversions/textblob-de.svg)](https://pypi.org/project/textblob-de/)
[![CI](https://github.com/markuskiller/textblob-de/actions/workflows/tests.yml/badge.svg?branch=dev)](https://github.com/markuskiller/textblob-de/actions/workflows/tests.yml)
[![Documentation](https://readthedocs.org/projects/textblob-de/badge/?version=latest)](https://textblob-de.readthedocs.io/en/latest/)
[![Downloads](https://img.shields.io/pypi/dm/textblob-de.svg)](https://pypi.org/project/textblob-de/)
[![License](https://img.shields.io/pypi/l/textblob-de.svg)](https://github.com/markuskiller/textblob-de/blob/main/LICENSE)

German language support for [TextBlob](https://textblob.readthedocs.io/) by Steven Loria.

This Python package is being developed as a `TextBlob` **Language Extension**. See [Extension Guidelines](https://textblob.readthedocs.io/en/dev/contributing.html) for details.

## Features

- Works with Python 3.10 to 3.15 and with current `TextBlob` releases (0.18 and later)
- All directly accessible `textblob_de` classes (e.g. `Sentence()` or `Word()`) are initialized with default models for German
- Properties or methods that do not yet work for German raise a `NotImplementedError`
- German sentence boundary detection and tokenization (`NLTKPunktTokenizer`)
- Consistent use of specified tokenizer for all tools (`NLTKPunktTokenizer` or `PatternTokenizer`)
- Part-of-speech tagging (`PatternTagger`) with keyword `include_punc=True` (defaults to `False`)
- Tagset conversion in `PatternTagger` with keyword `tagset='penn'|'universal'|'stts'` (defaults to `penn`)
- Parsing (`PatternParser`) with all `pattern` keywords, plus `pprint=True` (defaults to `False`)
- Noun Phrase Extraction (`PatternParserNPExtractor`)
- Lemmatization (`PatternParserLemmatizer`)
- Polarity detection (`PatternAnalyzer`) - Still **EXPERIMENTAL**, does not yet have information on subjectivity
- Fast polarity detection by look-up (`LexiconAnalyzer`, new in 0.5.0, opt-in): no parsing, counts emoticons, emoji and negations
- Full `pattern.text.de` API support on Python 3
- See [working features overview](http://langui.ch/nlp/python/textblob-de-dev/) for details

## Installing/Upgrading

```
$ pip install -U textblob-de
```

Or the latest development version:

```
$ pip install -U git+https://github.com/markuskiller/textblob-de.git@dev
```

> **Note**
>
> `TextBlob` is installed automatically. Nothing else has to be downloaded: since 0.5.0 `textblob-de` needs no NLTK data and no language model (`python -m textblob.download_corpora` is only needed for the English classes of `TextBlob`).

## Usage

```python
>>> from textblob_de import TextBlobDE as TextBlob
>>> text = '''Heute ist der 3. Mai 2014 und Dr. Meier feiert seinen 43. Geburtstag.
Ich muss unbedingt daran denken, Mehl, usw. für einen Kuchen einzukaufen. Aber leider
habe ich nur noch EUR 3.50 in meiner Brieftasche.'''
>>> blob = TextBlob(text)
>>> blob.sentences
[Sentence("Heute ist der 3. Mai 2014 und Dr. Meier feiert seinen 43. Geburtstag."),
 Sentence("Ich muss unbedingt daran denken, Mehl, usw. für einen Kuchen einzukaufen."),
 Sentence("Aber leider habe ich nur noch EUR 3.50 in meiner Brieftasche.")]
>>> blob.tokens
WordList(['Heute', 'ist', 'der', '3.', 'Mai', ...]
>>> blob.tags
[('Heute', 'RB'), ('ist', 'VB'), ('der', 'DT'), ('3.', 'LS'), ('Mai', 'NN'),
('2014', 'CD'), ...]
# Default: Only noun_phrases that consist of two or more meaningful parts are displayed.
# Not perfect, but a start (relies heavily on parser accuracy)
>>> blob.noun_phrases
WordList(['Mai 2014', 'Dr. Meier', 'seinen 43. Geburtstag', 'Kuchen einzukaufen',
'meiner Brieftasche'])
```

```python
>>> blob = TextBlob("Das Auto ist sehr schön.")
>>> blob.parse()
'Das/DT/B-NP/O Auto/NN/I-NP/O ist/VB/B-VP/O sehr/RB/B-ADJP/O schön/JJ/I-ADJP/O ././O/O'
>>> from textblob_de import PatternParser
>>> blob = TextBlob("Das ist ein schönes Auto.", parser=PatternParser(pprint=True, lemmata=True))
>>> blob.parse()
      WORD   TAG    CHUNK   ROLE   ID     PNP    LEMMA

       Das   DT     -       -      -      -      das
       ist   VB     VP      -      -      -      sein
       ein   DT     NP      -      -      -      ein
   schönes   JJ     NP ^    -      -      -      schön
      Auto   NN     NP ^    -      -      -      auto
         .   .      -       -      -      -      .
>>> from textblob_de import PatternTagger
>>> blob = TextBlob("Das Auto ist sehr schön.", pos_tagger=PatternTagger(include_punc=True))
>>> blob.tags
[('Das', 'DT'), ('Auto', 'NN'), ('ist', 'VB'), ('sehr', 'RB'), ('schön', 'JJ'), ('.', '.')]
```

Sentences are found by rule, with a list of German abbreviations. Abbreviations of your own texts can be added, and you can say what a line break means:

```python
>>> from textblob_de import NLTKPunktTokenizer
>>> text = "Das Gerät ist lt. Hst. Angabe wartungsfrei. Es läuft seit Jahren."
>>> TextBlob(text).sentences
[Sentence("Das Gerät ist lt. Hst."), Sentence("Angabe wartungsfrei."), Sentence("Es läuft seit Jahren.")]
>>> tokenizer = NLTKPunktTokenizer(abbreviations=["Hst."])
>>> TextBlob(text, tokenizer=tokenizer).sentences
[Sentence("Das Gerät ist lt. Hst. Angabe wartungsfrei."), Sentence("Es läuft seit Jahren.")]
>>> page = "Einkaufsliste\nBrot und Käse\nWir gehen am Samstag auf den Markt und kaufen dort alles ein."
>>> TextBlob(page, tokenizer=NLTKPunktTokenizer(newlines="auto")).sentences
[Sentence("Einkaufsliste"), Sentence("Brot und Käse"), Sentence("Wir gehen am Samstag auf den Markt und kaufen dort alles ein.")]
```

`newlines="space"` (the default) treats a single line break as a space, `newlines="break"` ends a sentence at every line break, and `newlines="auto"` ends it after a short line without final punctuation (headings, lists). A blank line always ends a sentence.

```python
>>> blob = TextBlob("Das Auto ist sehr schön.")
>>> blob.sentiment
Sentiment(polarity=1.0, subjectivity=0.0)
>>> blob = TextBlob("Das ist ein hässliches Auto.")
>>> blob.sentiment
Sentiment(polarity=-1.0, subjectivity=0.0)
```

> **Warning**
>
> **WORK IN PROGRESS:** The German polarity lexicon contains only uninflected forms and there are no subjectivity scores yet. As of version 0.2.3, lemmatized word forms are submitted to the `PatternAnalyzer`, increasing the accuracy of polarity values. New in version 0.2.7: return type of `.sentiment` is now adapted to the main [TextBlob](https://textblob.readthedocs.io/) library (`:rtype: namedtuple`).

`LexiconAnalyzer` (new in 0.5.0) looks each word up in the same lexicon without parsing the sentence, and counts emoticons, emoji and negations. A text takes about 0.03 ms instead of 2 ms. It is not the default; pass it to the blob or use it on its own:

```python
>>> from textblob_de import LexiconAnalyzer
>>> TextBlob("Das Essen war nicht gut.", analyzer=LexiconAnalyzer()).sentiment
Sentiment(polarity=-1.0, subjectivity=0.0)
>>> LexiconAnalyzer().analyze("Das war ein schöner Abend :-)", keep_assessments=True)
Sentiment(polarity=1.0, subjectivity=0.5, assessments=[(['schöner'], 1.0, 0.0, None), ([':-)'], 1.0, 1.0, 'mood')])
```

```python
>>> blob.words.lemmatize()
WordList(['das', 'sein', 'ein', 'hässlich', 'Auto'])
>>> from textblob_de.lemmatizers import PatternParserLemmatizer
>>> _lemmatizer = PatternParserLemmatizer()
>>> _lemmatizer.lemmatize("Das ist ein hässliches Auto.")
[('das', 'DT'), ('sein', 'VB'), ('ein', 'DT'), ('hässlich', 'JJ'), ('Auto', 'NN')]
```

## Access to `pattern` API in Python 3

```python
>>> from textblob_de.packages import pattern_de as pd
>>> print(pd.attributive("neugierig", gender=pd.FEMALE, role=pd.INDIRECT, article="die"))
neugierigen
```

> **Note**
>
> textblob-de always uses its bundled copy of `pattern.text.de`; an installed package named `pattern` is never imported. The functions are described in the [pattern documentation](https://github.com/clips/pattern/wiki/pattern-de). The bundled modules are `textblob_de.packages.pattern_de`, `pattern_text` and `pattern_tree`.

## Documentation and API Reference

- <https://textblob-de.readthedocs.io/en/latest/>

## Requirements

- Python >= 3.10
- [TextBlob](https://textblob.readthedocs.io/) >= 0.15.3

## TODO

- [Planned Extensions](https://textblob-de.readthedocs.io/en/latest/extensions.html)
- Additional PoS tagging options, e.g. NLTK tagging (`NLTKTagger`)
- Improve noun phrase extraction (e.g. based on `RFTagger` output)
- Improve sentiment analysis (find suitable subjectivity scores)
- Improve functionality of `Sentence()` and `Word()` objects
- Adapt more tests from the main [TextBlob](https://textblob.readthedocs.io/) library (esp. for `TextBlobDE()` in `test_blob.py`)

## License

The code of textblob-de is MIT licensed; see [LICENSE](https://github.com/markuskiller/textblob-de/blob/main/LICENSE). The package includes parts of the pattern library (BSD-3-Clause) and the German Polarity Lexicon (Apache-2.0); see [NOTICE](https://github.com/markuskiller/textblob-de/blob/main/NOTICE).

## Thanks

Coded with Wing IDE (free open source developer license)

[![Python IDE for Python - wingware.com](https://wingware.com/images/wingware-logo-180x58.png)](https://wingware.com/store/free)
