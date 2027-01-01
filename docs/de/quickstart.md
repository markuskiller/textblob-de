# Schnellstart

Diese Seite braucht zehn Minuten. Nötig ist Python 3.10 oder neuer; sonst muss nichts eingerichtet werden.

## Installation

```console
pip install -U textblob-de
```

Die Zeile installiert textblob-de und die zwei Bibliotheken, auf denen es aufbaut: TextBlob und NLTK. Danach müssen keine Daten heruntergeladen werden. (Wenn auf deinem Computer kein Python ist, nimm die Seite [Im Browser](browser.md).)

Starte Python und tippe die Zeilen nach `>>>` ein. Die Zeilen ohne `>>>` sind die Antworten von Python.

## Ein erster Blob

Ein *Blob* ist ein Text, den textblob-de gelesen hat. Mach einen aus einem beliebigen deutschen Text:

```{cast} quickstart
:steps: 1-3
```

Noch wird nichts ausgegeben. Die Arbeit geschieht, sobald du nach einem Resultat fragst.

## Sätze

```{cast} quickstart
:steps: 4-6
```

Die Punkte in `8.15` und in `Dr.` beenden keinen Satz. Jeder Satz ist selbst ein kleiner Blob: Er hat Wörter, Wortarten und eine Stimmung wie der ganze Text.

## Wörter

```{cast} quickstart
:steps: 7-9
```

`words` lässt die Satzzeichen weg, `tokens` behält sie. `count` achtet nicht auf Grossbuchstaben: Es findet auch `Der`.

## Wortarten

```{cast} quickstart
:steps: 10-11
```

Zu jedem Wort gehört ein *Tag*, ein Kürzel für seine Wortart:

| Tag | Bedeutung | Beispiel |
|---|---|---|
| `NN`, `NNS` | Nomen, Nomen im Plural | `Zug`, `Schiffe` |
| `NNP` | Name | `Bern` |
| `VB` | Verb | `fährt` |
| `JJ` | Adjektiv | `schön` |
| `RB` | Adverb | `auch` |
| `DT` | Artikel | `der` |
| `IN` | Präposition | `nach` |
| `PRP`, `PRP$` | Pronomen, Possessivpronomen | `sie`, `seine` |
| `CC` | Konjunktion | `und` |
| `CD` | Zahl | `8.15` |

Schau das Resultat an, bevor du es verwendest: `mit` gehört hier zum Verb (`mitkommen`) und ist keine Präposition, und `Dr.` ist kein Nomen. Die Bestimmung stimmt bei etwa fünf von sechs Wörtern. Mehr dazu steht unter [Wortarten und Grundformen](tagging.md).

## Nominalphrasen

Eine Nominalphrase ist ein Nomen mit den Wörtern, die zu ihm gehören.

```{cast} quickstart
:steps: 12
```

`Der Zug` fehlt: Nicht jede Nominalphrase wird gefunden.

## Grundformen

```{cast} quickstart
:steps: 13
```

Aus `fährt` wird `fahren`, aus `wartet` wird `warten`. `Kommt` bleibt, wie es ist, weil ein Wort mit Grossbuchstaben für ein Nomen gehalten wird. Die Grundform stimmt bei etwa vier von fünf Wörtern.

## Stimmung

Klingt ein Text positiv oder negativ? Die *Polarität* ist eine Zahl von -1.0 (negativ) bis 1.0 (positiv); 0.0 heisst neutral oder unbekannt.

```{cast} quickstart
:steps: 14-16
```

Die zweite Zahl, die Subjektivität, ist bei fast jedem deutschen Text 0.0; die Wortliste hat dafür noch keine Werte.

Ein Blob mit mehreren Sätzen gibt den Durchschnitt seiner Sätze zurück:

```{cast} quickstart
:steps: 17-19
```

Ein positiver und ein negativer Satz ergeben 0.0. Schau die einzelnen Sätze an, wenn ein Text länger ist als ein Satz.

Die Polarität kommt aus einer Wortliste. Sie versteht keine Ironie, und sie kennt nicht jedes Wort. [Stimmung](sentiment.md) zeigt, was geht, was nicht geht, und eine zweite, schnellere Analyse, die auch Emoticons liest.

## Wie weiter

- [Rezepte für Unterricht und Lehre](classroom.md): Wörter zählen, Satzlängen vergleichen, Rezensionen ordnen.
- [Was die Bibliothek kann und was nicht](limits.md): wie oft jedes Resultat stimmt.
- Die Bibliothek hat die gleichen Methoden wie TextBlob. Der [Schnellstart von TextBlob](https://textblob.readthedocs.io/en/dev/quickstart.html) (englisch) zeigt weitere; schreib `TextBlobDE`, wo dort `TextBlob` steht. Methoden, die englische Daten brauchen (Rechtschreibkorrektur, Wortbedeutungen), und die Übersetzung gibt es für Deutsch nicht; siehe [die Liste](limits.md#nicht-verfügbar).
