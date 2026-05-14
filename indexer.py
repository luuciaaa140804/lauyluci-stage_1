import json
import re
from pathlib import Path


def clean_text(text):
    # Pasamos a minúsculas y quitamos todo lo que no sean letras o espacios
    text = text.lower()
    words = re.findall(r'\b\w+\b', text)
    return words


def create_json_index(book_id):
    # 1. Buscar el archivo .body.txt en el datalake
    body_file = list(Path("datalake").rglob(f"{book_id}.body.txt"))[0]

    with open(body_file, "r", encoding="utf-8") as f:
        words = clean_text(f.read())

    # 2. Cargar índice existente o crear uno nuevo
    index_path = Path("datamarts/inverted_index.json")
    index_path.parent.mkdir(exist_ok=True)

    if index_path.exists():
        with open(index_path, "r", encoding="utf-8") as f:
            index = json.load(f)
    else:
        index = {}

    # 3. Actualizar el índice: palabra -> lista de IDs de libros
    # Usamos un set para no repetir el mismo libro en una palabra
    unique_words = set(words)
    for word in unique_words:
        if word not in index:
            index[word] = []
        if int(book_id) not in index[word]:
            index[word].append(int(book_id))

    # 4. Guardar el archivo (Estrategia: Single Monolithic File)
    with open(index_path, "w", encoding="utf-8") as f:
        json.dump(index, f, indent=4)

    return len(unique_words)


if __name__ == "__main__":
    # Probamos con el libro 1342
    num_words = create_json_index("1342")
    print(f"¡Índice creado! Se han procesado {num_words} palabras únicas.")
    print(f"Archivo guardado en: datamarts/inverted_index.json")