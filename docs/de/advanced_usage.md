# Die Teile eines Blobs wählen

Ein Blob benutzt vier Teile: einen Tokenizer, einen Tagger für die Wortarten, eine Suche nach Nominalphrasen und eine Stimmungsanalyse (und einen Parser für `parse()`). Jeder Teil lässt sich ersetzen, wenn der Blob gemacht wird.

```{cast} advanced-parts
```

| Argument | Standard | Andere Möglichkeiten |
|---|---|---|
| `tokenizer` | `NLTKPunktTokenizer()` | mit `abbreviations` und `newlines` ([Sätze](sentences.md)); `PatternTokenizer()` |
| `pos_tagger` | `PatternTagger()` | mit `tagset="stts"` oder `include_punc=True` ([Wortarten und Grundformen](tagging.md)) |
| `np_extractor` | `PatternParserNPExtractor()` | |
| `analyzer` | `PatternAnalyzer()` | `LexiconAnalyzer()` ([Stimmung](sentiment.md)) |
| `parser` | `PatternParser()` | mit `pprint`, `lemmata`, `relations`, `tagset` |

## Die gleichen Teile für viele Texte

`BlobberDE` behält die Teile und macht Blobs damit:

```{cast} advanced-blobber
```

## Von TextBlob her

Die Klassen heissen wie in TextBlob, mit `DE` am Schluss, und sie nehmen von sich aus die deutschen Teile.

| In TextBlob | In textblob-de |
|---|---|
| `from textblob import TextBlob` | `from textblob_de import TextBlobDE` |
| `TextBlob(text)` | `TextBlobDE(text)` |
| `Blobber()` | `BlobberDE()` |

Die [Anleitung für Fortgeschrittene von TextBlob](https://textblob.readthedocs.io/en/dev/advanced_usage.html) (englisch) beschreibt die Idee ausführlicher.
