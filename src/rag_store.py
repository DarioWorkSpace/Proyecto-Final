# src/rag_store.py
import hashlib
import math
import os
from pathlib import Path
from typing import Any

import chromadb
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.config import Configuracion


class RagError(Exception):
    """Error controlado en carga, fragmentación, embeddings o consulta RAG."""


class EmbeddingsSimulados:
    """Embeddings locales deterministas para pruebas sin consumir cuota de API."""

    def __init__(self, dimension: int = 128) -> None:
        self.dimension = dimension

    def _vectorizar(self, texto: str) -> list[float]:
        vec = [0.0] * self.dimension
        tokens = [t.strip(".,:;!?()[]{}\"'").lower() for t in texto.split() if t.strip()]
        for token in tokens:
            digest = hashlib.sha256(token.encode("utf-8")).digest()
            idx = int.from_bytes(digest[:2], "big") % self.dimension
            signo = 1.0 if digest[2] % 2 == 0 else -1.0
            vec[idx] += signo
        norma = math.sqrt(sum(x * x for x in vec))
        if norma > 0:
            vec = [x / norma for x in vec]
        else:
            vec[0] = 1.0
        return vec

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._vectorizar(t) for t in texts]

    def embed_query(self, text: str) -> list[float]:
        return self._vectorizar(text)


def obtener_embeddings(config: Configuracion) -> Any:
    """Crea el proveedor de embeddings encapsulando errores de inicialización."""
    try:
        if config.modo_modelo == "simulado":
            return EmbeddingsSimulados()
        from langchain_google_genai import GoogleGenerativeAIEmbeddings

        return GoogleGenerativeAIEmbeddings(
            model=config.modelo_embeddings,
            google_api_key=config.gemini_api_key,
        )
    except Exception as exc:
        raise RagError(f"No se pudo inicializar el modelo de embeddings: {exc}") from exc


def cargar_documentos_corpus(corpus_dir: str) -> list[Document]:
    """Lee archivos .md y .txt del corpus con validación de ruta."""
    ruta = Path(corpus_dir)
    if not ruta.exists() or not ruta.is_dir():
        raise RagError(f"La carpeta del corpus no existe o no es un directorio: '{corpus_dir}'.")

    archivos = sorted(
        [p for p in ruta.rglob("*") if p.is_file() and p.suffix.lower() in {".md", ".txt"}]
    )
    if not archivos:
        raise RagError(f"No se encontraron documentos (.md o .txt) en '{corpus_dir}'.")

    documentos: list[Document] = []
    for archivo in archivos:
        try:
            contenido = archivo.read_text(encoding="utf-8").strip()
        except OSError as exc:
            raise RagError(f"Error al leer el archivo '{archivo}': {exc}") from exc

        if contenido:
            documentos.append(
                Document(
                    page_content=contenido,
                    metadata={"source": archivo.name, "path": str(archivo)},
                )
            )

    if not documentos:
        raise RagError("Todos los archivos del corpus están vacíos.")
    return documentos


def fragmentar_documentos(
    documentos: list[Document],
    chunk_size: int,
    chunk_overlap: int,
) -> list[tuple[str, Document]]:
    """Divide documentos en fragmentos y genera un ID determinista por fragmento."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n## ", "\n# ", "\n\n", "\n", ". ", " ", ""],
    )
    fragmentos_con_id: list[tuple[str, Document]] = []

    for doc in documentos:
        fuente = doc.metadata.get("source", "desconocido")
        partes = splitter.split_text(doc.page_content)
        for indice, parte in enumerate(partes):
            texto_limpio = parte.strip()
            if not texto_limpio:
                continue
            huella = hashlib.sha256(f"{fuente}|{indice}|{texto_limpio}".encode("utf-8")).hexdigest()[:24]
            chunk_id = f"{fuente}::{indice}::{huella}"
            fragmentos_con_id.append(
                (
                    chunk_id,
                    Document(
                        page_content=texto_limpio,
                        metadata={
                            "source": fuente,
                            "chunk_index": indice,
                            "chunk_id": chunk_id,
                        },
                    ),
                )
            )
    return fragmentos_con_id


def _obtener_coleccion(config: Configuracion) -> Any:
    os.makedirs(config.persist_dir, exist_ok=True)
    cliente = chromadb.PersistentClient(path=config.persist_dir)
    nombre_coleccion = f"corpus_{config.modo_modelo}_{config.chunk_size}_{config.chunk_overlap}"
    return cliente.get_or_create_collection(name=nombre_coleccion)


def indexar_corpus_idempotente(config: Configuracion) -> dict[str, int]:
    """Indexa solo fragmentos nuevos; si ya existen en la colección, no los duplica."""
    try:
        documentos = cargar_documentos_corpus(config.corpus_dir)
        fragmentos = fragmentar_documentos(documentos, config.chunk_size, config.chunk_overlap)
        embeddings_provider = obtener_embeddings(config)
        coleccion = _obtener_coleccion(config)

        todos_ids = [chunk_id for chunk_id, _ in fragmentos]
        existentes_set: set[str] = set()

        if todos_ids:
            existente_resp = coleccion.get(ids=todos_ids, include=[])
            existentes_set = set(existente_resp.get("ids", []))

        nuevos = [(cid, doc) for cid, doc in fragmentos if cid not in existentes_set]

        if nuevos:
            nuevos_ids = [cid for cid, _ in nuevos]
            nuevos_textos = [doc.page_content for _, doc in nuevos]
            nuevos_metadatas = [doc.metadata for _, doc in nuevos]
            vectores = embeddings_provider.embed_documents(nuevos_textos)

            coleccion.add(
                ids=nuevos_ids,
                documents=nuevos_textos,
                metadatas=nuevos_metadatas,
                embeddings=vectores,
            )

        return {
            "total_documentos": len(documentos),
            "total_fragmentos": len(fragmentos),
            "agregados": len(nuevos),
            "omitidos_por_idempotencia": len(existentes_set),
            "total_en_coleccion": coleccion.count(),
        }
    except RagError:
        raise
    except Exception as exc:
        raise RagError(f"Fallo durante la indexación idempotente: {exc}") from exc


def consultar_contexto(pregunta: str, config: Configuracion) -> list[dict[str, Any]]:
    """Recupera los fragmentos más relevantes para una pregunta dada."""
    if not pregunta or not pregunta.strip():
        raise RagError("La pregunta para recuperar contexto no puede estar vacía.")

    try:
        embeddings_provider = obtener_embeddings(config)
        coleccion = _obtener_coleccion(config)

        if coleccion.count() == 0:
            indexar_corpus_idempotente(config)

        vector_consulta = embeddings_provider.embed_query(pregunta.strip())
        resultados = coleccion.query(
            query_embeddings=[vector_consulta],
            n_results=config.top_k,
            include=["documents", "metadatas", "distances"],
        )

        docs = (resultados.get("documents") or [[]])[0]
        metas = (resultados.get("metadatas") or [[]])[0]
        dists = (resultados.get("distances") or [[]])[0]

        recuperados: list[dict[str, Any]] = []
        for texto, meta, dist in zip(docs, metas, dists):
            recuperados.append(
                {
                    "contenido": texto,
                    "fuente": (meta or {}).get("source", "desconocido"),
                    "chunk_index": (meta or {}).get("chunk_index", -1),
                    "distancia": round(float(dist), 4) if dist is not None else None,
                }
            )
        return recuperados
    except RagError:
        raise
    except Exception as exc:
        raise RagError(f"Error al consultar contexto en RAG: {exc}") from exc