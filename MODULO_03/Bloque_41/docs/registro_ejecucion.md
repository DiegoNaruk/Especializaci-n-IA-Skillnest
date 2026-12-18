# Registro de ejecución

<!-- AUTO:INICIO -->
## Ejecución

| Campo | Valor |
|---|---|
| Fecha (UTC) | 2026-12-18 21:42:40 |
| Commit y estado del repositorio | 90e29a5a658873b2ccf6a9308af9e16ef807be6a (con cambios sin confirmar) |
| Python (anfitrión) | 3.14.3 |
| Proyecto Compose | friendly-flete-b41-respaldo-3d6cfbb2 |
| Imágenes de los contenedores | api: friendly-flete/api:0.4 (sha256:5da8c7d42960b77be7ef13cbb62504d5470952aa8fb681daec9872946fd68879, healthy); interfaz: friendly-flete/interfaz:0.1 (sha256:ed649a5cf720e4555ff88dc1fc4c945cbe87c1506fc8686c10ccab3a424a6d56, healthy) |
| Comando | `python -m MODULO_03.Bloque_41.registrar_ejecucion --proyecto friendly-flete-b41-respaldo-3d6cfbb2` |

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

El repositorio tenía cambios sin confirmar, incluidos los cambios de esta
actividad y eliminaciones locales preexistentes. Por eso el commit registrado
no identifica por sí solo todos los archivos usados para construir la imagen.

## Qué no se probó

No se probó un modelo real ni recuperación RAG: el cliente real no está
integrado. Las 12 consultas válidas de los 14 escenarios usaron el respaldo
de reglas simuladas, no un modelo generativo; las otras dos se rechazaron por
validación. Tampoco se verificaron disponibilidad o pagos reales ni carga con
múltiples usuarios simultáneos.

## Siguiente paso

Agregar un escenario que consulte la disponibilidad con un sinónimo distinto.
