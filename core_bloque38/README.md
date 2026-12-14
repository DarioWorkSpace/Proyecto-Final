# Bloque 38 — Composición Multi-Servicio y Verificación

Documentación operativa y de verificación del stack aislado del **Bloque 38** para el **Asistente Culinario RAG**.

## Propósito y aislamiento
* Todo el material de este bloque se mantiene dentro de `core_bloque38/` para no alterar el núcleo del proyecto (`api/`, `src/`, `docs/`, `tests/`, `requirements.txt`) ni interferir con los stacks de otros bloques.
* Usa puertos distintos al servicio principal (`8080:8000` para la API y `8081:80` para la interfaz auxiliar), nombres de contenedor `core38-*` y persistencia local en `core_bloque38/data/`.

## Contenido de `core_bloque38/`
* `compose.yaml`: define los servicios `api` (con `healthcheck`) e `interfaz` (con `depends_on` en `condition: service_healthy`).
* `Dockerfile` y `.dockerignore`: construyen la imagen de la API desde la raíz (`..`) excluyendo archivos locales/sensibles.
* `interfaz/Dockerfile` e `interfaz/index.html`: segundo servicio web ligero sobre Nginx.
* `buscar_secretos.py`: revisa que `.env` esté excluido en `.gitignore` y busca patrones de secretos en el repositorio.
* `verificar_stack.py`: valida la estructura de `compose.yaml` y, con `--vivo`, comprueba los endpoints activos en `8080` y `8081`.
* `verificar_entrega.py`: comprueba los entregables del bloque y las secciones requeridas en `README.md`.
* `verificacion_cruzada.md`: registro de revisión cruzada (`VC-1` a `VC-6`).

## Requisitos
* Docker y Docker Compose activos.
* Python 3.12+ con el entorno virtual del proyecto para ejecutar los scripts de verificación.
* Archivos base en la raíz: `.env.example`, `.gitignore` y `requirements.txt`.

## Configuración
* Copia `.env.example` a `.env` si necesitas variables locales (`Copy-Item .env.example .env`) y verifica que `.env` permanezca ignorado por Git.
* Por defecto, `core_bloque38/compose.yaml` configura `ENTORNO=desarrollo`, `MODELO=simulado`, `PERMITIR_RESPALDO=1` y parámetros RAG (`CHUNK_SIZE=600`, `CHUNK_OVERLAP=80`, `TOP_K=4`) sin credenciales hardcodeadas.

## Cómo arrancar
Desde la raíz del proyecto:

```powershell
docker compose -f core_bloque38/compose.yaml up -d --build
docker compose -f core_bloque38/compose.yaml ps
```

## Cómo comprobar que funciona
* Salud de la API del bloque: `http://localhost:8080/salud` (y documentación en `http://localhost:8080/docs`).
* Interfaz auxiliar del bloque: `http://localhost:8081/`.
* Scripts de comprobación desde la raíz del proyecto:

```powershell
python core_bloque38/buscar_secretos.py
python core_bloque38/verificar_stack.py --vivo
python core_bloque38/verificar_entrega.py
```

## Cómo detener
```powershell
docker compose -f core_bloque38/compose.yaml down
```

## Problemas frecuentes
* Puerto ya en uso: si 8080 o 8081 están ocupados, revisa qué contenedor o proceso los usa o detén instancias previas antes de volver a levantar.

* Servicio interfaz esperando a api: interfaz aguarda a que api pase su healthcheck (service_healthy); si tarda o falla, revisa los logs con 
```powershell
docker compose -f core_bloque38/compose.yaml logs api.
```
* Intentos de subir .env o claves: confirma que .env no aparezca en git status y corre 
```powershell 
python core_bloque38/buscar_secretos.py.
```