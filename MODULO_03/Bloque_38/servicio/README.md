# Friendly Flete: configuración del Bloque 38

El servicio usa datos simulados y no llama a Gemini. Arranca sin clave; `/salud`
indica el entorno y si hay una clave configurada, pero nunca muestra su valor.
La función `clave_modelo()` la lee solo cuando se solicita y avisa si falta.

Desde la raíz del repositorio:

```bash
docker build -t friendly-flete:0.3 MODULO_03/Bloque_38
python MODULO_03/Bloque_38/buscar_secretos.py friendly-flete:0.3
docker run --rm -p 8001:8000 friendly-flete:0.3
```

Consulta `http://127.0.0.1:8001/salud` o ejecuta el cliente en otra terminal:

```bash
python MODULO_03/Bloque_38/cliente_externo.py http://127.0.0.1:8001
```

Para practicar con una clave **falsa**, copia `MODULO_03/Bloque_38/.env.example`
como `MODULO_03/Bloque_38/.env`, edita la copia y vuelve a crear el contenedor:

```bash
docker run --rm -p 8001:8000 --env-file MODULO_03/Bloque_38/.env friendly-flete:0.3
```

No subas ni compartas `.env`. El ejemplo solo contiene nombres y valores inocuos.
Las variables se fijan al crear el contenedor: cambiar el archivo requiere
recrearlo. Las variables de entorno pueden ser visibles para administradores de
Docker; para producción usa un gestor de secretos apropiado.

`buscar_secretos.py` examina archivos de texto de Git y algunos no rastreados,
las reglas de Git, el ejemplo y el entorno e historial de la imagen. Omite
entornos virtuales, cachés, bases de datos y archivos `.env` privados. Reconoce
unos pocos marcadores de documentación y referencias `${VARIABLE}`. Es una
comprobación limitada: no inspecciona el historial de Git ni todas las capas o
formas posibles de secretos y no sustituye una auditoría.
