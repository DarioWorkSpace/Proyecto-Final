"""Verifica estructura, caso negativo y cobertura de hitos clave en la ficha."""

from __future__ import annotations

import re

from ficha_datos import FichaFuncional, SECCIONES_ESPERADAS


def evaluar_ficha(ficha: FichaFuncional) -> list[str]:
    mensajes: list[str] = []
    titulos = list(ficha.secciones.keys())

    if len(titulos) != 5 or tuple(titulos) != SECCIONES_ESPERADAS:
        mensajes.append(
            f"ERROR: Se esperaban exactamente las 5 secciones en orden; encontradas: {titulos}"
        )
        return mensajes

    for titulo, cuerpo in ficha.secciones.items():
        if not cuerpo.strip():
            mensajes.append(f"ERROR: La sección '{titulo}' está vacía.")

    criterios = ficha.secciones["4. Criterios de aceptación"]
    if not re.search(r"\b(403|422|inválid|vací|bloquead|negativ|error)\b", criterios, flags=re.IGNORECASE):
        mensajes.append(
            "AVISO: Agregar un criterio explícito sobre entradas inválidas o bloqueadas (caso negativo)."
        )

    plan = ficha.secciones["5. Plan de construcción por hitos"]
    if not re.search(r"\bfastapi\b", plan, flags=re.IGNORECASE):
        mensajes.append("AVISO: El plan por hitos debe mencionar explícitamente FastAPI.")
    if not re.search(r"\b(docker|contenedor|compose)\b", plan, flags=re.IGNORECASE):
        mensajes.append("AVISO: El plan por hitos debe mencionar explícitamente el contenedor o Docker.")

    return mensajes