"""Carga y estructura las cinco secciones de la ficha de diseño funcional."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re


SECCIONES_ESPERADAS: tuple[str, ...] = (
    "1. Problema de negocio y alcance",
    "2. Requerimientos funcionales y no funcionales",
    "3. Arquitectura de la solución",
    "4. Criterios de aceptación",
    "5. Plan de construcción por hitos",
)


@dataclass(frozen=True)
class FichaFuncional:
    ruta: Path
    secciones: dict[str, str]


def resolver_ruta_ficha() -> Path:
    base_dir = Path(__file__).resolve().parent
    candidatas = (
        base_dir / "ficha_diseño_funcional.md",
        base_dir.parent / "docs" / "ficha_diseño_funcional.md",
    )
    for candidata in candidatas:
        if candidata.exists():
            return candidata
    raise FileNotFoundError(
        "No se encontró ficha_diseño_funcional.md en core_bloque34/ ni en docs/."
    )


def cargar_ficha(ruta: Path | None = None) -> FichaFuncional:
    objetivo = ruta or resolver_ruta_ficha()
    contenido = objetivo.read_text(encoding="utf-8")

    encabezados = list(re.finditer(r"^##\s+(.+?)\s*$", contenido, flags=re.MULTILINE))
    secciones: dict[str, str] = {}

    for idx, match in enumerate(encabezados):
        titulo = match.group(1).strip()
        inicio = match.end()
        fin = encabezados[idx + 1].start() if idx + 1 < len(encabezados) else len(contenido)
        secciones[titulo] = contenido[inicio:fin].strip()

    return FichaFuncional(ruta=objetivo, secciones=secciones)