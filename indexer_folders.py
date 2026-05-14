import re
from pathlib import Path


def clean_text(text):
    text = text.lower()
    return re.findall(r'\b\w+\b', text)


def create_folder_index(book_id):
    # 1. Buscar el archivo .body.txt
    body_file = list(Path("datalake").rglob(f"{book_id}.body.txt"))[0]

    with open(body_file, "r", encoding="utf-8") as f:
        words = set(clean_text(f.read()))

    # 2. Definir ruta base del Datamart de carpetas
    base_path = Path("datamarts/inverted_index_folders")

    # 3. Guardar cada palabra en su archivo correspondiente
    for word in words:
        if not word: continue

        # Primera letra para la subcarpeta (ej: 'a' para 'adventure')
        first_letter = word[0] if word[0].isalpha() else "_"
        word_dir = base_path / first_letter.upper()
        word_dir.mkdir(parents=True, exist_ok=True)

        word_file = word_dir / f"{word}.txt"

        # Leemos si ya existe el archivo para no duplicar el ID del libro
        existing_ids = []
        if word_file.exists():
            with open(word_file, "r") as f:
                existing_ids = f.read().splitlines()

        # Si el libro no está en el archivo, lo añadimos [cite: 166, 167]
        if str(book_id) not in existing_ids:
            with open(word_file, "a") as f:
                f.write(f"{book_id}\n")

    return len(words)


if __name__ == "__main__":
    num = create_folder_index("1342")
    print(f"¡Estrategia de carpetas completada! {num} palabras procesadas.")
    print("Revisa la carpeta: datamarts/inverted_index_folders")