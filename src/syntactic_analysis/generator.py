import random
from dataclasses import dataclass
from typing import Optional, List

try:
    from syntactic_analysis.grammar import Tense, Mood, Voice, NounPhrase, conjugate, VerbPhrase
    from syntactic_analysis.lexicon import (
        PRONOUNS,
        NOUNS,
        ADJECTIVES,
        DETERMINERS,
        VERBS,
        VerbType,
        Verb,
        Pronoun,
        Noun,
        Determiner,
        Adjective,
        Gender,
    )
except ImportError:
    from grammar import Tense, Mood, Voice, NounPhrase, conjugate, VerbPhrase
    from lexicon import (
        PRONOUNS,
        NOUNS,
        ADJECTIVES,
        DETERMINERS,
        VERBS,
        VerbType,
        Verb,
        Pronoun,
        Noun,
        Determiner,
        Adjective,
        Gender,
    )


def _capitalize_first(s: str) -> str:
    return s[0].upper() + s[1:] if s else ""


@dataclass
class GeneratedSentence:
    text: str
    subject_str: str
    predicate_str: str
    object_str: Optional[str]
    agent_str: Optional[str]
    tense: Tense
    mood: Mood
    voice: Voice
    verb: Verb
    syntax_tree: str


class SentenceGenerator:
    def random_np(self, force_noun: bool = False, force_pronoun: bool = False) -> NounPhrase:
        if force_pronoun or (not force_noun and random.random() < 0.3):
            return NounPhrase(is_pronoun=True, pronoun=random.choice(PRONOUNS))

        noun = random.choice(NOUNS)
        is_pl = random.choice([True, False]) if noun.countable else False

        dets = [d for d in DETERMINERS if (not is_pl or d.word_pl != "") and (noun.countable or d.allows_uncountable)]
        if noun.countable and not is_pl:
            dets = [d for d in dets if d.word_sg != ""]

        det = random.choice(dets) if dets else DETERMINERS[0]
        adj = random.choice(ADJECTIVES) if random.random() < 0.5 else None
        return NounPhrase(is_pronoun=False, determiner=det, adjective=adj, noun=noun, is_plural=is_pl)

    def create_noun_phrase(
        self,
        noun: Optional[Noun] = None,
        is_plural: bool = False,
        determiner: Optional[Determiner] = None,
        adjective: Optional[Adjective] = None,
        pronoun: Optional[Pronoun] = None,
        is_pronoun: bool = False,
    ) -> NounPhrase:
        if is_pronoun and pronoun:
            return NounPhrase(is_pronoun=True, pronoun=pronoun)
        n = noun or random.choice(NOUNS)
        return NounPhrase(
            is_pronoun=False,
            determiner=determiner,
            adjective=adjective,
            noun=n,
            is_plural=is_plural and n.countable,
        )

    def generate_detailed(
        self,
        subject: Optional[NounPhrase] = None,
        verb: Optional[Verb] = None,
        tense: Optional[Tense] = None,
        mood: Optional[Mood] = None,
        voice: Optional[Voice] = None,
        direct_object: Optional[NounPhrase] = None,
    ) -> GeneratedSentence:
        v_selected = verb or random.choice(VERBS)
        t = tense or random.choice(list(Tense))
        m = mood or random.choice(list(Mood))

        if voice:
            v = voice if v_selected.verb_type == VerbType.TRANSITIVE else Voice.ACTIVE
        else:
            v = random.choice([Voice.ACTIVE, Voice.PASSIVE]) if v_selected.verb_type == VerbType.TRANSITIVE else Voice.ACTIVE

        subj = subject if subject is not None else self.random_np()

        obj_str, agent_str = "", ""
        if v == Voice.ACTIVE:
            gram_subj = subj
            if v_selected.verb_type == VerbType.TRANSITIVE:
                obj = direct_object if direct_object is not None else self.random_np()
                obj_str = obj.to_string(as_subject=False)
            elif v_selected.verb_type == VerbType.REFLEXIVE:
                if m == Mood.IMPERATIVE:
                    obj_str = "yourself"
                elif subj.is_pronoun and subj.pronoun:
                    obj_str = subj.pronoun.reflexive
                elif subj.is_pl:
                    obj_str = "themselves"
                elif subj.noun and subj.noun.gender == Gender.MASCULINE:
                    obj_str = "himself"
                elif subj.noun and subj.noun.gender == Gender.FEMININE:
                    obj_str = "herself"
                else:
                    obj_str = "itself"
            else:
                obj_str = ""
        else:
            # Passive: object promotes to grammatical subject
            obj = direct_object if direct_object is not None else self.random_np()
            gram_subj = obj
            agent_str = f"by {subj.to_string(as_subject=False)}"

        vp = conjugate(v_selected, gram_subj.person, gram_subj.is_pl, t, m, v)
        subj_str = gram_subj.to_string(as_subject=True)
        tokens = []

        if m == Mood.IMPERATIVE:
            if vp.is_negated:
                tokens.extend(["Do", "not"])
            tokens.extend(vp.aux_other + [vp.main_v])
            if obj_str:
                tokens.append(obj_str)
            if agent_str:
                tokens.append(agent_str)
            predicate_str = " ".join(filter(None, ["Do not" if vp.is_negated else "", *vp.aux_other, vp.main_v]))
            final_text = _capitalize_first(" ".join(filter(None, tokens))) + "!"

        elif m == Mood.INTERROGATIVE:
            aux_lead = vp.aux1 or "do"
            tokens.extend([aux_lead, subj_str])
            if vp.is_negated:
                tokens.append("not")
            tokens.extend(vp.aux_other + [vp.main_v])
            if obj_str:
                tokens.append(obj_str)
            if agent_str:
                tokens.append(agent_str)
            predicate_str = " ".join(filter(None, [aux_lead, *vp.aux_other, vp.main_v]))
            final_text = _capitalize_first(" ".join(filter(None, tokens))) + "?"

        else:
            tokens.append(subj_str)
            pred_tokens = []
            if vp.aux1:
                pred_tokens.append(vp.aux1)
                if vp.is_negated:
                    pred_tokens.append("not")
                pred_tokens.extend(vp.aux_other)
            elif vp.is_negated:
                do_aux = "does" if (gram_subj.person == 3 and not gram_subj.is_pl) else "do"
                pred_tokens.extend([do_aux, "not"])
            pred_tokens.append(vp.main_v)
            predicate_str = " ".join(pred_tokens)

            tokens.extend(pred_tokens)
            if obj_str:
                tokens.append(obj_str)
            if agent_str:
                tokens.append(agent_str)
            final_text = _capitalize_first(" ".join(filter(None, tokens))) + "."

        tree_lines = [
            f"[S] Zdanie ({t.value}, {m.value}, strona {v.value.lower()})",
            f" ├── [NP: Podmiot] -> {subj_str if m != Mood.IMPERATIVE else '(you - domyślny)'}",
            " └── [VP: Fraza orzeczeniowa]",
            f"       ├── [PRED: Orzeczenie] -> {predicate_str}",
        ]
        if obj_str:
            role = "Zaimek zwrotny" if v_selected.verb_type == VerbType.REFLEXIVE else "Dopełnienie bliższe (Object)"
            tree_lines.append(f"       ├── [NP: {role}] -> {obj_str}")
        if agent_str:
            tree_lines.append(f"       └── [PP: Wykonawca (Agent)] -> {agent_str}")

        syntax_tree = "\n".join(tree_lines)

        return GeneratedSentence(
            text=final_text,
            subject_str=subj_str if m != Mood.IMPERATIVE else "(you)",
            predicate_str=predicate_str,
            object_str=obj_str if obj_str else None,
            agent_str=agent_str if agent_str else None,
            tense=t,
            mood=m,
            voice=v,
            verb=v_selected,
            syntax_tree=syntax_tree,
        )

    def generate(
        self,
        subject: Optional[NounPhrase] = None,
        verb: Optional[Verb] = None,
        tense: Optional[Tense] = None,
        mood: Optional[Mood] = None,
        voice: Optional[Voice] = None,
        direct_object: Optional[NounPhrase] = None,
    ) -> str:
        return self.generate_detailed(
            subject=subject,
            verb=verb,
            tense=tense,
            mood=mood,
            voice=voice,
            direct_object=direct_object,
        ).text

    def generate_all_tenses(
        self,
        subject: NounPhrase,
        verb: Verb,
        mood: Mood = Mood.INDICATIVE,
        voice: Voice = Voice.ACTIVE,
        direct_object: Optional[NounPhrase] = None,
    ) -> List[GeneratedSentence]:
        results = []
        for t in list(Tense):
            sent = self.generate_detailed(
                subject=subject,
                verb=verb,
                tense=t,
                mood=mood,
                voice=voice,
                direct_object=direct_object,
            )
            results.append(sent)
        return results
