from textblob_de import BlobberDE, LexiconAnalyzer
blobber = BlobberDE(analyzer=LexiconAnalyzer())
reviews = ["Sehr freundliches Personal!", "Das Essen war kalt und teuer.", "Das Hotel liegt am Bahnhof."]
for review in reviews:
    print(blobber(review).polarity, review)
