# Servicio Friendly Flete

Desde la raíz del repositorio, instala las dependencias con `python -m pip install -r requirements.txt` y ejecuta:

```bash
python -m uvicorn MODULO_03.Bloque_37.servicio.main:app --reload
```

La documentación está en `http://127.0.0.1:8000/docs`. Para verificar el servicio sin arrancar el servidor, ejecuta `python verificar_servicio.py`.

El servicio no requiere claves ni hace llamadas externas. Solo cotiza el ejemplo de carga liviana desde Talagante a San Bernardo, con el tarifario simulado de `datos/tarifario_fletes_ligeros.json`; no representa precios ni disponibilidad reales. La orden `FF-001` también es simulada. Todavía no conecta el flujo RAG, el control humano ni pagos.

La consulta acepta entre 3 y 500 caracteres después de quitar espacios. Los identificadores de órdenes siguen el formato `FF-001`; las órdenes inexistentes devuelven 404. Los errores 404, 405 y 422 incluyen `codigo` y `mensaje`, y los 422 incluyen los campos inválidos.

Para comprobar la tabla desde la raíz:

```bash
python -m pytest -q MODULO_03/Bloque_36/tests/test_api.py
python MODULO_03/Bloque_36/cliente_externo.py
python -m MODULO_03.Bloque_36.registrar_pruebas
```

Los dos últimos comandos requieren el servidor en marcha; aceptan la URL base como argumento opcional. El registro generado se guarda en `docs/registro_pruebas.md`.

## Imagen Docker

Desde la raíz del repositorio, con Docker Desktop en marcha:

```bash
python MODULO_03/Bloque_37/verificar_dockerfile.py
docker build -f MODULO_03/Bloque_37/dockerfile -t friendly-flete:0.2 MODULO_03/Bloque_37
python MODULO_03/Bloque_37/verificar_imagen.py friendly-flete:0.2
```

El verificador necesita `httpx2` instalado localmente; las dependencias de desarrollo están en `MODULO_03/Bloque_37/requirements-dev.txt`. Arranca un contenedor temporal en un puerto libre y lo elimina al terminar. Comprueba los 14 casos, el usuario y el estado de salud, además de buscar archivos `.env` y `.git` en `/app`. Esa búsqueda y las comprobaciones del Dockerfile no sustituyen una auditoría de secretos.

Para usar el servicio manualmente, elige un puerto libre en el equipo, por ejemplo:

```bash
docker run --rm -p 8001:8000 friendly-flete:0.2
```

En otra terminal, ejecuta `python MODULO_03/Bloque_37/cliente_externo.py http://127.0.0.1:8001`. Para detener el contenedor, pulsa Ctrl+C en la primera terminal. La etiqueta de Python fija la versión principal y menor, pero puede actualizarse; reconstruye y vuelve a verificar la imagen tras cualquier cambio.
