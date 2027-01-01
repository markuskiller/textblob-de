from textblob_de import TextBlobDE, Word
from textblob_de.parsers import PatternParser
TextBlobDE("Anna hat gestern ein spannendes Buch gelesen.").tags
TextBlobDE("Die Katzen schlafen auf den Dächern.").words.lemmatize()
Word("Buch").pluralize()
TextBlobDE("Er hat Hunger.", parser=PatternParser(lemmata=True)).parse()
TextBlobDE("Er hat Hunger.", parser=PatternParser(lemmata=True, tagset="stts")).parse()
