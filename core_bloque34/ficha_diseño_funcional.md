# Ficha de Diseño Funcional — Asistente Culinario RAG

## 1. Problema de negocio y alcance
* **Dominio:** Consulta de menú y reglas de seguridad alimentaria para comensales con alergias, intolerancias, celiaquía, dietas vegetarianas/veganas y preferencias culinarias (como ingredientes específicos o preparaciones).
* **Problema:** En recomendaciones alimentarias, omitir un alérgeno, confundir un ingrediente compuesto (por ejemplo, *"leche de coco"* frente a lácteos animales) o responder sin respaldo en el menú puede generar riesgos sanitarios o respuestas engañosas.
* **Alcance del MVP / Gate 3:**
  * Evaluación del catálogo normalizado de **24 platos** (`docs/menu_base.json`) across entradas, fondos, acompañamientos y postres.
  * Recuperación normativa idempotente en **ChromaDB** sobre **5 documentos** de reglas y sustituciones (`docs/corpus/*.md`).
  * API REST en **FastAPI** (`GET /salud`, `GET /menu`, `POST /consultas`), interfaz web (`demo.html`) con consulta libre y bloqueo de restricciones, despliegue con **Docker Compose** y registro de métricas en `logs/metricas.jsonl`.
* **Fuera de alcance / límites explícitos:** No certifica ausencia total de trazas o contaminación cruzada en cocina real, no cubre todas las alergias o condiciones médicas existentes y no reemplaza asesoría médica o nutricional (`docs/limitaciones.md`).

## 2. Requerimientos funcionales y no funcionales
* **Funcionales:**
  * Validar y sanitizar consultas de entrada (`POST /consultas`) y filtrar intentos de *prompt injection* tanto en la consulta como en fragmentos recuperados (`src/prevencion_prompt_inyection.py`).
  * Detectar restricciones dietéticas y alérgenos (`celiaquia_gluten`, `vegano`, `vegetariano`, `intolerancia_lactosa`, `alergia_lacteos`, `alergia_huevo`, `mani`, `frutos_secos`, `mariscos_pescados`) y consultar el corpus en ChromaDB (`src/rag_store.py`).
  * Clasificar los 24 platos en `apto`, `adaptable` o `no_apto` (`src/cadena_cocina.py`) y verificar que los platos citados en la respuesta estén respaldados por el catálogo evaluado (`verificar_fundamentacion`).
  * Permitir consultas abiertas y selección/bloqueo de restricciones desde `demo.html` y `/docs`.
* **No funcionales:**
  * **Seguridad y privacidad:** Sin exponer secretos ni trazas internas en respuestas de error (`api/errores.py`) ni guardar prompts sensibles o credenciales en `logs/metricas.jsonl` (`src/metricas.py`).
  * **Idempotencia y persistencia:** Re-indexación sin duplicados en ChromaDB (`CHUNK_SIZE=600`, `CHUNK_OVERLAP=80`, `TOP_K=4`) y persistencia mediante volúmenes en `compose.yml`.
  * **Resiliencia:** Soporte para modo simulado / respaldo explícito (`MODELO=simulado` o `PERMITIR_RESPALDO=1`) cuando no se utiliza o no está disponible el modelo externo.

## 3. Arquitectura de la solución
* **Capa de API (`api/`):** `api/main.py` expone `/salud`, `/menu` y `/consultas` con CORS habilitado; `api/esquemas.py` define contratos Pydantic; `api/errores.py` estandariza respuestas de error (`403`, `422`, `500`, `503`).
* **Núcleo RAG y cadena culinaria (`src/`):** `config.py`, `rag_store.py`, `prevencion_prompt_inyection.py`, `cadena_cocina.py`, `prompts.py`, `llm.py`, `metricas.py` y `utilidades.py`.
* **Conocimiento y datos (`docs/`):** `docs/corpus/*.md` (5 reglas) y `docs/menu_base.json` (24 platos), además de documentación de soporte (`api.md`, `decisiones.md`, `limitaciones.md`, `matriz_riesgos.md`, `matriz_pruebas.md`, `avance.md`, `defensa.md`, `demo_respaldo.md`).
* **Interfaz y despliegue:** `demo.html`, `Dockerfile`, `compose.yml`, `.env.example` y `.gitignore`.

## 4. Criterios de aceptación
* **CA-01 (Salud y catálogo):** `GET /salud` responde `200 OK` sin exponer secretos y `GET /menu` devuelve los 24 platos normalizados (con soporte de filtro por categoría).
* **CA-02 (Evaluación y fundamentación):** `POST /consultas` con restricciones válidas devuelve `200 OK`, evalúa los 24 platos (`apto`, `adaptable`, `no_apto`) y pasa la verificación de fundamentación.
* **CA-03 (Seguridad y errores uniformes):** Entradas vacías o inválidas devuelven `422` y los intentos de *prompt injection* devuelven `403` con estado `bloqueada` y estructura uniforme sin trazas internas.
* **CA-04 (RAG idempotente y respaldo):** Re-ejecutar la indexación no agrega duplicados, y las pruebas con `pytest` pasan sin requerir llamadas reales al LLM externo.
* **CA-05 (Observabilidad y contenedores):** Cada consulta registra métricas (`latencias_etapas_ms`, tokens, costo estimado, estado) en `logs/metricas.jsonl` y el servicio levanta con `docker compose` persistiendo `chroma_db` y `logs`.

## 5. Plan de construcción por hitos
1. **Hito 1 — Base, corpus y RAG idempotente:** Estructura del repositorio, 5 documentos en `docs/corpus/`, catálogo de 24 platos en `docs/menu_base.json` y carga/búsqueda en ChromaDB (`src/rag_store.py`).
2. **Hito 2 — Cadena culinaria, seguridad y métricas:** Detección de restricciones, evaluación de platos, defensa anti-*prompt injection*, verificación de fundamentación, respaldo simulado y registro JSONL (`src/`).
3. **Hito 3 — API, pruebas y contenedorización:** Endpoints FastAPI (`api/`), suite `pytest` (`tests/`) y despliegue con `Dockerfile` y `compose.yml`.
4. **Hito 4 — Interfaz, documentación y cierre Gate 3:** `demo.html` con consulta libre y bloqueos, documentación en `docs/` y `README.md`, video demostrativo (máx. 5 min) y commit/push final en `main`.