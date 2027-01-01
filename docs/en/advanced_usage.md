# Choosing the parts of a blob

A blob uses four parts: a tokenizer, a tagger, a noun phrase extractor and a sentiment analyzer (and a parser for `parse()`). Each can be replaced when the blob is made.

```{cast} advanced-parts
```

| Argument | Default | Other choices |
|---|---|---|
| `tokenizer` | `NLTKPunktTokenizer()` | with `abbreviations` and `newlines` ([Sentences](sentences.md)); `PatternTokenizer()` |
| `pos_tagger` | `PatternTagger()` | with `tagset="stts"` or `include_punc=True` ([Tags and base forms](tagging.md)) |
| `np_extractor` | `PatternParserNPExtractor()` | |
| `analyzer` | `PatternAnalyzer()` | `LexiconAnalyzer()` ([Sentiment](sentiment.md)) |
| `parser` | `PatternParser()` | with `pprint`, `lemmata`, `relations`, `tagset` |

## One set of parts for many texts

`BlobberDE` keeps the parts and makes blobs with them:

```{cast} advanced-blobber
```

## Coming from TextBlob

The classes have the names of TextBlob with `DE` at the end, and they take German parts by default.

| In TextBlob | In textblob-de |
|---|---|
| `from textblob import TextBlob` | `from textblob_de import TextBlobDE` |
| `TextBlob(text)` | `TextBlobDE(text)` |
| `Blobber()` | `BlobberDE()` |

The [advanced guide of TextBlob](https://textblob.readthedocs.io/en/dev/advanced_usage.html) describes the idea in more detail.
