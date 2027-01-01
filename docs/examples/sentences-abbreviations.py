from textblob_de import TextBlobDE
from textblob_de.tokenizers import NLTKPunktTokenizer
text = "Siehe Abschn. 3 der lfd. Ausgabe."
len(TextBlobDE(text).sentences)
tokenizer = NLTKPunktTokenizer(abbreviations=["Abschn.", "lfd."])
len(TextBlobDE(text, tokenizer=tokenizer).sentences)
