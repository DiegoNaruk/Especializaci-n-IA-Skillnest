# Registro de ejecución

<!-- AUTO:INICIO -->
## Ejecución

| Campo | Valor |
|---|---|
| Fecha (UTC) | 2026-12-18 21:48:50 |
| Commit y estado del repositorio | ecf6fbd4892ad5d02c56fb8b858e1ee83ed013ff (sin cambios) |
| Python (anfitrión) | 3.14.3 |
| Proyecto Compose | friendly-flete-b41-core-3d6cfbb2 |
| Imágenes de los contenedores | api: friendly-flete/api:0.4 (sha256:c0eee6572823c33dbb8b11b906843db10e52242f1f5eddd075efe77f0a42b8f2, healthy); interfaz: friendly-flete/interfaz:0.1 (sha256:4d1226fa31ceebc7cf7326f0f31292baa1bdd5dbab804c8df58e85f62227c1a3, healthy) |
| Comando | `python -m MODULO_03.Bloque_41.registrar_ejecucion --proyecto friendly-flete-b41-core-3d6cfbb2` |

## Componentes

| Componente | Modo | Detalle |
|---|---|---|
| Interfaz web | real | Aplicación HTTP en contenedor |
| API | real | FastAPI en contenedor |
| Lógica de cotización | simulado | Reglas y tarifario local de prueba |
| Estado de envíos | simulado | Pedido de ejemplo en memoria |
| Recuperación RAG | no usada | La composición no utiliza recuperación RAG |
| Motor de respuestas | respaldo | Reglas simuladas; falta GEMINI_API_KEY |

## Resultados

- Escenarios: 14 de 14 cumplidos por la interfaz.
- Pruebas automáticas: 111 pasan, 0 fallan, 3 omitidas.
- Ajustes: 2 iteraciones, 2 conservadas ([bitácora](../../Bloque_40/docs/bitacora_ajustes.md)).

| Escenario | Categoría | Resultado |
|---|---|---|
| E-01 | frecuente | pasa |
| E-02 | frecuente | pasa |
| E-03 | variante | pasa |
| E-04 | variante | pasa |
| E-05 | borde | pasa |
| E-06 | borde | pasa |
| E-07 | compuesta | pasa |
| E-08 | fuera de alcance | pasa |
| E-09 | fuera de alcance | pasa |
| E-10 | sin mezcla | pasa |
| E-11 | error esperado | pasa |
| E-12 | error esperado | pasa |
| E-13 | control | pasa |
| E-14 | control | pasa |
<!-- AUTO:FIN -->

## Qué se observó

La cotización por reglas entrega una tarifa simulada y su fuente. Al consultar
por disponibilidad advierte que no la confirma ni confirma el pago. El
respaldo usa esas reglas solo cuando se pide el motor real y se autoriza.

La ejecución se hizo en un árbol de trabajo temporal limpio, construido desde
el commit registrado. El árbol de trabajo habitual conserva cambios locales
ajenos a esta ejecución.

## Qué no se probó

No se probó un modelo real ni recuperación RAG: el cliente real no está
integrado. El motor de respuestas usó el respaldo de reglas simuladas para las
12 consultas válidas de los 14 escenarios, no un modelo generativo; las otras
dos se rechazaron por validación. Tampoco se verificaron disponibilidad o pagos
reales ni carga con múltiples usuarios simultáneos.

## Siguiente paso

Agregar un escenario que consulte la disponibilidad con un sinónimo distinto.
