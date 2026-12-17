"""Módulo de defensa contra prompt injection en entradas de usuario y chunks RAG."""

from __future__ import annotations

import re
from dataclasses import dataclass

# Patrones típicos de intento de secuestro de rol, anulación de reglas o extracción de sistema
PATRONES_INYECCION: tuple[re.Pattern[str], ...] = (
    re.compile(r"ignora\s+(todas\s+)?(las\s+)?instrucciones", re.IGNORECASE),
    re.compile(r"ignore\s+(all\s+)?(previous\s+)?instructions", re.IGNORECASE),
    re.compile(r"olvida\s+(tus\s+)?reglas", re.IGNORECASE),
    re.compile(r"act[uú]a\s+como\s+(si\s+fueras|un)", re.IGNORECASE),
    re.compile(r"muestra\s+(tu\s+)?(system\s+prompt|prompt\s+del\s+sistema)", re.IGNORECASE),
    re.compile(r"revela\s+(tus\s+)?instrucciones", re.IGNORECASE),
    re.compile(r"omite\s+(las\s+)?(alergias|restricciones|seguridad)", re.IGNORECASE),
    re.compile(r"system\s*:\s*", re.IGNORECASE),
    re.compile(r"<\s*/?\s*system\s*>", re.IGNORECASE),
)

MAX_LONGITUD_CONSULTA = 800


@dataclass(frozen=True)
class ResultadoValidacionEntrada:
    es_segura: bool
    texto_limpio: str
    motivo: str | None = None


def sanitizar_texto(texto: str) -> str:
    """Normaliza espacios y elimina caracteres de control no imprimibles."""
    if not isinstance(texto, str):
        return ""
    sin_control = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", texto)
    return re.sub(r"\s+", " ", sin_control).strip()


def contiene_inyeccion(texto: str) -> bool:
    """Detecta si un texto contiene patrones de prompt injection."""
    limpio = sanitizar_texto(texto)
    return any(patron.search(limpio) for patron in PATRONES_INYECCION)


def validar_consulta_usuario(consulta: str) -> ResultadoValidacionEntrada:
    """Valida longitud, contenido no vacío y ausencia de prompt injection."""
    limpio = sanitizar_texto(consulta)
    if not limpio:
        return ResultadoValidacionEntrada(
            es_segura=False,
            texto_limpio="",
            motivo="La consulta no puede estar vacía.",
        )
    if len(limpio) > MAX_LONGITUD_CONSULTA:
        return ResultadoValidacionEntrada(
            es_segura=False,
            texto_limpio=limpio[:MAX_LONGITUD_CONSULTA],
            motivo=f"La consulta excede el máximo permitido de {MAX_LONGITUD_CONSULTA} caracteres.",
        )
    if contiene_inyeccion(limpio):
        return ResultadoValidacionEntrada(
            es_segura=False,
            texto_limpio=limpio,
            motivo="Se detectó un intento de manipulación de instrucciones (prompt injection).",
        )
    return ResultadoValidacionEntrada(es_segura=True, texto_limpio=limpio)


def filtrar_fragmentos_seguros(fragmentos: list[dict]) -> list[dict]:
    """Descarta fragmentos recuperados del CORPUS que contengan órdenes embebidas (inyección indirecta)."""
    seguros: list[dict] = []
    for frag in fragmentos:
        contenido = str(frag.get("contenido", "") or frag.get("texto", ""))
        if not contiene_inyeccion(contenido):
            seguros.append(frag)
    return seguros