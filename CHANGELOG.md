# Changelog

## 0.5.0 (unreleased)

- **Python 3.10 or later is required** (`requires-python = ">=3.10"`, was 3.8). Use `textblob-de==0.4.4` on Python 3.8 and 3.9
- **Sentence splitting by rule; no NLTK data is needed any more.** This changes output. `NLTKPunktTokenizer`, the default tokenizer, keeps its name and still runs the code of NLTK's Punkt tokenizer, but without the trained German model: a list of abbreviations (new data file `textblob_de/data/de-abbreviations.txt`, 173 entries) and eight rules take its place. Nothing is downloaded: `python -m textblob.download_corpora` and `python -m nltk.downloader punkt_tab` are no longer necessary, and the result no longer depends on the installed NLTK version (tested with NLTK 3.7 to 3.10)
  - Fixed: ordinal numbers no longer end a sentence, `Mein 1. Hauptfach war doof mein 2. Versuch war etwas besser.` is one sentence ([Issue #8](https://github.com/markuskiller/textblob-de/issues/8)). A sentence that ends in a number is still found: `Er ist 3. Sie ist 4.`. An ordinal is recognised after an article, a possessive or a short preposition (`die 8. Klasse`, `ein 2. Versuch`, `im 1. Stock`, `die 1000. Ausgabe`, `die 3. UN-Resolution`); a year after a preposition ends the sentence (`seit 1990. Deutschland ...`)
  - Fixed: a sentence that ends in a full stop and a closing quotation mark (`.«`, `.“`, `.»`, `."`) is split from the next one ([Issue #14](https://github.com/markuskiller/textblob-de/issues/14)), and `»Komm!«, rief sie.` stays one sentence
  - Fixed: common abbreviations such as `ggf.`, `i.d.R.`, `Abb.`, `Abschn.`, `ca.`, `evtl.`, `Fa.` do not split a sentence. **New:** `NLTKPunktTokenizer(abbreviations=["Hst.", "lfd."])` adds abbreviations of your own texts; pass the tokenizer to `TextBlobDE(text, tokenizer=...)` or `BlobberDE(tokenizer=...)` ([Issue #20](https://github.com/markuskiller/textblob-de/issues/20))
  - **New:** `NLTKPunktTokenizer(newlines=...)` says what a single line break means: `"space"` (default: nothing; only a blank line ends a sentence), `"break"` (every line break ends a sentence) or `"auto"` (a line break ends a sentence after a short line without final punctuation, for headings and lists; not for narrow columns)
  - Changed: a blank line always ends a sentence (a heading without a full stop used to run into the next paragraph), a sentence is split after `...` or `…` when a capital letter follows, and a sentence no longer starts with white space when the text does
  - Measured on eight test sets (four German Universal Dependencies test files, two dialogue texts in two quotation styles, 5,712 sentence boundaries): mean F1 .910 → .972, false splits 100 → 39, missed boundaries 567 → 567. On held-out text that no rule was written on (11,400 boundaries): false splits 218 → 150, missed 1,239 → 1,241. Speed: more than 1 million characters per second. `benchmarks/sentences.py` reproduces the figures; the results are in `benchmarks/results/`. `benchmarks/fetch_ud.py` fetches the files of Universal Dependencies release 2.19 and checks each one against its SHA-256 value
  - Limits: a sentence without final punctuation (a heading) is only found at a blank line or with `newlines="break"` or `"auto"`; these are 511 of the 567 missed boundaries. After an abbreviation of the list, a new sentence is found if it starts with an article, pronoun, preposition, conjunction or adverb (`... Brot usw. Dann geht er.`), but not if it starts with a noun or a name
  - `PatternTokenizer` and the bundled `pattern` parser: the numbers `0.` to `31.` are no longer listed as abbreviations (`ABBREVIATIONS_DE`, `pattern_de.ABBREVIATIONS`). The same rules as above decide whether a number with a full stop is an ordinal inside a sentence. This removes the limitation of 0.4.4 (`Er ist 3. Sie ist 4.` is two sentences again) and covers larger numbers (`seinen 43. Geburtstag`, `die 100. Ausgabe`)
  - Everything that depends on the sentence boundaries changes with them: on the project's fixed text (46 short texts) the default tokenizer finds 278 sentences where 0.4.4 found 320 (21 texts differ; the blob sentiment of 14 and the noun phrases of 11 texts change with the boundaries). `tests/data/golden.json` is regenerated
  - The development set-up needs no NLTK data, and CI downloads none. One CI job runs with NLTK 3.8.1
- **Sentiment: nouns are found.** This changes output. `PatternAnalyzer` (the default analyzer) lower-cased the text before it looked a word up, and the 3,800 nouns of the polarity lexicon are written with a capital letter, so that no noun was ever found: `Das ist ein Erfolg` had polarity 0.0 ([Issue #22](https://github.com/markuskiller/textblob-de/issues/22))
  - Fixed: a word is looked up as it is written. `Das ist ein Erfolg` is 1.0, `Das war kein Erfolg` is -0.5, `Sie hat Angst.` is -1.0. A noun is also found in a text without capital letters (`das war ein erfolg`), unless its lower-case spelling is another German word: `Er sucht seinen Hund.` stays 0.0 (`sucht` is not `Sucht`), and so do `trotz`, `nichts` and the other words that the tagger lexicon or the verb table list in lower case
  - Changed: an adjective before a noun keeps its own value (`ein schöner Erfolg` gives two values; the bundled pattern code treated the adjective as an intensifier of the noun and dropped it). An entry with polarity 0 (`Auto`, `Hund`; 594 nouns) counts as an unknown word, so `Das ist ein hässliches Auto.` stays -1.0
  - Changed: an intensity word that no known word follows (`viel`, `mehr`, `kaum`, `wenig`, `extrem`, `gar`, `überhaupt`) counts for nothing. In 0.4.4 it lowered the mean polarity and was the only source of a subjectivity above 0.0: `Das Auto ist schön und kostet viel.` was (0.5, 0.5) and is (1.0, 0.0). Subjectivity is now 0.0 except for emoticons
  - The polarity lexicon `textblob_de/data/de-sentiment.xml` was audited and 69 of its entries corrected: the polarity sign of 41 entries contradicted the plain meaning of the word and is reversed (`furchtlos`, `schmerzlos`, `feinfühlig` were negative; `anwidern`, `androhen`, `krisengeschüttelt`, `Bärendienst` were positive), the spelling of 22 entries is corrected (`erqickend`, `Diphterie`, `Exitenzkrise`) and 6 entries are removed (five misspelled doubles of listed words, and `osteuropäisch`). The header of the file lists every changed entry; `LICENSES.md` and `NOTICE` record the modification. The lexicon now has 7,958 entries
  - Measured in three classes (macro-F1) on three German test sets, SB10k, GermEval 2017 and PotTS: .442 → .470, .356 → .374, .384 → .421; mean .394 → .422. A text takes 2 to 4 ms instead of 80 to 100 ms. `benchmarks/sentiment.py` reproduces the figures, `benchmarks/fetch_sentiment.py` fetches the test sets (not part of the repository)
  - **New:** `python tools/audit` checks the bundled lexicons for mistakes of form (duplicates, malformed entries, values outside the allowed set, a noun in lower case, the same word with opposite signs). It runs in CI
  - On the project's fixed text, the sentiment of 10 of the 46 texts changes. `tests/data/golden.json` is regenerated
- **Tagger: lexicon and rules audited.** This changes output: tags and lemmas, and with them noun phrases and sentiment
  - Fixed: the forms of `sein` and the pronoun `du` ([Issue #9](https://github.com/markuskiller/textblob-de/issues/9)). `Ich bin. Du bist. Er ist. Wir sind. Ihr seid. Sie sind.` is six times pronoun plus verb (it was `Du/JJ bist/NN` and `Ihr/PRP$ seid/NN`). The tagger lexicon lacked `bist`, `seid`, `hast`, `habt`, `wirst`, `willst`, `wollt`, `sollst`, `weisst`, `wisst`, `gibst`, `nimmst`, `siehst` and most other inflected verb forms. It now has every form of the auxiliary and modal verbs, the colloquial `hab`, and 16,995 further forms of the bundled verb table `de-verbs.txt` (38,440 → 55,348 forms). Not added as verb forms: 298 forms whose spelling with a capital letter is an entry of the lexicon (`ass`/`Ass`, `biss`/`Biss`, `wand`/`Wand`), and 20 forms that are far more often the inflected form of an adjective of the lexicon (`grüne`, `schnelle`, `bequeme`; they are listed as adjectives)
  - Fixed: `Peter hat einen schönen Hund.` has `schönen/JJ`, the noun phrase `schönen Hund` and polarity 1.0 ([Issue #6](https://github.com/markuskiller/textblob-de/issues/6)); the lexicon listed `schönen` as a verb
  - Changed: a text is tagged sentence by sentence. `PatternTagger`, `PatternParser` and `PatternParserLemmatizer` gave the whole text to the tagger as one sentence, so only the first word of a text was also looked up in lower case, and the contextual rules read across sentence ends. Now this holds for the first word of each sentence (`Das stimmt. Du hast recht.` has `Du/PRP`), also after an opening quotation mark or a dash. The form of the output is the same as before
  - Changed: a modal verb is `MD` in the default tag set (`kann`, `will`, `muss`, `darf` and 61 other forms were `VB`; `sollte` already was `MD`). With `tagset="stts"` the forms of `sein`, `haben` and `werden` are `VAFIN`, `VAINF`, `VAPP` also as full verbs, as STTS defines it (`Er ist krank` was `ist/VVFIN`), and modal verbs are `VMFIN`, `VMINF`, `VMPP`. No other verb has these tags (`Er kommt wieder` had `kommt/VAFIN`, because some contextual rules make an auxiliary of any verb)
  - The tagger lexicon `de-lexicon.txt` was audited: 178 forms were listed twice (and one more on a line that held two entries), 176 of them with different tags of which only the second was used (now one entry with both tags; the first tag was chosen for each form); 392 entries were written with `ß` and never found, because the tagger looks every word up with `ss` (269 rewritten, 123 removed because the form with `ss` is listed); 1,883 lines had the tag `VB` (1,858 entries after the steps before), which is not an STTS tag and came out as `VB` in every tag set (the infinitives are `VVINF` now, 46 other forms have the tag of their form); in 45 entries `ue`, `ae` or `oe` had been turned into an umlaut (`Feür`, `Maür`, `Qülle`, `aktüll`, `isrälisch`, `Köxistenz`: 33 removed because the right form is listed, 12 rewritten); 25 entries had a wrong part of speech (`durchs`, `dito`, `feil` and eight adjectives were nouns; `Alltag`, `Rang`, `Begriffe`, `Wandels` were not); one line held two entries. Every changed entry is listed in the pull request
  - The contextual rules `de-context.txt` were audited. Six rules are removed, because each made a wrong tag in a very frequent construction: an auxiliary before a participle became an adverb (`Er hat es gesehen`: `hat/RB`), an adverb before an auxiliary became a participle (`Gestern hat er ...`: `Gestern/VBN`), a noun at the start of a sentence became an adverb before a verb (`Kinder spielen gern`) or a participle before an auxiliary, and a pronoun after a subordinating conjunction became an adjective (`Wenn er kommt`: `er/JJ`). One rule had a misspelt tag and never applied; two rules use commands (`PREV1OR2OR3WD`, `NEXT1OR2OR3WD`) that the bundled code did not implement, it does now. Three rules are added: the word `Ihr` before a finite verb is a pronoun (`Ihr seid`, `Ihr habt`, `Ihr könnt`), before a noun it stays possessive
  - Fixed: the lemma of a verb form written with `ß`. The verb table is written with `ss`, so such a form was never found and its lemma was guessed: `ließ` gave `laßen`, `heißt` gave `heeißen`, `mußte` gave `mußen`. They give `lassen`, `heißen`, `müssen` now. The lemma has `ß` where standard German writes it (`stieß` → `stoßen`, `schloß` → `schließen`, `grüßt` → `grüßen`) and `ss` everywhere else. A form that is not tagged as a verb still gets no verb lemma: `aß` is one, because `ass` is among the 298 forms above
  - Fixed: damaged forms in the verb table `de-verbs.txt`. In 57 forms of seven verbs `ue` had been turned into `ü` (`überqüren`, `qüllen`, `beqümen`, `qütschen`; `tü`, `tüst`, `tünd` of `tun` and `kundtun`; `braü`), and one form had a capital letter (`Wuchsen`). `quillt` had the lemma `qüllen`; `überquert` and `tue` were not found and were nouns. They are verbs with the lemmas `quellen`, `überqueren`, `tun` now
  - Measured on three German treebank test files (Universal Dependencies GSD, HDT, LIT; 81,763 words), share of right tags in eleven coarse classes: 86.1 → 92.3, 84.7 → 89.8, 83.0 → 89.2 per cent; right lemmas of nouns, verbs and adjectives: 74.2 → 79.8, 73.0 → 77.7, 75.1 → 79.4; right STTS tags: 77.3 → 86.8, 75.6 → 83.2, 73.8 → 84.6 (2.5, 1.8 and 3.9 points of these come from the verb class alone). Sentiment (macro-F1): SB10k .470 → .474, GermEval .374 → .370, PotTS .421 → .416, mean .422 → .420: with better lemmas more words of a text are found in the polarity lexicon, and on two sets more of these hits disagree with the label than agree. Tagging is as fast as before; the first use reads the larger lexicon (about 10 ms more). `benchmarks/tagging.py` reproduces the figures
  - Changed: a contextual rule changes the tag of a known word only to a tag that the lexicon lists for this word. The rules come from a Brill tagger, where this is the condition of every rule ("change X to Y in this context, if the word is unknown or can be Y"), and a line of the lexicon lists the possible tags of a form for this purpose. The bundled code kept the first tag only and applied every rule to every word: `Kinder spielen gern.` had `gern/RP`, `Er hat es gesehen.` had `gesehen/RP`, `Frau Keller` at the start of a sentence had `Frau/JJ`, `keine Zeit` had `keine/JJ`. For the condition, a verb form of the lexicon has every verb tag that the verb table gives it (4,435 entries), and a capitalised entry also has the tags of the same word in lower case, which it can be at the start of a sentence (`Liebe NN ADJA`, 857 entries). `pattern_de.parser.lexicon.tags(word)` returns the tags of a word; `find_tags(tokens, lexical=False)` tags without the condition
  - `python tools/audit` now also checks the tagger lexicon (a form listed twice, a malformed line, a tag the code does not know, `ß`, a wrong umlaut, a noun in lower case, order, encoding, a missing form of an auxiliary or modal verb or of the verb table), the two rule files (a tag or a command that the code does not know, wrong number of arguments, no rules) and the verb table (a line without 24 forms, a form that is not in lower case, `ß`, a wrong umlaut, a line listed twice)
  - On the project's fixed text, the tags of 43 of the 46 texts change, the lemmas of 38, the noun phrases of 19 and the sentiment of 14. `tests/data/golden.json` is regenerated
- **Word lists in the code audited.** The abbreviations, emoticons, gender endings, plural and singular rules and verb prefixes of the bundled pattern code, and the negations of `PatternAnalyzer`
  - Fixed: the plural of nouns in `-rau`. `Word("Frau").pluralize()` gave `Fraün`; it gives `Frauen`. The rule was damaged by the same wrong umlaut as the lexicon (`raün`), and two singular rules with it (`raün`, `haün`)
  - Fixed: `gender()` of the bundled pattern code tried its three lists of endings one after the other, so the neuter endings `-lein` and `-ma` never applied: `Fräulein` was feminine because of `-in`, `Thema`, `Klima`, `Drama` because of `-a`. The longest ending decides now. Of the nouns of the tagger lexicon, 55 change from feminine to neuter, which is right for 46; for four of them feminine was right (`Firma`, `Mama`, `Oma`, `Muslima`)
  - Fixed: `PatternParser.parsetree()` printed the tokenised text to standard output
  - The abbreviation ` S.` was listed with a space and is `S.`; the verb prefix `weg` was listed twice. No effect on output
  - `python tools/audit` checks these lists: an abbreviation with a space around it or without its full stop, an emoticon in two classes, a plural or singular rule or a gender ending that can never apply, a prefix or a negation listed twice, a wrong umlaut
  - On the project's fixed text only the plural of `Frau` changes. Tagging, lemma and sentiment figures are unchanged
- **New: `LexiconAnalyzer`, a fast sentiment analyzer by look-up.** It is opt-in: `PatternAnalyzer` stays the default of `TextBlobDE`, and no existing output changes
  - `TextBlobDE(text, analyzer=LexiconAnalyzer()).sentiment`, `BlobberDE(analyzer=LexiconAnalyzer())` or `LexiconAnalyzer().analyze(text)` return `Sentiment(polarity, subjectivity)`. No sentence is parsed and no word is tagged: the text is cut into tokens, each word is looked up in the audited polarity lexicon, and the values are added. The polarity is the sum, limited to -1.0 .. 1.0, and 0.0 (neutral) if the sum lies inside the threshold of 0.7, so that one weak word alone decides nothing (`LexiconAnalyzer(threshold=0.0)` switches this off)
  - A word is looked up as it is written, with the rules for nouns of `PatternAnalyzer` (`Erfolg`, `erfolg`; `sucht` is not `Sucht`) and with `ss` for `ß` (the lexicon is written without `ß`: `Spaß` is found as `Spass`). A form without an entry is looked up by its base form, which comes from the package's own functions that need no tag: the verb table (`enttäuschte` → `enttäuschen`), the adjective without its ending (`schönen` → `schön`), the singular of a noun (`Erfolge` → `Erfolg`, also `Erfolgen` and `Erfolges`). The spelling decides which base forms are tried: a word that is written as a noun and that the tagger lexicon knows as a noun is looked up as a noun, not as a verb or a short adjective with an ending (`Wunder` is not `wund`, `Weine` not `weinen`, `Mauer` not `mau`; but `Arbeitslose` is `arbeitslos`), and a name has no base form. `LexiconAnalyzer(lemmatize=False)` looks up the written form only
  - Emoticons and emoji count as +1.0 or -1.0: a table of 97 emoji with one plain reading and patterns for emoticons (`:-)`, `;)`, `=D`, `:'(`, `:/`, `^^`, `<3`, `xD`, `-.-`, `(:`), written for this project. Signs that occur in plain text are no emoticons: `Titel:(Untertitel)`, `(Fortsetzung folgt:)`, `(2014): ...`, `2:3`, `C:/Temp`, `D:\`, `**Hinweis:**`, `a[1:]`, the row `|:---|` of a table, a web address. An emoji that is joined to another one (`❤️‍🔥`) has no value
  - Before the look-up, character references are resolved (`&lt;3` is `<3`, as in the text of many tweets) and letters with combining marks are composed (NFC)
  - A negation (`nicht`, `kein`, `nie`, `ohne`, `weder` ...) reverses the value of a word among the three tokens after it, up to a comma, full stop or bracket: `Das Essen war nicht gut.` is -1.0, `Kein Problem` is 1.0. `LexiconAnalyzer(negation=False)` switches this off
  - `LexiconAnalyzer().analyze(text, keep_assessments=True)` and `.assessments(text)` return the list of `(words, polarity, subjectivity, label)` tuples behind the result
  - The work is done by plain functions in the new module `textblob_de.lexicon_sentiment` (`sentiment(text)`, `assessments(text)`, `tokenize(text)`), which imports neither TextBlob nor NLTK
  - Measured in three classes (macro-F1) on SB10k, GermEval 2017 and PotTS; all three are texts from social media:

    | Called as | SB10k | GermEval | PotTS | mean |
    | --- | --- | --- | --- | --- |
    | `TextBlobDE(text).sentiment` (the default) | .474 | .370 | .416 | .420 |
    | `PatternAnalyzer().analyze(text)` | .503 | .363 | .607 | .491 |
    | `LexiconAnalyzer().analyze(text)` | .549 | .366 | .633 | .516 |
    | `TextBlobDE(text, analyzer=LexiconAnalyzer()).sentiment` | .559 | .366 | .644 | .523 |

    Accuracy, in the same order: .472, .453, .450; .505, .436, .657; .557, .473, .687; .567, .472, .697. The first two rows differ although both use `PatternAnalyzer`: a blob cuts the text into words with the NLTK tokenizer, which splits an emoticon into its signs, and returns the mean of its sentences; `analyze(text)` uses the tokenizer of the `pattern` code, which keeps emoticons. Most of the distance between the default and `LexiconAnalyzer` is therefore the emoticons: with words alone `LexiconAnalyzer` reaches .467, .372, .401 (mean .413), and 182, 202 and 506 texts of the three sets contain an emoticon or emoji
  - Parts of the method, each switched off: without the look-up by base form .519, .364, .625 (mean .503); without negation .542, .359, .633 (mean .511); with threshold 0.0 .544, .355, .639 (mean .513). The threshold, the reach of a negation and the rules for base forms and emoticons were chosen on the training part of SB10k (macro-F1 there: .558; `PatternAnalyzer().analyze` .497, the default blob .455) and on the word lists of the package, on no test set. A text of the test sets takes 0.03 ms (0.1 ms while the words are new), `PatternAnalyzer` 2 ms; the first call reads the data files and takes about 0.1 s. `benchmarks/sentiment.py --analyzer LexiconAnalyzer [--option lemmatize=false]` and `--analyzer PatternAnalyzer` reproduce the figures; the results are in `benchmarks/results/sentiment-lexicon-0.5.0.json`
  - Limits: no irony, no comparison, no word outside the lexicon. A negation after the word is not seen (`Ich mag das nicht.`), a double negation is not resolved (`nicht ohne Erfolg`). A superlative (`am schönsten`), an irregular comparative (`besser`) and some plurals with an umlaut (`Ängste`; `Unfälle` and `Kräfte` are found) are not reduced to their base form. Without a tag the base form can be wrong: the particle `bitte` is found as the verb `bitten`, the verb `heissen` as `heiss`, `Note` as `Not`; in a text without capital letters `wunder` is `wund`. `<3` is a heart, also in `Kinder <3 Jahre`. The subjectivity is 0.0 for every word of the lexicon and 1.0 for emoticons and emoji. Intensifiers (`viel`, `kaum`) are not used: the lexicon has seven, and they changed no figure by more than .001. A blob with several sentences returns the mean of its sentences, which is not the value of `analyze()` for the whole text. `TextBlobDE.sentiment_assessments` still raises `NotImplementedError`
  - `python tools/audit` also checks the emoji table (a sign listed twice or in two classes, an entry that is not one sign) and the negations. `tests/data/golden.json` additionally records the result and the assessments of `LexiconAnalyzer` for each of the 46 texts; nothing else in the file changes
  - Fixed on the way, in code that is new in this release: `PatternAnalyzer(lemmatize=False)` raised `KeyError: '!'` for an exclamation mark after `mehr`, `viel`, `kaum` or another intensity word
- **Soft hyphens are no longer part of a word.** This changes output for texts that contain the character U+00AD, as texts copied from web pages and e-books often do ([Issue #15](https://github.com/markuskiller/textblob-de/issues/15), first part)
  - Fixed: a soft hyphen marks a place where a word may be broken at the end of a line; it is invisible. It stayed inside tokens, tags, lemmas and noun phrases, so that such a word was never found in a lexicon: `Ver\xadsprich mehr, als du hal\xadten kannst!` gave the tokens `Ver\xadsprich` and `hal\xadten` and the lemmas `Ver\xadSprich` and `hal\xadten`. Both tokenizers (`NLTKPunktTokenizer`, `PatternTokenizer`) now remove it, and so do `LexiconAnalyzer` and the tokenizer of the bundled pattern code (`pattern_de.parse()`, `tag()`, `tokenize()`). Everything built on the tokens follows: `words`, `tags`, `lemmatize()`, `noun_phrases`, `parse()`, `sentiment`, `word_counts`
  - Not changed: the text itself. `blob.raw`, `str(blob)` and the sentences of the default tokenizer are still parts of the text as it was given, soft hyphens included, and `sentence.start` and `sentence.end` are positions in that text. The sentence boundaries are found as if the text had no soft hyphens (`am 3. Ja\xadnuar` is no sentence end)
  - On the project's fixed text, one of the 46 texts has soft hyphens (`Donau\xaddampf\xadschiff\xadfahrt`): its tokens, words, tags, lemmas and parse output change (the lemma was `Donau\xadDampf\xadSchiff\xadFahrt`, it is `Donaudampfschifffahrt`). `tests/data/golden.json` is regenerated
  - The other part of the issue, the quality of the lemmas, is not part of 0.5.0
- **Runs in the browser's Python (Pyodide), with one install line.** For courses in which the participants have only a browser: `await micropip.install("textblob-de")` in Pyodide 0.28 or later (or `%pip install textblob-de` in JupyterLite), then `from textblob_de import TextBlobDE` works with no further step. No data is downloaded, because no NLTK data is needed any more
  - The state before: 0.4.4 could be installed and imported in Pyodide, but the first `TextBlobDE("...")` failed with `LookupError: Resource 'punkt_tab' not found`, and NLTK's downloader does not work in a browser
  - Measured with Pyodide 314.0.8 (Python 3.14) in Chromium, Firefox and WebKit: the browser receives about 9 MB for Python, NLTK, TextBlob and textblob-de together (textblob-de itself: 0.5 MB); the first result appears 4 to 7 seconds after the click on a fast line, a later run at once
  - **New:** `docs/browser/textblob-de-im-browser.html`, a single page to hand out to a course. It loads Python and textblob-de after a click and runs the program in its text field. Nothing is sent anywhere
  - New CI jobs, both required: *Pyodide (Python in the browser)* installs the built wheel with micropip and runs the test suite in Pyodide (886 tests; 13 tests that start a process or a thread are skipped there, markers `subprocess` and `threads`). It fails if the installation brings a package that is not on its list, so a new dependency cannot enter unnoticed. *Browser page (Chromium, Firefox, WebKit)* runs the hand-out page in the three browsers and compares the output with a local run (`tools/check_browser.py`)
  - Fixed: an error inside a module that is imported on first use kept its name but lost its reason. `from textblob_de import TextBlobDE` said `cannot import name 'TextBlobDE'` when a dependency failed with an `AttributeError` while it was imported; the message now names the module and the reason
  - Limits: Pyodide 0.27 (Python 3.12) has an older NLTK than TextBlob requires; there `await micropip.install(["textblob-de", "ssl"])` is needed. A program in a browser cannot start a process or a thread, read the files of the computer or open a network connection. The first load needs the package servers `cdn.jsdelivr.net`, `pypi.org` and `files.pythonhosted.org`
- **New handbook, in English and German.** The documentation is rewritten for beginners and for teaching: start page, quick-start, recipes for teaching, guides (sentences, tags and base forms, sentiment, the parts of a blob, the bundled pattern functions), a page *What the library can and cannot do* with the measured figures in plain words, the page *textblob-de in the browser*, and the API reference. No change to the package
  - **Every example is a recording of a real run.** An example is a file in `docs/examples`; `tools/record_casts.py` runs it statement by statement, as at the Python prompt, and stores input and output in `docs/casts.json`; a page shows it with the directive `{cast}` (`docs/_ext/casts.py`). The whole transcript is on the page as text. The script `docs/_static/handbook.js` adds four buttons: *Play*, *Step* (one line per click, to go through an example with a group), *Show all* and *Copy input*. Nothing moves before a button is pressed, and with the system setting "reduce motion" there is no *Play*
  - The recordings cannot go out of date: `tests/test_casts.py` runs every example again on every Python and TextBlob version of the CI matrix and in Pyodide (the 32 examples give the same output everywhere), and the job *Docs* runs `tools/record_casts.py --check`
  - Platform: Sphinx 9 with Markdown sources (MyST) and the theme `shibuya`, pinned in the dependency group `docs`. One configuration, `docs/conf.py`; sources in `docs/en`. `docs/build.py` builds both editions with warnings as errors and checks every link inside the result; Read the Docs (`.readthedocs.yaml`) and the CI job *Docs* run this script. The pages load nothing from another server (no web fonts)
  - `tests/test_docs.py`: a code block on a page must be a recording or one of a few listed command lines; a link to another page or to a heading must lead somewhere; the docstring examples that the API reference shows are run (the example of `BlobberDE` named a class that does not exist and is corrected)
  - The addresses of the old documentation still exist: `quickstart.html`, `advanced_usage.html`, `api_reference.html`, `changelog.html`, `contributing.html`, `authors.html` and `license.html`; `readme.html` and `extensions.html` are short pages that say where the content went. Changelog, contributing guide, credits and licence texts are included from the files of the repository, not copied. The reference no longer repeats the classifier, format and exception classes of TextBlob; it links to TextBlob's reference
  - Measured for the page about the limits: of the 567 missed sentence boundaries, 318 follow a line without any final sign, 218 a colon or semicolon (where the treebanks start a new sentence) and 31 a full stop, question mark or exclamation mark
  - The German edition (`docs/de`) has the same pages with the same recordings and is built into the folder `de/`; every page has a switch to the same page in the other language. `tests/test_docs.py` fails when one edition has a page, a recording, a command or a figure in a table that the other lacks
  - **A Python prompt on the page *textblob-de in the browser*.** One button loads Python for the browser (Pyodide) and installs textblob-de; before the click nothing is loaded, and the text next to the button says how much it loads (about 9 MB) and from which three servers. Then the reader types at a prompt `>>>` that runs in the tab and answers in the form of the recorded examples; statements of several lines, the history with the arrow keys and Python's error messages work. Nothing that is typed leaves the browser (`docs/_static/console.js`)
  - **The handbook is checked in Chromium, Firefox and WebKit** (`tools/check_handbook.py`, in the CI job *Browser page*): the pages load nothing from another server; an example is complete on the page without JavaScript and is the stored recording; *Play*, *Step*, *Show all* and *Copy input* work with mouse and keyboard; there is no *Play* with "reduce motion"; the language switch leads to the same page and back; the console loads nothing before the click, uses only the three package servers and answers the first example of the handbook as it is recorded (ready after 3 to 6 seconds on a fast line, 9.6 MB received)
- **Handbook, README and hand-out page: written for any course that teaches language processing, not for schools only.** The pages spoke of classes, pupils, teachers and the school network. They now speak of courses, workshops and participants, and name the settings: a lesson at school, an introductory course at a university, adult education, a workshop, learning on one's own. The page *Recipes for the classroom* is called *Recipes for teaching* (*Rezepte für Unterricht und Lehre*); its address `classroom.html` is unchanged. The section about a blocked download speaks of the network of a school, university or company.
- **Handbook: the console names the next line to try, and the line stays.** After each statement the empty input field showed an example as grey placeholder text, which disappeared with the first key and could not be taken over. Now the next statement of the first example of the handbook (the recording `start`) stands below the input field while the reader types, and a button *Insert* (*Einfügen*) puts it into the field; after the last statement the line says how to go on. The placeholder is gone. `tests/test_docs.py` fails when the list in `console.js` differs from the recording; `tools/check_handbook.py` walks through the example with the button and by hand in the three browsers.
- **Handbook: the console installs textblob-de from the handbook itself.** It asked PyPI for `textblob-de>=0.5.0` and therefore could not start on the published pages before 0.5.0 was released (*Can't find a pure Python 3 wheel*). Now `docs/build.py` builds the wheel of the source tree and puts it next to the pages, and the console installs that file: it runs the version that the pages describe, here, in CI and on Read the Docs. `tools/check_handbook.py` compares this wheel file by file with the one in `dist/` and no longer hands a wheel to the page. TextBlob and NLTK come from the same servers as before; the hand-out page still installs the release from PyPI. When loading fails, the console shows the line that names the error instead of Python's whole traceback (which goes to the browser's console), and the check covers that case. New in the dependency group `docs`: `hatchling`.
- Handbook, page *textblob-de in the browser*: the two install lines also work in [WebTigerPython](https://webtigerpython.ethz.ch/). The wheel of `0.5.0rc1` was run in the public JupyterLite (Python 3.14.2, NLTK 3.9.4) and in WebTigerPython (Python 3.13.2, NLTK 3.9.1): a short program (sentences, tags, noun phrases, sentiment) gives the results of a local run
- **README: the examples are recordings, too.** The examples showed shortened and partly outdated output. Now the lines with a prompt are the input and `tools/record_casts.py` writes below them what Python prints (`--readme` for the README alone; `--check` compares). `tests/test_readme.py` runs them again on every Python and TextBlob version of the CI matrix and in Pyodide, and once in a process that refuses every network connection and every request for NLTK data: after `pip install textblob-de` the examples work with no further command. Also corrected: the supported `TextBlob` versions (0.15.3 and later, as in `pyproject.toml`; the README said 0.18), the note on sentiment (it described the state of 0.2.3 and 0.2.7), the links to the new handbook, and the link to the page of planned extensions, which no longer exist
- **Benchmarks: one command for each table of figures.** The handbook page *What the library can and cannot do* and `AGENTS.md` name the command behind every table; the results of each version are in `benchmarks/results`
  - **New:** `benchmarks/words.py` measures word tokenisation on four treebank test files (the script of the benchmark bundle, for the two tokenizers of the package). F1 of the default tokenizer: GSD .978, HDT .993, PUD .970, LIT .996 (0.4.4: .978, .993, .969, .996); results in `benchmarks/results/words-0.4.4.json` and `words-0.5.0.json`
  - The handbook has a section *Words* with these figures and a known limitation, recorded as an example: German quotation marks stay attached to the word next to them (`„Ich`, `morgen.“`, also `«` and `»`). Such a word is tagged as a noun, and the default sentiment analyzer finds no value for it (`Das war „schlecht“.` is 0.0; `LexiconAnalyzer` gives -1.0). This is the behaviour of 0.4.4 too and is not changed in this release
- **Copyright years: no end year is written by hand.** `LICENSE` said "2014-2019" and so did the documentation
  - The handbook computes its year when it is built (`docs/conf.py`)
  - `LICENSE` now says "2014-2027". It is the one file with a range of years. `uv run python tools/update_year.py` sets the last year to the current one (`--check` only tests it), and the release check (`.github/scripts/check_release.py`) refuses to publish a release whose `LICENSE` does not end in the year of publication. `CONTRIBUTING.md` names the command in the first step of a release
  - `tests/test_years.py` scans the files of the repository for a range of years and fails for one outside its list of allowed files: the changelog, the lock files, the tagger lexicon (word forms such as `1994-1998`) and the copyright line of the University of Antwerp for the bundled pattern code in `NOTICE` and `LICENSES.md`, which stays as its authors wrote it. Source headers and docstrings have dates, no ranges
- Development environment: `uv.lock` holds `docutils` 0.23.2 for every Python version (it held 0.21.2 and 0.22.4 for Python 3.10 to 3.12, for which two security advisories exist). `docutils` builds the handbook and checks the description of the package; it is not a dependency of the package
- **Faster start, and no repeated work per blob.** No change to output (the golden test passes unchanged)
  - `import textblob_de` imports neither NLTK nor `TextBlob` and reads no data file: 2 to 3 ms instead of about 335 ms. The classes are imported when they are first used (`textblob_de.TextBlobDE`, `from textblob_de import TextBlobDE`, `from textblob_de import *` and `textblob_de.blob` work as before). On Python 3.15 the package also declares its submodules in `__lazy_modules__` (PEP 810). Type checkers see the real classes
  - Each data file is read once per process, at first use, and shared: a second `TextBlobDE("...")` costs about 0.02 ms (0.4.4: 84 ms, it built the sentence tokenizer again), and a later blob with all properties about 3 ms (0.4.4: 127 ms). `PatternParserNPExtractor` no longer reads the verb table again for each instance
  - This also holds when several threads start together: the data files and the sentence tokenizer are loaded under a lock, each once, and a thread never works with a half-filled table. (The bundled `pattern` code loaded its tables without a lock.) A table whose file could not be read is empty again and is loaded at the next use
  - The first use of a class still pays for the import of NLTK and TextBlob (about 0.33 s, as before), and the first blob for the data it uses: about 0.09 s with all properties (0.4.4: 0.27 s). Figures: one Windows laptop, Python 3.10, 3.13 and 3.15; `tests/test_startup.py` checks the properties (no NLTK after import, no data file read at import, each file read once) and one time: a later blob is created in under a millisecond
- Project base renewed, without a change to the package's code or output:
  - One `pyproject.toml` (PEP 621, build backend `hatchling`) replaces `setup.py` with its custom commands, `MANIFEST.in`, `tox.ini`, `run_tests.py` and the three `requirements*.txt`. The package is in `src/textblob_de`. The version is written in one place, `__version__` in `src/textblob_de/__init__.py`
  - Licence metadata is the SPDX expression `MIT AND BSD-3-Clause AND Apache-2.0` (own code; bundled `pattern` code and data; German Polarity Lexicon). New file `textblob_de/data/LICENSES.md` lists every bundled data file with source, licence and whether it was modified. `NOTICE` now names the German Polarity Lexicon, and the distribution includes the text of the Apache License 2.0
  - Development uses `uv` with dependency groups (`test`, `docs`, `lint`, `build`, `dev`) and a lock file; `uv sync` prepares a fresh clone. `ruff` is configured in `pyproject.toml`
  - The `Makefile` is gone. Its targets are replaced by GitHub Actions workflows and by the plain commands in the new `AGENTS.md`; `CONTRIBUTING.md` links to it. Targets without use today (Bitbucket push, `register`, PDF docs) are dropped
  - One README and one changelog, in Markdown: `README.md`, `CHANGELOG.md` (was `HISTORY.rst`, dates are ISO dates now), `AUTHORS.md`, `CONTRIBUTING.md`. The `.rst` twins, `prepare_docs.py` and the pandoc step are removed. The description on PyPI is `README.md`
  - Removed the Wing IDE project files and the unused theme copy `docs/src/_themes`; removed the docs pages about the Makefile
  - CI: tests run on Python 3.10 to 3.15 with `TextBlob` 0.15.3 (the declared minimum, was 0.17.1) and the newest release. The new job *CI passed* summarises all jobs and is the only required check. `dependabot.yml` keeps the pinned actions and the development dependencies current
- Code modernisation, without a change to output (the golden test passes unchanged):
  - Python 2 support is removed from the code: `textblob_de.compat` is gone, `Word` subclasses `str`, no `from __future__` imports, coding cookies, `unicode` or `basestring`
  - The bundled `pattern` code is always used; an installed package named `pattern` is never imported (the PyPI project of that name is an unrelated package, and upstream pattern is archived). The bundled code uses package-relative imports, so `import textblob_de` no longer edits `sys.path` and no longer creates a top-level module `_pattern`. `from _pattern.de import ...` with `textblob_de/ext` on the `PYTHONPATH` therefore no longer works; use `from textblob_de.packages import pattern_de`
  - **Removed** the bundled `pattern` `search` module and its export `textblob_de.packages.pattern_search`: nothing used it and it could not run on Python 3 (`xrange`, `sort(cmp=...)`). Also removed the bundled `_pattern/compat.py`
  - `pattern_text.Model()` raises `ImportError` with a clear message instead of trying to import `pattern.vector`, which was never bundled
  - Type hints on all functions of the package's own modules and a `py.typed` marker; `mypy` checks the package's own code (`disallow_untyped_defs`), the bundled pattern code is excluded
  - Only `str` counts as a string: `WordList.append(b"...")` and `.extend()` no longer turn bytes into a `Word` with the text `b'...'`, and the classifiers no longer treat bytes as a file name
  - `PatternParserNPExtractor` reads the verb table as UTF-8 on every platform (it used the locale's encoding, which on Windows with Python before 3.15 garbled verb forms with umlauts)
  - `python -m textblob_de.ext._pattern.text.de -s "Das ist ein Satz."` works (the bundled command line used an import that only worked on Python 2)
  - The bundled parser and sentiment functions decode byte strings as UTF-8 before they work on them (on Python 3 they raised `TypeError`). The lexicon files are closed after reading (no `ResourceWarning`). `pattern_text.parse()` and the other functions that choose a language module raise `ImportError` for a language that is not bundled, instead of a `ValueError` from a Python 2 import call
- Tests and CI:
  - The tests are plain pytest (`assert`, `pytest.raises`, fixtures, markers). `nose`/`pynose` and every `unittest.TestCase` are gone. 187 tests are collected (131 before)
  - The 13 tests of `tests/test_blob.py` that were skipped are reviewed: 12 run now (they check the `NotImplementedError` of the methods that have no German implementation, and the classifier and analyzer overrides); one is an expected failure with a written reason (`WordList.lemmatize()` does not reduce plural nouns). About 600 lines of commented-out English tests are removed, and 39 new tests cover `TextBlobDE` with German text
  - New `tests/test_packaging.py`: the installed distribution holds its data files and licence files, every data file is listed in `LICENSES.md`, the only dependency is `textblob`, and the import leaves `sys.path` alone. `tests/test_baseline.py` replaces the script `tests/check_baseline.py`
  - The tests no longer need NLTK's `wordnet` data
  - CI runs the tests on **Linux, macOS and Windows** (Python 3.10 to 3.15, oldest and newest `TextBlob`, 36 jobs, each testing the built wheel). New jobs: *Lint and type check* (`ruff check`, `ruff format --check`, `mypy`, bundled code compiles without warnings), *Docs* (Sphinx build, warnings are errors) and a check of the file lists of sdist and wheel in *Build* (`tools/check_dist.py`). All are part of *CI passed*
  - `ruff check` and `ruff format --check` pass for the whole repository, not only for `src/`
- `CONTRIBUTING.md` describes how a release is published, and how a release tag is changed. The upload jobs of `publish.yml` stop if the release tag no longer points to the commit they built
- Docs: the licence page describes the three licences of the package and shows `NOTICE`
- Tests: `tests/test_golden.py` compares the output on a fixed German text (46 texts, about 275 sentences, written for this project) with `tests/data/golden.json`, which was recorded with release 0.4.4 as installed from PyPI: sentences, tokens, tags, lemmas, noun phrases, parse output and sentiment, and the bundled inflection functions on a word list. `python tests/golden.py --write` regenerates the file. A change that is not meant to alter output must leave it untouched

## 0.4.4 (2026-12-31)

- Fixed installation with `TextBlob` 0.18 and later (`ModuleNotFoundError: No module named 'textblob.translate'`, [Issue #24](https://github.com/markuskiller/textblob-de/issues/24)). Merged [Pull Request #25](https://github.com/markuskiller/textblob-de/pull/25) (thanks @fmos)
- Removed `translate()` and `detect_language()`, following their removal from `TextBlob`. Both raise `NotImplementedError` on blobs, sentences and words, with every supported `TextBlob` version (without this, `TextBlob` < 0.18 would still send the text to Google)
- Supported Python versions: 3.8 to 3.15 (`python_requires='>=3.8'`). Python 2 and Python < 3.8 are no longer supported; use `textblob-de==0.4.3` there
- Minimum `TextBlob` version is now 0.15.3
- Fixed `TypeError` in `pattern_de.tenses()` for verb forms that are both past participle and finite form, e.g. `entschieden` ([Issue #23](https://github.com/markuskiller/textblob-de/issues/23), thanks @RajK853)
- `setup.py` reads the README and the changelog as UTF-8, independent of the locale ([Issue #13](https://github.com/markuskiller/textblob-de/issues/13))
- The package description on PyPI is Markdown now (`README.md` and the new `HISTORY.md`, which `make docs` generates from `HISTORY.rst`). At present PyPI shows reStructuredText descriptions of new uploads as plain text
- Fixed invalid escape sequences in the bundled `pattern` code (`SyntaxWarning` on Python 3.12 and later)
- Tests run on GitHub Actions (replaces Travis-CI); `pynose` replaces `nose` as test runner
- `python run_tests.py` (used by `tox` and `make test`) found no tests on Windows and reported success. It finds them now, and fails when no test runs
- Fixed docs build on [RTD](http://textblob-de.readthedocs.org) (`.readthedocs.yaml`, theme installed from PyPI)
- Merged [Pull Request #21](https://github.com/markuskiller/textblob-de/pull/21) (thanks @anetschka)
- Fixed tests
- `PatternTokenizer`: extended list of abbreviations. New are legal abbreviations (`BGBl.`, `ABl.`, `Bundesgesetzbl.`, `gem.`, `v.`), spaced forms such as `z. B.`, and the ordinals `0.` to `31.`
  - Changed behaviour: dates and ordinals no longer end a sentence. `Heute ist der 3. Mai.` and `Er wohnt im 2. Stock.` are one sentence each (0.4.3 split them after the number)
  - Known limitation: a sentence that ends in a number from 0 to 31 or in one of the new abbreviations runs into the next sentence. `Er ist 3. Sie ist 4.` is one sentence now (two in 0.4.3). This also changes results that depend on sentence boundaries, for example the sentiment of a blob created with `tokenizer=PatternTokenizer()`
  - `PatternTagger`, `PatternParser`, `PatternAnalyzer` and `PatternParserNPExtractor` use `PatternTokenizer` when they are used on their own. The default tokenizer of `TextBlobDE`, `NLTKPunktTokenizer`, is not affected

## 0.4.3 (2019-01-03)

- Added support for Python3.7 (`StopIteration --> return`) [Pull Request #18](https://github.com/markuskiller/textblob-de/pull/18) (thanks @andrewmfiorillo)
- Fixed tests for Google translation examples
- Updated tox/Travis-CI config files to include latest Python & pypy versions
- Updated sphinx_rtd_theme to version 0.4.2 to fix rendering problems on [RTD](http://textblob-de.readthedocs.org)
- Updated `setup.py publish` commands, `Makefile` & `Manifest.in` to new PyPI (using `twine`)

## 0.4.2 (2015-05-02)

- Removed dependency on [NLTK,](https://github.com/nltk/nltk/) as it already is a [TextBlob](http://textblob.readthedocs.org/en/dev/) dependency
- Temporary workaround for [NLTK Issue #824](https://github.com/nltk/nltk/issues/824) for tox/Travis-CI
- (update 13/01/2015) [NLTK Issue #824](https://github.com/nltk/nltk/issues/824) fixed, workaround removed
- Enabled `pattern` tagset conversion (`'penn'|'universal'|'stts'`) for `PatternTagger`
- Added tests for tagset conversion
- Fixed test for Arabic translation example (Google translation has changed)
- Added tests for lemmatizer
- Bugfix: `PatternAnalyzer` no longer breaks on subsequent ocurrences of the same `(word, tag)` pairs on Python3 see comments to [Pull Request #11](https://github.com/markuskiller/textblob-de/pull/11)
- Bugfix/performance enhancement: Sentiment dictionary in `PatternAnalyzer` no longer reloaded for every sentence [Pull Request #11](https://github.com/markuskiller/textblob-de/pull/11) (thanks @Arttii)

## 0.4.1 (2014-10-03)

- Docs hosted on [RTD](http://textblob-de.readthedocs.org)
- Removed dependency on nltk's depricated `PunktWordTokenizer` and replaced it with `TreebankWordTokenizer` see [nltk/nltk#746 (comment)](https://github.com/nltk/nltk/pull/746#issuecomment-57625756) for details

## 0.4.0 (2014-09-17)

- Fixed [Issue #7](https://github.com/markuskiller/textblob-de/issues/7) (restore `textblob>=0.9.0` compatibility)
- Depend on `nltk3`. Vendorized `nltk` was removed in `textblob>=0.9.0`
- Fixed `ImportError` on Python2 (`unicodecsv`)

## 0.3.1 (2014-08-29)

- Improved `PatternParserNPExtractor` (less false positives in verb filter)
- Made sure that all keyword arguments with default `None` are checked with `is not None`
- Fixed shortcut to `_pattern.de` in vendorized library
- Added `Makefile` to facilitate development process
- Added docs and API reference

## 0.3.0 (2014-08-14)

- Fixed [Issue #5](https://github.com/markuskiller/textblob-de/issues/5) (text + space + period)

## 0.2.9 (2014-08-14)

- Fixed tokenization in `PatternParser` (if initialized manually, punctuation was not always separated from words)
- Improved handling of empty strings (Issue #3) and of strings containing single punctuation marks (Issue #4) in `PatternTagger` and `PatternParser`
- Added tests for empty strings and for strings containing single punctuation marks

## 0.2.8 (2014-08-14)

- Fixed [Issue #3](https://github.com/markuskiller/textblob-de/issues/3) (empty string)
- Fixed [Issue #4](https://github.com/markuskiller/textblob-de/issues/4) (space + punctuation)

## 0.2.7 (2014-08-13)

- Fixed [Issue #1](https://github.com/markuskiller/textblob-de/issues/1) lemmatization of strings containing a forward slash (`/`)
- Enhancement [Issue #2](https://github.com/markuskiller/textblob-de/issues/2) use the same rtype as `textblob` for sentiment detection.
- Fixed tokenization in `PatternParserLemmatizer`

## 0.2.6 (2014-08-04)

- Fixed `MANIFEST.in` for package data in `sdist`

## 0.2.5 (2014-08-04)

- `sdist` is non-functional as important files are missing due to a misconfiguration in `MANIFEST.in` - does not affect `wheels`
- Major internal refactoring (but no backwards-incompatible API changes) with the aim of restoring complete compatibility to original `pattern>=2.6` library on Python2
- Separation of `textblob` and `pattern` code
- On Python2 the vendorized version of `pattern.text.de` is only used if original is not installed (same as `nltk`)
- Made `pattern.de.pprint` function and all parser keywords accessible to customise parser output
- Access to complete `pattern.text.de` API on Python2 and Python3 `from textblob_de.packages import pattern_de as pd`
- `tox` passed on all major platforms (Win/Linux/OSX)

## 0.2.3 (2014-07-26)

- Lemmatizer: `PatternParserLemmatizer()` extracts lemmata from Parser output
- Improved polarity analysis through look-up of lemmatised word forms

## 0.2.2 (2014-07-22)

- Option: Include punctuation in `tags`/`pos_tags` properties (`b = TextBlobDE(text, tagger=PatternTagger(include_punc=True))`)
- Added `BlobberDE()` class initialized with German models
- `TextBlobDE()`, `Sentence()`, `WordList()` and `Word()` classes are now all initialized with German models
- Restored complete API compatibility with `textblob.tokenizers` module of the main [TextBlob](http://textblob.readthedocs.org/en/dev/) library

## 0.2.1 (2014-07-20)

- Noun Phrase Extraction: `PatternParserNPExtractor()` extracts NPs from Parser output
- Refactored the way `TextBlobDE()` passes on arguments and keyword arguments to individual tools
- *Backwards-incompatible*: Deprecate `parser_show_lemmata=True` keyword in `TextBlob()`. Use `parser=PatternParser(lemmata=True)` instead.

## 0.2.0 (2014-07-18)

- vastly improved tokenization (`NLTKPunktTokenizer` and `PatternTokenizer` with tests)
- consistent use of specified tokenizer for all tools
- `TextBlobDE` with initialized default models for German
- Parsing (`PatternParser`) plus `test_parsers.py`
- **EXPERIMENTAL** implementation of Polarity detection (`PatternAnalyzer`)
- first attempt at extracting German Polarity clues into `de-sentiment.xml`
- tox tests passing for py26, py27, py33 and py34

## 0.1.3 (2014-07-09)

- First release on PyPI

## 0.1.0 - 0.1.2 (2014-07-09)

- First release on github
- A number of experimental releases for testing purposes
- Adapted version badges, tests & travis-ci config
- Code adapted from sample extension [textblob-fr](https://github.com/sloria/textblob-fr)
- Language specific linguistic resources copied from [pattern-de](https://github.com/clips/pattern/tree/master/pattern/text/de)
