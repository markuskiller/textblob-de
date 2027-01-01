# Wortarten und Grundformen

## Wortarten

Die Bibliothek schlägt jedes Wort in einer Liste von 55'000 deutschen Wortformen nach und korrigiert die Wortart dann mit Regeln über die Nachbarwörter und über Wortendungen.

```{cast} tagging-tags
```

Die Tags sind die der Penn Treebank, wie in TextBlob; der [Schnellstart](quickstart.md#wortarten) hat eine Tabelle. Die feineren deutschen Tags (STTS: `ADJA`, `VVFIN`, `ARTDEF` ...) und die Satzzeichen sind Optionen des Taggers:

```{cast} tagging-tagsets
```

Mit `tagset="stts"` gehört der Punkt zum Resultat, mit dem Tag `S`.

## Grundformen

`lemmatize()` führt jedes Wort auf seine Grundform zurück: ein Verb auf den Infinitiv, ein Adjektiv auf die Form ohne Endung, ein Nomen auf den Singular.

```{cast} tagging-lemmas
```

`PatternParserLemmatizer` gibt die Grundformen mit ihren Tags zurück. In beiden Resultaten wird `Kinder` nicht zu `Kind`: Nomen im Plural bleiben meist, wie sie sind.

## Singular und Plural eines Wortes

```{cast} tagging-words
```

Diese Methoden arbeiten mit Regeln zu Wortendungen, nicht mit einem Wörterbuch.

## Wortgruppen: der Parser

`parse()` gibt jedes Wort mit seinem Tag und der Wortgruppe zurück, zu der es gehört (`NP`: Nominalphrase, `VP`: Verbalphrase, `PP`: Präposition, `PNP`: Präpositionalphrase). Mit `pprint=True` ist das Resultat eine Tabelle:

```{cast} tagging-parse
```

## Grenzen

```{cast} tagging-limits
```

- **Wortarten**: `spannendes` ist ein Adjektiv, `gelesen` ein Verb. Gemessen an drei Sammlungen deutscher Texte stimmt das genaue Tag bei 79 bis 83 von 100 Wörtern und die Wortklasse (Nomen, Verb, Adjektiv ...) bei 85 bis 89 von 100.
- **Grundformen** stimmen bei 76 bis 78 von 100 Nomen, Verben und Adjektiven. Die Hälfte dieser Wörter steht schon in der Grundform; von den Wörtern, die verändert werden müssen, stimmen weniger. Plurale mit Umlaut (`Dächern`) bleiben, wie sie sind, und eine Regel kann eine Form liefern, die es nicht gibt (`Büche`).
- Mit `tagset="stts"` gibt der Parser das Wort selbst in Kleinschreibung als Grundform zurück (`hat`, nicht `haben`): Seine Regeln für Grundformen arbeiten mit den Penn-Tags.

Die Zahlen für jede Sammlung stehen auf der Seite [Was die Bibliothek kann und was nicht](limits.md#wortarten-und-grundformen).
