from textblob_de import TextBlobDE
text = "Am 3. Mai kam Dr. Meier um ca. 8.30 Uhr an. «Wo bist du?», fragte er. Sie antwortete nicht ... Dann ging er z. B. ins Kino."
for sentence in TextBlobDE(text).sentences:
    print(sentence)
