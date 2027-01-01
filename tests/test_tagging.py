"""Tags and lemmas after the audit of the tagger lexicon and of the tagger rules (0.5.0).

The bundled module is imported directly, as in ``test_pattern_de.py``.
"""

import pytest

from textblob_de import PatternParser, PatternParserLemmatizer, PatternTagger, TextBlobDE
from textblob_de.ext._pattern.text import Context
from textblob_de.ext._pattern.text import de as pattern_de

SIX_SENTENCES = "Ich bin. Du bist. Er ist. Wir sind. Ihr seid. Sie sind."


def stts(text):
    return PatternTagger(tagset="stts").tag(text)


def penn(text):
    return PatternTagger().tag(text)


def lexicon_tag(form):
    return pattern_de.parser.lexicon.get(form)


class TestIssue9:
    """Forms of "sein" and the pronoun "du" (issue #9)."""

    def test_pronoun_plus_verb_in_one_text(self):
        tags = TextBlobDE(SIX_SENTENCES).tags
        assert [word for word, _ in tags] == SIX_SENTENCES.replace(".", "").split()
        assert [tag for _, tag in tags] == ["PRP", "VB"] * 6

    def test_pronoun_plus_verb_sentence_by_sentence(self):
        for sentence in TextBlobDE(SIX_SENTENCES).sentences:
            assert [tag for _, tag in sentence.tags] == ["PRP", "VB"], sentence

    def test_stts_tags(self):
        tags = [(word, tag) for word, tag in stts(SIX_SENTENCES) if word != "."]
        assert [tag for _, tag in tags] == ["PPER", "VAFIN"] * 6

    def test_the_parser_of_the_issue(self):
        parsed = TextBlobDE(SIX_SENTENCES, parser=PatternParser(lemmata=True)).parse()
        assert parsed.split(" ")[3:6] == ["Du/PRP/B-NP/O/du", "bist/VB/B-VP/O/sein", "././O/O/."]
        assert parsed.split(" ")[12:14] == ["Ihr/PRP/B-NP/O/ihr", "seid/VB/B-VP/O/sein"]

    def test_lemmas(self):
        lemmas = PatternParserLemmatizer().lemmatize(SIX_SENTENCES)
        assert [lemma for lemma, _ in lemmas][1::2] == ["sein"] * 6

    @pytest.mark.parametrize(
        "form",
        ["bist", "seid", "hast", "habt", "wirst", "willst", "wollt", "sollst", "weisst", "wisst",
         "gibst", "nimmst", "siehst"],
    )  # fmt: skip
    def test_frequent_forms_that_were_missing(self, form):
        assert lexicon_tag(form) in ("VVFIN", "VAFIN", "VMFIN")

    def test_du_at_the_start_of_a_later_sentence(self):
        assert penn("Das stimmt. Du hast recht.")[2:4] == [("Du", "PRP"), ("hast", "VB")]


class TestIssue6:
    """An adjective that the lexicon listed as a verb (issue #6)."""

    def setup_method(self):
        self.blob = TextBlobDE("Peter hat einen schönen Hund.")

    def test_tag(self):
        assert ("schönen", "JJ") in self.blob.tags

    def test_noun_phrase(self):
        assert self.blob.noun_phrases == ["schönen Hund"]

    def test_sentiment(self):
        assert self.blob.sentiment.polarity > 0


