from textblob_de import TextBlobDE
blob = TextBlobDE("Die kleine Katze schläft auf dem warmen Dach.")
blob.tags
[word for word, tag in blob.tags if tag == "JJ"]
