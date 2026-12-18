# Registro de pruebas de la API
Fecha: 2026-12-18
Servicio probado: http://127.0.0.1:18766 (cliente: httpx2)
Resultado: 14 de 14 casos cumplidos

| Caso | Descripción | Petición | Esperado | Obtenido | Resultado |
|---|---|---|---|---|---|
| V-01 | cotizacion de carga liviana simulada | POST /consulta {"consulta": "Cotiza un flete de carga l... | 200 | 200 | PASA |
| V-02 | consulta sin informacion disponible | POST /consulta {"consulta": "Venden cajas de carton?"} | 200 | 200 | PASA |
| V-03 | estado de una orden existente | GET /envios/FF-001 | 200 | 200 | PASA |
| V-04 | comprobacion de salud | GET /salud | 200 | 200 | PASA |
| I-01 | falta el campo consulta | POST /consulta {} | 422 | 422 | PASA |
| I-02 | pregunta vacia | POST /consulta {"consulta": ""} | 422 | 422 | PASA |
| I-03 | pregunta solo con espacios | POST /consulta {"consulta": "   "} | 422 | 422 | PASA |
| I-04 | pregunta de 600 caracteres | POST /consulta {"consulta": "aaaaaaaaaaaaaaaaaaaaaaaaaa... | 422 | 422 | PASA |
| I-05 | pregunta con tipo incorrecto | POST /consulta {"consulta": 123} | 422 | 422 | PASA |
| I-06 | cuerpo que no es JSON valido | POST /consulta {"consulta":  | 422 | 422 | PASA |
| I-07 | identificador de pedido mal formado | GET /envios/ABC | 422 | 422 | PASA |
| I-08 | pedido que no existe | GET /envios/FF-999 | 404 | 404 | PASA |
| I-09 | metodo no permitido | GET /consulta | 405 | 405 | PASA |
| I-10 | ruta que no existe | GET /ruta-inexistente | 404 | 404 | PASA |
