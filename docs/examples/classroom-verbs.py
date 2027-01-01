from textblob_de import TextBlobDE
from textblob_de.packages import pattern_de
blob = TextBlobDE("Jeden Abend steigt Frau Jansen die Stufen hinauf. Oben zündet sie das Licht an. Die Kinder besuchen sie oft.")
verbs = [word for word, tag in blob.tags if tag == "VB"]
verbs
[pattern_de.lemma(verb) for verb in verbs]
for person in (1, 2, 3):
    print(pattern_de.conjugate("steigen", pattern_de.PRESENT, person, pattern_de.SINGULAR), pattern_de.conjugate("steigen", pattern_de.PAST, person, pattern_de.SINGULAR))
