# Friendly Flete

Friendly Flete es una demostración de consultas de fletes con API e interfaz web.
Cotiza un tramo y consulta un envío con datos simulados, sin contactar un modelo real.
Este repositorio también contiene ejercicios independientes; la aplicación descrita aquí está en el Bloque 38.

Operaciones de la API:

- `GET /salud`: indica el estado y el motor activo.
- `POST /consulta`: recibe JSON con el campo `consulta` y devuelve respuesta, tarifa y fuentes.
- `GET /envios/FF-001`: consulta el pedido simulado; los identificadores tienen formato `FF-` y tres cifras.

Consulta la [referencia de la API](docs/api.md) para ver parámetros, estados y respuestas ejecutadas.
El único pedido simulado existente es `FF-001`; otro identificador válido devuelve 404.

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
En PowerShell usa `curl.exe` para las consultas sin cuerpo o los ejemplos de Python
de la referencia para enviar JSON; las comillas de los comandos `curl` están pensadas para macOS y Linux.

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
.venv/bin/python -m pytest -q -p no:cacheprovider MODULO_03/Bloque_38/servicio/test_servicio.py MODULO_03/Bloque_44/test_contar_friccion.py MODULO_03/Bloque_44/test_readme.py MODULO_03/Bloque_44/test_probar_en_frio.py MODULO_03/Bloque_45/test_api_md.py MODULO_03/Bloque_45/test_transferencia.py MODULO_03/Bloque_45/test_decisiones.py
```

Estas pruebas cubren la API simulada y los verificadores de documentación; no son toda la suite del repositorio.
Para comprobar la documentación, ejecuta desde la raíz:

- `.venv/bin/python verificar_readme.py`: contrasta ocho reglas.
- `.venv/bin/python contar_friccion.py --readme README.md`: compara el README con el diario.
- `.venv/bin/python probar_en_frio.py`: clona el último commit y sigue los comandos documentados.
- `.venv/bin/python generar_api_md.py --comprobar`: detecta si la referencia de la API está desactualizada; sin `--comprobar`, la regenera.
- `.venv/bin/python verificar_transferencia.py`: verifica el [registro de transferencia](docs/prueba_transferencia.md), incluidas las dos pasadas con lectores.
- `.venv/bin/python registrar_transferencia.py --escribir`: regenera el registro después de actualizar los datos reales en `transferencia.py`.
- `.venv/bin/python -m MODULO_03.Bloque_45.verificar_decisiones`: contrasta decisiones, limitaciones, riesgos y transferencia; fallará mientras esta última no se complete.
- `.venv/bin/python -m MODULO_03.Bloque_43.verificar_riesgos`: comprueba los riesgos y sus evidencias.
- `.venv/bin/python MODULO_03/Gate_3/ensayo_demo.py --respaldo`: ejecuta los siete pasos y guarda sus respuestas; usa `--comprobar` para comparar el respaldo vigente.
- `.venv/bin/python MODULO_03/Gate_3/medir_guion.py`: contrasta el guion con el proyecto y la secuencia de la demo.
- `.venv/bin/python MODULO_03/Gate_3/verificar_gate3.py --escribir`: reúne la evidencia y genera el informe. Con `--con-docker` usa imágenes locales en un proyecto Compose aislado; con `--con-frio` clona el último commit e instala sus dependencias.

El informe del Gate es orientativo: las imágenes locales pueden no corresponder
al código actual y la presentación en vivo y el origen de los datos requieren
confirmación humana. Los criterios no compensables son una propuesta pendiente
de validación; consulta [el informe](MODULO_03/Gate_3/docs/gate3.md) y
[la presentación](MODULO_03/Gate_3/docs/presentacion.md).

La prueba en frío solo recibe archivos guardados en Git y utiliza los comandos
de macOS o Linux de este README; la variante de Windows no se ha automatizado.

## Decisiones técnicas

El detalle y las alternativas están en [decisiones de arquitectura](MODULO_03/Bloque_45/docs/decisiones.md).

- **D-01:** reglas por palabras para la cotización simulada.
- **D-02:** motor simulado por omisión y respaldo explícito.
- **D-03:** validación de entradas y errores de la API.
- **D-04:** defensas experimentales separadas de la API.
- **D-05:** API e interfaz en servicios de Compose distintos.
- **D-06:** referencia de la API generada a partir del contrato y ejemplos.

## Limitaciones conocidas

El detalle, las evidencias y los riesgos están en [limitaciones conocidas](MODULO_03/Bloque_45/docs/limitaciones.md).

- **LIM-01:** la API no interpreta la negación en el caso MP-08.
- **LIM-02:** la API no reconoce `valor` como sinónimo de tarifa en el caso MP-10.
- **LIM-03:** un ataque con guiones evade un filtro experimental.
- **LIM-04:** una afirmación agregada evade el detector experimental.
- **LIM-05:** una cifra en letras evade el detector experimental.

Las defensas experimentales no protegen la API; consulta [la matriz de riesgos](MODULO_03/Bloque_43/docs/matriz_riesgos.md). Solo existe una tarifa y un envío simulados, no se confirma disponibilidad ni pago real, y el motor real no está integrado. Los verificadores no sustituyen una revisión humana, una auditoría de seguridad ni una prueba completa de Docker.

## Estructura del repositorio

- `MODULO_03/Bloque_38/`: API, interfaz, configuración y composición del servicio.
- `MODULO_03/Bloque_42/`: matriz y ejecución de escenarios de prueba.
- `MODULO_03/Bloque_43/`: ensayos experimentales de seguridad y matriz de riesgos.
- `MODULO_03/Bloque_44/`: pruebas de los verificadores de documentación.
- `MODULO_03/Gate_3/`: guion, ensayo, respaldo, rúbrica y verificador del Gate.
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
