from textblob_de import TextBlobDE
blob = TextBlobDE("Das Hotel war schön. Das Frühstück war schlecht. Die Lage ist zentral.")
for sentence in blob.sentences:
    print(sentence.sentiment.polarity, sentence)
blob.sentiment
blob.polarity
