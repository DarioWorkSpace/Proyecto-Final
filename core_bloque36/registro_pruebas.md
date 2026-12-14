# Registro de pruebas de la API
Fecha: 2026-12-14
Servicio probado: http://127.0.0.1:8000 (cliente: httpx)
Resultado: 12 de 12 casos cumplidos

| Caso | Descripción | Petición | Esperado | Obtenido | Resultado |
|---|---|---|---|---|---|
| V-01 | CA-01: comprobación de salud del servicio | GET /salud | 200 | 200 | PASA |
| V-02 | CA-01: consulta del catálogo base de platos | GET /menu | 200 | 200 | PASA |
| V-03 | CA-02: consulta culinaria válida apta para celíacos | POST /consultas {"consulta": "¿Qué opciones aptas para c... | 200 | 200 | PASA |
| V-04 | CA-02: consulta válida sin coincidencias directas en catálogo | POST /consultas {"consulta": "¿Tienen sushi vegano de pu... | 200 | 200 | PASA |
| I-01 | CA-03: falta campo obligatorio consulta en POST /consultas | POST /consultas {} | 422 | 422 | PASA |
| I-02 | CA-03: consulta vacía o solo espacios en POST /consultas | POST /consultas {"consulta": "   "} | 422 | 422 | PASA |
| I-03 | CA-03: consulta demasiado larga (> 800 caracteres) | POST /consultas {"consulta": "aaaaaaaaaaaaaaaaaaaaaaaaaa... | 422 | 422 | PASA |
| I-04 | CA-03: tipo equivocado en consulta (número en lugar de texto) | POST /consultas {"consulta": 12345} | 422 | 422 | PASA |
| I-05 | CA-03: cuerpo que no es JSON válido en POST /consultas | POST /consultas {"consulta": "sin cerrar | 422 | 422 | PASA |
| I-06 | CA-03: recurso o subruta inexistente (404) | GET /menu/plato-inexistente-9999 | 404 | 404 | PASA |
| I-07 | CA-03: método HTTP no permitido en /consultas (405) | GET /consultas | 405 | 405 | PASA |
| I-08 | CA-03: ruta inexistente en el servicio (404) | GET /ruta-que-no-existe | 404 | 404 | PASA |
