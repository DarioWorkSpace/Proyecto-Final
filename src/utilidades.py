"""Utilidades de normalización de texto y carga del catálogo de platos."""

from __future__ import annotations

import json
import unicodedata
from pathlib import Path
from typing import Any


def normalizar_minusculas(texto: str) -> str:
    """Convierte a minúsculas, quita tildes y normaliza espacios."""
    if not isinstance(texto, str):
        return ""
    sin_acentos = "".join(
        ch for ch in unicodedata.normalize("NFKD", texto) if not unicodedata.combining(ch)
    )
    return " ".join(sin_acentos.lower().split())


def cargar_menu_base(ruta_menu: str | Path) -> list[dict[str, Any]]:
    """Carga y normaliza el catálogo de platos desde docs/menu_base.json."""
    ruta = Path(ruta_menu)
    if not ruta.exists():
        raise FileNotFoundError(f"No se encontró el catálogo de platos en: {ruta}")

    datos = json.loads(ruta.read_text(encoding="utf-8"))
    platos_raw = datos.get("platos", datos) if isinstance(datos, dict) else datos
    if not isinstance(platos_raw, list):
        raise ValueError("El catálogo de platos debe ser una lista o contener la clave 'platos'.")

    platos_normalizados: list[dict[str, Any]] = []
    for item in platos_raw:
        if not isinstance(item, dict):
            continue
        ingredientes_raw = item.get("ingredientes", [])
        ingredientes = [
            normalizar_minusculas(str(ing))
            for ing in (ingredientes_raw if isinstance(ingredientes_raw, list) else [])
            if str(ing).strip()
        ]
        platos_normalizados.append(
            {
                "id": item.get("id", ""),
                "nombre": str(item.get("nombre", "Plato sin nombre")).strip(),
                "categoria": str(item.get("categoria", "general")).strip(),
                "ingredientes": ingredientes,
                "alergenos_declarados": [
                    normalizar_minusculas(str(a))
                    for a in (item.get("alergenos", []) or [])
                    if str(a).strip()
                ],
                "apto_vegano_base": bool(item.get("apto_vegano", False)),
                "sin_gluten_base": bool(item.get("sin_gluten", False)),
            }
        )
    return platos_normalizados