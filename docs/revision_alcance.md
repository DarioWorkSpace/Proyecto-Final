# Revisión de Alcance — Asistente Culinario RAG

## 1. Alcance incluido en el MVP / Gate 3
* Evaluación del catálogo de **24 platos** (`docs/menu_base.json`) clasificados en `apto`, `adaptable` y `no_apto`.
* Recuperación normativa idempotente en **ChromaDB** (`src/rag_store.py`) sobre **5 documentos** en `docs/corpus/*.md` (`CHUNK_SIZE=600`, `CHUNK_OVERLAP=80`, `TOP_K=4`).
* API en **FastAPI** (`api/main.py`) con `/salud`, `/menu` y `/consultas`, errores uniformes (`api/errores.py`) y pruebas con `pytest` (`tests/`).
* Defensa contra *prompt injection* (`src/prevencion_prompt_inyection.py`), verificación de fundamentación, modo respaldo/simulado (`src/llm.py`), interfaz `demo.html`, despliegue con Docker Compose (`compose.yml`) y registro en `logs/metricas.jsonl`.

## 2. Alcance excluido y límites explícitos
* No garantiza ausencia de trazas o contaminación cruzada en preparación real.
* No reemplaza diagnóstico médico ni indicación nutricional profesional.
* No cubre de forma exhaustiva todas las alergias o condiciones clínicas del mundo real (`docs/limitaciones.md`).

## 3. Trazabilidad con ficha e hitos
* Alineado con `core_bloque34/ficha_diseño_funcional.md` y `docs/diagrama_arquitectura.png`.
* Cubre los hitos de base RAG, cadena culinaria/seguridad/métricas, API/pruebas/Docker y cierre documental/demostrativo.