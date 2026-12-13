"""Manejadores uniformes de errores para FastAPI sin exponer trazas ni secretos."""

from __future__ import annotations

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from api.esquemas import CampoError, RespuestaErrorUniforme
from src.config import ConfiguracionError
from src.rag_store import RagError


def construir_error(
    status_code: int,
    codigo: str,
    mensaje: str,
    campos: list[CampoError] | None = None,
) -> JSONResponse:
    """Construye una respuesta JSON de error con estructura uniforme."""
    cuerpo = RespuestaErrorUniforme(
        codigo=codigo,
        mensaje=mensaje,
        campos=campos or [],
    )
    return JSONResponse(status_code=status_code, content=cuerpo.model_dump())


def registrar_manejadores_error(app: FastAPI) -> None:
    """Registra manejadores globales en la aplicación FastAPI."""

    @app.exception_handler(RequestValidationError)
    async def manejar_validacion_request(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        campos_error: list[CampoError] = []
        for err in exc.errors():
            loc = [str(parte) for parte in err.get("loc", []) if str(parte) != "body"]
            nombre_campo = ".".join(loc) if loc else "cuerpo"
            campos_error.append(
                CampoError(
                    campo=nombre_campo,
                    motivo=str(err.get("msg", "Valor inválido.")),
                )
            )
        return construir_error(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            codigo="entrada_invalida",
            mensaje="Los datos enviados no cumplen con el formato requerido.",
            campos=campos_error,
        )

    @app.exception_handler(ConfiguracionError)
    async def manejar_error_configuracion(
        request: Request, exc: ConfiguracionError
    ) -> JSONResponse:
        return construir_error(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            codigo="configuracion_invalida",
            mensaje="El servicio no está disponible por un problema de configuración.",
        )

    @app.exception_handler(RagError)
    async def manejar_error_rag(request: Request, exc: RagError) -> JSONResponse:
        return construir_error(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            codigo="error_recuperacion_rag",
            mensaje="No fue posible consultar el corpus de reglas en este momento.",
        )

    @app.exception_handler(RuntimeError)
    async def manejar_error_runtime(
        request: Request, exc: RuntimeError
    ) -> JSONResponse:
        return construir_error(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            codigo="modelo_no_disponible",
            mensaje="El modelo de lenguaje no está disponible en este momento.",
        )

    @app.exception_handler(Exception)
    async def manejar_error_inesperado(
        request: Request, exc: Exception
    ) -> JSONResponse:
        return construir_error(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            codigo="error_interno",
            mensaje="Ocurrió un error inesperado al procesar la solicitud.",
        )