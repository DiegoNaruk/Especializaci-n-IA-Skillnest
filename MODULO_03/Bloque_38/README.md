# Friendly Flete: despliegue con Docker Compose

API de fletes e interfaz web para consultar una tarifa simulada de carga
liviana entre Talagante y San Bernardo. No realiza pagos ni llamadas a Gemini.

## Requisitos

- Docker y Docker Compose con soporte para `up --wait`; comprueba
  `docker compose version` y que Docker Desktop esté iniciado.
- Puertos locales 18000 y 18080 libres. El puerto interno de ambos servicios
  es 8000; la interfaz se comunica con la API mediante `http://api:8000`.
- Para ejecutar los verificadores: Python y las dependencias de
  [requirements-dev.txt](requirements-dev.txt). Desde la raíz:

```bash
python -m pip install -r MODULO_03/Bloque_38/requirements-dev.txt
```

## Configuración

La configuración es opcional: copia [.env.example](.env.example) como `.env`
en la misma carpeta si deseas personalizarla. Ese archivo está excluido de Git
y de las imágenes; no lo compartas.

```bash
cp MODULO_03/Bloque_38/.env.example MODULO_03/Bloque_38/.env
```

- `ENTORNO`: nombre del entorno; por defecto `desarrollo`.
- `GEMINI_API_KEY`: secreto opcional. Para esta práctica usa solo una clave
  falsa o déjala vacía. El servicio simulado no la usa para llamar a Gemini.
- `API_URL`: dirección interna de la API, configurada en
  [compose.yaml](compose.yaml); normalmente no es necesario cambiarla.

Las variables se aplican al crear el contenedor. Tras cambiar `.env`, recrea
los servicios. Los administradores de Docker pueden ver variables del
contenedor; en producción utiliza un gestor de secretos.

## Cómo arrancar

Desde la raíz del repositorio:

```bash
docker compose -f MODULO_03/Bloque_38/compose.yaml up -d --build --wait
```

API y documentación: http://127.0.0.1:18000/docs.
Interfaz web: http://127.0.0.1:18080/.

## Cómo comprobar que funciona

```bash
docker compose -f MODULO_03/Bloque_38/compose.yaml ps
```

Los servicios `api` e `interfaz` deben estar `healthy`. En la interfaz,
envía la consulta de ejemplo: debe mostrar 28000 CLP y la fuente
`tarifario_fletes_ligeros`.

Los siguientes verificadores necesitan las dependencias de desarrollo:

```bash
python MODULO_03/Bloque_37/verificar_dockerfile.py MODULO_03/Bloque_38/Dockerfile
python MODULO_03/Bloque_37/verificar_dockerfile.py MODULO_03/Bloque_38/interfaz/dockerfile
python MODULO_03/Bloque_38/buscar_secretos.py friendly-flete/api:0.3
python MODULO_03/Bloque_38/verificar_stack.py
python MODULO_03/Bloque_38/verificar_entrega.py
```

Los dos primeros deben dar 7/7 y el tercero 5/5. El verificador del stack
crea un proyecto temporal, usa los mismos puertos 18000 y 18080, prueba
14 casos y lo elimina. **Detén antes el proyecto manual** para liberar los
puertos. La verificación de entrega solo dará 7/7 tras una revisión humana
real registrada en [verificacion_cruzada.md](docs/verificacion_cruzada.md).

## Cómo detener

```bash
docker compose -f MODULO_03/Bloque_38/compose.yaml down
```

## Problemas frecuentes

- **Puerto ocupado:** cierra el servicio que lo usa o cambia el puerto externo
  en [compose.yaml](compose.yaml), este README y [verificar_stack.py](verificar_stack.py).
- **Interfaz responde 502:** revisa `docker compose -f MODULO_03/Bloque_38/compose.yaml logs api`.
- **Docker no conecta:** abre Docker Desktop y espera a que el motor esté listo.
- **Salud indica «sin clave»:** es normal sin `GEMINI_API_KEY`. Si cambiaste
  `.env`, recrea el contenedor.

## Verificación cruzada

El estado y la plantilla para el revisor están en
[verificacion_cruzada.md](docs/verificacion_cruzada.md). Una autorrevisión
diferida es el último recurso y debe identificarse como tal.
