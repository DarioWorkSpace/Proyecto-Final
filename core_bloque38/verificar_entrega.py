"""Verifica entregables del Bloque 38 y las 6 secciones requeridas en core_bloque38/README.md."""

from __future__ import annotations

from pathlib import Path
import sys

RAIZ = Path(__file__).resolve().parent.parent
CARPETA_BLOQUE = Path(__file__).resolve().parent

SECCIONES_OBLIGATORIAS = (
    "Requisitos",
    "Configuración",
    "Cómo arrancar",
    "Cómo comprobar que funciona",
    "Cómo detener",
    "Problemas frecuentes",
)

ARCHIVOS_BLOQUE = (
    "compose.yaml",
    "Dockerfile",
    ".dockerignore",
    "interfaz/Dockerfile",
    "interfaz/index.html",
    "buscar_secretos.py",
    "verificar_stack.py",
    "verificar_entrega.py",
    "verificacion_cruzada.md",
    "README.md",
)


def main() -> int:
    faltantes: list[str] = []

    for rel in ARCHIVOS_BLOQUE:
        if not (CARPETA_BLOQUE / rel).exists():
            faltantes.append(f"Falta core_bloque38/{rel}")

    for raiz_rel in (".env.example", ".gitignore"):
        if not (RAIZ / raiz_rel).exists():
            faltantes.append(f"Falta {raiz_rel} en la raíz del proyecto")

    readme = CARPETA_BLOQUE / "README.md"
    if readme.exists():
        contenido = readme.read_text(encoding="utf-8")
        for seccion in SECCIONES_OBLIGATORIAS:
            if seccion.lower() not in contenido.lower():
                faltantes.append(f"Falta la sección '{seccion}' en core_bloque38/README.md")

    if faltantes:
        for item in faltantes:
            print("ERROR:", item)
        return 1

    print("verificar_entrega: todos los archivos y secciones del Bloque 38 están presentes")
    return 0


if __name__ == "__main__":
    sys.exit(main())