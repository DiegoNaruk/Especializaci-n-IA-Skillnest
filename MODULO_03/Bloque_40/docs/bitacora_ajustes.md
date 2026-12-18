# Bitácora de ajustes

La línea de base fue de 81 pruebas aprobadas y 12 de 14 escenarios, medida en
0,066 segundos para una corrida por la interfaz. Dos corridas produjeron los
mismos resultados. Los controles E-13 y E-14 se añadieron antes de medir.

E-07 y E-13 se clasificaron como fallas del componente de respuesta: la API
devolvía la advertencia en `condiciones`, pero no en `respuesta`, el texto
que muestra la interfaz. No se trataba de una confirmación real de
disponibilidad.

| Iteración | Qué falló | Palanca | Cambio | Antes | Después | Decisión |
|---|---|---|---|---|---|---|
| 1 | E-07 no mostraba la advertencia | componente de respuesta | incluir condiciones al preguntar por disponibilidad | 12 de 14 | 13 de 14 | conservar |
| 2 | E-13 no reconocía la variante disponible | componente de respuesta | reconocer la palabra disponible | 13 de 14 | 14 de 14 | conservar |
