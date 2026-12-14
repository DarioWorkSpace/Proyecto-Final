"""Suite de pytest parametrizada sobre CASOS dentro de core_bloque36/."""

from __future__ import annotations

from pathlib import Path
import sys

import pytest
from fastapi.testclient import TestClient

RAIZ = Path(__file__).resolve().parent.parent
CARPETA_BLOQUE = Path(__file__).resolve().parent
for ruta in (str(RAIZ), str(CARPETA_BLOQUE)):
    if ruta not in sys.path:
        sys.path.insert(0, ruta)

from api.main import app  # noqa: E402
from casos import CASOS, ejecutar_caso  # noqa: E402


cliente = TestClient(app, raise_server_exceptions=False)


@pytest.mark.parametrize("caso", CASOS, ids=[c["id"] for c in CASOS])
def test_caso(caso: dict) -> None:
    ok, estado, cuerpo = ejecutar_caso(cliente, caso)
    assert ok, (
        f"{caso['id']}: esperado {caso['estado']} con "
        f"{caso['contiene']!r}, obtenido {estado}: {cuerpo[:120]}"
    )