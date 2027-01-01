from textblob_de import TextBlobDE
text = "Der Zug nach Bern fährt um 8.15 Uhr. Am Bahnhof wartet schon Dr. Meier! Kommt seine Schwester auch mit?"
blob = TextBlobDE(text)
blob.sentences
len(blob.sentences)
for sentence in blob.sentences:
    print(len(sentence.words), sentence)
blob.words
blob.tokens
blob.words.count("der")
blob.tags
[word for word, tag in blob.tags if tag == "NN"]
blob.noun_phrases
blob.words.lemmatize()
TextBlobDE("Das Essen war wirklich gut.").sentiment
TextBlobDE("Der Film war langweilig und viel zu lang.").sentiment
TextBlobDE("Der Zug fährt um acht Uhr.").sentiment
review = TextBlobDE("Das Hotel war schön. Das Frühstück war schlecht.")
for sentence in review.sentences:
    print(sentence.sentiment.polarity, sentence)
review.sentiment
