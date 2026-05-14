import sqlite3
import re
from pathlib import Path


def extract_metadata(header_content):
    # Buscamos líneas que empiecen por Title, Author, etc.
    title = re.search(r"Title:\s*(.*)", header_content)
    author = re.search(r"Author:\s*(.*)", header_content)
    language = re.search(r"Language:\s*(.*)", header_content)

    return {
        "title": title.group(1).strip() if title else "Unknown",
        "author": author.group(1).strip() if author else "Unknown",
        "language": language.group(1).strip() if language else "Unknown"
    }


def save_to_datamart(book_id, metadata):
    # Conectamos a la base de datos (se creará el archivo metadata.db)
    conn = sqlite3.connect("metadata.db")
    cursor = conn.cursor()

    # Creamos la tabla según el esquema del proyecto [cite: 95, 96]
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS books (
            book_id INTEGER PRIMARY KEY,
            title TEXT,
            author TEXT,
            language TEXT
        )
    ''')

    # Insertamos los datos extraídos
    cursor.execute('''
        INSERT OR REPLACE INTO books (book_id, title, author, language)
        VALUES (?, ?, ?, ?)
    ''', (book_id, metadata['title'], metadata['author'], metadata['language']))

    conn.commit()
    conn.close()


# --- Ejemplo de ejecución ---
if __name__ == "__main__":
    # IMPORTANTE: Cambia esta ruta por la que se creó en tu ordenador
    # Ejemplo: Path("datalake/20260423/18/1342.header.txt")
    header_file = list(Path("datalake").rglob("*.header.txt"))[0]

    with open(header_file, "r", encoding="utf-8") as f:
        content = f.read()
        data = extract_metadata(content)
        book_id = header_file.name.split('.')[0]

        save_to_datamart(book_id, data)
        print(f"Datos guardados en el Datamart: {data}")