class TestVerbClass:
    """Auxiliary and modal verbs get their STTS class after the rules have run."""

    @pytest.mark.parametrize(
        ("token", "tag", "expected"),
        [
            ("ist", "VVFIN", "VAFIN"),
            ("Ist", "VVFIN", "VAFIN"),
            ("sein", "VVINF", "VAINF"),
            ("gewesen", "VVPP", "VAPP"),
            ("sei", "VVIMP", "VAIMP"),
            ("hat", "VAFIN", "VAFIN"),
            ("kann", "VVFIN", "VMFIN"),
            ("können", "VVINF", "VMINF"),
            ("gekonnt", "VVPP", "VMPP"),
            ("wolle", "VVIMP", "VMFIN"),
            ("muß", "VVFIN", "VMFIN"),
            ("geht", "VVFIN", "VVFIN"),
            ("sein", "PPOSAT", "PPOSAT"),
            ("Sein", "NN", "NN"),
            ("will", "NE", "NE"),
            ("ist", "VVIZU", "VVIZU"),
        ],
    )
    def test_verb_class(self, token, tag, expected):
        assert pattern_de.verb_class(token, tag) == expected

    def test_a_copula_is_an_auxiliary_in_stts(self):
        assert stts("Er ist krank.")[1] == ("ist", "VAFIN")
        assert stts("Das ist sein Hund.")[1:3] == [("ist", "VAFIN"), ("sein", "PPOSAT")]

    def test_a_full_verb_is_not_an_auxiliary(self):
        # Rules such as "VVFIN VAFIN NEXT1OR2WD wieder" make an auxiliary of any verb.
        assert pattern_de.verb_class("kommt", "VAFIN") == "VVFIN"
        assert pattern_de.verb_class("spielt", "VMFIN") == "VVFIN"
        assert stts("Er kommt wieder.")[1] == ("kommt", "VVFIN")
        assert stts("Sie spielt wieder Tennis.")[1] == ("spielt", "VVFIN")
        assert stts("Er geht durch den Wald.")[1] == ("geht", "VVFIN")

    def test_hab_is_a_form_of_haben(self):
        assert stts("Ich hab es gesehen.")[1] == ("hab", "VAFIN")
        assert penn("Hab ich doch gesagt.")[0] == ("Hab", "VB")

    def test_the_lexicon_keeps_the_tag_that_the_rules_expect(self):
        # "fertig ist" would become participle plus auxiliary if "ist" were VAFIN here.
        assert lexicon_tag("ist") == "VVFIN"
        assert stts("Ich weiss, dass sie fertig ist.")[-3:-1] == [
            ("fertig", "ADJD"),
            ("ist", "VAFIN"),
        ]

    def test_modal_verbs(self):
        assert penn("Er kann das. Sie will ein Eis.") == [
            ("Er", "PRP"), ("kann", "MD"), ("das", "DT"),
            ("Sie", "PRP"), ("will", "MD"), ("ein", "DT"), ("Eis", "NN"),
        ]  # fmt: skip
        assert stts("Wir müssen gehen.")[1:3] == [("müssen", "VMFIN"), ("gehen", "VVINF")]

    def test_a_modal_verb_alone_is_a_verb_phrase(self):
        assert "kann/MD/B-VP" in PatternParser().parse("Er kann das.")

    def test_universal_tag_set(self):
        tags = PatternTagger(tagset="universal").tag("Er kann kommen.")
        assert tags[1:] == [("kann", "VB"), ("kommen", "VB")]

    def test_every_form_is_written_as_the_tagger_looks_it_up(self):
        forms = pattern_de.AUXILIARY_FORMS | pattern_de.MODAL_FORMS
        assert not [form for form in forms if "ß" in form or form != form.lower()]
        assert not pattern_de.AUXILIARY_FORMS & pattern_de.MODAL_FORMS


