from textblob_de import TextBlobDE
blob = TextBlobDE("Es regnet. Wir bleiben zu Hause!")
second = blob.sentences[1]
second.start, second.end
blob.raw[second.start:second.end]
blob.raw_sentences
