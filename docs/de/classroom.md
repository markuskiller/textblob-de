# Rezepte für Unterricht und Lehre

Fünf kurze Aufgaben zu einem Text: für eine Lektion an der Schule, einen Einführungskurs an der Hochschule, einen Workshop oder zum Selberlernen. Jede läuft in einer Python-Sitzung so, wie sie hier steht, und auf der Seite [textblob-de im Browser](browser.md) ohne Installation. Mit *Schritt* lässt sich ein Rezept mit einer Gruppe Zeile um Zeile durchgehen.

Die Resultate stehen da, wie die Bibliothek sie liefert, mit ihren Fehlern. Die Fehler zu finden, gehört zur Aufgabe.

## Der Text

Ein kurzer Text mit sieben Sätzen. Setz deinen eigenen Text zwischen die drei Anführungszeichen.

```{cast} classroom-text
```

*Zum Besprechen:* Zählt die Wörter des ersten Satzes von Hand. Was zählt als Wort? (Satzzeichen nicht.)

## Welche Wörter sind häufig?

Weiter in der gleichen Sitzung. `Counter` zählt, wie oft jedes Wort vorkommt:

```{cast} classroom-frequency
:steps: 4-
```

Die häufigsten Wörter fast jedes deutschen Textes sind Artikel, Pronomen und `und`. Mit den Wortarten lassen sich nur die Nomen zählen.

*Zum Besprechen:* `Jeden` steht in der Liste der Adjektive. Was ist es wirklich? `sicher` steht nicht in der Liste: Ist das ein Fehler? (Hier sagt es, wie die Schiffe den Hafen finden, es ist also als Adverb gebraucht.) Die Bestimmung stimmt bei etwa vier von fünf Wörtern.

## Wie lang sind die Sätze?

```{cast} classroom-sentences
:steps: 4-
```

*Zum Besprechen:* Vergleicht zwei Texte, zum Beispiel eine Zeitungsmeldung und ein Märchen. Welcher hat die längeren Sätze? Liest sich der längste Satz schwerer als die anderen?

## Verben und ihre Formen

Das Tag `VB` bezeichnet ein Verb. `lemma` gibt den Infinitiv, `conjugate` eine Form:

```{cast} classroom-verbs
```

*Zum Besprechen:* Der Text hat drei Verben, das Resultat zwei. Welches fehlt, und wo steht sein zweiter Teil? (`zündet ... an`: Die Bibliothek kennt `zündet` nicht, und ein trennbares Verb wird nicht zusammengesetzt.) Welche der Formen von `steigen` ist unregelmässig?

## Welche Rezensionen klingen positiv?

`LexiconAnalyzer` gibt jedem Text eine Zahl von -1.0 (negativ) bis 1.0 (positiv):

```{cast} classroom-reviews
```

Die ersten zwei Rezensionen sind eindeutig, die dritte ist neutral. Die vierte zeigt die Grenze: `Nicht schlecht` zählt 1.0 und `enttäuscht` -1.0, die Summe ist 0.0. Eine Leserin würde die Rezension eher negativ nennen.

*Zum Besprechen:* Schreibt eine Rezension, die Menschen negativ und das Programm positiv nennt. (Ironie geht: `Na toll.`) Welche Wörter kennt das Programm? `assessments` zeigt sie.

## Mehr

- [Stimmung](sentiment.md) erklärt, was die Analyse zählt und was sie nicht sehen kann.
- [Was die Bibliothek kann und was nicht](limits.md) sagt, wie oft jedes Resultat stimmt. Es lohnt sich, diese Zahlen in einem Kurs zu zeigen: Ein Programm, das in vier von fünf Fällen recht hat, taugt zum Zählen, und bei einem einzelnen Wort ist ihm nicht zu trauen.
- [Die mitgelieferten Funktionen von pattern](pattern.md) hat mehr zu Verben, Nomen und Adjektiven.
