import re
from pathlib import Path


def main():
    project_root = Path(__file__).resolve().parents[2]
    input_file = project_root / "data" / "czech_modern_200k.txt"
    output_file = project_root / "data" / "czech_modern_200k_clean.txt"

    czech_alphabet = set("aábcčdďeéěfghiíjklmnňoópqrřsštťuúůvwxyýzž")

    with open(input_file, "r", encoding="utf-8") as file:
        text = file.read().lower()

    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"[^\w\s]", "", text)

    words = text.split()

    cleaned_words = []
    for word in words:
        if any(char.isdigit() for char in word):
            continue

        if not all(char in czech_alphabet for char in word):
            continue

        cleaned_words.append(word)

    final_text = " ".join(cleaned_words)

    output_file.parent.mkdir(parents=True, exist_ok=True)
    with open(output_file, "w", encoding="utf-8") as file:
        file.write(final_text)
    print(f"Oczyszczono tekst: {output_file}")


if __name__ == "__main__":
    main()
