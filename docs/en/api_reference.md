# API reference

The classes and functions of the package, from the text in the code. The [guides](index.md) show how they are used.

The classes `TextBlobDE`, `BlobberDE`, `Word`, `WordList` and `Sentence`, and the analyzers, taggers, tokenizers and parsers can be imported from `textblob_de` directly.

## Blob classes

```{eval-rst}
.. automodule:: textblob_de.blob
    :members:
    :inherited-members:
    :exclude-members: BlobberDE
```

## Blobber

```{eval-rst}
.. autoclass:: textblob_de.blob.BlobberDE
    :members:
    :special-members:
    :exclude-members: __weakref__
```

## Tokenizers

```{eval-rst}
.. automodule:: textblob_de.tokenizers
    :members:
    :inherited-members:
```

## Taggers

```{eval-rst}
.. automodule:: textblob_de.taggers
    :members:
    :inherited-members:
```

## Noun phrase extractors

```{eval-rst}
.. automodule:: textblob_de.np_extractors
    :members:
    :inherited-members:
```

## Lemmatizers

```{eval-rst}
.. automodule:: textblob_de.lemmatizers
    :members:
    :inherited-members:
```

## Sentiment analyzers

```{eval-rst}
.. automodule:: textblob_de.sentiments
    :members:
    :inherited-members:
```

## Sentiment by look-up: plain functions

```{eval-rst}
.. automodule:: textblob_de.lexicon_sentiment
    :members: sentiment, assessments, summarize, tokenize, THRESHOLD, NEGATIONS, EMOJI
```

## Parsers

```{eval-rst}
.. automodule:: textblob_de.parsers
    :members:
    :inherited-members:
```

## Base classes

```{eval-rst}
.. automodule:: textblob_de.base
    :members:
```

## Classes of TextBlob

Classifiers, file formats and exceptions are those of TextBlob and are described in the [API reference of TextBlob](https://textblob.readthedocs.io/en/dev/api_reference.html).
