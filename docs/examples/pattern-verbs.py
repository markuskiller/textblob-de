from textblob_de.packages import pattern_de
pattern_de.lemma("ging")
pattern_de.conjugate("gehen", pattern_de.PAST, 1, pattern_de.SINGULAR)
pattern_de.conjugate("gehen", pattern_de.PRESENT, 2, pattern_de.SINGULAR)
pattern_de.lexeme("gehen")[:8]
pattern_de.tenses("ging")
