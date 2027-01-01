from textblob_de.packages import pattern_de
pattern_de.tag("Die Katze schläft.")
sentence = pattern_de.parsetree("Die kleine Katze schläft auf dem Dach.", lemmata=True)[0]
for chunk in sentence.chunks:
    print(chunk.type, [(word.string, word.lemma) for word in chunk.words])
