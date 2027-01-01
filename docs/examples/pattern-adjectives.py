from textblob_de.packages import pattern_de
pattern_de.predicative("schönes")
pattern_de.attributive("schön", gender=pattern_de.NEUTER)
pattern_de.attributive("schön", gender=pattern_de.FEMALE, role=pattern_de.DATIVE)
pattern_de.comparative("schön")
