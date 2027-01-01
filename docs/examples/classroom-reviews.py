from textblob_de import BlobberDE, LexiconAnalyzer
reviews = [
    "Ein wunderbares Buch, spannend bis zur letzten Seite!",
    "Die Geschichte ist langweilig und die Figuren sind blass.",
    "Das Buch hat 300 Seiten und erschien im Mai.",
    "Nicht schlecht, aber das Ende hat mich enttäuscht.",
]
blobber = BlobberDE(analyzer=LexiconAnalyzer())
for review in reviews:
    print(f"{blobber(review).polarity:+.1f}  {review}")
LexiconAnalyzer().assessments(reviews[3])
