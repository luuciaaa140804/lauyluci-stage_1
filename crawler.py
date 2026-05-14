import requests
from pathlib import Path
from datetime import datetime

# Marcadores exactos del proyecto para delimitar el contenido
START_MARKER = "*** START OF THE PROJECT GUTENBERG EBOOK"
END_MARKER = "*** END OF THE PROJECT GUTENBERG EBOOK"


def download_book(book_id: int):
    # 1. Obtener fecha y hora actual para cumplir con la estructura del Datalake
    now = datetime.now()
    date_folder = now.strftime("%Y%m%d")  # Ejemplo: 20260423
    hour_folder = now.strftime("%H")  # Ejemplo: 18

    # 2. Crear la ruta: datalake/YYYYMMDD/HH/
    # Esta jerarquía garantiza trazabilidad y escalabilidad [cite: 66, 68]
    output_path = Path("datalake") / date_folder / hour_folder
    output_path.mkdir(parents=True, exist_ok=True)

    # 3. URL del libro en Project Gutenberg [cite: 24, 40]
    url = f"https://www.gutenberg.org/cache/epub/{book_id}/pg{book_id}.txt"
    print(f"Descargando libro {book_id} desde {url}...")

    try:
        response = requests.get(url)
        response.raise_for_status()  # Verifica si la descarga fue exitosa [cite: 43]
        text = response.text
    except Exception as e:
        print(f"Error en la descarga: {e}")
        return False

    # 4. Separar Header y Body usando los marcadores [cite: 50, 51]
    if START_MARKER not in text or END_MARKER not in text:
        print("Error: No se encontraron los marcadores de inicio/fin.")
        return False

    # Separamos el encabezado del resto
    header, body_and_footer = text.split(START_MARKER, 1)
    # Separamos el cuerpo del pie de página
    body, footer = body_and_footer.split(END_MARKER, 1)

    # 5. Guardar los archivos en el Datalake [cite: 74]
    # Nomenclatura: <ID>.body.txt y <ID>.header.txt
    body_path = output_path / f"{book_id}.body.txt"
    header_path = output_path / f"{book_id}.header.txt"

    with open(body_path, "w", encoding="utf-8") as f:
        f.write(body.strip())

    with open(header_path, "w", encoding="utf-8") as f:
        f.write(header.strip())

    return True


# Bloque de ejecución principal
if __name__ == "__main__":
    # Probamos con el libro 1342 (Pride and Prejudice) [cite: 23, 59]
    if download_book(1342):
        print("¡Proceso completado! Revisa la carpeta 'datalake'.")
    else:
        print("El proceso falló.")