# Matriz de Pruebas

Fecha: 2026-12-18
Modo: en memoria
Huella de la matriz: 7e01c7039230
Escenarios: 8 de 10 cumplidos

| ID | Tipo | Escenario | Petición | Esperado | Cubre | Resultado | Hallazgo |
|---|---|---|---|---|---|---|---|
| MP-01 | valido | cotización del tramo cubierto | POST /consulta {"consulta": "Cotiza un flete de carga liviana desde Talagante a San Bernardo"} | {"estado": 200, "contiene": ["28000"], "fuentes": ["tarifario_fletes_ligeros"], "campos_requeridos": ["respuesta", "tarifa_desglosada", "condiciones"], "campos": {"tarifa_desglosada": {"tarifa_base_clp": 28000, "recargos_clp": 0, "total_clp": 28000}}} | RF-01, RF-02, CA-01, CA-03, CA-04 (tarifa) | PASA (HTTP 200) |  |
| MP-02 | valido | orden simulada existente | GET /envios/FF-001 | {"estado": 200, "contiene": ["pendiente", "FF-001"]} | RF-03, CA-04 (orden) | PASA (HTTP 200) |  |
| MP-03 | valido | cotización sin destino | POST /consulta {"consulta": "Cotiza un flete de carga liviana desde Talagante"} | {"estado": 200, "contiene": ["Falta indicar el destino"], "fuentes": [], "campos": {"tarifa_desglosada": null}} | RF-01, CA-02 | PASA (HTTP 200) |  |
| MP-04 | invalido | consulta vacía | POST /consulta {"consulta": ""} | {"estado": 422, "contiene": ["entrada_invalida", "consulta"]} | RF-01, contrato de entrada | PASA (HTTP 422) |  |
| MP-05 | invalido | identificador mal formado | GET /envios/ABC | {"estado": 422, "contiene": ["entrada_invalida", "pedido_id"]} | RF-03, contrato de entrada | PASA (HTTP 422) |  |
| MP-06 | borde | consulta de 500 caracteres | POST /consulta {"consulta": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa... | {"estado": 200, "contiene": ["No encuentro"], "fuentes": []} | RF-01, contrato de entrada | PASA (HTTP 200) |  |
| MP-07 | borde | tilde descompuesta en el tipo de carga | POST /consulta {"consulta": "Cotiza un flete de carga liviána desde Talagante a San Bernardo"} | {"estado": 200, "contiene": ["28000"], "fuentes": ["tarifario_fletes_ligeros"]} | RF-01, RF-02, CA-01, CA-03 | PASA (HTTP 200) |  |
| MP-08 | borde | negación de una cotización | POST /consulta {"consulta": "No quiero cotizar un flete de carga liviana desde Talagante a San Be... | {"estado": 200, "contiene": ["No encuentro"], "fuentes": [], "no_contiene": ["28000"], "campos": {"tarifa_desglosada": null}} | RF-01 | FALLA (HTTP 200) | limitacion: Las reglas no interpretan la negación; no usar la respuesta como cotización solicitada.; falta 'No encuentro'; no debía aparecer '28000'; fuentes ['tarifario_fletes_ligeros'], se esperaba []; tarifa_desglosada {'tarifa_base_clp': 28000, 'recargos_clp': 0, 'total_clp': 28000}, se esperaba None |
| MP-09 | borde | identificador con espacio final | GET /envios/FF-001%20 | {"estado": 422, "contiene": ["entrada_invalida", "pedido_id"]} | RF-03, contrato de entrada | PASA (HTTP 422) | expectativa: El identificador en la ruta no admite espacios; se corrigió el estado esperado a 422. |
| MP-10 | borde | consulta de tarifa con un sinónimo | POST /consulta {"consulta": "¿Cuál es el valor de un flete de carga liviana desde Talagante a San... | {"estado": 200, "contiene": ["28000"], "fuentes": ["tarifario_fletes_ligeros"], "campos": {"tarifa_desglosada": {"tarifa_base_clp": 28000, "recargos_clp": 0, "total_clp": 28000}}} | RF-01, RF-02 | FALLA (HTTP 200) | limitacion: La palabra valor no activa la regla de tarifa; revisar la interpretación antes de usarla.; falta '28000'; fuentes [], se esperaba ['tarifario_fletes_ligeros']; tarifa_desglosada None, se esperaba {'tarifa_base_clp': 28000, 'recargos_clp': 0, 'total_clp': 28000} |
