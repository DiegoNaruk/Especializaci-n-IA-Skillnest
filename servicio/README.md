# Servicio Friendly Flete

Desde la raíz del repositorio, instala las dependencias con `python -m pip install -r requirements.txt` y ejecuta:

```bash
python -m uvicorn servicio.main:app --reload
```

La documentación está en `http://127.0.0.1:8000/docs`. Para verificar el servicio sin arrancar el servidor, ejecuta `python verificar_servicio.py`.

El servicio no requiere claves ni hace llamadas externas. Solo cotiza el ejemplo de carga liviana desde Talagante a San Bernardo, con el tarifario simulado de `datos/tarifario_fletes_ligeros.json`; no representa precios ni disponibilidad reales. La orden `FF-001` también es simulada. Todavía no conecta el flujo RAG, el control humano, pagos ni Docker.
