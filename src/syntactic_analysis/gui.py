"""Graficzny interfejs użytkownika (GUI) do analizy syntaktycznej (generator zdań SVO).
Zbudowany przy użyciu Tkinter i ttk.
"""

import sys
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, List, Tuple

# Dodaj 'src' do sys.path, jeśli nie istnieje
src_dir = str(Path(__file__).resolve().parents[1])
if src_dir not in sys.path:
    sys.path.insert(0, src_dir)

try:
    from syntactic_analysis.generator import SentenceGenerator, GeneratedSentence
    from syntactic_analysis.grammar import Tense, Mood, Voice, NounPhrase
    from syntactic_analysis.lexicon import (
        NOUNS,
        VERBS,
        ADJECTIVES,
        PRONOUNS,
        DETERMINERS,
        VerbType,
        Gender,
        Noun,
        Verb,
        Pronoun,
        Adjective,
        Determiner,
    )
except ImportError:
    from generator import SentenceGenerator, GeneratedSentence
    from grammar import Tense, Mood, Voice, NounPhrase
    from lexicon import (
        NOUNS,
        VERBS,
        ADJECTIVES,
        PRONOUNS,
        DETERMINERS,
        VerbType,
        Gender,
        Noun,
        Verb,
        Pronoun,
        Adjective,
        Determiner,
    )

# Zaimki osobowe w języku angielskim (Podmiot - mianownik)
ENGLISH_PRONOUNS_SUBJ: List[Tuple[str, Pronoun]] = [
    ("I (1st person singular)", PRONOUNS[0]),
    ("you (2nd person singular / plural)", PRONOUNS[1]),
    ("he (3rd person singular masculine)", PRONOUNS[2]),
    ("she (3rd person singular feminine)", PRONOUNS[3]),
    ("it (3rd person singular neuter)", PRONOUNS[4]),
    ("we (1st person plural)", PRONOUNS[5]),
    ("they (3rd person plural)", PRONOUNS[6]),
]

# Zaimki osobowe w języku angielskim (Dopełnienie - biernik)
ENGLISH_PRONOUNS_OBJ: List[Tuple[str, Pronoun]] = [
    ("me (1st person singular)", PRONOUNS[0]),
    ("you (2nd person singular / plural)", PRONOUNS[1]),
    ("him (3rd person singular masculine)", PRONOUNS[2]),
    ("her (3rd person singular feminine)", PRONOUNS[3]),
    ("it (3rd person singular neuter)", PRONOUNS[4]),
    ("us (1st person plural)", PRONOUNS[5]),
    ("them (3rd person plural)", PRONOUNS[6]),
]

TENSE_OPTIONS: List[Tuple[str, Tense]] = [
    ("Present Simple", Tense.PRS_S),
    ("Present Continuous", Tense.PRS_C),
    ("Present Perfect", Tense.PRS_P),
    ("Present Perfect Continuous", Tense.PRS_PC),
    ("Past Simple", Tense.PST_S),
    ("Past Continuous", Tense.PST_C),
    ("Past Perfect", Tense.PST_P),
    ("Past Perfect Continuous", Tense.PST_PC),
    ("Future Simple", Tense.FUT_S),
    ("Future Continuous", Tense.FUT_C),
    ("Future Perfect", Tense.FUT_P),
    ("Future Perfect Continuous", Tense.FUT_PC),
]

MOOD_OPTIONS: List[Tuple[str, Mood]] = [
    ("Oznajmujące (Indicative)", Mood.INDICATIVE),
    ("Pytające (Interrogative)", Mood.INTERROGATIVE),
    ("Przeczące (Negative)", Mood.NEGATIVE),
    ("Rozkazujące (Imperative)", Mood.IMPERATIVE),
    ("Przypuszczające (Conditional - would)", Mood.CONDITIONAL),
]

VOICE_OPTIONS: List[Tuple[str, Voice]] = [
    ("Czynna (Active)", Voice.ACTIVE),
    ("Bierna (Passive)", Voice.PASSIVE),
]

DETERMINER_OPTIONS: List[Tuple[str, Optional[Determiner]]] = [
    ("(automatyczny / domyślny)", None),
    ("a / an (rodzajnik nieokreślony)", DETERMINERS[1]),
    ("the (rodzajnik określony)", DETERMINERS[0]),
    ("this / these (zaimek wskazujący)", DETERMINERS[4]),
    ("my (zaimek dzierżawczy)", DETERMINERS[3]),
    ("some (określnik ilościowy)", DETERMINERS[5]),
    ("(brak rodzajnika)", DETERMINERS[2]),
]

SORTED_NOUNS: List[Noun] = sorted(NOUNS, key=lambda n: n.singular)
SORTED_ADJECTIVES: List[Adjective] = sorted(ADJECTIVES, key=lambda a: a.word)


