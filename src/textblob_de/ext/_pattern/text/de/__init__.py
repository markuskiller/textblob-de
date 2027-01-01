#### PATTERN | DE ##################################################################################
# Copyright (c) 2012 University of Antwerp, Belgium
# Author: Tom De Smedt <tom@organisms.be>
# License: BSD (see LICENSE.txt for details).
# http://www.clips.ua.ac.be/pages/pattern

# Source: https://github.com/clips/pattern/pattern/text/de/__init__.py
# git-commit: 2014-05-10 (eb98cd7)

# Modified: 2014-08-04 Markus Killer <m.killer@langui.ch>

####################################################################################################
# German linguistical tools using fast regular expressions.
import os
import re

try:
    MODULE = os.path.dirname(os.path.realpath(__file__))
except:
    MODULE = ""

# Import parser base classes.
from .. import (
    Lexicon, Model, Morphology, Context, Parser as _Parser, ngrams, pprint, commandline,
    PUNCTUATION, decode_string
)
# Import parser universal tagset.
from .. import (
    penntreebank2universal,
    PTB, PENN, UNIVERSAL,
    NOUN, VERB, ADJ, ADV, PRON, DET, PREP, ADP, NUM, CONJ, INTJ, PRT, PUNC, X
)
# Import parse tree base classes.
from ..tree import (
    Tree, Text, Sentence, Slice, Chunk, PNPChunk, Chink, Word, table,
    SLASH, WORD, POS, CHUNK, PNP, REL, ANCHOR, LEMMA, AND, OR
)
# Import sentiment analysis base classes.
from .. import (
    Sentiment, NOUN, VERB, ADJECTIVE, ADVERB
)
# Import verb tenses.
from .. import (
    INFINITIVE, PRESENT, PAST, FUTURE,
    FIRST, SECOND, THIRD,
    SINGULAR, PLURAL, SG, PL,
    INDICATIVE, IMPERATIVE, SUBJUNCTIVE,
    PROGRESSIVE,
    PARTICIPLE, GERUND
)
# Import inflection functions.
from .inflect import (
    article, referenced, DEFINITE, INDEFINITE,
    pluralize, singularize, NOUN, VERB, ADJECTIVE,
    grade, comparative, superlative, COMPARATIVE, SUPERLATIVE,
    verbs, conjugate, lemma, lexeme, tenses,
    predicative, attributive,
    gender, MASCULINE, MALE, FEMININE, FEMALE, NEUTER, NEUTRAL, PLURAL, M, F, N, PL,
            NOMINATIVE, ACCUSATIVE, DATIVE, GENITIVE, SUBJECT, OBJECT, INDIRECT, PROPERTY
)
# Import all submodules.
from . import inflect

# textblob-de: rules for ordinal numbers (the package five levels up).
from ....._sentences import protect_ordinals, restore_ordinals

#--- GERMAN PARSER ---------------------------------------------------------------------------------
# The German parser (accuracy 96% for known words) is based on Schneider & Volk's language model:
# Schneider, G. & Volk, M. (1998). 
# Adding Manual Constraints and Lexical Look-up to a Brill-Tagger for German.
# Proceedings of the ESSLLI workshop on recent advances in corpus annotation. Saarbrucken, Germany.
# http://www.zora.uzh.ch/28579/

