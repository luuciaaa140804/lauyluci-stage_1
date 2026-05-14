import json
import sqlite3
from pathlib import Path


def search_word(word):
    word = word.lower().strip()

    # 1. Buscar en el índice (usaremos la estrategia JSON por ser más rápida para pruebas)
    index_path = Path("datamarts/inverted_index.json")
    if not index_path.exists():
        print("El índice no existe. Ejecuta primero indexer.py")
        return

    with open(index_path, "r", encoding="utf-8") as f:
        index = json.load(f)

    book_ids = index.get(word, [])

    if not book_ids:
        print(f"No se encontraron libros con la palabra: '{word}'")
        return

    # 2. Consultar los metadatos en SQLite para saber qué libros son
    conn = sqlite3.connect("metadata.db")
    cursor = conn.cursor()

    print(f"\nResultados para '{word}' ({len(book_ids)} libros encontrados):")
    print("-" * 50)

    for b_id in book_ids:
        cursor.execute("SELECT title, author FROM books WHERE book_id = ?", (b_id,))
        result = cursor.fetchone()
        if result:
            print(f"ID: {b_id} | Título: {result[0]} | Autor: {result[1]}")

    conn.close()


if __name__ == "__main__":
    while True:
        query = input("\nIntroduce una palabra para buscar (o 'salir'): ")
        if query.lower() == 'salir':
            break
        search_word(query)