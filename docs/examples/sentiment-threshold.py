from textblob_de import LexiconAnalyzer
LexiconAnalyzer().assessments("Die Aufgabe ist einfach.")
LexiconAnalyzer().analyze("Die Aufgabe ist einfach.")
LexiconAnalyzer(threshold=0.0).analyze("Die Aufgabe ist einfach.")
LexiconAnalyzer().analyze("Die Aufgabe ist einfach und schnell gelöst.")
