from textblob_de.packages import pattern_de
pattern_de.pluralize("Haus")
pattern_de.singularize("Häuser")
pattern_de.gender("Katze")
pattern_de.article("Katze", pattern_de.DEFINITE, gender=pattern_de.FEMALE)
pattern_de.article("Hund", pattern_de.DEFINITE, gender=pattern_de.MALE, role=pattern_de.OBJECT)
