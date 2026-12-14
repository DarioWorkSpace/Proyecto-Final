# Guion de Defensa Técnica — Asistente Culinario RAG

## 1. Problema
* **Dominio:** Asistente de recomendación culinaria orientado a evaluar platos y menús frente a alergias alimentarias, intolerancias, celiaquía, dietas específicas (como vegetariana o vegana) y preferencias.
* **Por qué importa:** En el ámbito alimentario, inventar un ingrediente, omitir una restricción o caer en falsos positivos/negativos por nombres compuestos puede afectar directamente la seguridad o la utilidad de la recomendación.
* **Solución:** Combinar recuperación normativa con ChromaDB sobre reglas culinarias y un catálogo estructurado de 24 platos (`docs/menu_base.json`) evaluado de forma determinista, expuesto mediante FastAPI y apoyado por `demo.html`.

## 2. Arquitectura
* **Catálogo y reglas:** 5 documentos normativos en `docs/corpus/` (celiaquía/gluten, dieta vegana, vegetarianismo/lácteos/lactosa/huevo, alérgenos como maní/frutos secos/mariscos/pescados, y sustituciones/técnicas de cocina) separados del menú base de 24 platos en `docs/menu_base.json`.
* **RAG idempotente:** Fragmentación controlada (`CHUNK_SIZE=600`, `CHUNK_OVERLAP=80`, `TOP_K=4`) con identificadores deterministas para evitar duplicados al re-indexar.
* **Seguridad y resiliencia:** Validación de entrada con Pydantic, bloqueo de patrones sospechosos / *prompt injection*, separación de roles/contexto y modo simulado/respaldo cuando no se utiliza o no está disponible el LLM externo.
* **API, interfaz y observabilidad:** Endpoints FastAPI (`GET /salud`, `GET /menu`, `POST /consultas`), interfaz `demo.html` con selección múltiple, despliegue con Docker Compose y volúmenes persistentes para `chroma_db` y `logs/metricas.jsonl`.

## 3. Riesgos y límites
* **Riesgos clave:** Clasificación errónea por ingredientes compuestos o sinónimos (ej. `leche de coco`, `quesillo`, `choritos`, `vacuno`, `avena`), intentos de *prompt injection*, exposición de secretos o archivos generados, y fallos o falta de cuota del modelo externo.
* **Límites explícitos:** No certifica ausencia total de contaminación cruzada en cocina real ni cubre todas las alergias o condiciones médicas posibles, el modo simulado prioriza respaldo determinista sobre redacción libre, y no reemplaza asesoría médica o nutricional.

## 4. Demo (máx. 5 minutos)
1. **Entorno y estado (`GET /salud` y `demo.html`):** Mostrar el servicio corriendo y la interfaz `demo.html` conectada a la API.
2. **Consulta válida con restricciones (`POST /consultas`):** Seleccionar restricciones combinables (por ejemplo, `sin_gluten` y `sin_mariscos`), mostrar la evaluación de platos (`apto`, `adaptable`, `no_apto`) y las fuentes/contexto consultados.
3. **Bloqueo de seguridad:** Enviar un intento de *prompt injection* o instrucción para ignorar restricciones y mostrar el rechazo controlado (`403` / bloqueo previo) sin alterar las reglas.
4. **Observabilidad (`logs/metricas.jsonl`):** Mostrar cómo queda registrada la ejecución en `logs/metricas.jsonl` con marcas de tiempo, latencias por etapa, tokens y costo estimado.

## 5. Cierre
* **Estado verificado:** Suite de pruebas (`pytest -v`) aprobada sin llamadas reales al LLM, despliegue en Docker Compose y control de versiones en `main`.
* **Próximo paso final:** Completar la grabación del video demostrativo (máximo 5 minutos), enlazarlo en `README.md` y dejar el repositorio limpio para la entrega.

---

## Tabla de diapositivas sugerida

| Diapositiva | Título / Tema | Contenido principal |
| :--- | :--- | :--- |
| **1** | Portada y problema culinario | Objetivo del Asistente Culinario RAG, restricciones dietéticas/alérgenos y por qué se requiere precisión y seguridad. |
| **2** | Corpus normativo y catálogo de 24 platos | Separación entre reglas (`docs/corpus/*.md`) y menú (`docs/menu_base.json`), ingredientes normalizados y casos aptos vs. con interferencia. |
| **3** | Arquitectura y RAG idempotente | Flujo con FastAPI, ChromaDB, chunking (`600`/`80`, `k=4`), idempotencia, modo simulado/respaldo y `demo.html`. |
| **4** | Seguridad, validaciones y observabilidad | Defensa contra *prompt injection*, validación Pydantic, errores uniformes y registro en `logs/metricas.jsonl` + Docker. |
| **5** | Riesgos, limitaciones y cierre | Matriz de riesgos, límites explícitos del sistema, pruebas (`pytest`) y enlace al video demostrativo. |