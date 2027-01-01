from textblob_de import TextBlobDE, Word
blob = TextBlobDE("Das ist ein Haus.")
blob.translate(to="en")
blob.correct()
Word("Haus").definitions
