# Was die Bibliothek kann und was nicht

textblob-de arbeitet mit Wortlisten und Regeln. Es hat kein trainiertes Sprachmodell. Das hält es klein (ein halbes Megabyte), schnell installiert und ohne Netz und im Browser brauchbar, und es begrenzt, wie oft ein Resultat stimmt.

Diese Seite sagt, wie oft. Gemessen wurde an veröffentlichten Testtexten, in denen Menschen die Sätze, die Wortarten, die Grundformen oder die Meinung von Hand markiert haben. Mit den Zahlen kannst du ein Resultat einschätzen, bevor du dich darauf verlässt.

## Kurz gefasst

| Aufgabe | Richtig, von 100 | Gut für | Nicht gut für |
|---|---|---|---|
| Sätze | 90 von 100 Satzenden gefunden; 99 von 100 gesetzten stimmen | Fliesstext mit Satzzeichen | Titel, Listen, Text ohne Schlusszeichen (siehe die Option [`newlines`](sentences.md)) |
| Wörter eines Satzes | 97 bis 100 | Fliesstext | direkte Rede in deutschen Anführungszeichen (`„Ich`), siehe [Wörter](#wörter) |
| Wortarten (Wortklasse) | 85 bis 89 | Nomen, Verben, Adjektive eines Textes zählen | eine Aussage über ein einzelnes Wort |
| Wortarten (genaues deutsches Tag) | 79 bis 83 | | Grammatikanalyse |
| Grundformen | 76 bis 78 von 100 Nomen, Verben und Adjektiven | gebräuchliche Verben und Adjektive | Nomen im Plural, seltene Wörter |
| Stimmung | 45 bis 69 von 100 Beiträgen (positiv, negativ oder neutral) | Gruppen von Texten vergleichen | ein Urteil über einen einzelnen Text; Ironie |

## Sätze

Gemessen an 6'013 Sätzen: vier Sammlungen (Nachrichten und Webtexte, Computernachrichten, Wikipedia, Prosa um 1800) und zwei kurze Dialoge. *Falsch* ist ein Satzende, das die Bibliothek setzt, wo keines ist; *verpasst* ist eines, das sie nicht findet. F1 ist ein Wert von 0 bis 1, der beides zusammenfasst.

| Testtext | Sätze | 0.4.4: F1 (falsch / verpasst) | 0.5.0: F1 (falsch / verpasst) |
|---|---|---|---|
| GSD: Web, Nachrichten, Rezensionen | 977 | 0.924 (8 / 124) | 0.926 (4 / 125) |
| HDT: Computernachrichten | 2'000 | 0.889 (37 / 349) | 0.894 (21 / 347) |
| PUD: Nachrichten, Wikipedia | 1'000 | 0.987 (20 / 4) | 0.993 (11 / 3) |
| LIT: Prosa um 1800 | 1'920 | 0.973 (7 / 88) | 0.974 (2 / 92) |
| Dialog 1 | 77 | 0.882 (17 / 2) | 0.993 (1 / 0) |
| Dialog 2 | 39 | 0.871 (11 / 0) | 1.000 (0 / 0) |

In Worten:

- Von 5'712 Satzenden findet die Bibliothek 5'145, das sind 90 von 100. Sie setzt 39 falsche.
- **Fast alle verpassten Satzenden haben keinen Punkt.** Von den 567 verpassten stehen 318 nach einem Titel oder einer anderen Zeile ganz ohne Schlusszeichen und 218 nach einem Doppelpunkt oder Strichpunkt, wo die Testtexte einen neuen Satz beginnen und die Bibliothek nicht. Nur 31 stehen nach einem Punkt, Fragezeichen oder Ausrufezeichen.
- In Fliesstext mit üblicher Zeichensetzung (PUD, die Dialoge) wird fast jeder Satz gefunden.
- Bei der direkten Rede ist der Gewinn gegenüber 0.4.4 am grössten: Ein Zitat mit Fragezeichen wird nicht mehr von dem Satz abgeschnitten, der danach weitergeht.
- Keiner der Testtexte ist moderne Erzählliteratur.

Für Text mit Titeln oder Listen hilft die Option `newlines` des Tokenizers. Falsche und verpasste Satzenden, wenn die Testtexte auf drei Arten umbrochen sind (die Umbrüche sind nachgebildet):

| Testtext | Umbruch | `"space"` (Standard) | `"auto"` | `"break"` |
|---|---|---|---|---|
| GSD | ein Absatz pro Zeile | 4 / 129 | 4 / 18 | 6 / 15 |
| GSD | Zeilen mit höchstens 62 Zeichen | 4 / 129 | 12 / 51 | 1'420 / 13 |
| GSD | Zeilen mit höchstens 38 Zeichen | 4 / 129 | 139 / 52 | 2'501 / 12 |
| HDT | ein Absatz pro Zeile | 21 / 357 | 21 / 29 | 18 / 21 |
| HDT | Zeilen mit höchstens 62 Zeichen | 21 / 357 | 46 / 111 | 3'583 / 20 |
| HDT | Zeilen mit höchstens 38 Zeichen | 21 / 357 | 371 / 140 | 6'320 / 20 |
| LIT | ein Absatz pro Zeile | 2 / 93 | 2 / 9 | 2 / 7 |
| LIT | Zeilen mit höchstens 62 Zeichen | 2 / 93 | 2 / 32 | 3'544 / 7 |
| LIT | Zeilen mit höchstens 38 Zeichen | 2 / 93 | 139 / 46 | 6'076 / 5 |

`"auto"` findet die meisten Titel, wenn eine Zeile ein Absatz ist. Für schmale Spalten eignet es sich nicht, und `"break"` nur für Text mit einem Satz oder Titel pro Zeile.

## Wörter

Gemessen an den Sätzen der vier Sammlungen. Ein Wort gilt als gefunden, wenn es dort beginnt und endet, wo die Sammlung ein Wort hat. Der Wert ist F1, wie oben.

| Testtext | Wörter | 0.4.4 | 0.5.0 |
|---|---|---|---|
| GSD: Web, Nachrichten, Rezensionen | 16'225 | 0.978 | 0.978 |
| HDT: Computernachrichten | 37'354 | 0.993 | 0.993 |
| PUD: Nachrichten, Wikipedia | 21'001 | 0.969 | 0.970 |
| LIT: Prosa um 1800 | 40'340 | 0.996 | 0.996 |

```{cast} limits-words
```

In Worten:

- 97 bis 100 von 100 Wörtern werden dort getrennt, wo die Sammlungen trennen.
- **Deutsche Anführungszeichen bleiben am Wort daneben hängen**: `„Ich`, `morgen.“`, ebenso `«` und `»`. Ein solches Wort wird in den Wortlisten nicht gefunden: Es gilt als Nomen, und die Standard-Stimmungsanalyse findet keinen Wert dafür (`LexiconAnalyzer` trennt die Wörter selbst und findet ihn). Gerade Anführungszeichen (`"`) werden abgetrennt. Ersetze bei einem Text mit direkter Rede zuerst die Zeichen, wie im Beispiel.
- Ein Kompositum mit Bindestrich bleibt ein Wort (`Qing-Dynastie`, `E-Mails`). Die Sammlungen trennen am Bindestrich; das ist der häufigste Unterschied und eine Frage der Konvention.

## Wortarten und Grundformen

Gemessen an 81'763 Wörtern aus drei Sammlungen, ohne Satzzeichen.

| Testtext | Genaues deutsches Tag (STTS) | Wortklasse (11 Klassen) | Grundform von Nomen, Verben, Adjektiven |
|---|---|---|---|
| GSD: Web, Nachrichten, Rezensionen | 82.5 (0.4.4: 77.3) | 89.0 (86.1) | 78.2 (74.2) |
| HDT: Computernachrichten | 79.4 (75.6) | 86.9 (84.7) | 75.7 (73.0) |
| LIT: Prosa um 1800 | 80.2 (73.8) | 85.5 (83.0) | 77.9 (75.1) |

In Worten:

- **Etwa jedes achte Wort bekommt die falsche Wortklasse** (ein Nomen gilt als Adjektiv) und etwa jedes fünfte das falsche genaue Tag. Bibliotheken mit einem trainierten Modell, etwa spaCy oder Stanza, sind genauer und um ein Vielfaches grösser.
- Eine Zählung über einen ganzen Text (wie viele Nomen, welche Verben) ist brauchbar. Eine Aussage über ein einzelnes Wort braucht den Blick eines Menschen.
- **Etwa jede vierte Grundform ist falsch.** Jedes Wort zu lassen, wie es ist, wäre bei der Hälfte richtig (50 bis 53 von 100); die Regeln bringen also etwa 25 von 100 dazu. Am besten geht es bei Verben und Adjektiven. Nomen im Plural bleiben meist, wie sie sind (`Kinder`, `Dächern`).
- Die Bestimmung der Wortarten liest etwa 10'000 Wörter pro Sekunde.

Bekannte Fehler:

```{cast} tagging-limits
```

- Ein Adjektiv mit einer Endung, die in der Wortliste fehlt, gilt als Nomen (`spannendes`), ein Partizip am Satzende als Partikel (`gelesen`).
- `pluralize()` und `singularize()` arbeiten mit Regeln zur Endung: Aus `Buch` wird `Büche`.
- Die Grundform des Parsers ist kleingeschrieben, auch bei einem Nomen (`hunger`).
- **Mit `tagset="stts"` gibt der Parser das Wort selbst als Grundform zurück** (`hat`, nicht `haben`), weil seine Regeln für Grundformen mit den anderen Tags arbeiten. Nimm die Standard-Tags, wenn du Grundformen brauchst.

## Stimmung

Gemessen an drei Sammlungen von Beiträgen aus sozialen Medien. Menschen haben jeden Beitrag als positiv, negativ oder neutral markiert. **Alle drei sind soziale Medien**: kurze, lockere Texte mit Ironie, Dialekt und eigener Schreibweise. Für eine Wortliste ist das die schwierigste Textsorte. Für Rezensionen oder Nachrichten gibt es keine Zahlen, weil es dafür keine frei verwendbare Testsammlung gibt.

Die Tabelle zeigt, wie viele von 100 Beiträgen die richtige der drei Marken bekommen, und in Klammern das Makro-F1: ein Wert von 0 bis 1, der die drei Marken gleich gewichtet, egal wie viele Beiträge jede hat.

| | SB10k: 870 Tweets | GermEval 2017: 2'369 Beiträge über ein Bahnunternehmen | PotTS: 1'514 Tweets |
|---|---|---|---|
| Immer «neutral» antworten | 33 (.167) | 69 (.272) | 36 (.175) |
| 0.4.4, `TextBlobDE(text).sentiment` | 45 (.442) | 47 (.356) | 43 (.384) |
| 0.5.0, `TextBlobDE(text).sentiment` | 47 (.470) | 45 (.375) | 45 (.421) |
| 0.5.0, `LexiconAnalyzer().analyze(text)` | 56 (.549) | 47 (.366) | 69 (.633) |

In Worten:

- **Etwa die Hälfte der Antworten stimmt**; ein Würfel mit drei Seiten hätte bei einem Drittel recht.
- In der zweiten Sammlung sind die meisten Beiträge neutral. Dort stimmt die Antwort «neutral» öfter (69 von 100) als beide Analysen (45 und 47). Ein hoher Anteil richtiger Antworten allein sagt wenig; darum steht der zweite Wert dabei.
- `LexiconAnalyzer` ist bei Tweets klar besser, weil es Emoticons und Emoji liest: 182 der 870 und 506 der 1'514 Tweets enthalten eines.
- Die Polarität eines einzelnen Textes ist ein Hinweis. Der Durchschnitt vieler Texte (alle Rezensionen eines Buchs, alle Beiträge einer Woche) ist nützlicher.

Was die Analysen nicht sehen:

```{cast} sentiment-limits
```

- Ironie (`Na toll`), Wörter ausserhalb der Liste (`der Hammer`, `schmutzig`) und eine Verneinung, die nach dem Wort kommt (`Ich mag das nicht`).
- **Die Subjektivität ist bei fast jedem Text 0.0.** Die Wortliste hat dafür keine Werte; nur Emoticons und Emoji haben einen.
- Die Liste hat etwa 8'000 Wortformen mit fünf Werten (-1.0, -0.7, 0, 0.7, 1.0). Zwischen «gut» und «wunderbar» unterscheidet sie nicht.

## Nicht verfügbar

textblob-de hat die Methoden von TextBlob. Einige davon brauchen englische Daten oder einen Online-Dienst und gehen für Deutsch nicht:

```{cast} limits-methods
```

| Nicht verfügbar | Warum |
|---|---|
| `translate()`, `detect_language()` | TextBlob hat den Übersetzungsdienst entfernt, den sie benutzten. |
| `correct()`, `spellcheck()` | Das Paket enthält keine deutschen Rechtschreibdaten. |
| `definitions`, `synsets`, `define()` sowie `lemma` und `lemmatize()` eines einzelnen `Word` | Sie benutzen WordNet, ein englisches Wörterbuch. Für Grundformen nimm `blob.words.lemmatize()`; siehe [Wortarten und Grundformen](tagging.md). |
| `sentiment_assessments` | Nimm `LexiconAnalyzer().assessments(text)`; siehe [Stimmung](sentiment.md). |

## Im Browser

Die Bibliothek läuft unverändert im Python eines Browsers. Was dort anders ist (keine Dateien, kein Netz, etwa 9 MB beim ersten Laden), steht auf der Seite [textblob-de im Browser](browser.md).

## Selbst nachmessen

Die Programme, die diese Zahlen geliefert haben, liegen im Ordner [`benchmarks`](https://github.com/markuskiller/textblob-de/tree/dev/benchmarks) des Repositorys, die Resultate jeder Version in `benchmarks/results`. Zwei der Programme laden die Testsammlungen herunter; sie sind nicht Teil des Repositorys. Ein Befehl für jede Tabelle dieser Seite:

```console
uv run python benchmarks/fetch_ud.py
uv run python benchmarks/sentences.py
uv run python benchmarks/newlines.py
uv run python benchmarks/words.py
uv run python benchmarks/tagging.py
uv run python benchmarks/fetch_sentiment.py
uv run python benchmarks/sentiment.py
uv run python benchmarks/sentiment.py --analyzer LexiconAnalyzer
```

| Sammlung | Quelle |
|---|---|
| GSD, HDT, PUD, LIT | deutsche Baumbanken von [Universal Dependencies](https://universaldependencies.org/), Testdateien |
| Dialog 1, Dialog 2 | für dieses Projekt geschrieben; in `tests/data` |
| SB10k | Cieliebak et al. 2017, Tweets, Testteil |
| GermEval 2017 | Wojatzki et al. 2017, Beiträge über die Deutsche Bahn, Entwicklungsdatei |
| PotTS | Sidarenka 2016, Potsdam Twitter Sentiment Corpus, Testteil |
