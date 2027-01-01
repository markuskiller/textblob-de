from textblob_de import TextBlobDE
from textblob_de.parsers import PatternParser
blob = TextBlobDE("Die kleine Katze schläft auf dem warmen Dach.")
blob.parse()
blob = TextBlobDE("Die kleine Katze schläft.", parser=PatternParser(pprint=True, lemmata=True))
blob.parse()
