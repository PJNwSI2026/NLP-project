import pytest
import numpy as np

from syntactic_analysis.lexicon import NOUNS, VERBS, ADJECTIVES, PRONOUNS, DETERMINERS, VerbType
from syntactic_analysis.grammar import Tense, Mood, Voice, conjugate
from syntactic_analysis.generator import SentenceGenerator
from semantic_analysis.vocabulary import TRANSITIVE_VERBS, NOUNS as SEMANTIC_NOUNS, NOUN_TO_CAT
from semantic_analysis.main import KohonenSOM


def test_lexicon_counts():
    """Verify syntactic lexical base meets project requirements (>=100 each)."""
    assert len(NOUNS) >= 100
    assert len(VERBS) >= 100
    assert len(ADJECTIVES) >= 100
    assert len(PRONOUNS) >= 7
    assert len(DETERMINERS) >= 5


def test_verb_types_coverage():
    """Verify presence of transitive, intransitive and reflexive verbs."""
    transitive = [v for v in VERBS if v.verb_type == VerbType.TRANSITIVE]
    intransitive = [v for v in VERBS if v.verb_type == VerbType.INTRANSITIVE]
    reflexive = [v for v in VERBS if v.verb_type == VerbType.REFLEXIVE]

    assert len(transitive) > 0
    assert len(intransitive) > 0
    assert len(reflexive) > 0


def test_generator_sentences():
    """Ensure generator creates syntactically valid non-empty sentences."""
    generator = SentenceGenerator()
    for _ in range(50):
        sentence = generator.generate()
        assert len(sentence) > 0
        assert sentence[0].isupper()
        assert sentence[-1] in (".", "!", "?")


def test_interrogative_pronoun_capitalization():
    """Ensure the pronoun 'I' is not lowercased to 'i' in questions."""
    generator = SentenceGenerator()
    verb = next(v for v in VERBS if v.verb_type == VerbType.INTRANSITIVE)
    subj_i = generator.random_np(force_pronoun=True)
    subj_i.pronoun = PRONOUNS[0]  # "I"

    vp = conjugate(verb, subj_i.person, subj_i.is_pl, Tense.PRS_C, Mood.INTERROGATIVE, Voice.ACTIVE)
    tokens = [vp.aux1 or "do", subj_i.to_string(as_subject=True), *vp.aux_other, vp.main_v]
    text = " ".join(filter(None, tokens))
    first_cap = text[0].upper() + text[1:] + "?"

    assert " i " not in f" {first_cap} ", f"Found lowercased 'i' in '{first_cap}'"


def test_semantic_vocabulary_counts():
    """Verify semantic analysis meets requirements (>=1000 nouns, 100 transitive verbs)."""
    assert len(SEMANTIC_NOUNS) >= 1000
    assert len(TRANSITIVE_VERBS) == 100
    assert len(NOUN_TO_CAT) >= 1000


def test_kohonen_som_initialization_and_bmu():
    """Verify Kohonen SOM initializes with correct shape and finds BMU."""
    som = KohonenSOM(rows=5, cols=10, input_dim=100)
    assert som.weights.shape == (5, 10, 100)

    sample_vec = np.random.uniform(0, 1, size=(100,))
    sample_vec /= np.linalg.norm(sample_vec)
    r, c = som.find_bmu(sample_vec)

    assert 0 <= r < 5
    assert 0 <= c < 10


def test_gui_instantiation():
    """Verify Tkinter GUI initializes, updates, and destroys cleanly."""
    from syntactic_analysis.gui import SyntacticGUI
    app = SyntacticGUI()
    app.update()
    assert app.last_generated is not None
    assert len(app.last_generated.text) > 0
    app.destroy()