class TestSentenceBySentence:
    """A list of tokens that holds several sentences is tagged sentence by sentence."""

    @pytest.mark.parametrize(
        ("tokens", "expected"),
        [
            ("Ich bin . Du bist .", [["Ich", "bin", "."], ["Du", "bist", "."]]),
            ("Er kam", [["Er", "kam"]]),
            ("Wer ? Du !", [["Wer", "?"], ["Du", "!"]]),
            ("« Komm ! » Er kam .", [["«", "Komm", "!", "»"], ["Er", "kam", "."]]),
            ("Was ? ! Nein .", [["Was", "?", "!"], ["Nein", "."]]),
            ("Was ?! Nein !! Doch", [["Was", "?!"], ["Nein", "!!"], ["Doch"]]),
            ("Er kam ... und ging .", [["Er", "kam", "...", "und", "ging", "."]]),
            ("Am 3. Mai , d.h. bald .", [["Am", "3.", "Mai", ",", "d.h.", "bald", "."]]),
            ("Ende . 2 Tage später", [["Ende", "."], ["2", "Tage", "später"]]),
            (".", [["."]]),
        ],
    )
    def test_sentences(self, tokens, expected):
        assert pattern_de.sentences(tokens.split()) == expected

    def test_no_tokens(self):
        assert pattern_de.sentences([]) == [[]]
        assert pattern_de.parser.find_tags([]) == []

    def test_every_token_keeps_its_place(self):
        tokens = "« Komm ! » Er kam . Und dann ? Nichts".split()
        assert [word for word, _ in pattern_de.parser.find_tags(tokens)] == tokens

    def test_the_first_word_of_each_sentence_is_looked_up_in_lower_case(self):
        # "Gestern" is not in the lexicon, "gestern" is.
        assert lexicon_tag("Gestern") is None
        tags = pattern_de.parser.find_tags("Er kam . Gestern ging er .".split(), tagset="stts")
        assert tags[3] == ["Gestern", "ADV"]

    @pytest.mark.parametrize("start", ['"', "-", "( ", '" -'])
    def test_the_first_word_after_a_quotation_mark_is_looked_up_in_lower_case(self, start):
        tokens = f"{start} Gestern ging er .".split()
        tags = pattern_de.parser.find_tags(tokens, tagset="stts")
        assert [word for word, _ in tags] == tokens
        assert ["Gestern", "ADV"] in tags
        later = pattern_de.parser.find_tags(["Er", "kam", ".", *tokens], tagset="stts")
        assert ["Gestern", "ADV"] in later

    def test_a_capitalised_entry_is_not_replaced_by_the_one_in_lower_case(self):
        # "Essen" is a noun of the lexicon, "essen" a verb.
        tags = pattern_de.parser.find_tags('" Essen ist fertig .'.split(), tagset="stts")
        assert tags[1] == ["Essen", "NN"]

    def test_first_word(self):
        assert pattern_de.first_word(["»", "-", "Komm", "!"]) == 2
        assert pattern_de.first_word(["Komm", "!"]) == 0
        assert pattern_de.first_word(["...", "!"]) == 0
        assert pattern_de.first_word([]) == 0

    def test_one_list_and_single_sentences_give_the_same_tags(self):
        sentences = ["Du hast recht .", "Ihr seid da .", "Gestern kam sie ."]
        together = pattern_de.parser.find_tags(" ".join(sentences).split())
        alone = [t for s in sentences for t in pattern_de.parser.find_tags(s.split())]
        assert together == alone

    def test_the_tag_set_is_compared_by_value(self):
        # A name that was built at run time is not the same object as the constant.
        name = "".join(["st", "ts"])
        assert pattern_de.parser.find_tags(["Er", "ist", "da"], tagset=name)[1] == ["ist", "VAFIN"]

    @pytest.mark.parametrize("name", ["STTS", "Stts", "other"])
    def test_another_name_of_the_tag_set_gives_stts_tags(self, name):
        # As before 0.5.0: only "penn" and "universal" convert the tags of the lexicon.
        tags = pattern_de.parser.find_tags(["Er", "ist", "da"], tagset=name)
        assert tags == [["Er", "PPER"], ["ist", "VAFIN"], ["da", "ADV"]]

    def test_words_keep_their_eszett(self):
        assert pattern_de.parser.find_tags(["Er", "weiß", "es", "."])[1] == ["weiß", "VB"]


