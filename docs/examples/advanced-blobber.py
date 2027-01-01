from textblob_de import BlobberDE, LexiconAnalyzer
blobber = BlobberDE(analyzer=LexiconAnalyzer())
first = blobber("Das ist ein schönes Auto.")
second = blobber("Die Farbe ist hässlich.")
first.sentiment
second.sentiment
first.analyzer is second.analyzer
