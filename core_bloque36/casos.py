"""Tabla de casos válidos e inválidos para el Asistente Culinario RAG (Bloque 36)."""

from __future__ import annotations

from typing import Any


CASOS: list[dict[str, Any]] = [
    # --- Casos válidos (V-01..V-04) ---
    {
        "id": "V-01",
        "descripcion": "CA-01: comprobación de salud del servicio",
        "metodo": "GET",
        "ruta": "/salud",
        "estado": 200,
        "contiene": "estado",
    },
    {
        "id": "V-02",
        "descripcion": "CA-01: consulta del catálogo base de platos",
        "metodo": "GET",
        "ruta": "/menu",
        "estado": 200,
        "contiene": "platos",
    },
    {
        "id": "V-03",
        "descripcion": "CA-02: consulta culinaria válida apta para celíacos",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {
            "consulta": "¿Qué opciones aptas para celiaquía y sin maní hay en el menú?",
            "incluir_detalle_platos": False,
        },
        "estado": 200,
        "contiene": "respuesta",
    },
    {
        "id": "V-04",
        "descripcion": "CA-02: consulta válida sin coincidencias directas en catálogo",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {
            "consulta": "¿Tienen sushi vegano de pulpo ahumado con trufa blanca?",
        },
        "estado": 200,
        "contiene": "respuesta",
    },
    # --- Casos inválidos (I-01..I-08) cubriendo 422, 404 y 405 ---
    {
        "id": "I-01",
        "descripcion": "CA-03: falta campo obligatorio consulta en POST /consultas",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {},
        "estado": 422,
        "contiene": "codigo",
    },
    {
        "id": "I-02",
        "descripcion": "CA-03: consulta vacía o solo espacios en POST /consultas",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"consulta": "   "},
        "estado": 422,
        "contiene": "codigo",
    },
    {
        "id": "I-03",
        "descripcion": "CA-03: consulta demasiado larga (> 800 caracteres)",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"consulta": "a" * 850},
        "estado": 422,
        "contiene": "codigo",
    },
    {
        "id": "I-04",
        "descripcion": "CA-03: tipo equivocado en consulta (número en lugar de texto)",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"consulta": 12345},
        "estado": 422,
        "contiene": "codigo",
    },
    {
        "id": "I-05",
        "descripcion": "CA-03: cuerpo que no es JSON válido en POST /consultas",
        "metodo": "POST",
        "ruta": "/consultas",
        "contenido": '{"consulta": "sin cerrar',
        "estado": 422,
        "contiene": "codigo",
    },
    {
        "id": "I-06",
        "descripcion": "CA-03: recurso o subruta inexistente (404)",
        "metodo": "GET",
        "ruta": "/menu/plato-inexistente-9999",
        "estado": 404,
        "contiene": "detail",
    },
    {
        "id": "I-07",
        "descripcion": "CA-03: método HTTP no permitido en /consultas (405)",
        "metodo": "GET",
        "ruta": "/consultas",
        "estado": 405,
        "contiene": "detail",
    },
    {
        "id": "I-08",
        "descripcion": "CA-03: ruta inexistente en el servicio (404)",
        "metodo": "GET",
        "ruta": "/ruta-que-no-existe",
        "estado": 404,
        "contiene": "detail",
    },
]


def ejecutar_caso(cliente: Any, caso: dict[str, Any]) -> tuple[bool, int, str]:
    """Envía el caso con cualquier cliente que tenga .request()."""
    if "contenido" in caso:
        respuesta = cliente.request(
            caso["metodo"],
            caso["ruta"],
            content=caso["contenido"],
            headers={"Content-Type": "application/json"},
        )
    else:
        respuesta = cliente.request(
            caso["metodo"],
            caso["ruta"],
            json=caso.get("json"),
        )
    ok = respuesta.status_code == caso["estado"] and caso["contiene"] in respuesta.text
    return ok, respuesta.status_code, respuesta.text