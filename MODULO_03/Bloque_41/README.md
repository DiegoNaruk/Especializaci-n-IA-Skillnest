# Bloque 41: registro de ejecución

El [registro](docs/registro_ejecucion.md) combina resultados medidos con notas
manuales. El generador actualiza solamente el contenido entre las marcas
`AUTO:INICIO` y `AUTO:FIN`; conserva el texto exterior y rechaza el archivo si
faltan marcas o aparece una posible credencial.

Desde la raíz, con Docker activo y las dependencias de desarrollo instaladas:

```bash
GEMINI_API_KEY='' docker compose -p friendly-flete-bloque41 -f MODULO_03/Bloque_38/compose.yaml up -d --build --wait --wait-timeout 120
python -m MODULO_03.Bloque_40.verificar_ejecucion
python -m MODULO_03.Bloque_41.registrar_ejecucion
docker compose -p friendly-flete-bloque41 -f MODULO_03/Bloque_38/compose.yaml down
```

Para otro nombre de proyecto Compose, añade `--proyecto NOMBRE` al generador.
El registro comprueba que ambos contenedores estén sanos, ejecuta los
escenarios y una selección de pruebas, y lee la bitácora del Bloque 40. Si
los servicios no responden o no puede interpretar los resultados, no escribe.
Las pruebas se detallan en la constante `PRUEBAS` del generador.

El estado de Git abarca todo el repositorio, excepto el propio registro:
archivos nuevos y eliminaciones locales también cuentan como cambios sin
confirmar. El hash identifica el último commit, pero no identifica por sí solo
esos cambios. El registro incluye el ID de la imagen usada por cada contenedor
en ejecución. La detección de secretos es preventiva y basada en
patrones; no garantiza detectar todas las credenciales.

La selección explícita del motor de respaldo, sus límites y su condición de
retiro se describen en [respaldos.md](docs/respaldos.md). El registro consulta
el motor activo en `/salud` y cuenta también las pruebas omitidas.
