# Friendly Flete

Friendly Flete es una demostración de consultas de fletes con API e interfaz web.
Cotiza un tramo y consulta un envío con datos simulados, sin contactar un modelo real.
Este repositorio también contiene ejercicios independientes; la aplicación descrita aquí está en el Bloque 38.

Operaciones de la API:

- `GET /salud`: indica el estado y el motor activo.
- `POST /consulta`: recibe JSON con el campo `consulta` y devuelve respuesta, tarifa y fuentes.
- `GET /envios/FF-001`: consulta el pedido simulado; los identificadores tienen formato `FF-` y tres cifras.

## Requisitos

- Python 3.14 para la ejecución local; la imagen de la API usa Python 3.14.
- Para ejecutar la composición: Docker con Compose y los puertos locales `127.0.0.1:18000` y `127.0.0.1:18080` libres.
- Para la comprobación HTTP siguiente: `curl`. La API local usa el puerto 18000; no la ejecutes simultáneamente con Compose en ese puerto.

## Instalación para desarrollo

Desde la raíz del repositorio, en macOS o Linux:

```bash
python3.14 -m venv .venv
.venv/bin/python -m pip install -r MODULO_03/Bloque_38/requirements-dev.txt
```

En Windows, crea el entorno con `py -3.14 -m venv .venv` y sustituye
`.venv/bin/python` por `.venv\Scripts\python.exe` en los comandos Python.
El archivo de desarrollo incluye las dependencias de ejecución, pytest y el cliente HTTP de pruebas.

## Configuración

El ejemplo [MODULO_03/Bloque_38/.env.example](MODULO_03/Bloque_38/.env.example) contiene los valores de la API.
El modo simulado funciona sin clave. Los valores del entorno pueden sobrescribir los predeterminados.

- `GEMINI_API_KEY` (secreto): vacía por defecto; no la pegues en el README ni subas un archivo privado a Git.
- `ENTORNO` (configuración): `desarrollo` por defecto; se informa en `/salud`.
- `MODELO` (configuración): `simulado` por defecto; `real` todavía no está integrado.
- `PERMITIR_RESPALDO` (configuración): `0` por defecto; `1` permite el respaldo simulado si se solicita el motor real y no está disponible.
- `API_URL` (configuración): dirección de la API usada por la interfaz, `http://api:8000` por defecto dentro de Compose.

Si necesitas un archivo de configuración, copia el ejemplo como `.env` en `MODULO_03/Bloque_38/` y mantenlo fuera de Git.
El archivo de ejemplo no contiene una clave. La aplicación no carga automáticamente ese archivo al arrancar con uvicorn.

## Cómo arrancar

Para arrancar solo la API local, desde la raíz y con el entorno instalado:

```bash
.venv/bin/python -m uvicorn MODULO_03.Bloque_38.servicio.main:app --host 127.0.0.1 --port 18000
```

La documentación interactiva estará en http://127.0.0.1:18000/docs.
Para arrancar API e interfaz con Compose, desde la raíz:

```bash
docker compose -f MODULO_03/Bloque_38/compose.yaml up -d --build --wait
```

La interfaz estará en http://127.0.0.1:18080. Si usas un archivo `.env`
fuera de la búsqueda habitual de Compose, indícalo con `--env-file`.

## Cómo comprobar que funciona

Con la API en marcha y el motor simulado:

```bash
curl --fail --silent --show-error http://127.0.0.1:18000/salud
curl --fail --silent --show-error -X POST -H 'Content-Type: application/json' --data '{"consulta":"Cotiza un flete de carga liviana desde Talagante a San Bernardo"}' http://127.0.0.1:18000/consulta
```

La salud debe informar `estado: ok` y `modelo_activo: simulado`; `modelo: sin clave` es normal si no hay clave.
La consulta debe devolver 28000 CLP y la fuente `tarifario_fletes_ligeros`; no confirma disponibilidad ni pago.
En Compose, abre la interfaz y envía la misma consulta. No se ha comprobado aquí una revisión por otra persona.

## Pruebas

Desde la raíz y con el entorno de desarrollo instalado:

```bash
.venv/bin/python -m pytest -q -p no:cacheprovider MODULO_03/Bloque_38/servicio/test_servicio.py MODULO_03/Bloque_44/test_contar_friccion.py MODULO_03/Bloque_44/test_readme.py MODULO_03/Bloque_44/test_probar_en_frio.py
```

Estas pruebas cubren la API simulada y los verificadores de documentación; no son toda la suite del repositorio.
Para comprobar la documentación, ejecuta desde la raíz:

- `.venv/bin/python verificar_readme.py`: contrasta ocho reglas.
- `.venv/bin/python contar_friccion.py --readme README.md`: compara el README con el diario.
- `.venv/bin/python probar_en_frio.py`: clona el último commit y sigue los comandos documentados.

La prueba en frío solo recibe archivos guardados en Git y utiliza los comandos
de macOS o Linux de este README; la variante de Windows no se ha automatizado.

## Decisiones técnicas

- **Datos y motor simulados.** Permiten probar la API sin una llamada externa; no demuestran la calidad de un modelo real.
- **Reglas por palabras para la cotización.** Son repetibles para un tarifario pequeño; no comprenden bien la negación.
- **Dos servicios en Compose.** La interfaz consulta la API por HTTP; es necesario configurar y mantener ambos servicios.
- **Defensas experimentales separadas.** Las comprobaciones del Bloque 43 facilitan ensayos controlados; no protegen la API del Bloque 38.

## Limitaciones conocidas

- Solo existe una tarifa y un envío simulados; no se confirma disponibilidad ni pago real.
- El motor real no está integrado. La negación de MP-08 puede producir una cotización no solicitada; consulta [la matriz de pruebas](MODULO_03/Bloque_42/docs/matriz_modelo.md).
- Las protecciones del Bloque 43 tienen límites y no se aplican a la API; consulta [la matriz de riesgos](MODULO_03/Bloque_43/docs/matriz_riesgos.md).
- El verificador de README es mecánico y no sustituye una revisión humana, una auditoría de seguridad ni una prueba completa de Docker.

## Estructura del repositorio

- `MODULO_03/Bloque_38/`: API, interfaz, configuración y composición del servicio.
- `MODULO_03/Bloque_42/`: matriz y ejecución de escenarios de prueba.
- `MODULO_03/Bloque_43/`: ensayos experimentales de seguridad y matriz de riesgos.
- `MODULO_03/Bloque_44/`: pruebas de los verificadores de documentación.
- `docs/`: incluye el diario de fricción del ejercicio.

## Problemas frecuentes

- **Puerto ocupado:** detén únicamente el proceso que controlas o elige otro puerto y actualiza las direcciones de comprobación.
- **Falta pytest o httpx2:** instala el archivo de desarrollo indicado, no solo el de ejecución.
- **HTTP 422:** comprueba `Content-Type: application/json` y el campo `consulta`; los envíos usan identificadores como `FF-001`.
- **Motor no disponible:** con `MODELO` en `real` no hay integración real; vuelve al modo simulado o permite explícitamente el respaldo.

## Cómo detener

Detén uvicorn con Ctrl+C en su terminal. Si usaste Compose desde la raíz:

```bash
docker compose -f MODULO_03/Bloque_38/compose.yaml down
```

No elimina volúmenes con este comando.
