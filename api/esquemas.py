"""Esquemas Pydantic para validación de peticiones y respuestas de la API culinaria."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, field_validator


class SolicitudConsultaCocina(BaseModel):
    """Cuerpo de entrada para consultar opciones culinarias y restricciones."""

    consulta: str = Field(
        ...,
        min_length=1,
        max_length=800,
        description="Consulta sobre dietas, alergias, intolerancias o platos del menú.",
    )
    incluir_detalle_platos: bool = Field(
        default=False,
        description="Si es True, incluye la evaluación detallada de los platos del menú.",
    )

    @field_validator("consulta")
    @classmethod
    def validar_no_vacia(cls, valor: str) -> str:
        limpio = " ".join(valor.split()).strip()
        if not limpio:
            raise ValueError("La consulta no puede estar vacía ni contener solo espacios.")
        return limpio


class PlatoEvaluadoResponse(BaseModel):
    """Representación resumida y segura de un plato evaluado."""

    id: str = ""
    nombre: str
    categoria: str = ""
    estado_compatibilidad: Literal["apto", "adaptable", "no_apto"]
    detalle_evaluacion: str


class RespuestaConsultaCocina(BaseModel):
    """Respuesta estructurada de una consulta culinaria."""

    estado: Literal["ok", "bloqueada", "sin_informacion"] = "ok"
    respuesta: str
    restricciones_detectadas: list[str] = Field(default_factory=list)
    fuentes: list[str] = Field(default_factory=list)
    resumen_platos: dict[str, int] = Field(default_factory=dict)
    platos: list[PlatoEvaluadoResponse] | None = None
    fundamentada: bool = True


class RespuestaSalud(BaseModel):
    """Estado de salud del servicio y configuración no sensible."""

    estado: str = "ok"
    entorno: str
    modelo: str
    respaldo_activo: bool = False


class CampoError(BaseModel):
    """Detalle puntual de un campo inválido."""

    campo: str
    motivo: str


class RespuestaErrorUniforme(BaseModel):
    """Formato homogéneo de error para toda la API."""

    codigo: str
    mensaje: str
    campos: list[CampoError] = Field(default_factory=list)