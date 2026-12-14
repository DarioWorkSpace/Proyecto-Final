# Asistente Culinario RAG

API y núcleo modular en Python y FastAPI para consultar opciones de menú y reglas dietéticas (celiaquía/sin gluten, veganismo, vegetarianismo, intolerancia a la lactosa, alergias a lácteos/huevo, maní, frutos secos y mariscos/pescados) con control de *prompt injection*, evaluación determinista del catálogo de 24 platos, verificación de fundamentación y observabilidad en `.jsonl`.

---------------------------------------------

## Arquitectura del proyecto

```text
Proyecto-Final/
├── api/
│   ├── main.py          # Endpoints FastAPI (/salud, /menu, /consultas) y /docs
│   ├── esquemas.py      # Contratos Pydantic de entrada, salida y error
│   └── errores.py       # Manejadores uniformes de error sin exponer trazas
├── src/
│   ├── config.py        # Carga y validación de configuración desde entorno
│   ├── rag_store.py     # Chunking, indexación idempotente en ChromaDB y búsqueda
│   ├── prevencion_prompt_inyection.py  # Validación de entrada y filtro de chunks
│   ├── cadena_cocina.py # Detección de restricciones, menú, fundamentación y flujo
│   ├── prompts.py       # Mensajes separados de sistema y usuario
│   ├── llm.py           # Cliente Gemini con modo simulado / respaldo explícito
│   ├── metricas.py      # Latencias por etapa, tokens, costo estimado y log JSONL
│   └── utilidades.py    # Carga y normalización del menú base
├── core_bloque34/       # Ficha de diseño funcional y verificadores del Bloque 34
├── core_bloque36/       # Casos válidos/inválidos, cliente HTTP y registro de pruebas
├── core_bloque38/       # Stack aislado (API :8080 / interfaz :8081), scripts y capturas
├── docs/
│   ├── corpus/          # 5 documentos de reglas dietéticas y alérgenos (.md)
│   ├── menu_base.json   # Catálogo normalizado de 24 platos
│   ├── avance.md        # Bitácora de avance del proyecto
│   ├── decisiones.md    # Decisiones técnicas y de diseño
│   ├── limitaciones.md  # Limitaciones explícitas del sistema
│   ├── matriz_riesgos.md # Matriz de riesgos y mitigaciones
│   ├── matriz_pruebas.md # Escenarios de prueba válidos, inválidos y de borde
│   ├── revision_alcance.md # Alcance MVP/Gate 3 y exclusiones
│   ├── api.md           # Referencia de endpoints, códigos HTTP y ejemplos
│   ├── defensa.md       # Guion de defensa técnica y diapositivas
│   └── demo_respaldo.md # Comandos y escenarios de respaldo para la demo
├── tests/               # Pruebas unitarias y de API con pytest
├── demo.html            # Interfaz web de prueba con selección múltiple
├── Dockerfile
├── compose.yml
└── requirements.txt
 ```
---------------------------------------------

## Flujo de una consulta

```text
Cliente (POST /consultas)
   │
   ▼
[1] Validación Pydantic + Filtro anti-prompt injection (si falla -> 403 / 422 + log)
   │
   ▼
[2] Detección de restricciones + Recuperación RAG (ChromaDB) + Filtro de chunks
   │
   ▼
[3] Evaluación de 24 platos (apto / adaptable / no_apto) + Construcción de prompts
   │
   ▼
[4] Invocación LLM (o respaldo determinista) + Verificación de fundamentación
   │
   ▼
[5] Registro en logs/*.jsonl (latencias por etapa, tokens, costo) + Respuesta JSON
```
---------------------------------------------

## Detalles del Flujo de una consulta

1. **Validación y seguridad de entrada:** la petición llega a `POST /consultas`, se valida con Pydantic y pasa por los controles anti-*prompt injection*. Si se rechaza, devuelve el error correspondiente y registra el evento bloqueado en `logs/*.jsonl`.
2. **Detección de restricciones y recuperación RAG:** se identifican las restricciones dietéticas o alérgenos presentes en la consulta, se consultan los fragmentos relevantes en ChromaDB y se filtran posibles inyecciones en los chunks recuperados.
3. **Evaluación del catálogo y armado de prompts:** se evalúan los 24 platos del menú (`apto`, `adaptable` o `no_apto`) y se arman los mensajes de sistema y usuario con contexto delimitado.
4. **Generación y control de fundamentación:** se invoca el modelo configurando la respuesta o usando el respaldo determinista cuando corresponde, y se verifica que los platos mencionados estén respaldados por el catálogo evaluado.
5. **Observabilidad y respuesta:** se registran latencias por etapa (`validacion`, `rag`, `evaluacion_y_llm`), latencia total, tokens de entrada/salida y costo estimado en `logs/*.jsonl`, y se devuelve la respuesta estructurada al cliente.

