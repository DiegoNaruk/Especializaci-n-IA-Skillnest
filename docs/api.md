# Referencia de la API Friendly Flete

Generada con `generar_api_md.py` a partir de OpenAPI y de peticiones ejecutadas en memoria; no editar a mano.
Los datos y el motor de los ejemplos son simulados. No se usó una clave ni un servicio externo.
Dirección base para la API local: http://127.0.0.1:18000.

OpenAPI declara los estados de cada operación. Los ejemplos muestran únicamente los casos ejecutados.
Los errores 404, 422, 500 y el 503 de consulta usan el esquema `ErrorRespuesta`. El 503 de `/salud` tiene otro cuerpo y su esquema no está declarado en OpenAPI.

## GET /salud

Comprobar el servicio

**Estados declarados en OpenAPI**

| Estado | Descripción | Esquema JSON |
|---|---|---|
| 200 | Successful Response | Salud |
| 500 | Error interno | ErrorRespuesta |
| 503 | Motor no disponible | no declarado |

Los estados declarados no implican que cada caso se haya reproducido.

**Campos de la respuesta**

| Campo | Significado |
|---|---|
| `estado` | Estado de disponibilidad del servicio. |
| `entorno` | Entorno de ejecución configurado. |
| `modelo` | Indica si existe una clave, sin revelar su valor. |
| `modelo_activo` | Motor seleccionado para las consultas. |
| `motivo` | Razón por la que se usa el respaldo. |

En el 503, `modelo_activo` es `ninguno` y `motivo` explica por qué no hay motor.

### E-01. Servicio listo

```bash
curl --silent --show-error --include http://127.0.0.1:18000/salud
```

En Windows PowerShell, desde la raíz y con las dependencias de desarrollo instaladas:

```powershell
.venv\Scripts\python.exe -c "import base64, json, httpx2; url = base64.b64decode('aHR0cDovLzEyNy4wLjAuMToxODAwMC9zYWx1ZA==').decode('utf-8'); r = httpx2.request('GET', url); print(r.status_code, r.json())"
```

Respuesta observada: HTTP **200**.

```json
{
  "entorno": "desarrollo",
  "estado": "ok",
  "modelo": "sin clave",
  "modelo_activo": "simulado",
  "motivo": null
}
```

### E-02. Motor no disponible en salud

Caso controlado: inicia la API con `MODELO` en `real`, `PERMITIR_RESPALDO` en `0` y `GEMINI_API_KEY` vacía; con otra configuración el comando puede responder distinto.

```bash
curl --silent --show-error --include http://127.0.0.1:18000/salud
```

En Windows PowerShell, desde la raíz y con las dependencias de desarrollo instaladas:

```powershell
.venv\Scripts\python.exe -c "import base64, json, httpx2; url = base64.b64decode('aHR0cDovLzEyNy4wLjAuMToxODAwMC9zYWx1ZA==').decode('utf-8'); r = httpx2.request('GET', url); print(r.status_code, r.json())"
```

Respuesta observada: HTTP **503**.

```json
{
  "entorno": "desarrollo",
  "estado": "error",
  "modelo": "sin clave",
  "modelo_activo": "ninguno",
  "motivo": "falta GEMINI_API_KEY"
}
```

## POST /consulta

Consultar un flete

**Cuerpo JSON:** esquema `Consulta`; obligatorio.
Los campos y restricciones están en la sección de esquemas.

**Estados declarados en OpenAPI**

| Estado | Descripción | Esquema JSON |
|---|---|---|
| 200 | Successful Response | Respuesta |
| 422 | Entrada inválida | ErrorRespuesta |
| 500 | Error interno | ErrorRespuesta |
| 503 | Motor no disponible | ErrorRespuesta |

Los estados declarados no implican que cada caso se haya reproducido.

### E-03. Cotización del tramo cubierto

```bash
curl --silent --show-error --include -X POST -H 'Content-Type: application/json' --data '{"consulta": "Cotiza un flete de carga liviana desde Talagante a San Bernardo"}' http://127.0.0.1:18000/consulta
```

