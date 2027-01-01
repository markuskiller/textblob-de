# Stimmung

Die *Polarität* eines Textes ist eine Zahl von -1.0 (negativ) bis 1.0 (positiv). Sie kommt aus einer Liste von etwa 8'000 deutschen Wortformen, jede mit einem Wert: `gut` 1.0, `einfach` 0.7, `langsam` -0.7, `schlecht` -1.0. textblob-de hat zwei Analysen, die diese Liste benutzen.

## Der Standard: `PatternAnalyzer`

```{cast} sentiment-default
```

Die Standardanalyse zerlegt jeden Satz, führt die Wörter auf ihre Grundformen zurück und schlägt sie nach. Ein Blob mit mehreren Sätzen gibt den Durchschnitt seiner Sätze zurück. `polarity` ist eine Abkürzung für `sentiment.polarity`.

## Durch Nachschlagen: `LexiconAnalyzer`

`LexiconAnalyzer` schlägt jedes Wort nach, ohne den Satz zu zerlegen. Es liest einen Text in etwa 0.03 Millisekunden statt in 2, und es zählt Emoticons, Emoji und Verneinungen:

```{cast} sentiment-lexicon
```

- `:-)` zählt 1.0, `:-(` zählt -1.0; ebenso etwa hundert Emoji.
- Eine Verneinung (`nicht`, `kein`, `nie`, `ohne` ...) kehrt den Wert eines Wortes um, das unter den drei Wörtern danach steht: `nicht gut` ist -1.0, `Kein Problem` ist 1.0.
- `keep_assessments=True` gibt die Wörter hinter dem Resultat zurück. Der letzte Eintrag jedes Tupels ist `'mood'` bei einem Emoticon oder Emoji.
- Ein Wort ohne Eintrag wird über seine Grundform nachgeschlagen: `Erfolge` als `Erfolg`.

Die Werte werden addiert. Eine Summe innerhalb von -0.7 .. 0.7 wird als 0.0 gemeldet, damit ein einzelnes schwaches Wort nichts entscheidet:

```{cast} sentiment-threshold
```

## Viele Texte: der Blobber

Ein `BlobberDE` macht Blobs, die ihre Teile gemeinsam haben. Damit bekommt jeder Text die gleiche Analyse:

```{cast} sentiment-blobber
```

## Grenzen

```{cast} sentiment-limits
```

- **Ironie** wird nicht verstanden: `Na toll` zählt als Lob.
- **Wörter ausserhalb der Liste** zählen nichts: `der Hammer`, `schmutzig`.
- **Eine Verneinung nach dem Wort** wird nicht gesehen: `Ich mag das nicht.`
- **Die Subjektivität** ist bei jedem Wort der Liste 0.0; nur Emoticons und Emoji haben einen Wert.
- `sentiment_assessments` eines Blobs ist nicht verfügbar; nimm `LexiconAnalyzer().assessments(text)`.
- Ein langer Text mit positiven und negativen Teilen tendiert zu 0.0. Schau die einzelnen Sätze an.

Gemessen an drei Sammlungen von Beiträgen aus sozialen Medien gibt der Standard bei 45 bis 47 von 100 Beiträgen die richtige der drei Antworten (positiv, negativ, neutral), `LexiconAnalyzer` bei 47 bis 69. Soziale Medien sind für eine Wortliste die schwierigste Textsorte. Die Zahlen stehen auf der Seite [Was die Bibliothek kann und was nicht](limits.md#stimmung).
