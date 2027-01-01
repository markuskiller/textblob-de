# What the library can and cannot do

textblob-de works with word lists and rules. It has no trained language model. This keeps it small (half a megabyte), quick to install and usable offline and in a browser, and it sets limits to how often a result is right.

This page says how often. The figures were measured on published test texts in which people have marked the sentences, the tags, the base forms or the opinion by hand. Use them to judge a result before you rely on it.

## In short

| Task | Right, out of 100 | Good for | Not good for |
|---|---|---|---|
| Sentences | 90 of 100 sentence ends found; 99 of 100 that it sets are right | running text with punctuation | headings, lists, text without final punctuation (see the option [`newlines`](sentences.md)) |
| Words of a sentence | 97 to 100 | running text | direct speech in German quotation marks (`„Ich`), see [Words](#words) |
| Tags (word class) | 85 to 89 | counting nouns, verbs, adjectives in a text | a decision about a single word |
| Tags (exact German tag) | 79 to 83 | | grammar analysis |
| Base forms | 76 to 78 of 100 nouns, verbs and adjectives | verbs and adjectives in common use | plural nouns, rare words |
| Sentiment | 45 to 69 of 100 posts (positive, negative or neutral) | comparing groups of texts | a verdict on one text; irony |

## Sentences

Measured on 6,013 sentences: four collections (news and web text, computer news, Wikipedia, prose from around 1800) and two short dialogues. *Wrong* is a sentence end that the library sets where there is none; *missed* is one that it does not find. F1 is a score from 0 to 1 that combines both.

| Test text | Sentences | 0.4.4: F1 (wrong / missed) | 0.5.0: F1 (wrong / missed) |
|---|---|---|---|
| GSD: web, news, reviews | 977 | 0.924 (8 / 124) | 0.926 (4 / 125) |
| HDT: computer news | 2,000 | 0.889 (37 / 349) | 0.894 (21 / 347) |
| PUD: news, Wikipedia | 1,000 | 0.987 (20 / 4) | 0.993 (11 / 3) |
| LIT: prose around 1800 | 1,920 | 0.973 (7 / 88) | 0.974 (2 / 92) |
| Dialogue 1 | 77 | 0.882 (17 / 2) | 0.993 (1 / 0) |
| Dialogue 2 | 39 | 0.871 (11 / 0) | 1.000 (0 / 0) |

In words:

- Of 5,712 sentence ends the library finds 5,145, which is 90 in 100. It sets 39 that are wrong.
- **Nearly all missed sentence ends have no full stop.** Of the 567 that are missed, 318 come after a heading or another line without any final sign, and 218 after a colon or semicolon, where the test texts start a new sentence and the library does not. Only 31 come after a full stop, question mark or exclamation mark.
- In running text with normal punctuation (PUD, the dialogues) nearly every sentence is found.
- Direct speech is the largest gain over 0.4.4: a quotation with a question mark is no longer cut from the sentence that goes on after it.
- None of the test texts is modern fiction.

For text with headings or lists, the option `newlines` of the tokenizer helps. Wrong and missed sentence ends when the test texts are laid out in three ways (the layouts are simulated):

| Test text | Layout | `"space"` (default) | `"auto"` | `"break"` |
|---|---|---|---|---|
| GSD | one paragraph per line | 4 / 129 | 4 / 18 | 6 / 15 |
| GSD | lines wrapped at 62 characters | 4 / 129 | 12 / 51 | 1,420 / 13 |
| GSD | lines wrapped at 38 characters | 4 / 129 | 139 / 52 | 2,501 / 12 |
| HDT | one paragraph per line | 21 / 357 | 21 / 29 | 18 / 21 |
| HDT | lines wrapped at 62 characters | 21 / 357 | 46 / 111 | 3,583 / 20 |
| HDT | lines wrapped at 38 characters | 21 / 357 | 371 / 140 | 6,320 / 20 |
| LIT | one paragraph per line | 2 / 93 | 2 / 9 | 2 / 7 |
| LIT | lines wrapped at 62 characters | 2 / 93 | 2 / 32 | 3,544 / 7 |
| LIT | lines wrapped at 38 characters | 2 / 93 | 139 / 46 | 6,076 / 5 |

`"auto"` finds most headings when a line is a paragraph. It is not suitable for narrow columns, and `"break"` only for text with one sentence or heading per line.

## Words

Measured on the sentences of the four collections. A word counts as found when it begins and ends where the collection has a word. The score is F1, as above.

| Test text | Words | 0.4.4 | 0.5.0 |
|---|---|---|---|
| GSD: web, news, reviews | 16,225 | 0.978 | 0.978 |
| HDT: computer news | 37,354 | 0.993 | 0.993 |
| PUD: news, Wikipedia | 21,001 | 0.969 | 0.970 |
| LIT: prose around 1800 | 40,340 | 0.996 | 0.996 |

```{cast} limits-words
```

In words:

- 97 to 100 of 100 words are cut where the collections cut them.
- **German quotation marks stay attached to the word next to them**: `„Ich`, `morgen.“`, and the same with `«` and `»`. Such a word is not found in the word lists: it is called a noun, and the default sentiment analyzer finds no value for it (`LexiconAnalyzer` cuts the words itself and does). Straight quotation marks (`"`) are separated. For a text with direct speech, replace the marks first, as in the example.
- A compound with a hyphen stays one word (`Qing-Dynastie`, `E-Mails`). The collections cut at the hyphen; this is the most frequent difference, and a matter of convention.

## Tags and base forms

Measured on 81,763 words of three collections, without punctuation.

| Test text | Exact German tag (STTS) | Word class (11 classes) | Base form of nouns, verbs, adjectives |
|---|---|---|---|
| GSD: web, news, reviews | 82.5 (0.4.4: 77.3) | 89.0 (86.1) | 78.2 (74.2) |
| HDT: computer news | 79.4 (75.6) | 86.9 (84.7) | 75.7 (73.0) |
| LIT: prose around 1800 | 80.2 (73.8) | 85.5 (83.0) | 77.9 (75.1) |

In words:

- **About one word in eight gets the wrong word class** (a noun is called an adjective), and about one in five the wrong exact tag. Libraries with a trained model, such as spaCy or Stanza, are more accurate and many times larger.
- A count over a whole text (how many nouns, which verbs) is useful. A statement about one word needs a look by a person.
- **About one base form in four is wrong.** Leaving every word as it is would be right for half of them (50 to 53 in 100), so the rules add about 25 in 100. Verbs and adjectives do best. Plural nouns mostly stay as they are (`Kinder`, `Dächern`).
- The tagger reads about 10,000 words per second.

Known mistakes:

```{cast} tagging-limits
```

- An adjective with an ending that the word list lacks is called a noun (`spannendes`), and a participle at the end of the sentence a particle (`gelesen`).
- `pluralize()` and `singularize()` work by rules on the ending: `Buch` becomes `Büche`.
- The base form of the parser is written in lower case, also for a noun (`hunger`).
- **With `tagset="stts"` the parser returns the word itself as base form** (`hat`, not `haben`), because its rules for base forms work with the other tag set. Use the default tags when you need base forms.

## Sentiment

Measured on three collections of posts from social media. People have marked each post as positive, negative or neutral. **All three are social media**: short, informal texts with irony, dialect and spelling of their own. This is the hardest kind of text for a word list. There are no figures for reviews or news, because there is no test collection for them that may be used freely.

The table shows how many posts in 100 get the right one of the three marks, and in brackets the macro-F1, a score from 0 to 1 that counts the three marks equally, however many posts each has.

| | SB10k: 870 tweets | GermEval 2017: 2,369 posts about a railway company | PotTS: 1,514 tweets |
|---|---|---|---|
| Always answering "neutral" | 33 (.167) | 69 (.272) | 36 (.175) |
| 0.4.4, `TextBlobDE(text).sentiment` | 45 (.442) | 47 (.356) | 43 (.384) |
| 0.5.0, `TextBlobDE(text).sentiment` | 47 (.470) | 45 (.375) | 45 (.421) |
| 0.5.0, `LexiconAnalyzer().analyze(text)` | 56 (.549) | 47 (.366) | 69 (.633) |

In words:

- **About half of the answers are right**, where a coin with three sides would be right for a third.
- In the second collection most posts are neutral. There the answer "neutral" every time is right more often (69 in 100) than either analyzer (45 and 47). A high share of right answers alone says little; that is why the second score is given.
- `LexiconAnalyzer` is clearly better on tweets, because it reads emoticons and emoji: 182 of the 870 and 506 of the 1,514 tweets contain one.
- The polarity of one text is a hint. The mean of many texts (all reviews of a book, all posts of a week) is more useful.

What the analyzers cannot see:

```{cast} sentiment-limits
```

- Irony (`Na toll`), words outside the list (`der Hammer`, `schmutzig`), and a negation that comes after the word (`Ich mag das nicht`).
- **The subjectivity is 0.0 for nearly every text.** The word list has no values for it; only emoticons and emoji have one.
- The list has about 8,000 word forms with five values (-1.0, -0.7, 0, 0.7, 1.0). It does not grade between "good" and "wonderful".

## Not available

textblob-de has the methods of TextBlob. Some of them need English data or an online service and do not work for German:

```{cast} limits-methods
```

| Not available | Why |
|---|---|
| `translate()`, `detect_language()` | TextBlob removed the translation service they used. |
| `correct()`, `spellcheck()` | There is no German spelling data in the package. |
| `definitions`, `synsets`, `define()`, and `lemma` and `lemmatize()` of a single `Word` | They use WordNet, an English dictionary. For base forms use `blob.words.lemmatize()`; see [Tags and base forms](tagging.md). |
| `sentiment_assessments` | Use `LexiconAnalyzer().assessments(text)`; see [Sentiment](sentiment.md). |

## In a browser

The library runs in a browser's Python without changes. What is different there (no files, no network, a first load of about 9 MB) is on the page [textblob-de in the browser](browser.md).

## Measure it yourself

The programs that produced these figures are in the folder [`benchmarks`](https://github.com/markuskiller/textblob-de/tree/dev/benchmarks) of the repository, with the results of each version in `benchmarks/results`. The test collections are downloaded by two of the programs; they are not part of the repository. One command for each table of this page:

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

| Collection | Source |
|---|---|
| GSD, HDT, PUD, LIT | German treebanks of [Universal Dependencies](https://universaldependencies.org/), test files |
| Dialogue 1, Dialogue 2 | written for this project; in `tests/data` |
| SB10k | Cieliebak et al. 2017, tweets, test part |
| GermEval 2017 | Wojatzki et al. 2017, posts about Deutsche Bahn, development file |
| PotTS | Sidarenka 2016, Potsdam Twitter Sentiment Corpus, test part |
