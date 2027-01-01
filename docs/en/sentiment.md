# Sentiment

The *polarity* of a text is a number from -1.0 (negative) to 1.0 (positive). It comes from a list of about 8,000 German word forms, each with a value: `gut` 1.0, `einfach` 0.7, `langsam` -0.7, `schlecht` -1.0. textblob-de has two analyzers that use this list.

## The default: `PatternAnalyzer`

```{cast} sentiment-default
```

The default analyzer parses each sentence, reduces the words to their base forms and looks them up. A blob with several sentences returns the mean of its sentences. `polarity` is a shortcut for `sentiment.polarity`.

## By look-up: `LexiconAnalyzer`

`LexiconAnalyzer` looks each word up without parsing the sentence. It reads a text in about 0.03 milliseconds instead of 2, and it counts emoticons, emoji and negations:

```{cast} sentiment-lexicon
```

- `:-)` counts 1.0, `:-(` counts -1.0; so do about a hundred emoji.
- A negation (`nicht`, `kein`, `nie`, `ohne` ...) turns the value of a word among the three words after it: `nicht gut` is -1.0, `Kein Problem` is 1.0.
- `keep_assessments=True` returns the words behind the result. The last entry of each tuple is `'mood'` for an emoticon or emoji.
- A word without an entry is looked up by its base form: `Erfolge` as `Erfolg`.

The values are added. A sum inside -0.7 .. 0.7 is reported as 0.0, so that one weak word alone decides nothing:

```{cast} sentiment-threshold
```

## Many texts: the blobber

A `BlobberDE` makes blobs that share their parts. Use it to give every text the same analyzer:

```{cast} sentiment-blobber
```

## Limits

```{cast} sentiment-limits
```

- **Irony** is not understood: `Na toll` counts as praise.
- **Words outside the list** count nothing: `der Hammer`, `schmutzig`.
- **A negation after the word** is not seen: `Ich mag das nicht.`
- **The subjectivity** is 0.0 for every word of the list; only emoticons and emoji have a value.
- `sentiment_assessments` of a blob is not available; use `LexiconAnalyzer().assessments(text)`.
- A long text with positive and negative parts tends to 0.0. Look at the sentences.

Measured on three collections of posts from social media, the default gives the right one of the three answers (positive, negative, neutral) for 45 to 47 posts in 100, `LexiconAnalyzer` for 47 to 69. Social media is the hardest kind of text for a word list. The figures are on the page [What the library can and cannot do](limits.md#sentiment).