class SyntacticGUI(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Analiza Syntaktyczna — Generator Zdań SVO")
        self.geometry("1200x840")
        self.minsize(1050, 720)

        self.generator = SentenceGenerator()
        self.last_generated: Optional[GeneratedSentence] = None
        self._is_updating = False

        self._configure_styles()
        self._create_header()
        self._create_main_layout()

        # Inicjalizacja domyślnego stanu kontrolek
        self._is_updating = True
        self._on_subj_type_changed()
        self._on_verb_type_changed()
        self._on_obj_type_changed()
        self._on_mood_changed()
        self._is_updating = False
        self._bind_auto_update()
        self._on_generate_sentence()

    def _configure_styles(self):
        self.style = ttk.Style(self)
        if "clam" in self.style.theme_names():
            self.style.theme_use("clam")

        self.configure(bg="#F1F5F9")
        self.style.configure(".", background="#F1F5F9", font=("Segoe UI", 9))
        self.style.configure("TLabelframe", background="#FFFFFF", relief="solid", borderwidth=1)
        self.style.configure("TLabelframe.Label", background="#FFFFFF", font=("Segoe UI", 10, "bold"), foreground="#0F172A")
        self.style.configure("TFrame", background="#FFFFFF")
        self.style.configure("Header.TLabel", font=("Segoe UI", 15, "bold"), foreground="#FFFFFF", background="#1E293B")
        self.style.configure("SubHeader.TLabel", font=("Segoe UI", 9), foreground="#94A3B8", background="#1E293B")
        self.style.configure("Primary.TButton", font=("Segoe UI", 10, "bold"), padding=6)
        self.style.configure("Secondary.TButton", font=("Segoe UI", 9), padding=5)

        # Reguła kolorów: aktywne / wybieralne = BIAŁE (#FFFFFF), nieaktywne = SZARE (#E2E8F0)
        self.style.configure("TCombobox", padding=1)
        self.style.map(
            "TCombobox",
            fieldbackground=[("disabled", "#E2E8F0"), ("readonly", "#FFFFFF"), ("!disabled", "#FFFFFF")],
            foreground=[("disabled", "#94A3B8"), ("!disabled", "#0F172A")],
            background=[("disabled", "#E2E8F0"), ("!disabled", "#F1F5F9")],
            arrowcolor=[("disabled", "#94A3B8"), ("!disabled", "#0F172A")],
            selectbackground=[("readonly", "#FFFFFF")],
            selectforeground=[("readonly", "#0F172A")],
        )

        self.style.map(
            "TRadiobutton",
            foreground=[("disabled", "#94A3B8"), ("!disabled", "#0F172A")],
            background=[("disabled", "#FFFFFF"), ("!disabled", "#FFFFFF")],
        )

        self.style.map(
            "TLabel",
            foreground=[("disabled", "#94A3B8"), ("!disabled", "#0F172A")],
            background=[("disabled", "#FFFFFF"), ("!disabled", "#FFFFFF")],
        )

    def _create_header(self):
        header_frame = tk.Frame(self, bg="#1E293B", height=52)
        header_frame.pack(fill=tk.X, side=tk.TOP)
        header_frame.pack_propagate(False)

        lbl_title = ttk.Label(header_frame, text="ANALIZA SYNTAKTYCZNA JĘZYKA NATURALNEGO (GENERATOR SVO)", style="Header.TLabel")
        lbl_title.pack(anchor="w", padx=16, pady=(5, 0))

    def _create_main_layout(self):
        paned = ttk.PanedWindow(self, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True, padx=8, pady=6)

        # LEWY PANEL - Formularz konfiguracji w 5 krokach (bez scrolla)
        left_container = ttk.Frame(paned)
        paned.add(left_container, weight=3)

        # Stały pasek przycisków akcji na dole lewego panelu
        btn_bar = ttk.Frame(left_container, padding=(4, 4))
        btn_bar.pack(side=tk.BOTTOM, fill=tk.X)

        btn_gen = tk.Button(
            btn_bar,
            text="🚀 Generuj zdanie",
            bg="#2563EB",
            fg="#FFFFFF",
            activebackground="#1D4ED8",
            activeforeground="#FFFFFF",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=10,
            pady=6,
            cursor="hand2",
            command=self._on_generate_sentence,
        )
        btn_gen.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 4))

        btn_rand = tk.Button(
            btn_bar,
            text="🎲 Losuj ustawienia",
            bg="#E2E8F0",
            fg="#1E293B",
            activebackground="#CBD5E1",
            activeforeground="#1E293B",
            font=("Segoe UI", 9),
            relief="flat",
            padx=10,
            pady=6,
            cursor="hand2",
            command=self._on_randomize_settings,
        )
        btn_rand.pack(side=tk.LEFT, padx=4)

        form_container = ttk.Frame(left_container)
        form_container.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # PRAWY PANEL - Prezentacja wyników
        right_container = ttk.Frame(paned)
        paned.add(right_container, weight=4)

        self._build_form(form_container)
        self._build_results_panel(right_container)

    def _build_form(self, parent):
        form_frame = ttk.Frame(parent)
        form_frame.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)

        # -------------------------------------------------------------
        # KROK 1: PODMIOT (SUBJECT)
        # -------------------------------------------------------------
        f_subj = ttk.LabelFrame(form_frame, text=" 1. Podmiot (Subject) ", padding=(6, 4))
        f_subj.pack(fill=tk.X, pady=(0, 4))

        self.lbl_subj_status = ttk.Label(f_subj, text="", foreground="#2563EB", font=("Segoe UI", 8, "italic"))
        self.lbl_subj_status.grid(row=0, column=0, columnspan=2, sticky="w", padx=4, pady=0)

        self.subj_type_var = tk.StringVar(value="noun_phrase")
        self.r_subj1 = ttk.Radiobutton(
            f_subj, text="Fraza rzeczownikowa", value="noun_phrase", variable=self.subj_type_var, command=self._on_subj_type_changed
        )
        self.r_subj2 = ttk.Radiobutton(
            f_subj, text="Zaimek osobowy", value="pronoun", variable=self.subj_type_var, command=self._on_subj_type_changed
        )
        self.r_subj1.grid(row=1, column=0, sticky="w", padx=4, pady=1)
        self.r_subj2.grid(row=1, column=1, sticky="w", padx=4, pady=1)

        # Podsekcja: Zaimek osobowy (w języku angielskim)
        self.f_subj_pron = ttk.Frame(f_subj)
        self.f_subj_pron.grid(row=2, column=0, columnspan=2, sticky="ew", pady=1)
        self.lbl_subj_pron = ttk.Label(self.f_subj_pron, text="Zaimek (Person):")
        self.lbl_subj_pron.grid(row=0, column=0, sticky="w", padx=4)
        self.subj_pron_var = tk.StringVar(value=ENGLISH_PRONOUNS_SUBJ[0][0])
        self.cb_subj_pron = ttk.Combobox(
            self.f_subj_pron,
            textvariable=self.subj_pron_var,
            values=[name for name, _ in ENGLISH_PRONOUNS_SUBJ],
            state="disabled",
            width=30,
        )
        self.cb_subj_pron.grid(row=0, column=1, sticky="ew", padx=4)

        # Podsekcja: Fraza rzeczownikowa
        self.f_subj_np = ttk.Frame(f_subj)
        self.f_subj_np.grid(row=3, column=0, columnspan=2, sticky="ew", pady=1)

        self.subj_has_adj_var = tk.StringVar(value="noun_only")
        self.r_subj_np1 = ttk.Radiobutton(
            self.f_subj_np,
            text="Sam rzeczownik",
            value="noun_only",
            variable=self.subj_has_adj_var,
            command=self._on_subj_adj_toggle,
        )
        self.r_subj_np2 = ttk.Radiobutton(
            self.f_subj_np,
            text="Rzeczownik + Przymiotnik",
            value="noun_adj",
            variable=self.subj_has_adj_var,
            command=self._on_subj_adj_toggle,
        )
        self.r_subj_np1.grid(row=0, column=0, sticky="w", padx=4, pady=1)
        self.r_subj_np2.grid(row=0, column=1, sticky="w", padx=4, pady=1)

        self.lbl_subj_noun = ttk.Label(self.f_subj_np, text="Rzeczownik:")
        self.lbl_subj_noun.grid(row=1, column=0, sticky="w", padx=4, pady=1)
        f_subj_noun_row = ttk.Frame(self.f_subj_np)
        f_subj_noun_row.grid(row=1, column=1, sticky="ew", padx=4, pady=1)
        self.subj_noun_var = tk.StringVar(value=SORTED_NOUNS[0].singular)
        self.cb_subj_noun = ttk.Combobox(
            f_subj_noun_row,
            textvariable=self.subj_noun_var,
            values=[n.singular for n in SORTED_NOUNS],
            state="readonly",
            width=16,
        )
        self.cb_subj_noun.pack(side=tk.LEFT)
        self.cb_subj_noun.bind("<<ComboboxSelected>>", lambda e: self._on_subj_noun_selected())

        self.lbl_subj_num = ttk.Label(f_subj_noun_row, text="Liczba:")
        self.lbl_subj_num.pack(side=tk.LEFT, padx=(8, 2))
        self.subj_is_pl_var = tk.BooleanVar(value=False)
        self.rb_subj_sg = ttk.Radiobutton(f_subj_noun_row, text="Sg", value=False, variable=self.subj_is_pl_var)
        self.rb_subj_pl = ttk.Radiobutton(f_subj_noun_row, text="Pl", value=True, variable=self.subj_is_pl_var)
        self.rb_subj_sg.pack(side=tk.LEFT, padx=(0, 4))
        self.rb_subj_pl.pack(side=tk.LEFT)

        self.lbl_subj_det = ttk.Label(self.f_subj_np, text="Określnik:")
        self.lbl_subj_det.grid(row=2, column=0, sticky="w", padx=4, pady=1)
        self.subj_det_var = tk.StringVar(value=DETERMINER_OPTIONS[0][0])
        self.cb_subj_det = ttk.Combobox(
            self.f_subj_np,
            textvariable=self.subj_det_var,
            values=[name for name, _ in DETERMINER_OPTIONS],
            state="readonly",
            width=26,
        )
        self.cb_subj_det.grid(row=2, column=1, sticky="ew", padx=4, pady=1)

        self.lbl_subj_adj = ttk.Label(self.f_subj_np, text="Przymiotnik:")
        self.lbl_subj_adj.grid(row=3, column=0, sticky="w", padx=4, pady=1)
        self.subj_adj_var = tk.StringVar(value=SORTED_ADJECTIVES[0].word)
        self.cb_subj_adj = ttk.Combobox(
            self.f_subj_np,
            textvariable=self.subj_adj_var,
            values=[a.word for a in SORTED_ADJECTIVES],
            state="disabled",
            width=26,
        )
        self.cb_subj_adj.grid(row=3, column=1, sticky="ew", padx=4, pady=1)

        # -------------------------------------------------------------
        # KROK 2: ORZECZENIE (PREDICATE)
        # -------------------------------------------------------------
        f_pred = ttk.LabelFrame(form_frame, text=" 2. Orzeczenie (Predicate) ", padding=(6, 4))
        f_pred.pack(fill=tk.X, pady=(0, 4))

        ttk.Label(f_pred, text="Typ:").grid(row=0, column=0, sticky="w", padx=4, pady=1)
        self.verb_type_var = tk.StringVar(value=VerbType.TRANSITIVE.value)
        self.cb_verb_type = ttk.Combobox(
            f_pred,
            textvariable=self.verb_type_var,
            values=[VerbType.TRANSITIVE.value, VerbType.INTRANSITIVE.value, VerbType.REFLEXIVE.value],
            state="readonly",
            width=13,
        )
        self.cb_verb_type.grid(row=0, column=1, sticky="w", padx=4, pady=1)
        self.cb_verb_type.bind("<<ComboboxSelected>>", lambda e: self._on_verb_type_changed())

        ttk.Label(f_pred, text="Czasownik:").grid(row=0, column=2, sticky="w", padx=(8, 4), pady=1)
        self.verb_var = tk.StringVar()
        self.cb_verb = ttk.Combobox(f_pred, textvariable=self.verb_var, state="readonly", width=16)
        self.cb_verb.grid(row=0, column=3, sticky="ew", padx=4, pady=1)

        # -------------------------------------------------------------
        # KROK 3 i 4: CZAS GRAMATYCZNY + FORMA / TRYB (OBOK SIEBIE)
        # -------------------------------------------------------------
        mid_row = ttk.Frame(form_frame)
        mid_row.pack(fill=tk.X, pady=(0, 4))
        mid_row.columnconfigure(0, weight=1)
        mid_row.columnconfigure(1, weight=1)

        f_tense = ttk.LabelFrame(mid_row, text=" 3. Czas (Tense) ", padding=(6, 4))
        f_tense.grid(row=0, column=0, sticky="nsew", padx=(0, 3))

        self.tense_var = tk.StringVar(value=TENSE_OPTIONS[0][0])
        self.cb_tense = ttk.Combobox(
            f_tense,
            textvariable=self.tense_var,
            values=[name for name, _ in TENSE_OPTIONS],
            state="readonly",
            width=22,
        )
        self.cb_tense.pack(fill=tk.X, padx=2, pady=2)

        f_mood = ttk.LabelFrame(mid_row, text=" 4. Forma i Tryb ", padding=(6, 4))
        f_mood.grid(row=0, column=1, sticky="nsew", padx=(3, 0))

        ttk.Label(f_mood, text="Tryb:").grid(row=0, column=0, sticky="w", padx=2, pady=1)
        self.mood_var = tk.StringVar(value=MOOD_OPTIONS[0][0])
        self.cb_mood = ttk.Combobox(
            f_mood,
            textvariable=self.mood_var,
            values=[name for name, _ in MOOD_OPTIONS],
            state="readonly",
            width=22,
        )
        self.cb_mood.grid(row=0, column=1, sticky="ew", padx=2, pady=1)
        self.cb_mood.bind("<<ComboboxSelected>>", lambda e: self._on_mood_changed())

        self.lbl_voice = ttk.Label(f_mood, text="Strona:")
        self.lbl_voice.grid(row=1, column=0, sticky="w", padx=2, pady=1)
        self.voice_var = tk.StringVar(value=VOICE_OPTIONS[0][0])
        self.cb_voice = ttk.Combobox(
            f_mood,
            textvariable=self.voice_var,
            values=[name for name, _ in VOICE_OPTIONS],
            state="readonly",
            width=22,
        )
        self.cb_voice.grid(row=1, column=1, sticky="ew", padx=2, pady=1)

        # -------------------------------------------------------------
        # KROK 5: DOPEŁNIENIE BLIŻSZE (DIRECT OBJECT)
        # -------------------------------------------------------------
        self.f_obj = ttk.LabelFrame(form_frame, text=" 5. Dopełnienie bliższe (Direct Object) ", padding=(6, 4))
        self.f_obj.pack(fill=tk.X, pady=(0, 2))

        self.lbl_obj_status = ttk.Label(self.f_obj, text="", foreground="#2563EB", font=("Segoe UI", 8, "italic"))
        self.lbl_obj_status.grid(row=0, column=0, columnspan=2, sticky="w", padx=4, pady=0)

        self.obj_type_var = tk.StringVar(value="noun_phrase")
        self.r_obj1 = ttk.Radiobutton(
            self.f_obj, text="Fraza rzeczownikowa", value="noun_phrase", variable=self.obj_type_var, command=self._on_obj_type_changed
        )
        self.r_obj2 = ttk.Radiobutton(
            self.f_obj, text="Zaimek osobowy", value="pronoun", variable=self.obj_type_var, command=self._on_obj_type_changed
        )
        self.r_obj1.grid(row=1, column=0, sticky="w", padx=4, pady=1)
        self.r_obj2.grid(row=1, column=1, sticky="w", padx=4, pady=1)

        # Podsekcja: Zaimek w dopełnieniu (w języku angielskim)
        self.f_obj_pron = ttk.Frame(self.f_obj)
        self.f_obj_pron.grid(row=2, column=0, columnspan=2, sticky="ew", pady=1)
        self.lbl_obj_pron = ttk.Label(self.f_obj_pron, text="Zaimek (Person):")
        self.lbl_obj_pron.grid(row=0, column=0, sticky="w", padx=4)
        self.obj_pron_var = tk.StringVar(value=ENGLISH_PRONOUNS_OBJ[1][0])
        self.cb_obj_pron = ttk.Combobox(
            self.f_obj_pron,
            textvariable=self.obj_pron_var,
            values=[name for name, _ in ENGLISH_PRONOUNS_OBJ],
            state="disabled",
            width=30,
        )
        self.cb_obj_pron.grid(row=0, column=1, sticky="ew", padx=4)

        # Podsekcja: Fraza rzeczownikowa w dopełnieniu
        self.f_obj_np = ttk.Frame(self.f_obj)
        self.f_obj_np.grid(row=3, column=0, columnspan=2, sticky="ew", pady=1)

        self.obj_has_adj_var = tk.StringVar(value="noun_only")
        self.r_obj_np1 = ttk.Radiobutton(
            self.f_obj_np,
            text="Sam rzeczownik",
            value="noun_only",
            variable=self.obj_has_adj_var,
            command=self._on_obj_adj_toggle,
        )
        self.r_obj_np2 = ttk.Radiobutton(
            self.f_obj_np,
            text="Rzeczownik + Przymiotnik",
            value="noun_adj",
            variable=self.obj_has_adj_var,
            command=self._on_obj_adj_toggle,
        )
        self.r_obj_np1.grid(row=0, column=0, sticky="w", padx=4, pady=1)
        self.r_obj_np2.grid(row=0, column=1, sticky="w", padx=4, pady=1)

        self.lbl_obj_noun = ttk.Label(self.f_obj_np, text="Rzeczownik:")
        self.lbl_obj_noun.grid(row=1, column=0, sticky="w", padx=4, pady=1)
        f_obj_noun_row = ttk.Frame(self.f_obj_np)
        f_obj_noun_row.grid(row=1, column=1, sticky="ew", padx=4, pady=1)
        self.obj_noun_var = tk.StringVar(value=SORTED_NOUNS[1].singular if len(SORTED_NOUNS) > 1 else SORTED_NOUNS[0].singular)
        self.cb_obj_noun = ttk.Combobox(
            f_obj_noun_row,
            textvariable=self.obj_noun_var,
            values=[n.singular for n in SORTED_NOUNS],
            state="readonly",
            width=16,
        )
        self.cb_obj_noun.pack(side=tk.LEFT)
        self.cb_obj_noun.bind("<<ComboboxSelected>>", lambda e: self._on_obj_noun_selected())

        self.lbl_obj_num = ttk.Label(f_obj_noun_row, text="Liczba:")
        self.lbl_obj_num.pack(side=tk.LEFT, padx=(8, 2))
        self.obj_is_pl_var = tk.BooleanVar(value=False)
        self.rb_obj_sg = ttk.Radiobutton(f_obj_noun_row, text="Sg", value=False, variable=self.obj_is_pl_var)
        self.rb_obj_pl = ttk.Radiobutton(f_obj_noun_row, text="Pl", value=True, variable=self.obj_is_pl_var)
        self.rb_obj_sg.pack(side=tk.LEFT, padx=(0, 4))
        self.rb_obj_pl.pack(side=tk.LEFT)

        self.lbl_obj_det = ttk.Label(self.f_obj_np, text="Określnik:")
        self.lbl_obj_det.grid(row=2, column=0, sticky="w", padx=4, pady=1)
        self.obj_det_var = tk.StringVar(value=DETERMINER_OPTIONS[0][0])
        self.cb_obj_det = ttk.Combobox(
            self.f_obj_np,
            textvariable=self.obj_det_var,
            values=[name for name, _ in DETERMINER_OPTIONS],
            state="readonly",
            width=26,
        )
        self.cb_obj_det.grid(row=2, column=1, sticky="ew", padx=4, pady=1)

        self.lbl_obj_adj = ttk.Label(self.f_obj_np, text="Przymiotnik:")
        self.lbl_obj_adj.grid(row=3, column=0, sticky="w", padx=4, pady=1)
        self.obj_adj_var = tk.StringVar(value=SORTED_ADJECTIVES[1].word if len(SORTED_ADJECTIVES) > 1 else SORTED_ADJECTIVES[0].word)
        self.cb_obj_adj = ttk.Combobox(
            self.f_obj_np,
            textvariable=self.obj_adj_var,
            values=[a.word for a in SORTED_ADJECTIVES],
            state="disabled",
            width=26,
        )
        self.cb_obj_adj.grid(row=3, column=1, sticky="ew", padx=4, pady=1)

    def _build_results_panel(self, parent):
        res_frame = ttk.Frame(parent)
        res_frame.pack(fill=tk.BOTH, expand=True, padx=6, pady=6)

        # BANER Z WYGENEROWANYM ZDANIEM
        banner_frame = tk.Frame(res_frame, bg="#EFF6FF", bd=1, relief="solid")
        banner_frame.pack(fill=tk.X, pady=(0, 8))

        lbl_header = tk.Label(
            banner_frame,
            text="WYGENEROWANE ZDANIE W JĘZYKU ANGIELSKIM:",
            font=("Segoe UI", 9, "bold"),
            fg="#1D4ED8",
            bg="#EFF6FF",
        )
        lbl_header.pack(anchor="w", padx=12, pady=(8, 2))

        self.lbl_sentence = tk.Label(
            banner_frame,
            text="",
            font=("Segoe UI", 14, "bold"),
            fg="#0F172A",
            bg="#EFF6FF",
            wraplength=520,
            justify="left",
        )
        self.lbl_sentence.pack(anchor="w", padx=12, pady=(2, 8))

        # Przyciski pod banerem
        act_box = ttk.Frame(banner_frame)
        act_box.pack(fill=tk.X, padx=12, pady=(0, 8))

        btn_copy = ttk.Button(act_box, text="📋 Kopiuj zdanie", style="Secondary.TButton", command=self._on_copy_sentence)
        btn_copy.pack(side=tk.LEFT, padx=(0, 6))

        btn_all_tenses = ttk.Button(
            act_box, text="⚡ Odmiana w 12 czasach", style="Secondary.TButton", command=self._on_show_all_tenses
        )
        btn_all_tenses.pack(side=tk.LEFT)

        # ZAKŁADKI ANALIZY I MATRYCY CZASÓW
        self.notebook = ttk.Notebook(res_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        # Karta 1: Rozbicie składniowe i drzewo
        tab_analysis = ttk.Frame(self.notebook, padding=8)
        self.notebook.add(tab_analysis, text="  Struktura i Drzewo Składniowe  ")

        lbl_tree_h = ttk.Label(tab_analysis, text="Drzewo składniowe zdania (Constituent Syntax Tree):", font=("Segoe UI", 9, "bold"))
        lbl_tree_h.pack(anchor="w", pady=(0, 4))

        self.txt_syntax_tree = tk.Text(
            tab_analysis,
            wrap="word",
            height=10,
            font=("Consolas", 10),
            bg="#F8FAFC",
            relief="solid",
            borderwidth=1,
            padx=8,
            pady=8,
        )
        self.txt_syntax_tree.pack(fill=tk.BOTH, expand=True, pady=(0, 8))

        # Tabela ról składniowych
        lbl_table_h = ttk.Label(tab_analysis, text="Analiza elementów gramatycznych:", font=("Segoe UI", 9, "bold"))
        lbl_table_h.pack(anchor="w", pady=(0, 4))

        self.tree_details = ttk.Treeview(tab_analysis, columns=("Element", "Wartość"), show="headings", height=6)
        self.tree_details.heading("Element", text="Składowa gramatyczna")
        self.tree_details.heading("Wartość", text="Wartość w zdaniu")
        self.tree_details.column("Element", width=180, anchor="w")
        self.tree_details.column("Wartość", width=340, anchor="w")
        self.tree_details.pack(fill=tk.BOTH, expand=True)

        # Karta 2: Tabela 12 czasów
        tab_matrix = ttk.Frame(self.notebook, padding=8)
        self.notebook.add(tab_matrix, text="  Tabela 12 Czasów  ")

        self.lbl_matrix_desc = ttk.Label(
            tab_matrix,
            text="Wszystkie 12 czasów gramatycznych dla bieżących składników zdania:",
            font=("Segoe UI", 9, "bold"),
        )
        self.lbl_matrix_desc.pack(anchor="w", pady=(0, 4))

        self.tree_matrix = ttk.Treeview(tab_matrix, columns=("Tense", "Sentence"), show="headings", height=13)
        self.tree_matrix.heading("Tense", text="Czas gramatyczny (Tense)")
        self.tree_matrix.heading("Sentence", text="Zdanie")
        self.tree_matrix.column("Tense", width=200, anchor="w")
        self.tree_matrix.column("Sentence", width=360, anchor="w")

        matrix_scroll = ttk.Scrollbar(tab_matrix, orient="vertical", command=self.tree_matrix.yview)
        self.tree_matrix.configure(yscrollcommand=matrix_scroll.set)
        matrix_scroll.pack(side="right", fill="y")
        self.tree_matrix.pack(fill=tk.BOTH, expand=True)

    # -----------------------------------------------------------------
    # LOGIKA REAKCJI NA ZMIANY OPCJI
    # -----------------------------------------------------------------
    def _bind_auto_update(self):
        watched_vars = [
            self.subj_type_var,
            self.subj_pron_var,
            self.subj_has_adj_var,
            self.subj_noun_var,
            self.subj_is_pl_var,
            self.subj_det_var,
            self.subj_adj_var,
            self.verb_type_var,
            self.verb_var,
            self.tense_var,
            self.mood_var,
            self.voice_var,
            self.obj_type_var,
            self.obj_pron_var,
            self.obj_has_adj_var,
            self.obj_noun_var,
            self.obj_is_pl_var,
            self.obj_det_var,
            self.obj_adj_var,
        ]
        for var in watched_vars:
            var.trace_add("write", lambda *_: self._auto_generate())

    def _auto_generate(self):
        if not self._is_updating:
            self._on_generate_sentence()

    def _on_mood_changed(self):
        mood_name = self.mood_var.get()
        mood = next((m for name, m in MOOD_OPTIONS if name == mood_name), Mood.INDICATIVE)
        if mood == Mood.IMPERATIVE:
            self.lbl_subj_status.config(
                text="ℹ️ Tryb rozkazujący ma domyślny podmiot (you) — ustawienia podmiotu nie są używane."
            )
            self._disable_entire_subject_section()
        else:
            self.lbl_subj_status.config(text="")
            self.r_subj1.configure(state="normal")
            self.r_subj2.configure(state="normal")
            self._on_subj_type_changed()

    def _disable_entire_subject_section(self):
        self.r_subj1.configure(state="disabled")
        self.r_subj2.configure(state="disabled")
        self.lbl_subj_pron.configure(state="disabled")
        self.cb_subj_pron.configure(state="disabled")
        self.r_subj_np1.configure(state="disabled")
        self.r_subj_np2.configure(state="disabled")
        self.lbl_subj_noun.configure(state="disabled")
        self.cb_subj_noun.configure(state="disabled")
        self.lbl_subj_num.configure(state="disabled")
        self.rb_subj_sg.configure(state="disabled")
        self.rb_subj_pl.configure(state="disabled")
        self.lbl_subj_det.configure(state="disabled")
        self.cb_subj_det.configure(state="disabled")
        self.lbl_subj_adj.configure(state="disabled")
        self.cb_subj_adj.configure(state="disabled")

    def _on_subj_type_changed(self):
        mood_name = self.mood_var.get()
        mood = next((m for name, m in MOOD_OPTIONS if name == mood_name), Mood.INDICATIVE)
        if mood == Mood.IMPERATIVE:
            self._disable_entire_subject_section()
            return

        is_pron = (self.subj_type_var.get() == "pronoun")

        if is_pron:
            # Aktywny zaimek: BIAŁY, włączony
            self.lbl_subj_pron.configure(state="normal")
            self.cb_subj_pron.configure(state="readonly")

            # Nieaktywna fraza rzeczownikowa: SZARA, wyłączona
            self.r_subj_np1.configure(state="disabled")
            self.r_subj_np2.configure(state="disabled")
            self.lbl_subj_noun.configure(state="disabled")
            self.cb_subj_noun.configure(state="disabled")
            self.lbl_subj_num.configure(state="disabled")
            self.rb_subj_sg.configure(state="disabled")
            self.rb_subj_pl.configure(state="disabled")
            self.lbl_subj_det.configure(state="disabled")
            self.cb_subj_det.configure(state="disabled")
            self.lbl_subj_adj.configure(state="disabled")
            self.cb_subj_adj.configure(state="disabled")
        else:
            # Nieaktywny zaimek: SZARY, wyłączony
            self.lbl_subj_pron.configure(state="disabled")
            self.cb_subj_pron.configure(state="disabled")

            # Aktywna fraza rzeczownikowa: BIAŁA, włączona
            self.r_subj_np1.configure(state="normal")
            self.r_subj_np2.configure(state="normal")
            self.lbl_subj_noun.configure(state="normal")
            self.cb_subj_noun.configure(state="readonly")
            self.lbl_subj_num.configure(state="normal")
            self.rb_subj_sg.configure(state="normal")
            self._on_subj_noun_selected()
            self.lbl_subj_det.configure(state="normal")
            self.cb_subj_det.configure(state="readonly")
            self._on_subj_adj_toggle()

    def _on_subj_adj_toggle(self):
        if self.subj_type_var.get() == "noun_phrase":
            has_adj = (self.subj_has_adj_var.get() == "noun_adj")
            if has_adj:
                self.lbl_subj_adj.configure(state="normal")
                self.cb_subj_adj.configure(state="readonly")
            else:
                self.lbl_subj_adj.configure(state="disabled")
                self.cb_subj_adj.configure(state="disabled")

    def _on_subj_noun_selected(self):
        if self.subj_type_var.get() == "noun_phrase":
            noun_name = self.subj_noun_var.get()
            noun = next((n for n in SORTED_NOUNS if n.singular == noun_name), None)
            if noun and not noun.countable:
                self.subj_is_pl_var.set(False)
                self.rb_subj_pl.configure(state="disabled")
            else:
                self.rb_subj_pl.configure(state="normal")

    def _on_obj_type_changed(self):
        vt = VerbType(self.verb_type_var.get())
        if vt != VerbType.TRANSITIVE:
            return

        is_pron = (self.obj_type_var.get() == "pronoun")

        if is_pron:
            # Aktywny zaimek: BIAŁY, włączony
            self.lbl_obj_pron.configure(state="normal")
            self.cb_obj_pron.configure(state="readonly")

            # Nieaktywna fraza rzeczownikowa: SZARA, wyłączona
            self.r_obj_np1.configure(state="disabled")
            self.r_obj_np2.configure(state="disabled")
            self.lbl_obj_noun.configure(state="disabled")
            self.cb_obj_noun.configure(state="disabled")
            self.lbl_obj_num.configure(state="disabled")
            self.rb_obj_sg.configure(state="disabled")
            self.rb_obj_pl.configure(state="disabled")
            self.lbl_obj_det.configure(state="disabled")
            self.cb_obj_det.configure(state="disabled")
            self.lbl_obj_adj.configure(state="disabled")
            self.cb_obj_adj.configure(state="disabled")
        else:
            # Nieaktywny zaimek: SZARY, wyłączony
            self.lbl_obj_pron.configure(state="disabled")
            self.cb_obj_pron.configure(state="disabled")

            # Aktywna fraza rzeczownikowa: BIAŁA, włączona
            self.r_obj_np1.configure(state="normal")
            self.r_obj_np2.configure(state="normal")
            self.lbl_obj_noun.configure(state="normal")
            self.cb_obj_noun.configure(state="readonly")
            self.lbl_obj_num.configure(state="normal")
            self.rb_obj_sg.configure(state="normal")
            self._on_obj_noun_selected()
            self.lbl_obj_det.configure(state="normal")
            self.cb_obj_det.configure(state="readonly")
            self._on_obj_adj_toggle()

    def _on_obj_adj_toggle(self):
        if self.verb_type_var.get() == VerbType.TRANSITIVE.value and self.obj_type_var.get() == "noun_phrase":
            has_adj = (self.obj_has_adj_var.get() == "noun_adj")
            if has_adj:
                self.lbl_obj_adj.configure(state="normal")
                self.cb_obj_adj.configure(state="readonly")
            else:
                self.lbl_obj_adj.configure(state="disabled")
                self.cb_obj_adj.configure(state="disabled")

    def _on_obj_noun_selected(self):
        if self.verb_type_var.get() == VerbType.TRANSITIVE.value and self.obj_type_var.get() == "noun_phrase":
            noun_name = self.obj_noun_var.get()
            noun = next((n for n in SORTED_NOUNS if n.singular == noun_name), None)
            if noun and not noun.countable:
                self.obj_is_pl_var.set(False)
                self.rb_obj_pl.configure(state="disabled")
            else:
                self.rb_obj_pl.configure(state="normal")

    def _on_verb_type_changed(self):
        vt_val = self.verb_type_var.get()
        vt = VerbType(vt_val)

        # Filtrowanie czasowników wg typu
        matching_verbs = sorted([v.base for v in VERBS if v.verb_type == vt])
        self.cb_verb.configure(values=matching_verbs)
        if matching_verbs:
            if self.verb_var.get() not in matching_verbs:
                self.verb_var.set(matching_verbs[0])

        # Aktualizacja sekcji dopełnienia bliższego
        if vt == VerbType.INTRANSITIVE:
            self.lbl_obj_status.config(
                text="ℹ️ Czasownik nieprzechodni (SV) — nie przyjmuje dopełnienia bliższego."
            )
            self._disable_entire_object_section()
            self.lbl_voice.configure(state="disabled")
            self.cb_voice.configure(values=[VOICE_OPTIONS[0][0]], state="disabled")
            self.voice_var.set(VOICE_OPTIONS[0][0])
        elif vt == VerbType.REFLEXIVE:
            self.lbl_obj_status.config(
                text="ℹ️ Czasownik zwrotny — dopełnieniem jest automatycznie zaimek zwrotny podmiotu."
            )
            self._disable_entire_object_section()
            self.lbl_voice.configure(state="disabled")
            self.cb_voice.configure(values=[VOICE_OPTIONS[0][0]], state="disabled")
            self.voice_var.set(VOICE_OPTIONS[0][0])
        else:
            self.lbl_obj_status.config(
                text="ℹ️ Czasownik przechodni (SVO) — wybierz dopełnienie bliższe:"
            )
            self.r_obj1.configure(state="normal")
            self.r_obj2.configure(state="normal")
            self.lbl_voice.configure(state="normal")
            self.cb_voice.configure(values=[name for name, _ in VOICE_OPTIONS], state="readonly")
            self._on_obj_type_changed()

    def _disable_entire_object_section(self):
        self.r_obj1.configure(state="disabled")
        self.r_obj2.configure(state="disabled")
        self.lbl_obj_pron.configure(state="disabled")
        self.cb_obj_pron.configure(state="disabled")
        self.r_obj_np1.configure(state="disabled")
        self.r_obj_np2.configure(state="disabled")
        self.lbl_obj_noun.configure(state="disabled")
        self.cb_obj_noun.configure(state="disabled")
        self.lbl_obj_num.configure(state="disabled")
        self.rb_obj_sg.configure(state="disabled")
        self.rb_obj_pl.configure(state="disabled")
        self.lbl_obj_det.configure(state="disabled")
        self.cb_obj_det.configure(state="disabled")
        self.lbl_obj_adj.configure(state="disabled")
        self.cb_obj_adj.configure(state="disabled")

    # -----------------------------------------------------------------
    # GENEROWANIE ZDANIA Z FORMULARZA
    # -----------------------------------------------------------------
    def _build_subject(self) -> NounPhrase:
        if self.subj_type_var.get() == "pronoun":
            pron_name = self.subj_pron_var.get()
            pron = next((p for name, p in ENGLISH_PRONOUNS_SUBJ if name == pron_name), PRONOUNS[0])
            return NounPhrase(is_pronoun=True, pronoun=pron)
        else:
            noun_name = self.subj_noun_var.get()
            noun = next((n for n in SORTED_NOUNS if n.singular == noun_name), SORTED_NOUNS[0])
            is_pl = self.subj_is_pl_var.get()

            det_name = self.subj_det_var.get()
            det = next((d for name, d in DETERMINER_OPTIONS if name == det_name), None)
            if det is None:
                dets = [d for d in DETERMINERS if (not is_pl or d.word_pl != "") and (noun.countable or d.allows_uncountable)]
                det = dets[0] if dets else DETERMINERS[0]

            adj = None
            if self.subj_has_adj_var.get() == "noun_adj":
                adj_name = self.subj_adj_var.get()
                adj = next((a for a in SORTED_ADJECTIVES if a.word == adj_name), None)

            return NounPhrase(is_pronoun=False, determiner=det, adjective=adj, noun=noun, is_plural=is_pl and noun.countable)

    def _build_object(self) -> Optional[NounPhrase]:
        vt = VerbType(self.verb_type_var.get())
        if vt != VerbType.TRANSITIVE:
            return None

        if self.obj_type_var.get() == "pronoun":
            pron_name = self.obj_pron_var.get()
            pron = next((p for name, p in ENGLISH_PRONOUNS_OBJ if name == pron_name), PRONOUNS[1])
            return NounPhrase(is_pronoun=True, pronoun=pron)
        else:
            noun_name = self.obj_noun_var.get()
            noun = next((n for n in SORTED_NOUNS if n.singular == noun_name), SORTED_NOUNS[1])
            is_pl = self.obj_is_pl_var.get()

            det_name = self.obj_det_var.get()
            det = next((d for name, d in DETERMINER_OPTIONS if name == det_name), None)
            if det is None:
                dets = [d for d in DETERMINERS if (not is_pl or d.word_pl != "") and (noun.countable or d.allows_uncountable)]
                det = dets[0] if dets else DETERMINERS[0]

            adj = None
            if self.obj_has_adj_var.get() == "noun_adj":
                adj_name = self.obj_adj_var.get()
                adj = next((a for a in SORTED_ADJECTIVES if a.word == adj_name), None)

            return NounPhrase(is_pronoun=False, determiner=det, adjective=adj, noun=noun, is_plural=is_pl and noun.countable)

    def _on_generate_sentence(self):
        try:
            subj = self._build_subject()
            verb_name = self.verb_var.get()
            verb = next((v for v in VERBS if v.base == verb_name), VERBS[0])

            tense_name = self.tense_var.get()
            tense = next((t for name, t in TENSE_OPTIONS if name == tense_name), Tense.PRS_S)

            mood_name = self.mood_var.get()
            mood = next((m for name, m in MOOD_OPTIONS if name == mood_name), Mood.INDICATIVE)

            voice_name = self.voice_var.get()
            voice = next((v for name, v in VOICE_OPTIONS if name == voice_name), Voice.ACTIVE)

            obj = self._build_object()

            sent = self.generator.generate_detailed(
                subject=subj,
                verb=verb,
                tense=tense,
                mood=mood,
                voice=voice,
                direct_object=obj,
            )
            self._display_sentence(sent)
        except Exception as e:
            messagebox.showerror("Błąd generowania", f"Wystąpił nieoczekiwany błąd: {e}")

    def _display_sentence(self, sent: GeneratedSentence):
        self.last_generated = sent
        self.lbl_sentence.config(text=sent.text)

        # Aktualizacja drzewa składniowego
        self.txt_syntax_tree.delete("1.0", tk.END)
        self.txt_syntax_tree.insert(tk.END, sent.syntax_tree)

        # Aktualizacja tabeli ról
        for row in self.tree_details.get_children():
            self.tree_details.delete(row)

        details = [
            ("Podmiot (Subject)", sent.subject_str),
            ("Orzeczenie (Predicate)", sent.predicate_str),
        ]
        if sent.object_str:
            role = "Zaimek zwrotny" if sent.verb.verb_type == VerbType.REFLEXIVE else "Dopełnienie bliższe (Object)"
            details.append((role, sent.object_str))
        if sent.agent_str:
            details.append(("Wykonawca czynności (Agent by-phrase)", sent.agent_str))

        details.extend([
            ("Czas gramatyczny (Tense)", sent.tense.value),
            ("Tryb zdania (Mood)", sent.mood.value),
            ("Strona (Voice)", sent.voice.value),
            ("Kategoria czasownika", sent.verb.verb_type.value),
        ])

        for k, v in details:
            self.tree_details.insert("", tk.END, values=(k, v))

        # Wyczyść tabelę matrycy (zostanie wygenerowana po przejściu na zakładkę lub kliknięciu)
        for row in self.tree_matrix.get_children():
            self.tree_matrix.delete(row)

    def _on_show_all_tenses(self):
        if not self.last_generated:
            self._on_generate_sentence()

        subj = self._build_subject()
        verb_name = self.verb_var.get()
        verb = next((v for v in VERBS if v.base == verb_name), VERBS[0])
        mood_name = self.mood_var.get()
        mood = next((m for name, m in MOOD_OPTIONS if name == mood_name), Mood.INDICATIVE)
        voice_name = self.voice_var.get()
        voice = next((v for name, v in VOICE_OPTIONS if name == voice_name), Voice.ACTIVE)
        obj = self._build_object()

        sentences = self.generator.generate_all_tenses(
            subject=subj,
            verb=verb,
            mood=mood,
            voice=voice,
            direct_object=obj,
        )

        for row in self.tree_matrix.get_children():
            self.tree_matrix.delete(row)

        for s in sentences:
            self.tree_matrix.insert("", tk.END, values=(s.tense.value, s.text))

        self.lbl_matrix_desc.config(
            text=f"Odmiana zdania w 12 czasach ({mood.value}, strona {voice.value.lower()}):"
        )
        self.notebook.select(1)

    def _on_randomize_settings(self):
        import random

        self._is_updating = True
        try:
            # Losuj podmiot
            if random.random() < 0.35:
                self.subj_type_var.set("pronoun")
                self.subj_pron_var.set(random.choice(ENGLISH_PRONOUNS_SUBJ)[0])
            else:
                self.subj_type_var.set("noun_phrase")
                self.subj_has_adj_var.set("noun_adj" if random.random() < 0.5 else "noun_only")
                self.subj_noun_var.set(random.choice(SORTED_NOUNS).singular)
                self.subj_adj_var.set(random.choice(SORTED_ADJECTIVES).word)
                self.subj_det_var.set(random.choice(DETERMINER_OPTIONS)[0])
                self.subj_is_pl_var.set(random.choice([True, False]))

            # Losuj orzeczenie
            vt = random.choice(list(VerbType))
            self.verb_type_var.set(vt.value)
            self._on_verb_type_changed()
            matching = [v.base for v in VERBS if v.verb_type == vt]
            if matching:
                self.verb_var.set(random.choice(matching))

            # Losuj czas i tryb
            self.tense_var.set(random.choice(TENSE_OPTIONS)[0])
            self.mood_var.set(random.choice(MOOD_OPTIONS)[0])
            if vt == VerbType.TRANSITIVE and random.random() < 0.3:
                self.voice_var.set(VOICE_OPTIONS[1][0])
            else:
                self.voice_var.set(VOICE_OPTIONS[0][0])

            # Losuj dopełnienie
            if vt == VerbType.TRANSITIVE:
                if random.random() < 0.35:
                    self.obj_type_var.set("pronoun")
                    self.obj_pron_var.set(random.choice(ENGLISH_PRONOUNS_OBJ)[0])
                else:
                    self.obj_type_var.set("noun_phrase")
                    self.obj_has_adj_var.set("noun_adj" if random.random() < 0.5 else "noun_only")
                    self.obj_noun_var.set(random.choice(SORTED_NOUNS).singular)
                    self.obj_adj_var.set(random.choice(SORTED_ADJECTIVES).word)
                    self.obj_det_var.set(random.choice(DETERMINER_OPTIONS)[0])
                    self.obj_is_pl_var.set(random.choice([True, False]))
                self._on_obj_type_changed()

            self._on_subj_type_changed()
            self._on_mood_changed()
        finally:
            self._is_updating = False

        self._on_generate_sentence()

    def _on_copy_sentence(self):
        if self.last_generated:
            self.clipboard_clear()
            self.clipboard_append(self.last_generated.text)
            messagebox.showinfo("Skopiowano", f"Zdanie skopiowane do schowka:\n\n{self.last_generated.text}")


def main():
    app = SyntacticGUI()
    app.mainloop()


if __name__ == "__main__":
    main()
