"""Genera un resumen breve de las secciones y líneas de la ficha funcional."""

from __future__ import annotations

from ficha_datos import FichaFuncional


def construir_resumen(ficha: FichaFuncional) -> list[str]:
    lineas = [f"Archivo analizado: {ficha.ruta}"]
    for indice, (titulo, cuerpo) in enumerate(ficha.secciones.items(), start=1):
        items = [
            linea.strip()
            for linea in cuerpo.splitlines()
            if linea.strip().startswith(("-", "*")) or re_numerado(linea.strip())
        ]
        lineas.append(f"  {indice}. {titulo} ({len(items)} puntos)")
    return lineas


def re_numerado(texto: str) -> bool:
    return len(texto) >= 3 and texto[0].isdigit() and texto[1:3] in {". ", ") "}