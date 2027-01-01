# Die mitgelieferten Funktionen von pattern

textblob-de enthält den deutschen Teil der Bibliothek [pattern](https://github.com/clips/pattern) (Universität Antwerpen): Funktionen für die Formen deutscher Verben, Nomen und Adjektive sowie den Tagger und den Parser, die der Blob benutzt. Sie lassen sich direkt aufrufen, als Modul `pattern_de` von `textblob_de.packages`.

## Verben

```{cast} pattern-verbs
```

`conjugate(verb, tense, person, number)` gibt eine Form, `lemma` den Infinitiv, `lexeme` alle Formen, und `tenses` sagt, welche Formen ein Wort sein kann. Die Verbtabelle hat etwa 2'000 Verben; andere Verben werden nach den Regeln für regelmässige Verben konjugiert.

## Nomen

```{cast} pattern-nouns
```

`gender` schätzt das Geschlecht aus der Endung eines Nomens (`'m'`, `'f'` oder `'n'`). `article` gibt den Artikel für ein Geschlecht und eine Rolle im Satz; das Wort selbst schaut es nicht an.

## Adjektive

```{cast} pattern-adjectives
```

## Tagger und Parser

```{cast} pattern-parse
```

`parsetree` gibt Sätze mit ihren Wortgruppen und Wörtern als Objekte zurück. Eine Grundform des Parsers ist kleingeschrieben, auch bei einem Nomen.

Die Funktionen arbeiten mit Regeln. Bei gebräuchlichen Wörtern stimmen sie, bei anderen können sie falsch liegen; prüf ein Resultat, auf das es ankommt.
