# Servicio Friendly Flete

Desde la raíz del repositorio, instala las dependencias con `python -m pip install -r requirements.txt` y ejecuta:

```bash
python -m uvicorn servicio.main:app --reload
```

La documentación está en `http://127.0.0.1:8000/docs`. Para verificar el servicio sin arrancar el servidor, ejecuta `python verificar_servicio.py`.

El servicio no requiere claves ni hace llamadas externas. Solo cotiza el ejemplo de carga liviana desde Talagante a San Bernardo, con el tarifario simulado de `datos/tarifario_fletes_ligeros.json`; no representa precios ni disponibilidad reales. La orden `FF-001` también es simulada. Todavía no conecta el flujo RAG, el control humano, pagos ni Docker.

La consulta acepta entre 3 y 500 caracteres después de quitar espacios. Los identificadores de órdenes siguen el formato `FF-001`; las órdenes inexistentes devuelven 404. Los errores 404, 405 y 422 incluyen `codigo` y `mensaje`, y los 422 incluyen los campos inválidos.

Para comprobar la tabla desde la raíz:

```bash
python -m pytest -q MODULO_03/Bloque_36/tests/test_api.py
python MODULO_03/Bloque_36/cliente_externo.py
python -m MODULO_03.Bloque_36.registrar_pruebas
```

Los dos últimos comandos requieren el servidor en marcha; aceptan la URL base como argumento opcional. El registro generado se guarda en `docs/registro_pruebas.md`.
