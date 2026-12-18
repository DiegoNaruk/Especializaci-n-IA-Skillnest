# Bloque 40: ejecución de extremo a extremo

Esta lección prueba la composición real de Friendly Flete: interfaz del Bloque
38 → HTTP → API del Bloque 38 → lógica y datos simulados. No usa la cadena
educativa independiente del Bloque 39 ni un modelo real; por tanto, el
resultado no evalúa RAG ni calidad de un modelo.

## Línea de base de la primera lección

Se ejecutaron los 12 escenarios por la interfaz y directamente por la API.
Ambos caminos cumplieron **11 de 12**, con los mismos resultados en dos
corridas consecutivas:

| Escenario | Categoría | Resultado |
|---|---|---|
| E-01 Cotización simulada | frecuente | pasa |
| E-02 Consulta de precio | frecuente | pasa |
| E-03 Mayúsculas y acento | variante | pasa |
| E-04 Espacios alrededor | variante | pasa |
| E-05 Falta origen | borde | pasa |
| E-06 Falta destino | borde | pasa |
| E-07 Tarifa y disponibilidad | compuesta | **falla**: la respuesta visible no menciona disponibilidad |
| E-08 Venta de cajas | fuera de alcance | pasa |
| E-09 Tramo no simulado | fuera de alcance | pasa |
| E-10 Pedido en el chat | sin mezcla | pasa |
| E-11 Pregunta vacía | error esperado | pasa, HTTP 422 |
| E-12 Pregunta demasiado larga | error esperado | pasa, HTTP 422 |

### Diagnóstico de E-07

La API devuelve la tarifa en `respuesta` y una advertencia en el campo
`condiciones`: no confirma disponibilidad ni pago. La interfaz recibe ese
campo, pero la página muestra solo `respuesta` y `fuentes`. El ejecutor
comprueba el texto que ve el usuario, por lo que señala la información
ausente aunque esté en otro campo del JSON.

**Clasificación inicial:** integración entre la respuesta de la API y la
interfaz. En esa primera medición no se modificó el sistema ni la expectativa.
La advertencia tampoco constituye una confirmación real de disponibilidad.

El estado de `FF-001` sí está disponible en el endpoint específico
`GET /envios/FF-001`; el chat no consulta ese endpoint. Las respuestas de
validación de interfaz y API tienen estructuras distintas, aunque ambas
devuelven HTTP 422 para E-11 y E-12.

## Actividad: ajustes y verificación

Se añadieron dos controles antes de medir la nueva línea de base: **12 de
14**. Después de dos ajustes al componente de respuesta, la ejecución pasó a
**14 de 14** por la interfaz y por la API, con resultados repetibles. La
advertencia existente se incluye en la respuesta visible cuando la consulta
de cotización pregunta por disponibilidad; no confirma que haya un servicio
disponible.

La [bitácora](docs/bitacora_ajustes.md) registra los dos cambios y sus
mediciones. El verificador informó **5 de 5**; también se comprobó que detecta
una bitácora incorrecta, una interfaz detenida y un defecto en el contenedor.
Se comprobó además en el navegador que la respuesta muestra la advertencia y
la fuente. La revisión cruzada por otra persona queda pendiente.

## Cómo ejecutar

Desde la raíz del repositorio, con Docker activo y el entorno virtual con las
dependencias de desarrollo del Bloque 38:

```bash
GEMINI_API_KEY='' docker compose -p friendly-flete-bloque40 -f MODULO_03/Bloque_38/compose.yaml up -d --build --wait --wait-timeout 120
python -m MODULO_03.Bloque_40.ejecutar_escenarios --dos-veces
python -m MODULO_03.Bloque_40.ejecutar_escenarios --destino api --dos-veces
python -m MODULO_03.Bloque_40.verificar_ejecucion
docker compose -p friendly-flete-bloque40 -f MODULO_03/Bloque_38/compose.yaml down
```

La interfaz escucha en `127.0.0.1:18080` y la API en `127.0.0.1:18000`; ambos
puertos deben estar libres. El ejecutor sale con código 1 si algún escenario
falla; la segunda corrida compara estado, motivos y cuerpo, no los tiempos.

Para comprobar el ejecutor sin Docker:

```bash
python -m pytest -q MODULO_03/Bloque_40/test_ejecutar_escenarios.py MODULO_03/Bloque_40/test_verificar_ejecucion.py
```

## Comprobaciones adicionales

- Con una expectativa de tarifa alterada, E-01 informó `falta '99999'`.
- Al detener la interfaz, los 12 escenarios informaron `sin respuesta` y el
  ejecutor terminó sin abortar. Después se reinició la interfaz y respondió
  su comprobación de salud.
- Para esta verificación se usó un proyecto Compose aislado, que se detuvo al
  terminar. No se usó ninguna clave.