# The lexicon uses the Stuttgart/Tubinger Tagset (STTS):
# https://files.ifi.uzh.ch/cl/tagger/UIS-STTS-Diffs.html
STTS = "stts"
stts = tagset = {
      "ADJ": "JJ",
     "ADJA": "JJ",   # das große Haus
     "ADJD": "JJ",   # er ist schnell
      "ADV": "RB",   # schon
     "APPR": "IN",   # in der Stadt
  "APPRART": "IN",   # im Haus
     "APPO": "IN",   # der Sache wegen
     "APZR": "IN",   # von jetzt an
      "ART": "DT",   # der, die, eine
   "ARTDEF": "DT",   # der, die
   "ARTIND": "DT",   # eine
     "CARD": "CD",   # zwei
  "CARDNUM": "CD",   # 3
     "KOUI": "IN",   # [um] zu leben
     "KOUS": "IN",   # weil, damit, ob
      "KON": "CC",   # und, oder, aber
    "KOKOM": "IN",   # als, wie
     "KONS": "IN",   # usw.
       "NN": "NN",   # Tisch, Herr
      "NNS": "NNS",  # Tischen, Herren
       "NE": "NNP",  # Hans, Hamburg
      "PDS": "DT",   # dieser, jener
     "PDAT": "DT",   # jener Mensch
      "PIS": "DT",   # keiner, viele, niemand
     "PIAT": "DT",   # kein Mensch
    "PIDAT": "DT",   # die beiden Brüder
     "PPER": "PRP",  # ich, er, ihm, mich, dir
     "PPOS": "PRP$", # meins, deiner
   "PPOSAT": "PRP$", # mein Buch, deine Mutter
    "PRELS": "WDT",  # der Hund, [der] bellt
   "PRELAT": "WDT",  # der Mann, [dessen] Hund bellt
      "PRF": "PRP",  # erinnere [dich]
      "PWS": "WP",   # wer
     "PWAT": "WP",   # wessen, welche
     "PWAV": "WRB",  # warum, wo, wann
      "PAV": "RB",   # dafur, dabei, deswegen, trotzdem
    "PTKZU": "TO",   # zu gehen, zu sein
   "PTKNEG": "RB",   # nicht
    "PTKVZ": "RP",   # pass [auf]!
   "PTKANT": "UH",   # ja, nein, danke, bitte
     "PTKA": "RB",   # am schönsten, zu schnell 
    "VVFIN": "VB",   # du [gehst], wir [kommen] an
    "VAFIN": "VB",   # du [bist], wir [werden]
    "VVINF": "VB",   # gehen, ankommen
    "VAINF": "VB",   # werden, sein
    "VVIZU": "VB",   # anzukommen
    "VVIMP": "VB",   # [komm]!
    "VAIMP": "VB",   # [sei] ruhig!
     "VVPP": "VBN",  # gegangen, angekommen
     "VAPP": "VBN",  # gewesen
    "VMFIN": "MD",   # dürfen
    "VMINF": "MD",   # wollen
     "VMPP": "MD",   # gekonnt
     "SGML": "SYM",  #
       "FM": "FW",   #
      "ITJ": "UH",   # ach, tja
       "XY": "NN",   #
       "XX": "NN",   #
    "LINUM": "LS",   # 1.
        "C": ",",    # ,
       "Co": ":",    # :
       "Ex": ".",    # ! 
       "Pc": ")",    # )
       "Po": "(",    # (
        "Q": ".",    # ?
      "QMc": "\"",   # "
      "QMo": "\"",   # "
        "S": ".",    # .
       "Se": ":",    # ;
}

# textblob-de 0.5.0: auxiliary and modal verbs.
# In STTS the forms of "sein", "haben" and "werden" are VA.. and the forms of the six
# modal verbs are VM.., whatever their function in the sentence. The lexicon and the
# contextual rules follow an older convention: "sein", "haben" and "werden" are VV..
# as full verbs ("er ist krank") and VA.. only next to a participle. The rules were
# learned with these tags, so the lexicon keeps them and the class of the verb is set
# here, after the rules have been applied. Forms are written with "ss", as in the lexicon.
AUXILIARY_FORMS = frozenset((
    "sein bin bist ist sind seid war warst waren wart sei seist seiest seien seiet "
    "wäre wärst wärest wären wärt wäret gewesen "
    "haben habe hast hat habt hatte hattest hatten hattet hätte hättest hätten hättet "
    "habest habet gehabt hab "
    "werden werde wirst wird werdet wurde wurdest wurden wurdet würde würdest würden "
    "würdet ward werdest geworden worden"
).split())
MODAL_FORMS = frozenset((
    "dürfen darf darfst dürft durfte durftest durften durftet dürfte dürftest dürften "
    "dürftet dürfe dürfest dürfet gedurft "
    "können kann kannst könnt konnte konntest konnten konntet könnte könntest könnten "
    "könntet könne könnest könnet gekonnt "
    "mögen mag magst mögt mochte mochtest mochten mochtet möchte möchtest möchten "
    "möchtet möge mögest möget gemocht "
    "müssen muss musst müsst musste musstest mussten musstet müsste müsstest müssten "
    "müsstet müsse müssest müsset gemusst "
    "sollen soll sollst sollt sollte solltest sollten solltet solle sollest sollet gesollt "
    "wollen will willst wollt wollte wolltest wollten wolltet wolle wollest wollet gewollt"
).split())