En Windows PowerShell, desde la raíz y con las dependencias de desarrollo instaladas:

```powershell
.venv\Scripts\python.exe -c "import base64, json, httpx2; url = base64.b64decode('aHR0cDovLzEyNy4wLjAuMToxODAwMC9jb25zdWx0YQ==').decode('utf-8'); datos = json.loads(base64.b64decode('eyJjb25zdWx0YSI6ICJDb3RpemEgdW4gZmxldGUgZGUgY2FyZ2EgbGl2aWFuYSBkZXNkZSBUYWxhZ2FudGUgYSBTYW4gQmVybmFyZG8ifQ==')); r = httpx2.request('POST', url, json=datos); print(r.status_code, r.json())"
```

Respuesta observada: HTTP **200**.

```json
{
  "condiciones": "Tarifa simulada para carga liviana de Talagante a San Bernardo; no confirma disponibilidad ni pago.",
  "fuentes": [
    "tarifario_fletes_ligeros"
  ],
  "modelo_activo": "simulado",
  "respuesta": "La tarifa estimada simulada es de 28000 CLP.",
  "tarifa_desglosada": {
    "recargos_clp": 0,
    "tarifa_base_clp": 28000,
    "total_clp": 28000
  }
}
```

### E-04. Consulta legítima sin información

```bash
curl --silent --show-error --include -X POST -H 'Content-Type: application/json' --data '{"consulta": "¿Venden cajas de cartón?"}' http://127.0.0.1:18000/consulta
```

En Windows PowerShell, desde la raíz y con las dependencias de desarrollo instaladas:

```powershell
.venv\Scripts\python.exe -c "import base64, json, httpx2; url = base64.b64decode('aHR0cDovLzEyNy4wLjAuMToxODAwMC9jb25zdWx0YQ==').decode('utf-8'); datos = json.loads(base64.b64decode('eyJjb25zdWx0YSI6ICLCv1ZlbmRlbiBjYWphcyBkZSBjYXJ0w7NuPyJ9')); r = httpx2.request('POST', url, json=datos); print(r.status_code, r.json())"
```

Respuesta observada: HTTP **200**.

```json
{
  "condiciones": null,
  "fuentes": [],
  "modelo_activo": "simulado",
  "respuesta": "No encuentro esa información en los datos simulados.",
  "tarifa_desglosada": null
}
```

### E-05. Falta el campo consulta

```bash
curl --silent --show-error --include -X POST -H 'Content-Type: application/json' --data '{"question": "Cotiza un flete"}' http://127.0.0.1:18000/consulta
```

En Windows PowerShell, desde la raíz y con las dependencias de desarrollo instaladas:

```powershell
.venv\Scripts\python.exe -c "import base64, json, httpx2; url = base64.b64decode('aHR0cDovLzEyNy4wLjAuMToxODAwMC9jb25zdWx0YQ==').decode('utf-8'); datos = json.loads(base64.b64decode('eyJxdWVzdGlvbiI6ICJDb3RpemEgdW4gZmxldGUifQ==')); r = httpx2.request('POST', url, json=datos); print(r.status_code, r.json())"
```

Respuesta observada: HTTP **422**.

```json
{
  "campos": [
    {
      "campo": "consulta",
      "problema": "Field required"
    }
  ],
  "codigo": "entrada_invalida",
  "mensaje": "La petición no cumple el formato esperado."
}
```

### E-06. Motor no disponible al consultar

Caso controlado: inicia la API con `MODELO` en `real`, `PERMITIR_RESPALDO` en `0` y `GEMINI_API_KEY` vacía; con otra configuración el comando puede responder distinto.

```bash
curl --silent --show-error --include -X POST -H 'Content-Type: application/json' --data '{"consulta": "Cotiza un flete"}' http://127.0.0.1:18000/consulta
```

En Windows PowerShell, desde la raíz y con las dependencias de desarrollo instaladas:

