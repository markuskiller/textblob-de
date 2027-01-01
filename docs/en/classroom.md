# Recipes for teaching

Five short tasks on one text: for a lesson at school, an introductory course at a university, a workshop, or for learning on your own. Each works in a Python session as it is shown, and on the page [textblob-de in the browser](browser.md) without an installation. Press *Step* to go through a recipe line by line with a group.

The results are shown as the library gives them, with their mistakes. Finding the mistakes is part of the task.

## The text

A short text with seven sentences. Put your own text between the three quotation marks.

```{cast} classroom-text
```

*To discuss:* Count the words of the first sentence by hand. What counts as a word? (Punctuation does not.)

## Which words are frequent?

Go on in the same session. `Counter` counts how often each word occurs:

```{cast} classroom-frequency
:steps: 4-
```

The most frequent words of nearly every German text are articles, pronouns and `und`. The tags help to count the nouns only.

*To discuss:* `Jeden` is in the list of adjectives. What is it? `sicher` is not in the list: is that a mistake? (Here it says how the ships find the harbour, so it is used as an adverb.) The tagger is right for about four words in five.

## How long are the sentences?

```{cast} classroom-sentences
:steps: 4-
```

*To discuss:* Compare two texts, for example a news report and a fairy tale. Which has the longer sentences? Does the longest sentence read harder than the others?

## Verbs and their forms

The tag `VB` marks a verb. `lemma` gives the infinitive, `conjugate` a form:

```{cast} classroom-verbs
```

*To discuss:* The text has three verbs, the result has two. Which one is missing, and where is its second part? (`zündet ... an`: the tagger does not know `zündet`, and a separable verb is not put together.) Which of the forms of `steigen` is irregular?

## Which reviews sound positive?

`LexiconAnalyzer` gives every text a number from -1.0 (negative) to 1.0 (positive):

```{cast} classroom-reviews
```

The first two reviews are clear, the third is neutral. The fourth shows the limit: `Nicht schlecht` counts 1.0 and `enttäuscht` -1.0, so the sum is 0.0, and a reader would call the review rather negative.

*To discuss:* Write a review that a reader calls negative and the program calls positive. (Irony works: `Na toll.`) Which words does the program know? `assessments` shows them.

## More

- [Sentiment](sentiment.md) explains what the analyzer counts and what it cannot see.
- [What the library can and cannot do](limits.md) says how often each result is right. It is worth showing these figures in a course: a program that is right four times in five is useful for counting, and not to be trusted for a single word.
- [The bundled pattern functions](pattern.md) has more on verbs, nouns and adjectives.
