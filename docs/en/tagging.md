# Tags and base forms

## Tags

The tagger looks each word up in a list of 55,000 German word forms and then corrects the tag with rules about the neighbouring words and about word endings.

```{cast} tagging-tags
```

The tags are those of the Penn Treebank, as in TextBlob; the [quick-start](quickstart.md#parts-of-speech) has a table. The finer German tags (STTS: `ADJA`, `VVFIN`, `ARTDEF` ...) and the punctuation are options of the tagger:

```{cast} tagging-tagsets
```

With `tagset="stts"` the full stop is part of the result, with the tag `S`.

## Base forms

`lemmatize()` reduces each word to its base form: a verb to the infinitive, an adjective to the form without an ending, a noun to the singular.

```{cast} tagging-lemmas
```

`PatternParserLemmatizer` returns the base forms with their tags. In both results `Kinder` is not reduced to `Kind`: plural nouns mostly stay as they are.

## Singular and plural of one word

```{cast} tagging-words
```

These methods work with rules about word endings, not with a dictionary.

## Chunks: the parser

`parse()` returns each word with its tag and the chunk it belongs to (`NP`: noun phrase, `VP`: verb phrase, `PP`: preposition, `PNP`: prepositional noun phrase). With `pprint=True` the result is a table:

```{cast} tagging-parse
```

## Limits

```{cast} tagging-limits
```

- **Tags**: `spannendes` is an adjective, `gelesen` a verb. Measured on three collections of German text, the exact tag is right for 79 to 83 words in 100, and the class of word (noun, verb, adjective ...) for 85 to 89 in 100.
- **Base forms** are right for 76 to 78 in 100 nouns, verbs and adjectives. Half of these words are a base form already; of the words that have to be changed, fewer are right. Plurals with an umlaut (`Dächern`) stay as they are, and a rule can give a form that does not exist (`Büche`).
- With `tagset="stts"` the parser returns the word itself in lower case as its base form (`hat`, not `haben`): its rules for base forms work with the Penn tags.

The figures for each collection are on the page [What the library can and cannot do](limits.md#tags-and-base-forms).