class TestRules:
    """Corrections of the contextual rules."""

    def test_ihr_before_a_finite_verb_is_a_pronoun(self):
        tags = stts("Ihr habt Zeit. Ihr Hund bellt. Ihr könnt gehen. Ihr kommt spät.")
        assert [tag for word, tag in tags if word == "Ihr"] == ["PPER", "PPOSAT", "PPER", "PPER"]

    @pytest.mark.parametrize(
        "text",
        [
            "Er ging. Seine ist grösser.",
            "Meine ist hier.",
            "Unsere sind da.",
            "Sein Handeln war gut.",
            "Er kam. Ihr Hund bellt.",
        ],
    )
    def test_only_ihr_becomes_a_pronoun_before_a_verb(self, text):
        # The three rules are "WDNEXTTAG Ihr": as "NEXTTAG" they hit every possessive.
        assert "PPER" not in [tag for word, tag in stts(text) if word not in ("Er", "Das")]

    def test_the_three_rules_name_the_word(self):
        rules = [rule for rule in pattern_de.parser.context if rule[:2] == ["PPOSAT", "PPER"]]
        assert rules == [
            ["PPOSAT", "PPER", "WDNEXTTAG", "Ihr", tag] for tag in ("VVFIN", "VAFIN", "VMFIN")
        ]

    @pytest.mark.parametrize(
        "text", ["Wenn er kommt, gehen wir.", "Das stimmt. Weil sie lacht, lacht er."]
    )
    def test_a_pronoun_after_a_conjunction_stays_a_pronoun(self, text):
        # The rule "PPER ADJD PREVTAG KOUS" made an adjective of it.
        tags = penn(text)
        assert [tag for word, tag in tags if word in ("er", "sie", "wir")] == ["PRP", "PRP"]
        assert ["PPER", "ADJD", "PREVTAG", "KOUS"] not in list(pattern_de.parser.context)

    def test_an_auxiliary_before_a_participle_stays_a_verb(self):
        # The rule "VAFIN ADV NEXT1OR2OR3TAG VVPP" made an adverb of it.
        assert penn("Er hat es gesehen.")[1] == ("hat", "VB")
        assert stts("Wir haben gestern lange gearbeitet.")[1] == ("haben", "VAFIN")

    def test_a_noun_before_the_verb_stays_a_noun(self):
        # The rule "NN ADV SURROUNDTAG STAART VVFIN" made an adverb of the subject.
        assert penn("Kinder spielen gern.")[:2] == [("Kinder", "NN"), ("spielen", "VB")]
        assert penn("Das stimmt. Mama seufzte.")[2:] == [("Mama", "NN"), ("seufzte", "VB")]

    def test_a_word_before_an_auxiliary_is_not_a_participle(self):
        # The rule "NN VVPP SURROUNDTAG STAART VAFIN" made a participle of the first word.
        assert penn("Das stimmt. Gestern hat er gelacht.")[2:4] == [
            ("Gestern", "RB"),
            ("hat", "VB"),
        ]
        assert penn("Hunger hatte er nicht.")[:2] == [("Hunger", "NN"), ("hatte", "VB")]

    @pytest.mark.parametrize(
        ("rule", "tokens", "expected"),
        [
            ("ADV KON PREV1OR2OR3WD weder", "weder ich noch", "KON"),
            ("ADV KON PREV1OR2OR3WD weder", "weder er ich noch", "KON"),
            ("ADV KON PREV1OR2OR3WD weder", "weder er sie ich noch", "ADV"),
            ("ADV KON NEXT1OR2OR3WD weder", "noch ich er weder", "KON"),
            ("ADV KON NEXT1OR2OR3WD weder", "noch ich er sie weder", "ADV"),
        ],
    )
    def test_commands_that_were_not_implemented(self, rule, tokens, expected):
        context = Context()
        list.append(context, rule.split())
        words = tokens.split()
        tagged = [[word, "ADV" if word == "noch" else "XY"] for word in words]
        result = dict(map(tuple, context.apply(tagged)))
        assert result["noch"] == expected

    def test_the_rule_file_uses_both_commands(self):
        commands = {rule[2] for rule in pattern_de.parser.context}
        assert {"PREV1OR2OR3WD", "NEXT1OR2OR3WD"} <= commands

    def test_no_rule_has_the_misspelt_tag(self):
        assert not [rule for rule in pattern_de.parser.context if "ARTDIND" in rule]


