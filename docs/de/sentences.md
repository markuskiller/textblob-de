# Sätze

textblob-de findet Sätze mit Regeln: einer Liste deutscher Abkürzungen und Regeln für Anführungszeichen, Ordnungszahlen, Daten und Auslassungspunkte. Es braucht weder ein trainiertes Modell noch heruntergeladene Daten.

## Was die Regeln wissen

```{cast} sentences-rules
```

Ein Punkt beendet keinen Satz nach einer Ordnungszahl (`3.`), in einer Uhrzeit (`8.30`) oder nach einer Abkürzung der Liste (`Dr.`, `ca.`, `z. B.`). Ein Fragezeichen in Anführungszeichen bleibt bei seinem Satz, wenn der Satz weitergeht (`«Wo bist du?», fragte er.`).

## Wo ein Satz im Text steht

```{cast} sentences-positions
```

`start` und `end` sind Positionen im Text, den du übergeben hast. `raw_sentences` gibt die Sätze als einfache Zeichenketten zurück.

## Eigene Abkürzungen

Die mitgelieferte Liste hat etwa 170 Abkürzungen. Ein Text aus einem Fachgebiet hat weitere. Gib sie dem Tokenizer mit:

```{cast} sentences-abbreviations
```

Gross- oder Kleinschreibung und der Punkt am Schluss spielen keine Rolle: `"Abschn."`, `"abschn"` und `"i.d.R."` werden alle verstanden.

## Titel und Listen: was ein Zeilenumbruch bedeutet

Ein Titel hat keinen Punkt. In der Standardeinstellung gilt ein einzelner Zeilenumbruch als Leerzeichen, darum läuft ein Titel in den Satz danach hinein. Die Option `newlines` ändert das:

```{cast} sentences-newlines
```

| `newlines=` | Ein einzelner Zeilenumbruch | Geeignet für |
|---|---|---|
| `"space"` (Standard) | ist ein Leerraum; nur eine Leerzeile beendet einen Satz | Fliesstext, auch mit umbrochenen Zeilen |
| `"break"` | beendet einen Satz | ein Satz oder Titel pro Zeile, Listen, Untertitel |
| `"auto"` | beendet einen Satz, wenn die Zeile kein Schlusszeichen hat, nicht mit Komma oder Trennstrich endet und deutlich kürzer ist als eine volle Zeile | Fliesstext mit Titeln und Listen dazwischen |

Für schmale Spalten eignet sich `"auto"` nicht: Dort sind viele Zeilen kurz, und es trennt zu oft.

## Grenzen

```{cast} sentences-limits
```

- Nach einer Abkürzung wird ein neuer Satz nur gefunden, wenn er mit einem Artikel, einem Pronomen, einer Präposition, einer Konjunktion oder einem Adverb (`Dann`) beginnt, nicht wenn er mit einem Nomen oder Namen beginnt (`Peter`). Auf eine Abkürzung folgt viel öfter ein Name als ein neuer Satz.
- Ein Satz ohne Schlusszeichen wird nicht gefunden, ausser es folgt eine Leerzeile oder `newlines` ist gesetzt.

In den Testtexten findet die Bibliothek 5'145 von 5'712 Satzenden und setzt 39 falsche; siehe [Was die Bibliothek kann und was nicht](limits.md#sätze).

## Der Tokenizer des pattern-Codes

`PatternTokenizer` ist der zweite Tokenizer des Pakets. Ihn benutzen die Wortartbestimmung, der Parser und die Standard-Stimmungsanalyse, wenn sie für sich allein aufgerufen werden. Als Tokenizer eines Blobs gibt er Sätze zurück, die aus den Tokens wieder zusammengesetzt sind, mit einem Leerzeichen vor dem Satzzeichen:

```{cast} sentences-pattern
```

Nimm den Standard-Tokenizer, wenn du nicht die Tokens des pattern-Codes brauchst.
