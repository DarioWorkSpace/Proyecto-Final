"""Métricas de ejecución y registro estructurado en JSONL sin exponer secretos ni textos sensibles."""

from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def estimar_tokens(texto: str) -> int:
    """Estima tokens de forma segura y determinista a partir de la longitud del texto."""
    if not texto:
        return 0
    return max(1, len(texto) // 4)


def calcular_costo_estimado_usd(
    tokens_entrada: int,
    tokens_salida: int,
    precio_millon_entrada: float = 0.15,
    precio_millon_salida: float = 0.60,
) -> float:
    """Calcula un costo estimado en USD con redondeo estable."""
    costo = (tokens_entrada / 1_000_000) * precio_millon_entrada + (
        tokens_salida / 1_000_000
    ) * precio_millon_salida
    return round(costo, 8)


def registrar_metrica_jsonl(
    ruta_log: str | Path,
    *,
    evento: str,
    latencia_ms: float,
    tokens_entrada: int,
    tokens_salida: int,
    modelo: str,
    estado: str,
    latencias_etapas_ms: dict[str, float] | None = None,
    extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Escribe una línea JSONL con metadatos técnicos (nunca guarda prompts ni secretos)."""
    ruta = Path(ruta_log)
    ruta.parent.mkdir(parents=True, exist_ok=True)

    registro: dict[str, Any] = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "evento": evento,
        "estado": estado,
        "modelo": modelo,
        "latencia_ms": round(latencia_ms, 2),
        "tokens_entrada": int(tokens_entrada),
        "tokens_salida": int(tokens_salida),
        "tokens_total": int(tokens_entrada) + int(tokens_salida),
        "costo_estimado_usd": calcular_costo_estimado_usd(tokens_entrada, tokens_salida),
    }
    if latencias_etapas_ms is not None:
        registro["latencias_etapas_ms"] = {
            etapa: round(float(valor), 2)
            for etapa, valor in latencias_etapas_ms.items()
        }
    if extra:
        registro["metadatos"] = extra

    with ruta.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(registro, ensure_ascii=False) + "\n")

    return registro


class Cronometro:
    """Medidor simple de duración en milisegundos."""

    def __init__(self) -> None:
        self._inicio = time.perf_counter()

    def elapsed_ms(self) -> float:
        return (time.perf_counter() - self._inicio) * 1000.0