class TestLexicon:
    """Entries of the tagger lexicon that were corrected."""

    @pytest.mark.parametrize(
        ("form", "tag"),
        [
            ("schönen", "ADJA"),
            ("Du", "PPER"),
            ("kann", "VMFIN"),
            ("will", "VMFIN"),
            ("gehabt", "VAPP"),
            ("Latinum", "NE"),
            ("Laufbahn", "NN"),
            ("Strasse", "NN"),
            ("gehen", "VVINF"),
            ("abholen", "VVINF"),
            ("pfiffig", "ADJD"),
            ("gib", "VVIMP"),
            ("nimmst", "VVFIN"),
            ("gearbeitet", "VVPP"),
            ("durchs", "APPRART"),
            ("Alltag", "NN"),
            ("berichtet", "VVFIN"),
            ("versagt", "VVFIN"),
            ("gelindert", "VVPP"),
            ("hab", "VAFIN"),
            ("tue", "VVFIN"),
            ("überquert", "VVFIN"),
            ("quetschte", "VVFIN"),
            ("eventuell", "ADJD"),
            ("Feuer", "NN"),
            ("Trauerfeier", "NN"),
            ("grüne", "ADJA"),
            ("schnelle", "ADJA"),
            ("bequeme", "ADJA"),
        ],
    )
    def test_entry(self, form, tag):
        assert lexicon_tag(form) == tag

    @pytest.mark.parametrize(
        "form", ["Feür", "Qülle", "Maür", "aktüll", "teür", "beqüm", "qüllen", "tü", "überqüren"]
    )
    def test_no_entry_has_an_umlaut_that_was_ue(self, form):
        assert lexicon_tag(form) is None

    def test_an_adjective_is_not_a_form_of_a_rare_verb(self):
        # The verb table has "grünen", "schnellen" and "bequemen".
        assert penn("Das grüne Haus ist alt.")[1] == ("grüne", "JJ")
        assert penn("Eine schnelle Antwort hilft.")[1] == ("schnelle", "JJ")
        assert penn("Das bequeme Sofa ist neu.")[1] == ("bequeme", "JJ")

    def test_no_entry_has_the_tag_vb(self):
        assert "VB" not in set(pattern_de.parser.lexicon.values())

    def test_no_entry_is_written_with_eszett(self):
        assert not [form for form in pattern_de.parser.lexicon if "ß" in form]

    def test_a_word_with_eszett_is_found(self):
        assert stts("Die Straße ist groß.")[1] == ("Straße", "NN")
        assert stts("Die Straße ist groß.")[3] == ("groß", "ADJD")

    def test_the_forms_of_the_verb_table_are_tagged_as_verbs(self):
        assert penn("Du gibst nicht auf.")[1] == ("gibst", "VB")
        assert penn("Siehst du ihn?")[0] == ("Siehst", "VB")
        assert penn("Nimm das!")[0] == ("Nimm", "VB")

    def test_a_noun_keeps_its_entry_next_to_a_verb_form(self):
        # "Essen" and "essen", "Leben" and "leben" are separate entries.
        assert lexicon_tag("Essen") == "NN"
        assert lexicon_tag("essen").startswith("VV")
        assert penn("Das Essen war gut.")[1] == ("Essen", "NN")


