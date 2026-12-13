"""Cliente LLM de Gemini con caché y respaldo explícito controlado para pruebas."""

from __future__ import annotations

import os
from functools import lru_cache
from typing import Any

from langchain_core.messages import BaseMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from src.config import Configuracion, cargar_configuracion


class ModeloRespaldoLocal:
    """Respaldo determinista explícito (solo activo en modo simulado o PERMITIR_RESPALDO=1)."""

    model: str = "respaldo-local-determinista"

    def invoke(self, mensajes: list[BaseMessage]) -> Any:
        contenido_humano = ""
        for msg in mensajes:
            if getattr(msg, "type", "") == "human":
                contenido_humano = str(msg.content)

        class _RespuestaSimulada:
            def __init__(self, texto: str) -> None:
                self.content = texto
                self.usage_metadata = {
                    "input_tokens": max(1, len(contenido_humano) // 4),
                    "output_tokens": max(1, len(texto) // 4),
                    "total_tokens": max(2, (len(contenido_humano) + len(texto)) // 4),
                }

        texto = (
            "Respuesta generada en modo respaldo explícito: "
            "revisa las reglas dietéticas recuperadas y los platos compatibles evaluados "
            "según los ingredientes verificados del menú base."
        )
        return _RespuestaSimulada(texto)


def respaldo_habilitado(cfg: Configuracion | None = None) -> bool:
    """Indica si el respaldo local fue activado explícitamente por entorno o modo simulado."""
    valor = os.getenv("PERMITIR_RESPALDO", "").strip().lower()
    if valor in {"1", "true", "si", "sí", "yes"}:
        return True
    if cfg is not None and getattr(cfg, "modo_modelo", "") == "simulado":
        return True
    return False


def _obtener_cfg_segura() -> Configuracion | None:
    try:
        return cargar_configuracion()
    except Exception:
        return None


@lru_cache(maxsize=1)
def get_llm() -> Any:
    """Devuelve el cliente ChatGoogleGenerativeAI o el respaldo explícito si está autorizado."""
    cfg = _obtener_cfg_segura()
    if respaldo_habilitado(cfg):
        return ModeloRespaldoLocal()

    api_key = (
        getattr(cfg, "gemini_api_key", "")
        or os.getenv("GEMINI_API_KEY", "")
    ).strip()
    modelo = (
        getattr(cfg, "modelo_chat", "")
        or os.getenv("MODELO_CHAT", "gemini-2.5-flash")
    ).strip()

    if not api_key:
        raise RuntimeError(
            "Falta GEMINI_API_KEY en el entorno y no está activo el respaldo/modo simulado."
        )

    return ChatGoogleGenerativeAI(
        model=modelo,
        google_api_key=api_key,
        temperature=0.1,
    )


def estado_modelo() -> str:
    """Describe el estado actual del modelo para el endpoint /salud."""
    cfg = _obtener_cfg_segura()
    if respaldo_habilitado(cfg):
        return "respaldo_explicito"
    api_key = (
        getattr(cfg, "gemini_api_key", "")
        or os.getenv("GEMINI_API_KEY", "")
    ).strip()
    modelo = (
        getattr(cfg, "modelo_chat", "")
        or os.getenv("MODELO_CHAT", "gemini-2.5-flash")
    ).strip()
    if api_key:
        return f"activo ({modelo})"
    return "sin_clave"