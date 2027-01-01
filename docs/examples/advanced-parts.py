from textblob_de import LexiconAnalyzer, TextBlobDE
from textblob_de.taggers import PatternTagger
from textblob_de.tokenizers import NLTKPunktTokenizer
blob = TextBlobDE(
    "Ein guter Anfang\nDas Buch beginnt spannend :-)",
    tokenizer=NLTKPunktTokenizer(newlines="break"),
    pos_tagger=PatternTagger(include_punc=True),
    analyzer=LexiconAnalyzer(),
)
blob.raw_sentences
blob.tags
blob.sentiment
