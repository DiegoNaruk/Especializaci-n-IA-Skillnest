# Diagnóstico: contrato entre recuperador y prompt

## Alcance

La demostración usa la cadena simulada del Bloque 39 y reutiliza la interfaz del
Bloque 38. La API de demostración es independiente: no cambia la API original
ni integra un modelo real. Esta lección no tiene un entregable propio.

## Incidente reproducido

- **Síntoma:** al cambiar `texto` por `contenido` en una copia del recuperador,
  la API de demostración respondió 500 y la interfaz respondió 502. La
  interfaz existente convierte los errores HTTP de la API en 502.
- **Dónde se rompió:** el recuperador entregó `contenido`, pero
  `construir_prompt` necesitaba `texto`.
- **Causa:** se cambió una clave sin actualizar el contrato acordado.
- **Arreglo:** conservar `texto` en el recuperador; no fue necesario modificar
  los consumidores.
- **Prevención:** `exigir` valida los fragmentos y la salida del modelo antes
  de que los use el siguiente componente. Las pruebas cubren claves faltantes
  y extras, tipos incorrectos y respuestas del modelo que no son texto.

## Evidencia

El defecto se introdujo en copias temporales y en un contenedor de prueba; no
se modificó el archivo original. Antes de activar la guardia:

1. `/salud` de ambos servicios respondió correctamente.
2. La misma consulta dio 500 en la API y 502 en la interfaz.
3. El registro de la API mostró `KeyError: 'texto'`.
4. El diagnóstico mostró `['contenido', 'fuente']` tras recuperar y falló en
   `construir_prompt`.
5. De las 19 pruebas originales, fallaron 6: tres de recuperación y tres de
   cadena; 13 pasaron.

Con la guardia activa, el registro identificó `recuperar no cumple su
contrato`, el campo `0.texto` faltante y el campo `0.contenido` sobrante. La
respuesta de la API fue genérica y no incluyó el valor del fragmento. Después
de restaurar el código, la consulta respondió 200 por ambos caminos y la
interfaz devolvió la respuesta y su fuente.

El script de diagnóstico llama deliberadamente a cada componente por separado,
sin pasar por la guardia de `ejecutar`, para mostrar la frontera que falló.
Como cualquier diagnóstico, su salida y los registros deben tratarse como
información interna.

## Ejecutar

Desde la raíz del repositorio, con el entorno virtual activado y las
dependencias de `requirements.txt` de este bloque y `pytest` instaladas:

```bash
python -m MODULO_03.Bloque_39.diagnostico
python -m pytest -q MODULO_03/Bloque_39/Tests
```

Para comprobar la demostración con Docker:

```bash
docker compose -f MODULO_03/Bloque_39/compose.yaml up -d --build --wait
curl -s http://127.0.0.1:19000/salud
curl -s http://127.0.0.1:19080/salud
curl -sG http://127.0.0.1:19080/preguntar --data-urlencode "texto=¿Cuál es la tarifa?"
docker compose -f MODULO_03/Bloque_39/compose.yaml logs --no-log-prefix api
docker compose -f MODULO_03/Bloque_39/compose.yaml down
```

La interfaz también está disponible en `http://127.0.0.1:19080/`. Sus datos y
tarifas son simulados. La composición utiliza puertos distintos de los del
Bloque 38.
