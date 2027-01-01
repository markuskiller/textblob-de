"""Consistency checks of the tagger lexicon ``de-lexicon.txt``.

A line is ``form TAG`` or ``form TAG TAG ...``; the tagger uses the first tag.
The checks find mistakes of form and contradictions with the code and with
the verb table. Whether a tag fits a word cannot be checked by a script: the
changes made for 0.5.0 are listed in the pull request that made them.
"""

from collections import Counter
from pathlib import Path

from common import Findings, damaged_umlaut, package_directory

FILE = "ext/_pattern/text/de/de-lexicon.txt"
VERBS = "ext/_pattern/text/de/de-verbs.txt"
COMMENT = ";;;"

# Tags of the lexicon that the tag map of the code (``stts``) does not have.
# TRUNC is an STTS tag without a Penn Treebank counterpart ("Ein- und Ausgang"),
# "-" is the tag of the hyphen.
TAGS_WITHOUT_MAPPING = {"TRUNC", "-"}
NOUN_TAGS = {"NN", "NNS", "NE"}

# Nouns and names in lower case that are written like this, and a few tokens of
# the corpus the lexicon was made from (never looked up as words of a sentence,
# harmless).
LOWER_CASE_NOUNS_ACCEPTED = {
    "a-Moll", "a-Schwa", "c.", "clausus", "iMac", "iPad", "iPhone", "iPod", "km", "t",
    "uni", "uniagenda", "unipressedienstes", "unitip", "unizürich", "upd", "vdf-Reihe",
    "www-Servers", "produkte", "rixig", "seiten",
}  # fmt: skip

# The present participle is an adjective in STTS and is not listed as a verb form.
PRESENT_PARTICIPLE = 6

# Forms of the verb table that the lexicon does not list: the same word with a capital
# letter is an entry of the lexicon (nearly always a noun: ass/Ass, biss/Biss, wand/Wand,
# frage/Frage), and adding the form in lower case made one sentiment test set worse.
# Whether to add them is an open question of pull request #50.
VERB_FORMS_NOT_LISTED = frozenset((
    "alliierte ass backe beauftragte beauftragten befehle begabten belege belieben bereinigen "
    "berge berichte berufe beschlagnahme beschlagnahmen bestände beständen bete betrieb "
    "betriebe binde biss bissen blase bleibe blende blitze bogen braue brause braut bremse "
    "buche bucht buchten bände delegierten dienst dinge dingen ehre eile ende entscheide "
    "enttäuschten entwürfe erachten erbe erfolge erlasse ermessen ernte esse falle falte "
    "filme fische flamme flammen flechte floh floss flucht fluchten folge forschen frage "
    "frass fresse funke fülle gaben gebet gebiete gebot gebärde gebühren geselle grenze "
    "gruben gründe grüsse göre halle halte hasse haue hause hausen haut hetze hieb hocke "
    "hülle hüte illustrierte kehre kippe klage klammern klang klappe klemme klinge klänge "
    "knarre knie kniff knöpfe kost krache kratze kreise kreuze kriege kämme kühle kürze küsse "
    "lade last laufe leere lehne lehre leiste lese lichte liege lobe locke länge lüfte lüge "
    "malte mass massen messe miete mühe naht neige nähe paare parke peitsche pfeife pfiff "
    "pfiffe pflanze pflege plage plane planet predigt preise preisen presse probe pumpe "
    "quelle rage rang rast rate recke reife reihe reihen reise reize ringe rinne ritt rochen "
    "rolle ruhe runde rutsche rängen räume schale schalen scharte scheide scheine schenke "
    "scherze schiene schienen schlangen schleife schleppe schlinge schloss schlucke schmiede "
    "schminke schneide schnitt schnitte schosse schraube schrecke schritt schritte schuft "
    "schule schwamm schwelle schwur schwäche schärfe schätze schöne schütze sehne siebe sinne "
    "sog sorge spalte spann speise spende sperre spiele spinne spritze spucke stelle stich "
    "stifte stimme strebe strecke streife streite strich striche stärke stürme stütze suche "
    "summe süsse tage taste taufe teile trage traute trieb trog träume türme unterlagen "
    "unterschied unterschiede urteile verbot verbündete verdienst vereine vereinzelte "
    "vergleiche vergnügen verlaufe verletzte verlobte verstand vertrieb vertriebe verwundete "
    "wachse wacht wand warte weide weiden weihe weile weine weisse wende wette widerstand "
    "wiege wiese wiesen winde wuchs wände wärme zeuge ziele übereinkommen übergriff"
).split())  # fmt: skip


