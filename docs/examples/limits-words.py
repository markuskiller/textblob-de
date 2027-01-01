from textblob_de import LexiconAnalyzer, TextBlobDE
text = "Sie sagte: „Ich komme morgen.“"
TextBlobDE(text).words
TextBlobDE(text).tags
TextBlobDE(text.replace("„", '"').replace("“", '"')).words
TextBlobDE("Das war „schlecht“.").polarity
LexiconAnalyzer().analyze("Das war „schlecht“.").polarity
TextBlobDE("Die Qing-Dynastie schrieb E-Mails.").words