def verb_class(token, tag):
    """ Returns the tag with the verb class that STTS gives to the word:
        ist/VVFIN => VAFIN, kann/VVFIN => VMFIN, gewesen/VVPP => VAPP,
        and kommt/VAFIN => VVFIN (some contextual rules make an auxiliary of any verb).
        Only a word that was tagged as a verb is changed ("sein/PPOSAT" is not).
    """
    if tag[:2] in ("VV", "VA", "VM") and tag[2:] in ("FIN", "INF", "PP", "IMP"):
        form = token.lower().replace(u"ß", "ss")
        if form in MODAL_FORMS:
            return "VM" + (tag[2:] if tag[2:] != "IMP" else "FIN")
        if form in AUXILIARY_FORMS:
            return "VA" + tag[2:]
        return "VV" + tag[2:]
    return tag

def stts2penntreebank(token, tag):
    """ Converts an STTS tag to a Penn Treebank II tag.
        For example: ohne/APPR => ohne/IN
    """
    tag = verb_class(token, tag)
    return (token, stts.get(tag, tag))
    
def stts2universal(token, tag):
    """ Converts an STTS tag to a universal tag.
        For example: ohne/APPR => ohne/PREP
    """
    tag = verb_class(token, tag)
    if tag in ("KON", "KOUI", "KOUS", "KOKOM"):
        return (token, CONJ)
    if tag in ("PTKZU", "PTKNEG", "PTKVZ", "PTKANT"):
        return (token, PRT)
    if tag in ("PDF", "PDAT", "PIS", "PIAT", "PIDAT", "PPER", "PPOS", "PPOSAT"): 
        return (token, PRON)
    if tag in ("PRELS", "PRELAT", "PRF", "PWS", "PWAT", "PWAV", "PAV"):
        return (token, PRON)
    return penntreebank2universal(*stts2penntreebank(token, tag))

#let's add some legal abbreviations, too
# textblob-de 0.5.0: the ordinals "0." to "31." are no longer listed here.
# Rules decide whether a number with a full stop is an ordinal inside a
# sentence, see Parser.find_tokens() below and textblob_de/_sentences.py.
ABBREVIATIONS = set((
    "Abs.", "Abt.", "Ass.", "Br.", "Ch.", "Chr.", "Cie.", "Co.", "Dept.", "Diff.", 
    "Dr.", "Eidg.", "Exp.", "Fam.", "Fr.", "Hrsg.", "Inc.", "Inv.", "Jh.", "Jt.", "Kt.", 
    "Mio.", "Mrd.", "Mt.", "Mte.", "Nr.", "Nrn.", "Ord.", "Ph.", "Phil.", "Pkt.", 
    "Prof.", "Pt.", " S.", "St.", "Stv.", "Tit.", "VII.", "al.", "begr.","bzw.", 
    "chem.", "dent.", "dipl.", "e.g.", "ehem.", "etc.", "excl.", "exkl.", "gem.", "hum.", 
    "i.e.", "incl.", "ing.", "inkl.", "int.", "iur.", "lic.", "med.", "no.", "oec.", 
    "phil.", "phys.", "pp.", "psych.", "publ.", "rer.", "sc.", "soz.", "spez.", "stud.", 
    "theol.", "usw.", "v.", "vet.", "vgl.", "vol.", "wiss.",
    "d.h.", "h.c.", u"o.ä.", "u.a.", "z.B.", "z.T.", "z.Zt.", "z. B.", "d. h.", "h. c.", 
    u"o. ä.", "u. a.", "z. B.", "z. T.", "z. Zt.",
    "BGBl.", "ABl.", "Bundesgesetzbl.",
))

