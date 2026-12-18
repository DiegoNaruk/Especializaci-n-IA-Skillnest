# Informe del Gate 3

Fecha: 2026-12-18
Huella de evidencia: 3f9470e1fdf6
Puntaje orientativo: 74.5 de 100; umbral 60
Nota orientativa: 5.1; no es una calificación oficial
Resultado: PROVISIONAL — faltan fuentes o confirmaciones humanas

Las fuentes pendientes aportan cero a la estimación; no son una medición de fracaso.

## Criterios

| ID | Criterio | Peso | Puntos | Fuentes |
|---|---|---:|---:|---|
| C1 | Problema, requerimientos y arquitectura | 10 | 4.3 | ficha 0/1, decisiones 6/7 |
| C2 | Funcionamiento end-to-end | 25 | 18.8 | frio pendiente, demo 8/8, stack 1/1, ejecucion 5/5 |
| C3 | Integración IA, orquestación y RAG | 15 | 6.2 | mitigaciones 14/17, integracion_ia pendiente |
| C4 | Backend FastAPI y Docker | 15 | 12.3 | servicio 7/7, api_md 1/1, dockerfile 7/7, compose 2/7 |
| C5 | QA, pruebas y evaluación de calidad | 10 | 10.0 | pytest 83/83, matriz 6/6, parciales 5/5 |
| C6 | Seguridad, riesgos y trazabilidad | 10 | 10.0 | riesgos 6/6, secretos 1/1, registro 6/6 |
| C7 | Documentación técnica | 5 | 2.9 | readme 8/8, transferencia 1/6 |
| C8 | Demo y defensa técnica | 10 | 10.0 | guion 9/9, demo 8/8, respaldo 8/8 |

## Fuentes ejecutadas

| Fuente | Resultado | Detalle |
|---|---|---|
| api_md | 1/1 | /Users/diegoarayahernandez/Especializaci-n-IA-Skillnest/docs/api.md está al día con el servicio |
| compose | 2/7 | FALLA ENT-2 README con las secciones -> no se pudo comprobar (FileNotFoundError) |
| decisiones | 6/7 | FALLA DEC-7 -> prueba de transferencia pendiente: falta identificar al lector (puede ser anónimo); no hay pasadas reales registradas |
| demo | 8/8 | 8 de 8 comprobaciones cumplidas |
| dockerfile | 7/7 | 7 de 7 reglas cumplidas |
| ejecucion | 5/5 | 5 de 5 comprobaciones cumplidas |
| ficha | 0/1 | ERROR: los hitos suman 16 h y el tope es 0 h |
| guion | 9/9 | 9 de 9 comprobaciones cumplidas |
| matriz | 6/6 | 6 de 6 comprobaciones cumplidas |
| mitigaciones | 14/17 | LIMITE A-07 instrucción con guiones -> La regla por palabras no reconoce la instrucción separada con guiones. |
| parciales | 5/5 | 5 de 5 comprobaciones cumplidas |
| pytest | 83/83 | 83 passed in 0.22s |
| readme | 8/8 | 8 de 8 comprobaciones cumplidas |
| registro | 6/6 | 6 de 6 comprobaciones cumplidas |
| respaldo | 8/8 | Respaldo vigente |
| riesgos | 6/6 | 6 de 6 reglas verificadas; los riesgos pendientes no están aceptados. |
| secretos | 1/1 | sin coincidencias en archivos de texto revisados |
| servicio | 7/7 | 7 passed in 0.09s |
| stack | 1/1 | servicios sanos con imágenes locales existentes; no comprueba su vigencia |
| transferencia | 1/6 | FALLA TRA-1 estructura -> falta identificar al lector (puede ser anónimo); no hay pasadas reales registradas |

## No compensables propuestos

| ID | Criterio | Estado |
|---|---|---|
| NC-1 | Funcionamiento end-to-end en contenedores | pendiente: verificar que las imágenes usadas correspondan al código actual |
| NC-2 | Endpoints funcionales y validados | comprobaciones automáticas cumplidas |
| NC-3 | Demostración en vivo ante el evaluador | pendiente: demostración ante evaluador |
| NC-4 | Sin credenciales ni datos reales | pendiente: confirmar origen simulado del corpus; escaneo limitado |

## Entregables

- Código y contenedor: `MODULO_03/Bloque_38/servicio/main.py`, `MODULO_03/Bloque_38/Dockerfile`, `MODULO_03/Bloque_38/compose.yaml`
- README técnico: `README.md`
- Matrices de prueba y riesgo: `MODULO_03/Bloque_42/docs/matriz_modelo.md`, `MODULO_03/Bloque_43/docs/matriz_riesgos.md`
- Demo y respaldo: `MODULO_03/Gate_3/ensayo_demo.py`, `MODULO_03/Gate_3/docs/demo_respaldo.md`
- Presentación ejecutiva: `MODULO_03/Gate_3/docs/defensa.md`, `MODULO_03/Gate_3/docs/presentacion.md`

## Pendientes y límites

- Fuentes no ejecutadas o que necesitan evaluación: integracion_ia, presentación en vivo, origen del corpus, frio, vigencia de imágenes Docker
- Los criterios no compensables son una propuesta pendiente de validación institucional.
- La presentación en vivo, el origen de los datos y la claridad del guion requieren revisión humana.
- La API no integra un modelo real, RAG ni las defensas experimentales; la evidencia de IA no acredita esa integración.
- Docker usa imágenes locales existentes sin reconstruirlas; no demuestra que correspondan al código actual.
- El tiempo de demo es estimado; falta el ensayo humano con cronómetro.
- La prueba en frío usa el último commit, no los cambios locales, y crea un entorno e instala dependencias.