class TestVerbLemmaWithEszett:
    """The verb table is written with "ss"; forms with "ß" are found in it."""

    @pytest.mark.parametrize(
        ("form", "lemma"),
        [
            ("ließ", "lassen"),
            ("aß", "essen"),
            ("saß", "sitzen"),
            ("vergaß", "vergessen"),
            ("weiß", "wissen"),
            ("heißt", "heißen"),
            ("schließt", "schließen"),
            ("schloß", "schließen"),
            ("hieß", "heißen"),
            ("beschließt", "beschließen"),
            ("genießt", "genießen"),
            ("verläßt", "verlassen"),
            ("fußt", "fußen"),
            ("grüßt", "grüßen"),
            ("muß", "müssen"),
            # one verb, one lemma: a long vowel before "ß" in every form
            ("stoßen", "stoßen"),
            ("stößt", "stoßen"),
            ("stieß", "stoßen"),
            ("gestoßen", "stoßen"),
            ("büßt", "büßen"),
            ("vergrößert", "vergrößern"),
            ("äußerte", "äußern"),
            # the spelling from before 1996: a short vowel, the lemma has "ss"
            ("laßt", "lassen"),
            ("laß", "lassen"),
            ("faßt", "fassen"),
            ("paßt", "passen"),
            ("müßt", "müssen"),
            ("müßte", "müssen"),
            ("wißt", "wissen"),
            ("küßt", "küssen"),
            ("gewußt", "wissen"),
        ],
    )
    def test_lemma(self, form, lemma):
        guess = pattern_de.conjugate(form, pattern_de.INFINITIVE)
        assert pattern_de.verb_lemma_eszett(form, guess) == lemma

    def test_every_infinitive_of_the_table_with_eszett(self):
        """The whole list: which infinitives of the verb table standard German writes with "ß"."""
        with_eszett = sorted(
            pattern_de.RE_ESZETT.sub(lambda m: m.group(1) + "ß", row[0], 1)
            for row in pattern_de.verbs.rows
            if pattern_de.RE_ESZETT.search(row[0])
        )
        assert (
            sorted(set(with_eszett))
            == (
                "begrüßen beißen beschießen beschließen büßen entreißen entschließen ermäßigen "
                "erschießen erschließen fließen genießen gießen gleißen grüßen gutheißen heißen "
                "mäßigen reißen schießen schleißen schließen schmeißen stoßen süßen verbeißen "
                "verbüßen verdrießen vergrößern verheißen verschließen verstoßen weißen zerreißen "
                "äußern"
            ).split()
        )
        with_ss = {row[0] for row in pattern_de.verbs.rows if "ss" in row[0]}
        assert len(with_ss) == 92
        assert {"lassen", "küssen", "müssen", "wissen", "essen", "passen", "hassen"} <= with_ss

    def test_a_form_that_the_table_does_not_have_keeps_its_guess(self):
        assert pattern_de.verb_lemma_eszett("spaßt", "spaßen") == "spaßen"

    def test_in_a_sentence(self):
        parsed = pattern_de.parse(
            "Er ließ es sein . Sie heißt Anna .", tokenize=False, lemmata=True
        )
        assert "ließ/VB/B-VP/O/lassen" in parsed
        assert "heißt/VB/B-VP/O/heißen" in parsed

    def test_the_lemmatizer_writes_ss(self):
        lemmas = dict(PatternParserLemmatizer().lemmatize("Sie schließt die Tür."))
        assert "schliessen" in lemmas


