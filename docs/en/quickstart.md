# Quick-start

This page takes ten minutes. You need Python 3.10 or later; nothing else has to be set up.

## Install

```console
pip install -U textblob-de
```

The line installs textblob-de and the two libraries it builds on, TextBlob and NLTK. No data has to be downloaded afterwards. (If you have no Python on your computer, use the page [In the browser](browser.md).)

Start Python and type the lines after `>>>`. The lines without `>>>` are what Python answers.

## A first blob

A *blob* is a text that textblob-de has read. Make one from any German text:

```{cast} quickstart
:steps: 1-3
```

Nothing is printed yet. The work is done when you ask for a result.

## Sentences

```{cast} quickstart
:steps: 4-6
```

The full stops in `8.15` and in `Dr.` do not end a sentence. Each sentence is a small blob of its own: it has words, tags and a sentiment, like the whole text.

## Words

```{cast} quickstart
:steps: 7-9
```

`words` leaves the punctuation out, `tokens` keeps it. `count` does not look at capital letters: it finds `Der`.

## Parts of speech

```{cast} quickstart
:steps: 10-11
```

Each word comes with a *tag*, a short name for its part of speech:

| Tag | Meaning | Example |
|---|---|---|
| `NN`, `NNS` | noun, plural noun | `Zug`, `Schiffe` |
| `NNP` | name | `Bern` |
| `VB` | verb | `fährt` |
| `JJ` | adjective | `schön` |
| `RB` | adverb | `auch` |
| `DT` | article | `der` |
| `IN` | preposition | `nach` |
| `PRP`, `PRP$` | pronoun, possessive pronoun | `sie`, `seine` |
| `CC` | conjunction | `und` |
| `CD` | number | `8.15` |

Look at the result before you use it: `mit` belongs to the verb here (`mitkommen`) and is not a preposition, and `Dr.` is not a noun. The tagger is right for about five words in six. [Tags and base forms](tagging.md) tells more.

## Noun phrases

A noun phrase is a noun with the words that belong to it.

```{cast} quickstart
:steps: 12
```

`Der Zug` is missing: not every noun phrase is found.

## Base forms

```{cast} quickstart
:steps: 13
```

`fährt` becomes `fahren` and `wartet` becomes `warten`. `Kommt` stays as it is, because a word with a capital letter is taken for a noun. Base forms are right for about four words in five.

## Sentiment

Does a text sound positive or negative? The *polarity* is a number from -1.0 (negative) to 1.0 (positive); 0.0 means neutral or unknown.

```{cast} quickstart
:steps: 14-16
```

The second number, the subjectivity, is 0.0 for nearly every German text; the word list has no values for it yet.

A blob with several sentences returns the mean of its sentences:

```{cast} quickstart
:steps: 17-19
```

One positive and one negative sentence give 0.0. Look at the sentences when a text is longer than one sentence.

The polarity comes from a list of words. It does not understand irony, and it does not know every word. [Sentiment](sentiment.md) shows what works, what does not, and a second, faster analyzer that also reads emoticons.

## What next

- [Recipes for teaching](classroom.md): count words, compare sentence lengths, sort reviews.
- [What the library can and cannot do](limits.md): how often each result is right.
- The library has the same methods as TextBlob. The [TextBlob quick-start](https://textblob.readthedocs.io/en/dev/quickstart.html) shows more of them; write `TextBlobDE` where it says `TextBlob`. Methods that need English data (spelling correction, word definitions) and translation are not available for German; see [the list](limits.md#not-available).
