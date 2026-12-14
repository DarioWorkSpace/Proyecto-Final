"""Ejecuta la verificación completa de la ficha funcional."""

from __future__ import annotations

import sys

from ficha_datos import cargar_ficha
from resumen_ficha import construir_resumen
from verificar_ficha import evaluar_ficha


def main() -> int:
    try:
        ficha = cargar_ficha()
    except FileNotFoundError as exc:
        print(f"ERROR: {exc}")
        return 1

    for linea in construir_resumen(ficha):
        print(linea)

    hallazgos = evaluar_ficha(ficha)
    for hallazgo in hallazgos:
        print(hallazgo)

    if any(linea.startswith(("ERROR", "AVISO")) for linea in hallazgos):
        return 1

    print("Ficha verificada: las cinco secciones son coherentes")
    return 0


if __name__ == "__main__":
    sys.exit(main())