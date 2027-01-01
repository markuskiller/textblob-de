# The bundled pattern functions

textblob-de contains the German part of the library [pattern](https://github.com/clips/pattern) (University of Antwerp): functions for the forms of German verbs, nouns and adjectives, and the tagger and parser that the blob uses. They can be called directly, as the module `pattern_de` of `textblob_de.packages`.

## Verbs

```{cast} pattern-verbs
```

`conjugate(verb, tense, person, number)` gives a form, `lemma` the infinitive, `lexeme` all forms, and `tenses` says which forms a word can be. The verb table has about 2,000 verbs; other verbs are conjugated by rules for regular verbs.

## Nouns

```{cast} pattern-nouns
```

`gender` guesses the gender from the ending of a noun (`'m'`, `'f'` or `'n'`). `article` gives the article for a gender and a role in the sentence; it does not look at the word itself.

## Adjectives

```{cast} pattern-adjectives
```

## Tagger and parser

```{cast} pattern-parse
```

`parsetree` returns sentences with their chunks and words as objects. A base form of the parser is written in lower case, also for a noun.

The functions are rule-based. They are right for common words and can be wrong for others; check a result that matters.
