# Bitácora de Avance — Proyecto Final (Gate 3)

- **Dominio:** Asistente de recomendación culinaria con restricciones dietéticas, alérgenos y preferencias.
- **Paso 0 (Completado):** Estructura de carpetas (`api/`, `docs/corpus/`, `src/`, `tests/`, `logs/`), `.gitignore`, `.env.example` y entorno virtual inicial.
- **Paso 1 (En cierre / Validado):**
  - **Arquitectura y módulos base (`src/`):**
    - `src/__init__.py`: define `src/` como paquete de Python para importaciones limpias (`from src...`).
    - `src/config.py`: centraliza rutas, configuración y variables del entorno en un único punto.
    - `src/rag_store.py`: fragmenta los documentos `.md`, aplica indexación idempotente en ChromaDB (evitando duplicados al re-ejecutar) y recupera fragmentos relevantes según la consulta.
  - **Corpus de reglas (`docs/corpus/*.md`, 5 archivos):** Se descartó `recetas_base_seguras.md` para dejar el corpus enfocado exclusivamente en reglas, ingredientes y alérgenos:
    - `celiacos_sin_gluten.md`: cereales/condimentos con gluten o TACC, sustitutos seguros y prevención de contaminación cruzada.
    - `vegano_plant_based.md`: exclusión de origen animal, proteínas/bases vegetales y reemplazos sin derivados animales.
    - `vegetariano_lacteos_huevo.md`: diferencia entre vegetariano y vegano, control de huevo y distinción entre intolerancia a la lactosa y alergia a lácteos.
    - `alergenos_mani_frutos_secos_mariscos.md`: riesgos directos/ocultos y precauciones para maní, frutos secos, mariscos y pescados.
    - `sustituciones_y_tecnicas_cocina.md`: reemplazos prácticos de harinas/espesantes, salsas (como soya convencional por tamari sin gluten), aderezos y bases cremosas.
  - **Catálogo de menú (`docs/menu_base.json`, 24 platos):** Lista normalizada por ingredientes en minúsculas con opciones aptas y con interferencia para distintos perfiles:
    - *Entradas:* Crema de Zapallo Asado y Jengibre; Ceviche Clásico de Reineta con Choclo y Camote; Bruschetta con Pesto Tradicional de Albahaca y Nueces; Ensalada Tibia de Porotos Negros, Choclo y Palta; Camarones Salteados al Ajillo con Perejil; Caprese de Tomate, Quesillo y Albahaca.
    - *Fondos:* Bowl de Quinoa, Garbanzos Especiados y Palta; Salteado Oriental de Tofu y Vegetales con Arroz; Lomo Saltado Tradicional con Papas y Arroz; Curry Cremoso de Lentejas y Leche de Coco con Arroz; Pasta con Pollo y Salsa Alfredo; Tortilla Española de Papas, Espinaca y Cebolla; Guiso de Garbanzos con Espinaca y Comino; Risotto Cremoso de Champiñones y Queso Parmesano; Cazuela Marina de Choritos y Reineta con Papas; Salmón a la Plancha con Puré de Zapallo y Espinaca.
    - *Acompañamientos:* Arroz Pilaf con Almendras Tostadas y Perejil; Puré Rústico de Papas con Leche y Mantequilla; Vegetales Asados con Semillas de Girasol y Hierbas; Papas Doradas al Romero con Aceite de Oliva.
    - *Postres:* Pudín de Chía y Leche de Coco con Frutos Rojos; Brownie de Cacao y Mantequilla de Maní; Mousse Vegano de Cacao y Palta con Semillas de Calabaza; Parfait de Yogur Natural con Avena y Almendras.
  - **Validación RAG:** Indexación limpia de 5 documentos y 11 fragmentos con idempotencia verificada (0 agregados y 11 omitidos en segunda corrida) y pruebas de recuperación por consulta.
    - Comando de prueba ejecutado en consola:
      `python -c "from src.config import cargar_configuracion; from src.rag_store import indexar_corpus_idempotente, consultar_contexto; cfg = cargar_configuracion(); print('1ra vez:', indexar_corpus_idempotente(cfg)); print('2da vez:', indexar_corpus_idempotente(cfg)); print('Consulta:', consultar_contexto('intolerancia lactosa mariscos sin gluten', cfg))"`
- **Siguiente paso:** Paso 2 — Pendiente de autorización del usuario.