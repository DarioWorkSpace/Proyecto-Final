# src/config.py
import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


class ConfiguracionError(Exception):
    """Error controlado cuando falta o es inválida una variable de configuración."""


@dataclass(frozen=True)
class Configuracion:
    entorno: str
    modo_modelo: str
    gemini_api_key: str
    modelo_chat: str
    modelo_embeddings: str
    chunk_size: int
    chunk_overlap: int
    top_k: int
    corpus_dir: str = "docs/corpus"
    persist_dir: str = "chroma_db"


def _parse_entero_positivo(nombre: str, valor_defecto: int) -> int:
    raw = os.getenv(nombre, str(valor_defecto)).strip()
    try:
        numero = int(raw)
    except ValueError as exc:
        raise ConfiguracionError(f"La variable {nombre} debe ser un entero válido, recibido: '{raw}'.") from exc
    if numero < 0:
        raise ConfiguracionError(f"La variable {nombre} no puede ser negativa: {numero}.")
    return numero


def cargar_configuracion() -> Configuracion:
    entorno = os.getenv("ENTORNO", "desarrollo").strip().lower()
    modo_modelo = os.getenv("MODELO", "simulado").strip().lower()
    gemini_api_key = os.getenv("GEMINI_API_KEY", "").strip()
    modelo_chat = os.getenv("MODELO_CHAT", "gemini-2.5-flash").strip()
    modelo_embeddings = os.getenv("MODELO_EMBEDDINGS", "gemini-embedding-001").strip()

    chunk_size = _parse_entero_positivo("CHUNK_SIZE", 600)
    chunk_overlap = _parse_entero_positivo("CHUNK_OVERLAP", 80)
    top_k = _parse_entero_positivo("TOP_K", 4)

    if chunk_size <= 0:
        raise ConfiguracionError("CHUNK_SIZE debe ser mayor que 0.")
    if chunk_overlap >= chunk_size:
        raise ConfiguracionError("CHUNK_OVERLAP debe ser menor que CHUNK_SIZE.")
    if top_k <= 0:
        raise ConfiguracionError("TOP_K debe ser mayor que 0.")

    if modo_modelo not in {"simulado", "real"}:
        raise ConfiguracionError("MODELO debe ser 'simulado' o 'real'.")

    if modo_modelo == "real" and not gemini_api_key:
        raise ConfiguracionError("GEMINI_API_KEY es obligatoria cuando MODELO=real.")

    return Configuracion(
        entorno=entorno,
        modo_modelo=modo_modelo,
        gemini_api_key=gemini_api_key,
        modelo_chat=modelo_chat,
        modelo_embeddings=modelo_embeddings,
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        top_k=top_k,
    )