# Registro de ejecución

<!-- AUTO:INICIO -->
## Ejecución

| Campo | Valor |
|---|---|
| Fecha (UTC) | 2026-12-18 21:33:53 |
| Commit y estado del repositorio | 5d4852a53c998ee9d1b0dd623298cacfe26babd6 (con cambios sin confirmar) |
| Python (anfitrión) | 3.14.3 |
| Proyecto Compose | friendly-flete-b41-registro-3d6cfbb2 |
| Imágenes de los contenedores | api: friendly-flete/api:0.3 (sha256:5342a666d718598a70b093f0269aef03d3d1d8146980607f501f0255a1647fef, healthy); interfaz: friendly-flete/interfaz:0.1 (sha256:eee2a14d05c09c24ef3a5e908e44f42f42fd5519f807db83589283840e06ec14, healthy) |
| Comando | `python -m MODULO_03.Bloque_41.registrar_ejecucion --proyecto friendly-flete-b41-registro-3d6cfbb2` |

## Componentes

| Componente | Modo | Detalle |
|---|---|---|
| Interfaz web | real | Aplicación HTTP en contenedor |
| API | real | FastAPI en contenedor |
| Lógica de cotización | simulado | Reglas y tarifario local de prueba |
| Estado de envíos | simulado | Pedido de ejemplo en memoria |
| Modelo y recuperación | no usados | La composición no utiliza modelo ni RAG |

## Resultados

- Escenarios: 14 de 14 cumplidos por la interfaz.
- Pruebas automáticas: 98 pasan, 0 fallan.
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

En el navegador, la cotización mostró la tarifa simulada, su fuente y la
advertencia de que no confirma disponibilidad ni pago. La lógica identifica
palabras concretas; una expresión distinta podría necesitar otro escenario.

El repositorio tenía cambios sin confirmar: incluyen los archivos nuevos de
esta actividad y eliminaciones locales preexistentes. El código de la
composición del Bloque 38 no tenía cambios locales al construir las imágenes.

## Qué no se probó

No se probó un modelo real ni recuperación RAG, porque esta composición no
los utiliza. Tampoco se verificaron disponibilidad o pagos reales, ni carga
con múltiples usuarios simultáneos.

## Siguiente paso

Agregar un escenario que consulte la disponibilidad con un sinónimo distinto.
