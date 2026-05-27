from pypdf import PdfReader
import re
from collections import Counter

PDF_PATH = "pensiones.pdf"
CHUNK_SIZE = 1200
OVERLAP = 200


def limpiar_texto(texto):
    texto = texto.replace("\n", " ")
    texto = re.sub(r"\s+", " ", texto)
    return texto.strip()


def dividir_texto(texto, chunk_size=1200, overlap=200):
    chunks = []
    inicio = 0
    while inicio < len(texto):
        fin = inicio + chunk_size
        chunk = texto[inicio:fin]
        chunks.append(chunk)
        inicio += chunk_size - overlap
    return chunks


def tokenizar(texto):
    texto = texto.lower()
    palabras = re.findall(r"\b[\wáéíóúñ]+\b", texto)
    return palabras


def puntuar_chunk(pregunta, chunk):
    palabras_pregunta = tokenizar(pregunta)
    palabras_chunk = tokenizar(chunk)

    if not palabras_pregunta or not palabras_chunk:
        return 0

    freq_pregunta = Counter(palabras_pregunta)
    freq_chunk = Counter(palabras_chunk)

    score = 0
    for palabra, cantidad in freq_pregunta.items():
        score += cantidad * freq_chunk.get(palabra, 0)

    return score


def cargar_pdf(pdf_path):
    reader = PdfReader(pdf_path)
    documentos = []

    for i, pagina in enumerate(reader.pages):
        texto = pagina.extract_text()
        if texto:
            texto = limpiar_texto(texto)
            chunks = dividir_texto(texto, CHUNK_SIZE, OVERLAP)
            for chunk in chunks:
                documentos.append({
                    "pagina": i + 1,
                    "contenido": chunk
                })

    return documentos


def buscar_fragmentos(pregunta, documentos, top_k=3):
    resultados = []

    for doc in documentos:
        score = puntuar_chunk(pregunta, doc["contenido"])
        if score > 0:
            resultados.append({
                "pagina": doc["pagina"],
                "contenido": doc["contenido"],
                "score": score
            })

    resultados.sort(key=lambda x: x["score"], reverse=True)
    return resultados[:top_k]


def responder(pregunta, documentos):
    resultados = buscar_fragmentos(pregunta, documentos)

    if not resultados:
        print("\nNo encontré información suficientemente relacionada en el documento.\n")
        return

    print("\nFragmentos más relevantes encontrados:\n")
    for i, r in enumerate(resultados, 1):
        print(f"[Resultado {i}] Página {r['pagina']} | Puntaje: {r['score']}")
        print(r["contenido"][:700])
        print("-" * 100)


def main():
    print("Cargando PDF...")
    documentos = cargar_pdf(PDF_PATH)
    print(f"Se cargaron {len(documentos)} fragmentos desde el PDF.\n")

    while True:
        pregunta = input("Escribe tu pregunta sobre el DL 3500 (o escribe salir): ").strip()

        if pregunta.lower() in ["salir", "exit", "quit"]:
            print("Chatbot finalizado.")
            break

        responder(pregunta, documentos)
        print()


if __name__ == "__main__":
    main()