# The infinitives of de-verbs.txt that standard German writes with "ß": after "ie" and
# a diphthong always (heißen, schließen, äußern), after a long vowel in these stems
# (grüßen, büßen, mäßigen, stoßen, süßen, vergrößern). All others keep "ss" (lassen,
# küssen, müssen). tests/test_tagging.py has the whole list.
RE_ESZETT = re.compile(u"(ie|ei|au|eu|äu|grü|bü|mä|sto|sü|grö)ss")

def verb_lemma_eszett(word, lemma):
    """ Returns the lemma of a verb form that is written with "ß".
        textblob-de 0.5.0: the verb table (de-verbs.txt) is written with "ss", so a
        form with "ß" was never found in it and its lemma was guessed by rule
        (ließ => laßen, heißt => heeißen). The form is now also looked up with "ss",
        and the lemma of the table is returned in standard spelling:
        - ließ => lassen, weiß => wissen, vergaß => vergessen, and in the spelling
          from before 1996 laßt => lassen, mußte => müssen;
        - heißt => heißen, hieß => heißen, schloß => schließen, grüßt => grüßen,
          stieß => stoßen (see RE_ESZETT).
        The given lemma, the guess, is returned for a form that the table does not have.
    """
    known = verbs.lemma(word.replace(u"ß", "ss"), parse=False)
    if known is None:
        return lemma
    return RE_ESZETT.sub(lambda m: m.group(1) + u"ß", known, 1)

def find_lemmata(tokens):
    """ Annotates the tokens with lemmata for plural nouns and conjugated verbs,
        where each token is a [word, part-of-speech] list.
    """
    for token in tokens:
        word, pos, lemma = token[0], token[1], token[0]
        if pos.startswith(("DT", "JJ")):
            lemma = predicative(word)  
        if pos == "NNS":
            lemma = singularize(word)
        if pos.startswith(("VB", "MD")):
            lemma = conjugate(word, INFINITIVE) or word
            if u"ß" in word:
                lemma = verb_lemma_eszett(word, lemma)
        token.append(lemma.lower())
    return tokens
    
def sentences(tokens):
    """ Splits a list of tokens into sentences: a sentence ends with ".", "!" or "?"
        as a token of its own (also "?!" or "!!"), and the next one starts with the
        next token that has a letter or a digit (a quotation mark in between stays
        with the sentence before it).
        ["Ich", "bin", ".", "Du", "bist", "."] => [["Ich", "bin", "."], ["Du", "bist", "."]]
    """
    found, ended = [[]], False
    for token in tokens:
        if ended and any(ch.isalnum() for ch in token):
            found.append([])
            ended = False
        found[-1].append(token)
        if token == "." or (token and not token.strip("!?")):
            ended = True
    return found

def first_word(tokens):
    """ Returns the index of the first token that has a letter or a digit, or 0:
        the first word of a sentence that starts with a quotation mark or a dash.
    """
    for i, token in enumerate(tokens):
        if any(ch.isalnum() for ch in token):
            return i
    return 0

