import os
import sys
from pathlib import Path

# Add 'src' to sys.path if not present
src_dir = str(Path(__file__).resolve().parents[1])
if src_dir not in sys.path:
    sys.path.insert(0, src_dir)

try:
    from syntactic_analysis.lexicon import NOUNS, VERBS, ADJECTIVES, PRONOUNS, DETERMINERS, VerbType
    from syntactic_analysis.generator import SentenceGenerator
except ImportError:
    from lexicon import NOUNS, VERBS, ADJECTIVES, PRONOUNS, DETERMINERS, VerbType
    from generator import SentenceGenerator


def main():
    g = SentenceGenerator()

    lines = [
        "ANALIZA SYNTAKTYCZNA JĘZYKA NATURALNEGO (GENERATOR SVO)\n",
        "WYMOGI LEKSYKALNE PROJEKTU",
        f"- rzeczowniki: {len(NOUNS)}",
        f"- czasowniki: {len(VERBS)} - przechodnie SVO ({sum(1 for v in VERBS if v.verb_type == VerbType.TRANSITIVE)}), nieprzechodnie SV ({sum(1 for v in VERBS if v.verb_type == VerbType.INTRANSITIVE)}), zwrotne ({sum(1 for v in VERBS if v.verb_type == VerbType.REFLEXIVE)})",
        f"- przymiotniki: {len(ADJECTIVES)}",
        f"- zaimki: {len(PRONOUNS)}",
        f"- określniki: {len(DETERMINERS)}\n",
        "PRÓBKA WYGENEROWANYCH ZDAŃ",
    ]

    for i in range(50):
        lines.append(f"{i+1}. {g.generate()}")

    project_root = Path(__file__).resolve().parents[2]
    output_path = project_root / "results" / "syntactic_results" / "syntactic_analysis.txt"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Wygenerowano raport syntaktyczny: {output_path}")


if __name__ == "__main__":
    main()
