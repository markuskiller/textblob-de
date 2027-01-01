# API-Referenz

Die Klassen und Funktionen des Pakets, aus dem Text im Code. Die Beschreibungen sind englisch. Wie sie benutzt werden, zeigen die [Anleitungen](index.md).

Die Klassen `TextBlobDE`, `BlobberDE`, `Word`, `WordList` und `Sentence` sowie die Analysen, Tagger, Tokenizer und Parser lassen sich direkt aus `textblob_de` importieren.

## Blob-Klassen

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

## Tokenizer

```{eval-rst}
.. automodule:: textblob_de.tokenizers
    :members:
    :inherited-members:
```

## Tagger

```{eval-rst}
.. automodule:: textblob_de.taggers
    :members:
    :inherited-members:
```

## Suche nach Nominalphrasen

```{eval-rst}
.. automodule:: textblob_de.np_extractors
    :members:
    :inherited-members:
```

## Grundformen

```{eval-rst}
.. automodule:: textblob_de.lemmatizers
    :members:
    :inherited-members:
```

## Stimmungsanalysen

```{eval-rst}
.. automodule:: textblob_de.sentiments
    :members:
    :inherited-members:
```

## Stimmung durch Nachschlagen: einfache Funktionen

```{eval-rst}
.. automodule:: textblob_de.lexicon_sentiment
    :members: sentiment, assessments, summarize, tokenize, THRESHOLD, NEGATIONS, EMOJI
```

## Parser

```{eval-rst}
.. automodule:: textblob_de.parsers
    :members:
    :inherited-members:
```

## Basisklassen

```{eval-rst}
.. automodule:: textblob_de.base
    :members:
```

## Klassen von TextBlob

Klassifikatoren, Dateiformate und Ausnahmen sind die von TextBlob und stehen in der [API-Referenz von TextBlob](https://textblob.readthedocs.io/en/dev/api_reference.html) (englisch).
