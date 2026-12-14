# Verificación Cruzada — Bloque 38

* **Proyecto:** Asistente Culinario RAG
* **Fecha:** 2026-12-14
* **Entorno de pruebas:** Docker Compose aislado en `core_bloque38/` (`8080` API / `8081` interfaz)

| ID | Criterio revisado | Hallazgo | Decisión | Motivo |
| :--- | :--- | :--- | :--- | :--- |
| **VC-1** | Composición multi-servicio (`api` + `interfaz`) sin colisión con el stack principal | Sin hallazgos | aceptado | Se usa `core_bloque38/compose.yaml` con puertos `8080` y `8081` y nombres de contenedor `core38-*`. |
| **VC-2** | Dependencia de arranque ordenada con `healthcheck` y `service_healthy` | Sin hallazgos | aceptado | `interfaz` depende de `api` con `condition: service_healthy`. |
| **VC-3** | Imágenes sin `:latest` y contexto limpio con `.dockerignore` | Sin hallazgos | aceptado | Imágenes base fijadas (`python:3.12-slim`, `nginx:1.27-alpine`) y exclusiones configuradas. |
| **VC-4** | Gestión segura de configuración y ausencia de secretos en el repositorio | Sin hallazgos | aceptado | `.env` excluido en `.gitignore`, plantilla `.env.example` presente y chequeo con `buscar_secretos.py`. |
| **VC-5** | Documentación en `README.md` con las 6 secciones requeridas | Sin hallazgos | aceptado | Incluye `Requisitos`, `Configuración`, `Cómo arrancar`, `Cómo comprobar que funciona`, `Cómo detener` y `Problemas frecuentes`. |
| **VC-6** | Aislamiento respecto al código núcleo y entregables de bloques anteriores | Sin hallazgos | aceptado | Todo el material específico del Bloque 38 reside en `core_bloque38/` sin alterar `api/`, `src/` ni `requirements.txt`. |