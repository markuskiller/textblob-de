from textblob_de import TextBlobDE
from textblob_de.tokenizers import NLTKPunktTokenizer
text = "Ein Tag am See\nAm Morgen war das Wasser noch kalt.\nWir schwammen trotzdem."
TextBlobDE(text).raw_sentences
TextBlobDE(text, tokenizer=NLTKPunktTokenizer(newlines="break")).raw_sentences
TextBlobDE(text, tokenizer=NLTKPunktTokenizer(newlines="auto")).raw_sentences
