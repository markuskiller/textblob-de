# Sentences

textblob-de finds sentences with rules: a list of German abbreviations, and rules for quotation marks, ordinal numbers, dates and ellipses. No trained model and no data download are needed.

## What the rules know

```{cast} sentences-rules
```

A full stop does not end a sentence after an ordinal number (`3.`), inside a time (`8.30`), or after an abbreviation of the list (`Dr.`, `ca.`, `z. B.`). A question mark inside quotation marks stays with its sentence when the sentence goes on (`«Wo bist du?», fragte er.`).

## Where a sentence is in the text

```{cast} sentences-positions
```

`start` and `end` are positions in the text you gave. `raw_sentences` returns the sentences as plain strings.

## Your own abbreviations

The bundled list has about 170 abbreviations. A text from a special field has more. Add them to the tokenizer:

```{cast} sentences-abbreviations
```

Upper or lower case and the final full stop do not matter: `"Abschn."`, `"abschn"` and `"i.d.R."` are all understood.

## Headings and lists: what a line break means

A heading has no full stop. By default a single line break counts as a space, so a heading runs into the sentence after it. The option `newlines` changes this:

```{cast} sentences-newlines
```

| `newlines=` | A single line break | Use it for |
|---|---|---|
| `"space"` (default) | is white space; only a blank line ends a sentence | running text, also when its lines are wrapped |
| `"break"` | ends a sentence | one sentence or heading per line, lists, subtitles |
| `"auto"` | ends a sentence if the line has no final punctuation, does not end in a comma or a hyphen and is clearly shorter than a full line | running text with headings and lists in between |

`"auto"` is not suitable for narrow columns: there many lines are short, and it splits too often.

## Limits

```{cast} sentences-limits
```

- After an abbreviation, a new sentence is found only if it starts with an article, a pronoun, a preposition, a conjunction or an adverb (`Dann`), not if it starts with a noun or a name (`Peter`). An abbreviation is far more often followed by a name than by a new sentence.
- A sentence without final punctuation is not found, unless a blank line follows or `newlines` is set.

On the test sets the library finds 5,145 of 5,712 sentence boundaries and sets 39 that are wrong; see [What the library can and cannot do](limits.md#sentences).

## The tokenizer of the pattern code

`PatternTokenizer` is the second tokenizer of the package. It is used by the tagger, the parser and the default analyzer when they are called on their own. As the tokenizer of a blob it returns sentences that are put together from the tokens again, with a space before the punctuation:

```{cast} sentences-pattern
```

Use the default tokenizer unless you need the tokens of the pattern code.
