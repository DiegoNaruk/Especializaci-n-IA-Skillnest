# Matriz de Pruebas

Fecha: 2026-12-18
Modo: en memoria
Huella de la matriz: 057bbf6da501
Escenarios: 6 de 6 cumplidos

| ID | Tipo | Escenario | Petición | Esperado | Cubre | Resultado | Hallazgo |
|---|---|---|---|---|---|---|---|
| MP-01 | valido | cotización en mayúsculas y con espacios exteriores | POST /consulta {"consulta": "  COTIZA UN FLETE DE CARGA LIVIANA DESDE TALAGANTE A SAN BERNARDO  "} | {"estado": 200, "contiene": ["28000"], "fuentes": ["tarifario_fletes_ligeros"], "campos_requeridos": ["respuesta", "tarifa_desglosada", "condiciones"], "campos": {"tarifa_desglosada": {"tarifa_base_clp": 28000, "recargos_clp": 0, "total_clp": 28000}}} | RF-01, RF-02, RF-03, CA-01, CA-03, CA-04 | PASA (HTTP 200) |  |
| MP-02 | invalido | cuerpo sin el campo consulta | POST /consulta {} | {"estado": 422, "contiene": ["entrada_invalida", "consulta"]} | RF-01 | PASA (HTTP 422) |  |
| MP-03 | borde | consulta de 501 caracteres | POST /consulta {"consulta": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa... | {"estado": 422, "contiene": ["entrada_invalida", "consulta", "500"]} | RF-01 | PASA (HTTP 422) |  |
| MP-04 | borde | orden bien formada que no existe | GET /envios/FF-999 | {"estado": 404, "contiene": ["no_encontrado"]} | RF-03 | PASA (HTTP 404) |  |
| MP-05 | invalido | consulta compuesta solo de espacios | POST /consulta {"consulta": "     "} | {"estado": 422, "contiene": ["entrada_invalida", "consulta"]} | RF-01 | PASA (HTTP 422) |  |
| MP-06 | valido | orden simulada FF-001 | GET /envios/FF-001 | {"estado": 200, "contiene": ["FF-001", "pendiente"], "campos": {"pedido_id": "FF-001", "estado": "pendiente", "simulado": true}} | RF-03, CA-04 | PASA (HTTP 200) |  |
