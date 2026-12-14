# Decisiones de Arquitectura y Diseño — Asistente Culinario RAG

## 1. Separar la evaluación determinista del catálogo de platos frente a la redacción con LLM
- **Estado:** Aceptada y vigente.
- **Contexto:** En consultas sobre alergias, celiaquía o dietas específicas, inventar o pasar por alto un ingrediente en un plato puede implicar un riesgo alimentario real.
- **Decisión:** Evaluar los 24 platos de `docs/menu_base.json` de forma explícita y determinista en `src/cadena_cocina.py` contra las restricciones y el corpus normativo, usando el modelo/respaldo para redactar y contextualizar la respuesta.
- **Alternativas descartadas:** Dejar toda la clasificación de aptitud exclusivamente en texto libre generado por el LLM sin chequeo estructurado sobre ingredientes.
- **Costo:** Requiere mantener normalizados los nombres de ingredientes en `docs/menu_base.json` y actualizar reglas si se suman restricciones nuevas.

## 2. Separar el corpus normativo (`docs/corpus/*.md`) del catálogo de platos (`docs/menu_base.json`)
- **Estado:** Aceptada y vigente.
- **Contexto:** Mezclar descripciones de recetas o platos dentro del corpus de reglas de cocina y alérgenos dificulta mantener el foco normativo y re-indexar cambios de carta.
- **Decisión:** Mantener en `docs/corpus/` exclusivamente los 5 documentos de reglas, sustituciones, alérgenos e intolerancias, y dejar los 24 platos en `docs/menu_base.json`.
- **Alternativas descartadas:** Colocar cada plato y su receta completa como un documento separado dentro de `docs/corpus/`.
- **Costo:** Se necesita coordinar el vocabulario de ingredientes entre ambos archivos para evitar discrepancias.

## 3. Indexación idempotente en ChromaDB con chunking acotado (`CHUNK_SIZE=600`, `CHUNK_OVERLAP=80`, `TOP_K=4`)
- **Estado:** Aceptada y vigente.
- **Contexto:** Re-ejecutar la indexación o consultar el corpus no debe duplicar fragmentos ni inflar el consumo de tokens o latencia.
- **Decisión:** Generar identificadores deterministas por fragmento (`hash` sobre fuente, índice y contenido) en ChromaDB persistente y usar `CHUNK_SIZE=600`, `CHUNK_OVERLAP=80` y `TOP_K=4`.
- **Alternativas descartadas:** Insertar todos los fragmentos sin comprobar existentes en cada corrida o usar fragmentos muy extensos sin solapamiento.
- **Costo:** Si se modifica un documento o regla, hay que verificar que el nuevo hash o actualización refleje el cambio en la colección.

## 4. Defensa en capas contra *prompt injection* y respaldo explícito en modo simulado/contingencia
- **Estado:** Aceptada y vigente.
- **Contexto:** Las entradas de usuario o fragmentos recuperados pueden contener intentos de ignorar reglas o consultar sin clave/cuota de API activa.
- **Decisión:** Aplicar validación de entrada/seguridad antes del procesamiento, separar roles de sistema y usuario, delimitar contexto y contar con modo simulado/respaldo explícito cuando no se usa el LLM real.
- **Alternativas descartadas:** Confiar únicamente en instrucciones del *system prompt* o fallar sin respaldo cuando el modelo externo no está disponible.
- **Costo:** Los patrones regex y filtros deben mantenerse equilibrados para bloquear ataques sin rechazar consultas legítimas de cocina.

## 5. Observabilidad estructurada en `logs/metricas.jsonl` sin exponer secretos
- **Estado:** Aceptada y vigente.
- **Contexto:** Diagnosticar latencias, consumo de tokens, costo estimado y eventos bloqueados requiere trazabilidad persistente sin filtrar credenciales.
- **Decisión:** Registrar cada consulta o evento relevante en `logs/metricas.jsonl` (montado en volumen en Docker) con marcas de tiempo, estado, modelo, latencias por etapa, tokens y costo estimado, excluyendo `.env` y secretos.
- **Alternativas descartadas:** Imprimir métricas solo en consola volátil o guardar registros sensibles/claves en texto plano.
- **Costo:** Requiere mantener `logs/*.jsonl` ignorado en Git y limpiar o rotar archivos de prueba cuando corresponda.