from textblob_de import LexiconAnalyzer, TextBlobDE
analyzer = LexiconAnalyzer()
analyzer.analyze("Das war ein schöner Abend :-)")
analyzer.analyze("Das Essen war nicht gut.")
analyzer.analyze("Kein Problem, alles gut!", keep_assessments=True).assessments
TextBlobDE("Die Erfolge freuen uns sehr.", analyzer=analyzer).sentiment
