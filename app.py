import streamlit as st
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
    return re.findall(r"\b[\wáéíóúñ]+\b", texto)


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


@st.cache_data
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


st.set_page_config(page_title="Chatbot Pensiones", page_icon="📘")
st.title("🤖 Chatbot Inteligente sobre Pensiones ")
st.write("Haz preguntas sobre el Decreto Ley 3.500 usando el PDF cargado.")

documentos = cargar_pdf(PDF_PATH)

pregunta = st.text_input("Escribe tu pregunta:")

if pregunta:
    resultados = buscar_fragmentos(pregunta, documentos)

    if resultados:
        mejor = resultados[0]

        st.subheader("Respuesta")
        st.write(mejor["contenido"][:800])

        st.caption(f"Fuente: página {mejor['pagina']}")

        with st.expander("Ver otros fragmentos relacionados"):
            for i, r in enumerate(resultados[1:], start=2):
                st.markdown(f"**Resultado {i} — página {r['pagina']}**")
                st.write(r["contenido"])
                st.write("---")
    else:
        st.warning("No encontré información relacionada en el documento.")