def tag_set() -> set[str]:
    from textblob_de.ext._pattern.text.de import stts

    return set(stts) | TAGS_WITHOUT_MAPPING


def check() -> list[str]:
    findings = Findings()
    directory = package_directory()
    data = (directory / FILE).read_bytes()

    findings.add("file does not start with its comment", [COMMENT] if data[:3] != b";;;" else [])
    findings.add("carriage return in the file", ["\\r"] if b"\r" in data else [])
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as error:
        return [f"file is not UTF-8: {error}"]
    lines = [line for line in text.split("\n") if not line.startswith(COMMENT)]

    entries: list[tuple[str, list[str]]] = []
    malformed = []
    for line in lines:
        fields = line.removesuffix(" ").split(" ")
        if len(fields) < 2 or "" in fields or "\t" in line:
            malformed.append(repr(line))
        else:
            entries.append((fields[0], fields[1:]))
    findings.add("line is not a form and its tags, separated by single spaces", malformed)

    tags = tag_set()
    findings.add(
        "tag that the code does not know",
        [f"{form} ({tag})" for form, listed in entries for tag in listed if tag not in tags],
    )
    findings.add(
        "same tag twice in one entry",
        [form for form, listed in entries if len(set(listed)) < len(listed)],
    )
    counted = Counter(form for form, _ in entries)
    findings.add("form listed twice", sorted(form for form, n in counted.items() if n > 1))
    forms = [form for form, _ in entries]
    findings.add(
        "entries are not sorted by code point",
        [b for a, b in zip(forms, forms[1:]) if b < a],
    )
    findings.add(
        "form with ß (the tagger looks every word up with ss)",
        [form for form in forms if "ß" in form],
    )
    findings.add(
        "form with a character that is not printable or was wrongly decoded",
        [
            repr(form)
            for form in forms
            if not form.isprintable() or "\ufffd" in form or "Ã" in form
        ],
    )
    findings.add(
        "form in which ue, ae or oe was wrongly made an umlaut",
        [form for form in forms if damaged_umlaut(form)],
    )
    lower_case_nouns = {
        form for form, listed in entries if listed[0] in NOUN_TAGS and form[:1].islower()
    }
    findings.add(
        "noun without a capital letter",
        sorted(lower_case_nouns - LOWER_CASE_NOUNS_ACCEPTED),
    )
    findings.add(
        "accepted exception that is no longer an exception",
        sorted(LOWER_CASE_NOUNS_ACCEPTED - lower_case_nouns),
    )

    first = {form: listed[0] for form, listed in entries}
    findings.add(
        "form of an auxiliary or modal verb that is missing or not tagged as a verb",
        sorted(form for form in _auxiliaries() if not first.get(form, "").startswith("V")),
    )
    known, verb_forms = set(forms), _verb_forms(directory)
    findings.add(
        "form of the verb table that is not in the lexicon",
        sorted(verb_forms - known - VERB_FORMS_NOT_LISTED),
    )
    findings.add(
        "verb form accepted as not listed that is listed, is not a form of the verb table"
        " or has no entry with a capital letter",
        sorted(
            form
            for form in VERB_FORMS_NOT_LISTED
            if form in known or form not in verb_forms or form.capitalize() not in known
        ),
    )
    findings.add("file has no entries", [] if entries else [FILE])
    return findings.messages


def _auxiliaries() -> set[str]:
    from textblob_de.ext._pattern.text.de import AUXILIARY_FORMS, MODAL_FORMS

    return set(AUXILIARY_FORMS | MODAL_FORMS)


def _verb_forms(directory: Path) -> set[str]:
    """The forms of ``de-verbs.txt`` of one word, without the present participles."""
    forms = set()
    for line in (directory / VERBS).read_text(encoding="utf-8").split("\n"):
        if not line or line.startswith(COMMENT):
            continue
        for index, form in enumerate(line.split(",")):
            form = form.replace("ß", "ss")
            if form and index != PRESENT_PARTICIPLE and " " not in form:
                forms.add(form)
    return forms