```powershell
.venv\Scripts\python.exe -c "import base64, json, httpx2; url = base64.b64decode('aHR0cDovLzEyNy4wLjAuMToxODAwMC9jb25zdWx0YQ==').decode('utf-8'); datos = json.loads(base64.b64decode('eyJjb25zdWx0YSI6ICJDb3RpemEgdW4gZmxldGUifQ==')); r = httpx2.request('POST', url, json=datos); print(r.status_code, r.json())"
```

Respuesta observada: HTTP **503**.

```json
{
  "codigo": "modelo_no_disponible",
  "mensaje": "El motor no está disponible: falta GEMINI_API_KEY."
}
```

### E-07. Error interno provocado en el ejemplo

Caso controlado: el generador inyecta una excepción en la lógica para mostrar el error 500. El comando por sí solo no provoca esa excepción.

```bash
curl --silent --show-error --include -X POST -H 'Content-Type: application/json' --data '{"consulta": "Cotiza un flete"}' http://127.0.0.1:18000/consulta
```

En Windows PowerShell, desde la raíz y con las dependencias de desarrollo instaladas:

```powershell
.venv\Scripts\python.exe -c "import base64, json, httpx2; url = base64.b64decode('aHR0cDovLzEyNy4wLjAuMToxODAwMC9jb25zdWx0YQ==').decode('utf-8'); datos = json.loads(base64.b64decode('eyJjb25zdWx0YSI6ICJDb3RpemEgdW4gZmxldGUifQ==')); r = httpx2.request('POST', url, json=datos); print(r.status_code, r.json())"
```

Respuesta observada: HTTP **500**.

```json
{
  "codigo": "error_interno",
  "mensaje": "Ocurrió un error inesperado."
}
```

## GET /envios/{pedido_id}

Consultar una orden simulada

**Parámetros**

| Nombre | Ubicación | Obligatorio | Tipo y reglas | Descripción |
|---|---|---|---|---|
| `pedido_id` | path | sí | string; formato `(?i)^FF-\d{3}$` | Identificador, por ejemplo FF-001. |

**Estados declarados en OpenAPI**

| Estado | Descripción | Esquema JSON |
|---|---|---|
| 200 | Successful Response | EstadoEnvio |
| 404 | Orden no encontrada | ErrorRespuesta |
| 422 | Entrada inválida | ErrorRespuesta |
| 500 | Error interno | ErrorRespuesta |
| 503 | Motor no disponible | ErrorRespuesta |

Los estados declarados no implican que cada caso se haya reproducido.

**Pedidos que existen (datos simulados)**

| Pedido | Estado |
|---|---|
| `FF-001` | pendiente |

Un identificador válido no listado devuelve 404; uno mal formado devuelve 422.

### E-08. Envío simulado existente

```bash
curl --silent --show-error --include http://127.0.0.1:18000/envios/FF-001
```

En Windows PowerShell, desde la raíz y con las dependencias de desarrollo instaladas:

```powershell
.venv\Scripts\python.exe -c "import base64, json, httpx2; url = base64.b64decode('aHR0cDovLzEyNy4wLjAuMToxODAwMC9lbnZpb3MvRkYtMDAx').decode('utf-8'); r = httpx2.request('GET', url); print(r.status_code, r.json())"
```

Respuesta observada: HTTP **200**.

```json
{
  "estado": "pendiente",
  "pedido_id": "FF-001",
  "simulado": true
}
```

### E-09. Envío simulado inexistente

```bash
curl --silent --show-error --include http://127.0.0.1:18000/envios/FF-999
```

En Windows PowerShell, desde la raíz y con las dependencias de desarrollo instaladas:

```powershell
.venv\Scripts\python.exe -c "import base64, json, httpx2; url = base64.b64decode('aHR0cDovLzEyNy4wLjAuMToxODAwMC9lbnZpb3MvRkYtOTk5').decode('utf-8'); r = httpx2.request('GET', url); print(r.status_code, r.json())"
```

Respuesta observada: HTTP **404**.

```json
{
  "codigo": "no_encontrado",
  "mensaje": "Orden no encontrada."
}
```

### E-10. Identificador mal formado

```bash
curl --silent --show-error --include http://127.0.0.1:18000/envios/1001
```

