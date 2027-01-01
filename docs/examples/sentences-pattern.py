from textblob_de import TextBlobDE
from textblob_de.tokenizers import PatternTokenizer
blob = TextBlobDE("Heute ist der 3. Mai. Es regnet.", tokenizer=PatternTokenizer())
blob.raw_sentences
blob.tokens
