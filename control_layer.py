import time
from crawler import download_book
from processor import extract_metadata, save_to_datamart
from indexer import create_json_index
from indexer_folders import create_folder_index
from pathlib import Path


def run_pipeline(book_ids):
    for b_id in book_ids:
        print(f"\n--- Procesando Libro ID: {b_id} ---")

        # 1. Descarga (Crawler)
        if download_book(b_id):
            # Buscamos las rutas de los archivos recién creados
            header_file = list(Path("datalake").rglob(f"{b_id}.header.txt"))[0]

            # 2. Metadatos (Processor)
            with open(header_file, "r", encoding="utf-8") as f:
                meta = extract_metadata(f.read())
                save_to_datamart(b_id, meta)
                print(f"[CONTROL] Metadatos guardados.")

            # 3. Indexación (Estrategia 1: JSON)
            t0 = time.time()
            create_json_index(b_id)
            t1 = time.time()
            print(f"[CONTROL] Índice JSON actualizado en {t1 - t0:.4f}s.")

            # 4. Indexación (Estrategia 3: Carpetas)
            t0 = time.time()
            create_folder_index(b_id)
            t1 = time.time()
            print(f"[CONTROL] Índice de carpetas actualizado en {t1 - t0:.4f}s.")
        else:
            print(f"[CONTROL] Error al procesar el libro {b_id}")


if __name__ == "__main__":
    # Lista de algunos libros famosos de Project Gutenberg
    # 1342: Pride and Prejudice, 11: Alice in Wonderland, 1513: Romeo and Juliet
    libros_a_descargar = [1342, 11, 1513, 2701, 84]
    run_pipeline(libros_a_descargar)