---------------------------------------------

## Decisiones técnicas y parámetros

* **Técnica (Cadena + RAG):** combinar recuperación sobre el corpus de reglas dietéticas con evaluación explícita del catálogo de 24 platos y chequeo de fundamentación permite aplicar criterios consistentes y reducir respuestas fuera de contexto o no respaldadas.
* **Modelos y modo de ejecución:** la configuración se controla por entorno (`MODELO=simulado` o `real`, `MODELO_CHAT=gemini-2.5-flash`, `MODELO_EMBEDDINGS=gemini-embedding-001`), facilitando pruebas repetibles y despliegue seguro sin incrustar claves en el código.
* **`CHUNK_SIZE=600` y `CHUNK_OVERLAP=80`:** un tamaño de 600 caracteres permite mantener reglas o sustituciones completas dentro de un mismo fragmento, mientras que el solapamiento de 80 caracteres conserva el contexto entre cortes contiguos.
* **`TOP_K=4`:** recuperar los 4 fragmentos más relevantes entrega suficiente contexto normativo por consulta sin sobrecargar el prompt ni disparar el consumo de tokens.

---------------------------------------------

## Instalación y ejecución

### 1. Configurar variables de entorno

Copia `.env.example` a `.env` y define tus variables de entorno (mantén `.env` fuera de Git y nunca subas claves reales):

```powershell
Copy-Item .env.example .env
```
---------------------------------------------

## Ejecutar con Docker Compose (recomendado para despliegue)
```powershell
docker compose up --build
```
* **Documentación interactiva de la API:** http://localhost:8000/docs
* **Endpoint de salud:** http://localhost:8000/salud
* **Los directorios ./chroma_db y ./logs quedan montados como volúmenes para persistir el índice vectorial y los registros .jsonl.**

---------------------------------------------

## Ejecutar en local y correr pruebas

**Para creacion de entorno virtual :**
```powershell
python -m venv .venv
```
**Para levantar el entorno virtual :**
```powershell
.\.venv\Scripts\Activate.ps1
```
**Para instalar dependencias :**
```powershell
pip install -r requirements.txt
```
**Para ejecutar las pruebas :**
```powershell
python -m pytest -v
```
**Para ejecutar la API :**
```powershell
uvicorn api.main:app --reload
```
---------------------------------------------

## Observabilidad 
Observabilidad (R12): cada consulta agrega una línea en logs/metricas.jsonl con timestamp, evento, estado, modelo, latencia_ms, latencias_etapas_ms (validacion, rag, evaluacion_y_llm), tokens_entrada, tokens_salida, tokens_total y costo_estimado_usd, sin exponer secretos.

---------------------------------------------

## Incorporación extra

 **Interfaz web de Prueba (`demo.html`):** permite combinar restricciones dietéticas mediante checkboxes, generar o editar consultas, probar el bloqueo de seguridad y revisar el detalle de los 24 platos (requiere la API activa en `http://localhost:8000`).

 ---------------------------------------------

## Video demostrativo (máx. 5 minutos)
* **Enlace:** (pendiente de agregar al grabar)
* **Contenido:** uso de `demo.html` / API con restricciones, bloqueo de seguridad y revisión de `logs/metricas.jsonl`.

## Documentación
* [Bitácora de avance](docs/avance.md)
* [Decisiones técnicas](docs/decisiones.md)
* [Limitaciones conocidas](docs/limitaciones.md)
* [Matriz de riesgos](docs/matriz_riesgos.md)
* [Matriz de pruebas](docs/matriz_pruebas.md)
* [Referencia de API](docs/api.md)
* [Guion de defensa](docs/defensa.md)
* [Respaldo de demo](docs/demo_respaldo.md)
* [Ficha de diseño funcional](core_bloque34/ficha_diseño_funcional.md)




