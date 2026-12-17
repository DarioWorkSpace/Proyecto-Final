"""Orquestación culinaria: RAG de reglas dietéticas + evaluación de menú + fundamentación."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from src.config import Configuracion
from src.llm import estado_modelo, get_llm
from src.metricas import Cronometro, estimar_tokens, registrar_metrica_jsonl
from src.prevencion_prompt_inyection import (
    filtrar_fragmentos_seguros,
    validar_consulta_usuario,
)
from src.prompts import construir_mensajes
from src.rag_store import consultar_contexto
from src.utilidades import cargar_menu_base, normalizar_minusculas

RUTA_MENU_POR_DEFECTO = Path(__file__).resolve().parent.parent / "docs" / "menu_base.json"

RESTRICCIONES_MAP: dict[str, tuple[str, ...]] = {
    "celiaquia_gluten": (
        "celiaco",
        "celiaca",
        "celiaquia",
        "sin gluten",
        "sin tacc",
        "gluten",
        "trigo",
        "harina de trigo",
        "cebada",
        "centeno",
        "avena",
        "avena convencional",
        "salsa de soya convencional",
    ),
    "vegano": (
        "vegano",
        "vegana",
        "plant based",
        "plant-based",
        "sin productos animales",
        "sin origen animal",
    ),
    "vegetariano": (
        "vegetariano",
        "vegetariana",
        "sin carne",
        "no como carne",
        "sin vacuno",
        "sin pollo",
    ),
    "intolerancia_lactosa": (
        "intolerancia a la lactosa",
        "intolerante a la lactosa",
        "sin lactosa",
        "lactosa",
        "queso parmesano",
        "quesillo",
        "crema de leche",
        "mantequilla",
        "yogur",
    ),
    "alergia_lacteos": (
        "alergia a la leche",
        "alergia lactea",
        "alergia a lacteos",
        "alergia a los lacteos",
        "sin lacteos",
        "sin lacteo",
        "no consumo lacteos",
        "evito lacteos",
        "proteina de leche",
        "caseina",
        "suero lacteo",
        "queso parmesano",
        "quesillo",
        "crema de leche",
        "mantequilla",
        "yogur",
    ),
    "alergia_huevo": (
        "alergia al huevo",
        "alergia a los huevos",
        "sin huevo",
        "sin huevos",
        "huevo",
    ),
    "mani": (
        "mani",
        "cacahuate",
        "cacahuete",
        "peanut",
        "mantequilla de mani",
    ),
    "frutos_secos": (
        "frutos secos",
        "almendra",
        "almendras",
        "nuez",
        "nueces",
        "avellana",
        "castana",
        "pistacho",
    ),
    "mariscos_pescados": (
        "marisco",
        "mariscos",
        "camaron",
        "camarones",
        "langostino",
        "pescado",
        "salmon",
        "atun",
        "choritos",
        "reineta",
    ),
}

INGREDIENTES_POR_RESTRICCION: dict[str, tuple[str, ...]] = {
    "celiaquia_gluten": (
        "trigo",
        "harina",
        "harina de trigo",
        "pan",
        "pan rallado",
        "fideos",
        "pasta",
        "cebada",
        "centeno",
        "avena",
        "galleta",
    ),
    "vegano": (
        "carne",
        "pollo",
        "res",
        "vacuno",
        "cerdo",
        "jamon",
        "tocino",
        "pescado",
        "atun",
        "salmon",
        "camaron",
        "mariscos",
        "choritos",
        "huevo",
        "huevos",
        "leche",
        "queso",
        "quesillo",
        "mantequilla",
        "crema",
        "nata",
        "yogur",
        "miel",
    ),
    "vegetariano": (
        "carne",
        "pollo",
        "res",
        "vacuno",
        "cerdo",
        "jamon",
        "tocino",
        "pescado",
        "atun",
        "salmon",
        "camaron",
        "mariscos",
        "choritos",
    ),
    "intolerancia_lactosa": (
        "leche",
        "queso",
        "quesillo",
        "mantequilla",
        "crema",
        "nata",
        "yogur",
        "helado de crema",
    ),
    "alergia_lacteos": (
        "leche",
        "queso",
        "quesillo",
        "mantequilla",
        "crema",
        "nata",
        "yogur",
        "suero",
        "caseina",
    ),
    "alergia_huevo": ("huevo", "huevos", "mayonesa", "merengue"),
    "mani": ("mani", "cacahuate", "cacahuete", "aceite de mani", "mantequilla de mani"),
    "frutos_secos": (
        "almendra",
        "almendras",
        "nuez",
        "nueces",
        "avellana",
        "avellanas",
        "pistacho",
        "pistachos",
        "castana",
        "castanas",
        "frutos secos",
    ),
    "mariscos_pescados": (
        "marisco",
        "mariscos",
        "camaron",
        "camarones",
        "langostino",
        "langostinos",
        "choritos",
        "pescado",
        "atun",
        "salmon",
        "merluza",
        "reineta",
    ),
}

TERMINOS_DOMINIO_CULINARIO: tuple[str, ...] = (
    # Categorías y estructura del menú
    "menu",
    "carta",
    "plato",
    "platos",
    "entrada",
    "entradas",
    "fondo",
    "fondos",
    "acompanamiento",
    "acompanamientos",
    "postre",
    "postres",
    "ingrediente",
    "ingredientes",
    # Restricciones, alergias e intolerancias
    "alergia",
    "alergias",
    "intolerancia",
    "dieta",
    "celiaco",
    "celiaca",
    "celiaquia",
    "gluten",
    "sin tacc",
    "lactosa",
    "lacteos",
    "lacteo",
    "vegano",
    "vegana",
    "vegetariano",
    "vegetariana",
    "mariscos",
    "marisco",
    "pescados",
    "pescado",
    "mani",
    "frutos secos",
    "huevo",
    "huevos",
    # Ingredientes y preparaciones presentes en menu_base.json
    "zapallo",
    "cebolla",
    "cebolla morada",
    "ajo",
    "jengibre",
    "aceite de oliva",
    "semillas de calabaza",
    "ceviche",
    "reineta",
    "limon",
    "cilantro",
    "aji verde",
    "camote",
    "choclo",
    "bruschetta",
    "pesto",
    "albahaca",
    "nueces",
    "queso parmesano",
    "ensalada",
    "porotos negros",
    "palta",
    "pimenton",
    "comino",
    "camarones",
    "mantequilla",
    "perejil",
    "caprese",
    "quesillo",
    "bowl",
    "quinoa",
    "garbanzos",
    "pepino",
    "tomate",
    "espinaca",
    "aceitunas",
    "salteado",
    "tofu",
    "brocoli",
    "zanahoria",
    "cebollin",
    "tamari",
    "aceite de sesamo",
    "lomo saltado",
    "vacuno",
    "salsa de soya",
    "vinagre",
    "papas",
    "arroz",
    "curry",
    "lentejas",
    "leche de coco",
    "curcuma",
    "pasta",
    "pollo",
    "alfredo",
    "crema de leche",
    "tortilla",
    "guiso",
    "pimenton dulce",
    "risotto",
    "champinones",
    "cazuela",
    "choritos",
    "salmon",
    "pure",
    "almendras",
    "vegetales",
    "semillas de girasol",
    "oregano",
    "romero",
    "pudin",
    "chia",
    "frutos rojos",
    "arandanos",
    "frambuesas",
    "vainilla",
    "sirope de agave",
    "brownie",
    "cacao",
    "mantequilla de mani",
    "chocolate",
    "mousse",
    "parfait",
    "yogur",
    "avena",
    "miel",
)


def _es_consulta_culinaria(consulta_normalizada: str) -> bool:
    """Indica si la consulta pertenece al dominio culinario o de restricciones."""
    return any(termino in consulta_normalizada for termino in TERMINOS_DOMINIO_CULINARIO)

@dataclass
class ResultadoConsultaCocina:
    ok: bool
    respuesta: str
    restricciones_detectadas: list[str] = field(default_factory=list)
    fuentes: list[str] = field(default_factory=list)
    platos_evaluados: list[dict[str, Any]] = field(default_factory=list)
    bloqueada_por_seguridad: bool = False
    motivo_bloqueo: str | None = None
    fundamentada: bool = True


def _obtener_config_segura(config: Configuracion | None = None) -> Configuracion | None:
    """Obtiene Configuracion si está disponible, o None si el entorno no está inicializado."""
    if config is not None:
        return config
    for nombre_fn in ("cargar_configuracion", "obtener_configuracion", "get_config"):
        try:
            import src.config as mod_config

            fn = getattr(mod_config, nombre_fn, None)
            if callable(fn):
                return fn()
        except Exception:
            continue
    return None


def detectar_restricciones(consulta_normalizada: str) -> list[str]:
    """Identifica restricciones dietéticas, alergias o intolerancias en la consulta."""
    detectadas: list[str] = []
    for clave, terminos in RESTRICCIONES_MAP.items():
        if any(termino in consulta_normalizada for termino in terminos):
            detectadas.append(clave)

    if "alergia_lacteos" in detectadas and "intolerancia_lactosa" in detectadas:
        detectadas.remove("intolerancia_lactosa")

    return detectadas


def evaluar_platos_menu(
    platos: list[dict[str, Any]],
    restricciones: list[str],
) -> list[dict[str, Any]]:
    """Evalúa cada plato del catálogo según las restricciones detectadas."""
    evaluados: list[dict[str, Any]] = []
    for plato in platos:
        ingredientes = plato.get("ingredientes", [])
        texto_ingredientes = " ".join(ingredientes)
        conflictos: list[str] = []
        adaptables: list[str] = []

        for restriccion in restricciones:
            prohibidos = INGREDIENTES_POR_RESTRICCION.get(restriccion, ())
            coincidencias = [
                ing
                for ing in ingredientes
                if any(
                    p in ing and not (p == "leche" and "leche de coco" in ing)
                    for p in prohibidos
                )
            ] or [p for p in prohibidos if p in texto_ingredientes]
            
            if coincidencias:
                if restriccion == "intolerancia_lactosa":
                    adaptables.append(
                        f"intolerancia a la lactosa (revisar sustitución sin lactosa para: {', '.join(coincidencias)})"
                    )
                else:
                    conflictos.append(
                        f"{restriccion} (ingredientes incompatibles: {', '.join(coincidencias)})"
                    )

        if conflictos:
            estado = "no_apto"
            detalle = "No apto por: " + "; ".join(conflictos)
        elif adaptables:
            estado = "adaptable"
            detalle = "Evaluar adaptación: " + "; ".join(adaptables)
        else:
            estado = "apto"
            detalle = "Compatible con las restricciones detectadas según ingredientes declarados."

        evaluados.append(
            {
                "id": plato.get("id", ""),
                "nombre": plato.get("nombre", ""),
                "categoria": plato.get("categoria", ""),
                "ingredientes": ingredientes,
                "estado_compatibilidad": estado,
                "detalle_evaluacion": detalle,
            }
        )

    return evaluados


def _recuperar_reglas_seguras(
    consulta: str,
    config: Configuracion | None = None,
) -> list[dict[str, Any]]:
    """Consulta rag_store.consultar_contexto(pregunta, config) y filtra inyección."""
    cfg = _obtener_config_segura(config)
    if cfg is None:
        return []

    raw_chunks = consultar_contexto(consulta, cfg)
    normalizados: list[dict[str, Any]] = []
    for chunk in raw_chunks or []:
        if isinstance(chunk, dict):
            contenido = str(chunk.get("contenido") or chunk.get("texto") or "")
            fuente = str(chunk.get("fuente") or "corpus")
            normalizados.append({"fuente": fuente, "contenido": contenido})

    return filtrar_fragmentos_seguros(normalizados)


def verificar_fundamentacion(respuesta: str, platos_evaluados: list[dict[str, Any]]) -> bool:
    """Verifica que los platos resaltados en negrita correspondan al catálogo evaluado."""
    if not respuesta.strip():
        return False
    nombres_validos = {
        normalizar_minusculas(str(p.get("nombre", "")))
        for p in platos_evaluados
        if p.get("nombre")
    }
    menciones_negrita = re.findall(r"\*\*([^*]{3,80})\*\*", respuesta)
    for mencion in menciones_negrita:
        m_norm = normalizar_minusculas(mencion)
        if m_norm in {
            "aptos",
            "no aptos",
            "adaptables",
            "recomendaciones",
            "reglas",
            "advertencia",
        }:
            continue
        if nombres_validos and not any(m_norm in nv or nv in m_norm for nv in nombres_validos):
            return False
    return True


def ejecutar_consulta_cocina(
    consulta: str,
    *,
    config: Configuracion | None = None,
    ruta_menu: str | Path | None = None,
    ruta_log_metricas: str | Path = "logs/metricas.jsonl",
) -> ResultadoConsultaCocina:
    """Ejecuta el flujo completo de consulta culinaria con seguridad, RAG, menú y métricas."""
    crono_total = Cronometro()
    crono_etapa = Cronometro()
    modelo_nombre = estado_modelo()

    validacion = validar_consulta_usuario(consulta)
    validacion_ms = crono_etapa.elapsed_ms()

    if not validacion.es_segura:
        registrar_metrica_jsonl(
            ruta_log_metricas,
            evento="consulta_cocina",
            latencia_ms=crono_total.elapsed_ms(),
            tokens_entrada=estimar_tokens(consulta),
            tokens_salida=0,
            modelo=modelo_nombre,
            estado="bloqueada_seguridad",
            latencias_etapas_ms={
                "validacion": validacion_ms,
                "rag": 0.0,
                "evaluacion_y_llm": 0.0,
            },
            extra={"motivo": validacion.motivo or "entrada_invalida"},
        )
        return ResultadoConsultaCocina(
            ok=False,
            respuesta="Consulta rechazada por políticas de validación o seguridad.",
            bloqueada_por_seguridad=True,
            motivo_bloqueo=validacion.motivo,
            fundamentada=True,
        )

    consulta_limpia = validacion.texto_limpio
    consulta_norm = normalizar_minusculas(consulta_limpia)
    restricciones = detectar_restricciones(consulta_norm)

    if not restricciones and not _es_consulta_culinaria(consulta_norm):
        msg_fuera_dominio = (
            "Esta consulta está fuera del dominio del asistente culinario. "
            "Solo puedo ayudarte con la carta de platos, ingredientes y restricciones alimentarias."
        )
        registrar_metrica_jsonl(
            ruta_log_metricas,
            evento="consulta_cocina",
            latencia_ms=crono_total.elapsed_ms(),
            tokens_entrada=estimar_tokens(consulta_limpia),
            tokens_salida=estimar_tokens(msg_fuera_dominio),
            modelo=modelo_nombre,
            estado="sin_informacion",
            latencias_etapas_ms={
                "validacion": validacion_ms,
                "rag": 0.0,
                "evaluacion_y_llm": 0.0,
            },
            extra={"motivo": "fuera_de_dominio"},
        )
        return ResultadoConsultaCocina(
            ok=False,
            respuesta=msg_fuera_dominio,
            restricciones_detectadas=[],
            fuentes=[],
            platos_evaluados=[],
            fundamentada=True,
        )

    crono_rag = Cronometro()
    fragmentos = _recuperar_reglas_seguras(consulta_limpia, config=config)
    fuentes = list(
        dict.fromkeys(str(f.get("fuente", "corpus")) for f in fragmentos if f.get("fuente"))
    )
    rag_ms = crono_rag.elapsed_ms()

    crono_eval = Cronometro()
    menu_path = Path(ruta_menu) if ruta_menu else RUTA_MENU_POR_DEFECTO
    platos_base = cargar_menu_base(menu_path)
    platos_eval = evaluar_platos_menu(platos_base, restricciones)

    mensajes = construir_mensajes(consulta_limpia, fragmentos, platos_eval)
    llm = get_llm()
    respuesta_llm = llm.invoke(mensajes)
    texto_respuesta = str(getattr(respuesta_llm, "content", respuesta_llm)).strip()

    fundamentada = verificar_fundamentacion(texto_respuesta, platos_eval)
    if not fundamentada:
        texto_respuesta = (
            "No fue posible validar que todos los platos citados correspondan al catálogo base "
            "verificado. Revisa los platos evaluados en el catálogo para evitar información no respaldada."
        )

    if not restricciones:
        texto_respuesta = (
            f"{texto_respuesta} "
            "(Nota: no se detectaron restricciones dietéticas ni alérgenos activos; "
            "el evaluador no filtra ingredientes libres arbitrarios fuera de las restricciones configuradas.)"
        ).strip()

    evaluacion_y_llm_ms = crono_eval.elapsed_ms()

    tokens_in = sum(estimar_tokens(str(getattr(m, "content", ""))) for m in mensajes)
    tokens_out = estimar_tokens(texto_respuesta)

    registrar_metrica_jsonl(
        ruta_log_metricas,
        evento="consulta_cocina",
        latencia_ms=crono_total.elapsed_ms(),
        tokens_entrada=tokens_in,
        tokens_salida=tokens_out,
        modelo=modelo_nombre,
        estado="ok",
        latencias_etapas_ms={
            "validacion": validacion_ms,
            "rag": rag_ms,
            "evaluacion_y_llm": evaluacion_y_llm_ms,
        },
        extra={
            "restricciones_count": len(restricciones),
            "fuentes_count": len(fuentes),
            "platos_evaluados_count": len(platos_eval),
            "fundamentada": fundamentada,
        },
    )

    return ResultadoConsultaCocina(
        ok=True,
        respuesta=texto_respuesta,
        restricciones_detectadas=restricciones,
        fuentes=fuentes,
        platos_evaluados=platos_eval,
        fundamentada=fundamentada,
    )