from textblob_de import TextBlobDE
from textblob_de.lemmatizers import PatternParserLemmatizer
blob = TextBlobDE("Die Kinder spielten im Garten und lachten laut.")
blob.words.lemmatize()
PatternParserLemmatizer().lemmatize("Die Kinder spielten im Garten und lachten laut.")
