from textblob_de import TextBlobDE
from textblob_de.taggers import PatternTagger
text = "Die kleine Katze schläft auf dem warmen Dach."
TextBlobDE(text, pos_tagger=PatternTagger(tagset="stts")).tags
TextBlobDE(text, pos_tagger=PatternTagger(include_punc=True)).tags[-2:]