class Parser(_Parser):
    
    def find_tokens(self, tokens, **kwargs):
        kwargs.setdefault("abbreviations", ABBREVIATIONS)
        kwargs.setdefault("replace", {})
        # textblob-de: the full stop of an ordinal number inside a sentence
        # ("der 3. Mai") is hidden from the tokenizer and put back afterwards.
        # Byte strings are decoded as in the base class (UTF-8, then Windows-1252).
        tokens, mark = protect_ordinals(decode_string(tokens))
        return restore_ordinals(_Parser.find_tokens(self, tokens, **kwargs), mark)
        
    def find_lemmata(self, tokens, **kwargs):
        return find_lemmata(tokens)
        
    def find_tags(self, tokens, **kwargs):
        if kwargs.get("tagset") in (PENN, None):
            kwargs.setdefault("map", lambda token, tag: stts2penntreebank(token, tag))
        if kwargs.get("tagset") == UNIVERSAL:
            kwargs.setdefault("map", lambda token, tag: stts2universal(token, tag))
        if kwargs.get("tagset") not in (PENN, None, UNIVERSAL):
            # STTS, and any other name: the tags of the lexicon (as before), with
            # the verb class of STTS.
            kwargs.setdefault("map", lambda token,tag: (token, verb_class(token, tag)))
        # The lexicon uses Swiss spelling: "ss" instead of "ß".
        # We restore the "ß" after parsing.
        # textblob-de 0.5.0: the contextual rules respect the tags of the lexicon.
        kwargs.setdefault("lexical", True)
        tokens_ss = [t.replace(u"ß", "ss") for t in tokens]
        # textblob-de 0.5.0: a list that holds several sentences is tagged sentence
        # by sentence. The first word of each sentence is then also looked up in lower
        # case ("Du bist." after another sentence), and the contextual rules no longer
        # read across the end of a sentence.
        tagged = []
        for sentence in sentences(tokens_ss):
            # The base class looks only the first token up in lower case. A first
            # word after a quotation mark or a dash gets the same look-up here.
            i = first_word(sentence)
            if i > 0 and sentence[i] not in self.lexicon and sentence[i].lower() in self.lexicon:
                sentence[i] = sentence[i].lower()
            tagged.extend(_Parser.find_tags(self, sentence, **kwargs))
        return [[w] + tagged[i][1:] for i, w in enumerate(tokens)]

parser = Parser(
     lexicon = os.path.join(MODULE, "de-lexicon.txt"),
   frequency = os.path.join(MODULE, "de-frequency.txt"),
  morphology = os.path.join(MODULE, "de-morphology.txt"),
     context = os.path.join(MODULE, "de-context.txt"),
     default = ("NN", "NE", "CARDNUM"),
    language = "de"
)

lexicon = parser.lexicon # Expose lexicon.

def tokenize(s, *args, **kwargs):
    """ Returns a list of sentences, where punctuation marks have been split from words.
    """
    return parser.find_tokens(s, *args, **kwargs)

def parse(s, *args, **kwargs):
    """ Returns a tagged Unicode string.
    """
    return parser.parse(s, *args, **kwargs)

def parsetree(s, *args, **kwargs):
    """ Returns a parsed Text from the given string.
    """
    return Text(parse(s, *args, **kwargs))

def tree(s, token=[WORD, POS, CHUNK, PNP, REL, LEMMA]):
    """ Returns a parsed Text from the given parsed string.
    """
    return Text(s, token)
    
def tag(s, tokenize=True, encoding="utf-8", **kwargs):
    """ Returns a list of (token, tag)-tuples from the given string.
    """
    tags = []
    for sentence in parse(s, tokenize, True, False, False, False, encoding, **kwargs).split():
        for token in sentence:
            tags.append((token[0], token[1]))
    return tags
    
def keywords(s, top=10, **kwargs):
    """ Returns a sorted list of keywords in the given string.
    """
    return parser.find_keywords(s, top=top, frequency=parser.frequency)

split = tree # Backwards compatibility.

#---------------------------------------------------------------------------------------------------
# python -m pattern.de xml -s "Ein Unglück kommt selten allein." -OTCL

if __name__ == "__main__":
    commandline(parse)
