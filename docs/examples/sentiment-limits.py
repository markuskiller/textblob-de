from textblob_de import LexiconAnalyzer, TextBlobDE
TextBlobDE("Na toll, schon wieder Regen.").sentiment
TextBlobDE("Das ist der Hammer!").sentiment
TextBlobDE("Das Zimmer war schmutzig.").sentiment
LexiconAnalyzer().analyze("Ich mag das nicht.")
TextBlobDE("Das Essen war wirklich gut.").sentiment.subjectivity
TextBlobDE("Das ist gut.").sentiment_assessments
