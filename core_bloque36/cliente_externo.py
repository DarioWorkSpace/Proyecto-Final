"""Cliente HTTP externo para ejecutar CASOS contra el servicio en marcha."""

from __future__ import annotations

from pathlib import Path
import sys

import httpx

CARPETA_BLOQUE = Path(__file__).resolve().parent
if str(CARPETA_BLOQUE) not in sys.path:
    sys.path.insert(0, str(CARPETA_BLOQUE))

from casos import CASOS, ejecutar_caso  # noqa: E402


def main() -> int:
    base_url = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"
    cumplidos = 0
    try:
        with httpx.Client(base_url=base_url, timeout=10.0) as cliente:
            for caso in CASOS:
                ok, estado, _ = ejecutar_caso(cliente, caso)
                estado_txt = "PASA" if ok else "FALLA"
                print(f"[{estado_txt}] {caso['id']} -> {estado} (esperado {caso['estado']})")
                if ok:
                    cumplidos += 1
    except httpx.ConnectError:
        print(f"No se pudo conectar a {base_url}. Arranca el servicio primero.")
        return 1

    print(f"{cumplidos} de {len(CASOS)} casos cumplidos")
    return 0 if cumplidos == len(CASOS) else 1


if __name__ == "__main__":
    sys.exit(main())