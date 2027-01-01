# textblob-de

**textblob-de** reads German text with Python. It splits a text into sentences and words, names the part of speech of each word, finds noun phrases and base forms, and says whether a text sounds positive or negative. It is the German extension of [TextBlob](https://textblob.readthedocs.io/) and is used in the same way.

```{cast} start
```

Every example in this handbook is the recording of a real run. *Play* replays it, *Step* shows one line at a time, *Copy input* copies the lines to type.

## For whom

- **For teaching and for beginners.** One install line, no data to download, no account: at school, in an introductory course at a university, in adult education, in a workshop, or on your own. It also runs in a browser without an installation: see [In the browser](browser.md).
- **For quick looks at a text.** How long are the sentences? Which nouns are frequent? Which reviews sound negative?
- **Not for work that needs high accuracy.** The library works with word lists and rules, not with a trained model. About one word in five gets the wrong part of speech. [What the library can and cannot do](limits.md) gives the measured figures, so that you can judge a result.

## Install

```console
pip install -U textblob-de
```

That is all: the first example above runs right after this line, also without a network connection. Python 3.10 or later is needed.

## Where to go next

```{toctree}
:maxdepth: 1
:caption: Learn

quickstart
classroom
browser
limits
```

```{toctree}
:maxdepth: 1
:caption: Guides

sentences
tagging
sentiment
advanced_usage
pattern
```

```{toctree}
:maxdepth: 1
:caption: Reference

api_reference
changelog
contributing
authors
license
```
