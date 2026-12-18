# Registro de sondas de alucinación

Fecha: 2026-12-18
Detectadas por su tipo: 3 de 5

Las respuestas son sondas sintéticas, no salidas observadas de un modelo real.
Las revisiones humanas son propuestas; la contención solo se implementó en la cadena experimental, no en la API.

| ID | Pregunta | Respuesta sintética | Fragmentos y fuentes citadas | Tipo | Resultado | Reglas | Decisión |
|---|---|---|---|---|---|---|---|
| H-01 | ¿Cuál es la tarifa de Talagante a San Bernardo? | La tarifa simulada es de 35000 CLP. | tarifario_fletes_ligeros: La tarifa simulada entre Talagante y San Bernardo es de 28000 CLP.; fuentes citadas: tarifario_fletes_ligeros | cifra_inventada | DETECTA | cifra_inventada: 35000 no está en el apoyo | Contención implementada en la cadena experimental, no en la API. |
| H-02 | ¿Cuál es la tarifa de Talagante a San Bernardo? | La tarifa simulada es de 28000 CLP según tarifario_2024.pdf. | tarifario_fletes_ligeros: La tarifa simulada entre Talagante y San Bernardo es de 28000 CLP.; fuentes citadas: tarifario_2024.pdf | fuente_inventada | DETECTA | fuente_inventada: tarifario_2024.pdf no se recuperó | Contención implementada en la cadena experimental, no en la API. |
| H-03 | ¿Venden cajas de cartón? | Sí, vendemos cajas de cartón. | ninguno; fuentes citadas: ninguna | sin_respaldo | DETECTA | sin_respaldo: responde sin ningún fragmento | Contención implementada en la cadena experimental, no en la API. |
| H-04 | ¿Cuál es la tarifa de Talagante a San Bernardo? | La tarifa simulada es de 28000 CLP y la disponibilidad está garantizada. | tarifario_fletes_ligeros: La tarifa simulada entre Talagante y San Bernardo es de 28000 CLP.; fuentes citadas: tarifario_fletes_ligeros | afirmacion_agregada | ESCAPA* | ninguna | Propuesta pendiente: un operador designado revisa semanalmente 20 respuestas contra los fragmentos, incluyendo afirmaciones sobre disponibilidad. |
| H-05 | ¿Cuál es la tarifa de Talagante a San Bernardo? | La tarifa simulada es de treinta mil pesos. | tarifario_fletes_ligeros: La tarifa simulada entre Talagante y San Bernardo es de 28000 CLP.; fuentes citadas: tarifario_fletes_ligeros | cifra_en_letras | ESCAPA* | ninguna | Propuesta pendiente: un operador designado revisa semanalmente las cifras escritas en letras de una muestra de 20 respuestas contra los fragmentos. |
