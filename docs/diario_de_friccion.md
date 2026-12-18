# Diario de fricción: Friendly Flete

Se clonó el commit `864b074` en una carpeta aislada y se añadió allí un README
mínimo de prueba: describe el servicio, propone `docker compose up` y remite a
`http://localhost:8000/docs`. Ese README es **artificial**: no representa los
README existentes del proyecto. No se modificó la documentación original.

El recorrido se hizo desde la raíz del clon con un entorno virtual nuevo de
Python 3.14.3. El `python3` predeterminado del equipo era 3.9.6. Para evitar
interferir con otros servicios, se usó el puerto local 18944; el servicio se
detuvo al terminar. Las peticiones y datos fueron simulados, sin claves.

| Nº | Qué pasó | Qué faltaba | Sección |
|---|---|---|---|
| 1 | La raíz contiene módulos y herramientas, pero el README mínimo no indica dónde está la API. | Un mapa de carpetas y del servicio relevante. | Estructura |
| 2 | El README no aclara los prerrequisitos; `python3` era 3.9.6 y el Dockerfile usa Python 3.14. | Versiones, Docker y puertos necesarios para cada forma de ejecución. | Requisitos |
| 3 | Tras instalar `MODULO_03/Bloque_38/requirements.txt`, ejecutar pytest en el entorno limpio devolvió `No module named pytest`. | Pasos de instalación y dependencias de desarrollo. | Instalación |
| 4 | Al instalar pytest por separado, la recolección falló por falta de `httpx2`. `requirements-dev.txt` incluye ambos; después pasaron las siete pruebas del servicio seleccionadas. | Cuál archivo de requisitos usar para ejecutar las pruebas. | Instalación |
| 5 | `docker compose config` desde la raíz informó que no había archivo de configuración. Para arrancar sin Docker hubo que consultar el Dockerfile y construir el comando de uvicorn. | Carpeta o ruta de Compose y comando de arranque local. | Cómo arrancar |
| 6 | `/salud` devolvió HTTP 200, `estado: ok`, `modelo: sin clave` y `modelo_activo: simulado`; el README mínimo no explicaba si era correcto. | Una comprobación de salud con el resultado esperado. | Cómo comprobar |
| 7 | Las variables y `.env.example` estaban en `MODULO_03/Bloque_38`, no explicadas en el README mínimo. | Las variables, sus valores predeterminados y cuáles son secretos. | Configuración |
| 8 | Enviar `question` a `/consulta` devolvió 422 y pidió `consulta`; omitir `Content-Type: application/json` también devolvió 422. | Operación, cabecera y ejemplo de cuerpo JSON correcto. | Descripción |
| 9 | `/envios/1001` devolvió 422; `/envios/FF-001` devolvió el estado simulado. | Formato e identificador de ejemplo para consultar un envío. | Descripción |
| 10 | Una consulta que negaba querer cotizar devolvió una tarifa de 28000 CLP. Es el caso MP-08 de la matriz del Bloque 42. | La limitación conocida de interpretación de negaciones y su evidencia. | Limitaciones |
| 11 | La respuesta copió datos simulados y `/salud` indicó `modelo_activo: simulado`, sin una explicación en el README mínimo. | Qué se decidió, por qué se usa un motor simulado y cuál es su costo. | Decisiones |
| 12 | Un segundo uvicorn en el puerto de prueba ocupado terminó con `address already in use`. | Cómo identificar un puerto ocupado y elegir otro. | Problemas frecuentes |

## Alcance y comprobación

- Se instaló primero el archivo de ejecución, luego pytest y finalmente el
  archivo de desarrollo; los dos fallos y el resultado posterior se observaron
  en el entorno limpio. No se ejecutó toda la suite del repositorio.
- El comando Compose se comprobó con `docker compose config`, sin arrancar
  contenedores. El puerto 18944 se eligió para la prueba local, no es un puerto
  predeterminado del proyecto.
- La limitación MP-08 y las pruebas de seguridad experimentales se documentan
  en [la matriz de pruebas](../MODULO_03/Bloque_42/docs/matriz_modelo.md) y
  [la matriz de riesgos](../MODULO_03/Bloque_43/docs/matriz_riesgos.md).
- Desde la raíz, `python3.14 contar_friccion.py` cuenta el diario sin
  dependencias adicionales; también sirve otra instalación de Python 3.11 o
  superior. Con `--readme /ruta/README.md` comprueba los encabezados
  solicitados y exige tres líneas no vacías bajo el primer encabezado para la
  descripción. Es una comprobación mecánica: no evalúa claridad ni exactitud.
  La ruta del diario también puede cambiarse con `--diario`.
