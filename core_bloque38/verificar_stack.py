"""Verifica la composición multi-servicio del Bloque 38 y, si está arriba, sus endpoints."""

from __future__ import annotations

from pathlib import Path
import sys
import urllib.error
import urllib.request

CARPETA_BLOQUE = Path(__file__).resolve().parent
COMPOSE_FILE = CARPETA_BLOQUE / "compose.yaml"


def comprobar_url(url: str) -> tuple[bool, str]:
    try:
        with urllib.request.urlopen(url, timeout=4) as resp:
            return resp.status == 200, f"HTTP {resp.status}"
    except urllib.error.URLError as exc:
        return False, str(exc.reason)


def main() -> int:
    errores: list[str] = []
    if not COMPOSE_FILE.exists():
        print("ERROR: no existe core_bloque38/compose.yaml")
        return 1

    texto = COMPOSE_FILE.read_text(encoding="utf-8")

    for servicio in ("api:", "interfaz:"):
        if servicio not in texto:
            errores.append(f"Falta el servicio '{servicio.rstrip(':')}' en compose.yaml")

    if "service_healthy" not in texto:
        errores.append("Falta 'condition: service_healthy' en depends_on de compose.yaml")

    for linea in texto.splitlines():
        limpia = linea.strip()
        if limpia.startswith("image:") and ":latest" in limpia:
            errores.append(f"Se detectó etiqueta :latest en compose.yaml: {limpia}")

    if errores:
        for e in errores:
            print("ERROR:", e)
        return 1

    print("verificar_stack: compose.yaml cumple estructura multi-servicio y healthcheck")

    if "--vivo" in sys.argv:
        ok_api, info_api = comprobar_url("http://127.0.0.1:8080/salud")
        ok_ui, info_ui = comprobar_url("http://127.0.0.1:8081/")
        print(f"API (8080/salud): {'OK' if ok_api else 'NO DISPONIBLE'} ({info_api})")
        print(f"Interfaz (8081/): {'OK' if ok_ui else 'NO DISPONIBLE'} ({info_ui})")
        if not (ok_api and ok_ui):
            return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())