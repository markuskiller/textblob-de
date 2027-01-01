from textblob_de import TextBlobDE
text = """Der alte Leuchtturm steht am Ende der Insel. Jeden Abend steigt Frau Jansen die
hundert Stufen hinauf. Oben zündet sie das Licht an, und die Schiffe finden sicher in den
Hafen. Im Winter ist der Wind kalt und das Meer ist laut. Trotzdem liebt Frau Jansen ihren
Leuchtturm. Die Kinder der Insel besuchen sie oft. Dann erzählt sie Geschichten von
Stürmen, Schiffen und fernen Ländern."""
blob = TextBlobDE(text)
from collections import Counter
Counter(blob.words.lower()).most_common(5)
nouns = [word for word, tag in blob.tags if tag.startswith("NN")]
Counter(nouns).most_common(4)
sorted({word for word, tag in blob.tags if tag == "JJ"})