class TestLexicalCondition:
    """A contextual rule changes a known word only to a tag that the lexicon lists for it."""

    def test_the_lexicon_keeps_every_tag_of_an_entry(self):
        lexicon = pattern_de.parser.lexicon
        assert lexicon.tags("ihr") == ("PPER", "PPOSAT")
        assert lexicon.tags("Hund") == ("NN",)
        assert lexicon.tags("Xyzzy") is None
        # The tagger still starts from the first tag.
        assert lexicon["ihr"] == "PPER"

    def rule(self, text):
        context = Context()
        list.append(context, text.split())
        return context

    def test_a_known_word_keeps_its_tag_if_the_new_tag_is_not_listed(self):
        context = self.rule("NN ADV NEXTTAG VVFIN")
        tagged = [["Kinder", "NN"], ["spielen", "VVFIN"]]
        assert context.apply(tagged, [("NN",), ("VVFIN",)])[0] == ["Kinder", "NN"]

    def test_a_known_word_changes_to_a_listed_tag(self):
        context = self.rule("NN ADV NEXTTAG VVFIN")
        tagged = [["Morgen", "NN"], ["kommt", "VVFIN"]]
        assert context.apply(tagged, [("NN", "ADV"), ("VVFIN",)])[0] == ["Morgen", "ADV"]

    def test_an_unknown_word_changes_freely(self):
        context = self.rule("NN ADV NEXTTAG VVFIN")
        tagged = [["Vorgestern", "NN"], ["kam", "VVFIN"]]
        assert context.apply(tagged, [None, ("VVFIN",)])[0] == ["Vorgestern", "ADV"]

    def test_without_the_list_every_rule_applies_as_in_pattern(self):
        context = self.rule("NN ADV NEXTTAG VVFIN")
        assert context.apply([["Kinder", "NN"], ["spielen", "VVFIN"]])[0] == ["Kinder", "ADV"]

    def test_the_condition_can_be_switched_off(self):
        tokens = "Er hat es gesehen .".split()
        assert pattern_de.parser.find_tags(tokens, tagset="stts")[3] == ["gesehen", "VVPP"]
        free = pattern_de.parser.find_tags(tokens, tagset="stts", lexical=False)
        assert free[3] == ["gesehen", "PTKVZ"]

    @pytest.mark.parametrize(
        ("text", "expected"),
        [
            ("Kinder spielen gern.", "Kinder/NN spielen/VVFIN gern/ADV"),
            ("Er hat es gesehen.", "Er/PPER hat/VAFIN es/PPER gesehen/VVPP"),
            ("Gestern hat er gelacht.", "Gestern/ADV hat/VAFIN er/PPER gelacht/VVPP"),
            ("Frau Keller hatte keine Zeit.", "Frau/NN Keller/NN hatte/VAFIN keine/PIAT Zeit/NN"),
            ("Wir gehen morgen ins Kino.", "Wir/PPER gehen/VVFIN morgen/ADV ins/APPRART Kino/NN"),
            (
                "Sie sah ihn und rief laut.",
                "Sie/PPER sah/VVFIN ihn/PPER und/KON rief/VVFIN laut/ADJD",
            ),
            (
                "Ihr seid da. Ihr Hund bellt.",
                "Ihr/PPER seid/VAFIN da/ADV Ihr/PPOSAT Hund/NN bellt/VVFIN",
            ),
            ("Das ist sein Hund.", "Das/PDS ist/VAFIN sein/PPOSAT Hund/NN"),
            ("Er will es sein.", "Er/PPER will/VMFIN es/PPER sein/VAINF"),
        ],
    )
    def test_sentences(self, text, expected):
        tags = [(word, tag) for word, tag in stts(text) if word != "."]
        assert " ".join(f"{word}/{tag}" for word, tag in tags) == expected

    def test_a_capitalised_word_can_be_its_lower_case_twin(self):
        # "Liebe" is a noun; at the start of a sentence before a noun it is the adjective.
        assert pattern_de.parser.lexicon.tags("Liebe")[:2] == ("NN", "ADJA")
        assert stts("Liebe Kinder, das war gut.")[0] == ("Liebe", "ADJA")
        assert stts("Die Liebe ist gross.")[1] == ("Liebe", "NN")

    def test_a_form_has_every_verb_tag_of_the_verb_table(self):
        # "besuchen" is the infinitive and the form of "wir" and "sie" in the verb table.
        assert pattern_de.parser.lexicon.tags("besuchen")[:2] == ("VVINF", "VVFIN")
        assert stts("Wir besuchen ihn morgen.")[1] == ("besuchen", "VVFIN")
        assert stts("Wir wollen kommen.")[2] == ("kommen", "VVINF")
