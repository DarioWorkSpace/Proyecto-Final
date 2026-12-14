"""Verifica cobertura de CASOS y genera core_bloque36/registro_pruebas.md."""

from __future__ import annotations

from datetime import date
import json
from pathlib import Path
import sys

import httpx

CARPETA_BLOQUE = Path(__file__).resolve().parent
if str(CARPETA_BLOQUE) not in sys.path:
    sys.path.insert(0, str(CARPETA_BLOQUE))

from casos import CASOS, ejecutar_caso  # noqa: E402


RUTA_REGISTRO = CARPETA_BLOQUE / "registro_pruebas.md"
ESTADOS_OBLIGATORIOS = (404, 405, 422)
COLUMNAS = ("Caso", "Descripción", "Petición", "Esperado", "Obtenido", "Resultado")


def verificar_cobertura(casos: list[dict]) -> list[str]:
    errores: list[str] = []
    validos = [c for c in casos if c["id"].startswith("V-")]
    invalidos = [c for c in casos if c["id"].startswith("I-")]

    if len(validos) < 3:
        errores.append(f"hay {len(validos)} casos validos y se piden 3")
    if len(invalidos) < 5:
        errores.append(f"hay {len(invalidos)} casos invalidos y se piden 5")

    esperados = {c["estado"] for c in invalidos}
    for estado in ESTADOS_OBLIGATORIOS:
        if estado not in esperados:
            errores.append(f"ningun caso invalido espera el estado {estado}")

    return errores


def describir(caso: dict) -> str:
    cuerpo = caso.get("contenido")
    if cuerpo is None and "json" in caso:
        cuerpo = json.dumps(caso["json"], ensure_ascii=False)
    texto = f"{caso['metodo']} {caso['ruta']}"
    if cuerpo:
        corto = cuerpo if len(cuerpo) <= 40 else cuerpo[:40] + "..."
        texto += f" {corto}"
    return texto.replace("|", "/")


def registrar(base_url: str) -> tuple[int, int]:
    filas: list[tuple[dict, bool, int]] = []
    with httpx.Client(base_url=base_url, timeout=10.0) as cliente:
        for caso in CASOS:
            ok, estado, _ = ejecutar_caso(cliente, caso)
            filas.append((caso, ok, estado))

    cumplidos = sum(1 for _, ok, _ in filas if ok)
    lineas = [
        "# Registro de pruebas de la API",
        f"Fecha: {date.today()}",
        f"Servicio probado: {base_url} (cliente: httpx)",
        f"Resultado: {cumplidos} de {len(filas)} casos cumplidos",
        "",
        "| " + " | ".join(COLUMNAS) + " |",
        "|" + "---|" * len(COLUMNAS),
    ]
    for caso, ok, estado in filas:
        veredicto = "PASA" if ok else "FALLA"
        lineas.append(
            f"| {caso['id']} | {caso['descripcion']} "
            f"| {describir(caso)} | {caso['estado']} "
            f"| {estado} | {veredicto} |"
        )

    RUTA_REGISTRO.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    return cumplidos, len(filas)


def main() -> int:
    base = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"
    errores = verificar_cobertura(CASOS)
    for error in errores:
        print("ERROR:", error)
    if errores:
        return 1

    try:
        cumplidos, total = registrar(base)
    except httpx.ConnectError:
        print(f"No se pudo conectar a {base}. Arranca el servicio.")
        return 1

    print(f"Registro escrito en {RUTA_REGISTRO}: {cumplidos} de {total} casos")
    return 0 if cumplidos == total else 1


if __name__ == "__main__":
    sys.exit(main())