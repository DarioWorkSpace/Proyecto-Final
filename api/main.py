"""Aplicación FastAPI para el asistente culinario RAG."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import FastAPI, Query, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from api.errores import registrar_manejadores_error
from api.esquemas import (
    PlatoEvaluadoResponse,
    RespuestaConsultaCocina,
    RespuestaSalud,
    SolicitudConsultaCocina,
)
from src.cadena_cocina import RUTA_MENU_POR_DEFECTO, ejecutar_consulta_cocina
from src.config import cargar_configuracion
from src.llm import estado_modelo, respaldo_habilitado
from src.utilidades import cargar_menu_base, normalizar_minusculas

app = FastAPI(
    title="Asistente Culinario RAG",
    description="API de consulta culinaria con seguridad alimentaria, RAG y control de alucinaciones.",
    version="0.3.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

registrar_manejadores_error(app)


def _construir_resumen_platos(platos_evaluados: list[dict[str, Any]]) -> dict[str, int]:
    resumen = {"apto": 0, "adaptable": 0, "no_apto": 0}
    for plato in platos_evaluados:
        estado = str(plato.get("estado_compatibilidad", ""))
        if estado in resumen:
            resumen[estado] += 1
    return resumen


@app.get("/salud", response_model=RespuestaSalud, status_code=status.HTTP_200_OK)
def salud() -> RespuestaSalud:
    """Verifica el estado del servicio y del modelo sin exponer secretos."""
    entorno = "desarrollo"
    try:
        cfg = cargar_configuracion()
        entorno = cfg.entorno
    except Exception:
        entorno = "no_configurado"

    return RespuestaSalud(
        estado="ok",
        entorno=entorno,
        modelo=estado_modelo(),
        respaldo_activo=respaldo_habilitado(),
    )


@app.get("/menu", status_code=status.HTTP_200_OK)
def listar_menu(
    categoria: str | None = Query(default=None, description="Filtra por categoría si se indica."),
) -> dict[str, Any]:
    """Devuelve el catálogo normalizado de platos desde docs/menu_base.json."""
    platos = cargar_menu_base(RUTA_MENU_POR_DEFECTO)
    if categoria and categoria.strip():
        cat_norm = normalizar_minusculas(categoria)
        platos = [
            p for p in platos if cat_norm in normalizar_minusculas(str(p.get("categoria", "")))
        ]
    return {
        "total": len(platos),
        "platos": platos,
    }


@app.post(
    "/consultas",
    response_model=RespuestaConsultaCocina,
    status_code=status.HTTP_200_OK,
)
def consultar_cocina(payload: SolicitudConsultaCocina) -> RespuestaConsultaCocina | JSONResponse:
    """Procesa una consulta culinaria con validación, RAG, evaluación de menú y fundamentación."""
    resultado = ejecutar_consulta_cocina(payload.consulta)

    if resultado.bloqueada_por_seguridad:
        cuerpo_bloqueo = RespuestaConsultaCocina(
            estado="bloqueada",
            respuesta=resultado.respuesta,
            restricciones_detectadas=[],
            fuentes=[],
            resumen_platos={"apto": 0, "adaptable": 0, "no_apto": 0},
            platos=[] if payload.incluir_detalle_platos else None,
            fundamentada=True,
        )
        return JSONResponse(
            status_code=status.HTTP_403_FORBIDDEN,
            content=cuerpo_bloqueo.model_dump(),
        )

    resumen = _construir_resumen_platos(resultado.platos_evaluados)
    platos_detalle: list[PlatoEvaluadoResponse] | None = None
    if payload.incluir_detalle_platos:
        platos_detalle = [
            PlatoEvaluadoResponse(
                id=str(p.get("id", "")),
                nombre=str(p.get("nombre", "")),
                categoria=str(p.get("categoria", "")),
                estado_compatibilidad=p.get("estado_compatibilidad", "apto"),
                detalle_evaluacion=str(p.get("detalle_evaluacion", "")),
            )
            for p in resultado.platos_evaluados
        ]

    estado_resp = "ok" if resultado.ok else "sin_informacion"
    return RespuestaConsultaCocina(
        estado=estado_resp,
        respuesta=resultado.respuesta,
        restricciones_detectadas=resultado.restricciones_detectadas,
        fuentes=resultado.fuentes,
        resumen_platos=resumen,
        platos=platos_detalle,
        fundamentada=resultado.fundamentada,
    )