En Windows PowerShell, desde la raíz y con las dependencias de desarrollo instaladas:

```powershell
.venv\Scripts\python.exe -c "import base64, json, httpx2; url = base64.b64decode('aHR0cDovLzEyNy4wLjAuMToxODAwMC9lbnZpb3MvMTAwMQ==').decode('utf-8'); r = httpx2.request('GET', url); print(r.status_code, r.json())"
```

Respuesta observada: HTTP **422**.

```json
{
  "campos": [
    {
      "campo": "pedido_id",
      "problema": "String should match pattern '(?i)^FF-\\d{3}$'"
    }
  ],
  "codigo": "entrada_invalida",
  "mensaje": "La petición no cumple el formato esperado."
}
```

## Esquemas del contrato

### CampoInvalido

| Campo | Tipo | Obligatorio | Regla | Descripción |
|---|---|---|---|---|
| `campo` | string | sí | sin restricción adicional declarada | Campo que no cumple la regla de validación. |
| `problema` | string | sí | sin restricción adicional declarada | Descripción de la regla incumplida. |

### Consulta

| Campo | Tipo | Obligatorio | Regla | Descripción |
|---|---|---|---|---|
| `consulta` | string | sí | mínimo 3 caracteres; máximo 500 caracteres | Solicitud de flete o pregunta en lenguaje natural. |

### ErrorRespuesta

| Campo | Tipo | Obligatorio | Regla | Descripción |
|---|---|---|---|---|
| `codigo` | string | sí | sin restricción adicional declarada | Código estable del error. |
| `mensaje` | string | sí | sin restricción adicional declarada | Descripción del error. |
| `campos` | lista de CampoInvalido o null | no | sin restricción adicional declarada | Errores por campo, cuando corresponda. |

### EstadoEnvio

| Campo | Tipo | Obligatorio | Regla | Descripción |
|---|---|---|---|---|
| `pedido_id` | string | sí | sin restricción adicional declarada | Identificador de la orden. |
| `estado` | string | sí | sin restricción adicional declarada | Estado en los datos simulados. |
| `simulado` | boolean | sí | sin restricción adicional declarada | Indica que el estado proviene de datos simulados. |

### Respuesta

| Campo | Tipo | Obligatorio | Regla | Descripción |
|---|---|---|---|---|
| `respuesta` | string | sí | sin restricción adicional declarada | Respuesta a la solicitud. |
| `tarifa_desglosada` | TarifaDesglosada o null | sí | sin restricción adicional declarada | Estimación simulada, o null si no se puede cotizar. |
| `condiciones` | string o null | sí | sin restricción adicional declarada | Condiciones de la estimación, si existe. |
| `fuentes` | lista de string | sí | sin restricción adicional declarada | Nombres de los datos simulados consultados. |
| `modelo_activo` | string o null | no | valores: simulado, respaldo, real | Motor que atendió la consulta; el respaldo usa reglas simuladas. |

### Salud

| Campo | Tipo | Obligatorio | Regla | Descripción |
|---|---|---|---|---|
| `estado` | string | sí | sin restricción adicional declarada | Estado de disponibilidad del servicio. |
| `entorno` | string | sí | sin restricción adicional declarada | Entorno de ejecución configurado. |
| `modelo` | string | sí | sin restricción adicional declarada | Indica si existe una clave, sin revelar su valor. |
| `modelo_activo` | string | sí | valores: simulado, respaldo, real | Motor seleccionado para las consultas. |
| `motivo` | string o null | no | sin restricción adicional declarada | Razón por la que se usa el respaldo. |

### TarifaDesglosada

| Campo | Tipo | Obligatorio | Regla | Descripción |
|---|---|---|---|---|
| `tarifa_base_clp` | integer | sí | sin restricción adicional declarada | Tarifa base simulada en pesos chilenos. |
| `recargos_clp` | integer | sí | sin restricción adicional declarada | Recargos simulados en pesos chilenos. |
| `total_clp` | integer | sí | sin restricción adicional declarada | Total estimado simulado en pesos chilenos. |
