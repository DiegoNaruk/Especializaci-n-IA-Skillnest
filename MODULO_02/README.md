# Módulo 2: pipelines, agentes y sistemas RAG

Este módulo amplía la integración con modelos de lenguaje hacia aplicaciones compuestas: clientes y cadenas, agentes con herramientas, recuperación aumentada por generación (RAG), evaluación, control de costos y mecanismos de supervisión.

## Contenidos

| Bloques | Temas |
| --- | --- |
| [Bloque 12](./Bloque_12/), [13](./Bloque_13/) | Prompts, llamadas al modelo y estrategias de reintento. |
| [Bloques 14](./Bloque_14/), [15](./Bloque_15/), [16](./Bloque_16/), [17](./Bloque_17/) | Clientes API, procesamiento de texto, métricas y límites de la evaluación por palabras. |
| [Bloque 18](./Bloque_18/), [19](./Bloque_19/), [20](./Bloque_20/) | Cadenas con LangChain, enrutamiento, manejo de errores y orquestación. |
| [Bloque 21](./Bloque_21/), [22](./Bloque_22/), [23](./Bloque_23/) | Agentes, herramientas, memoria, aprobación humana y límites de autonomía. |
| [Bloque 24](./Bloque_24/), [25](./Bloque_25/), [26](./Bloque_26/) | Chunking, embeddings, almacenes vectoriales, recuperación semántica y citas. |
| [Bloque 27](./Bloque_27/), [28](./Bloque_28/) | Evaluación de recuperación y RAG, métricas, costos y comprobaciones previas. |
| [Bloque 29](./Bloque_29/), [30](./Bloque_30/) | Preparación y validación de datasets, tuning y comparación de estrategias. |
| [Bloque 31](./Bloque_31/) | Logging estructurado, `trace_id`, consumo de tokens y filtro de inyección en RAG. |
| [Bloque 32](./Bloque_32/) | Versionado de prompts, punto de supervisión humana y matriz de riesgos. |

## Estructura

```text
MODULO_02/
├── Bloque_12/ ... Bloque_32/  # Ejercicios y material organizado por bloque
├── src/
│   └── requirements.txt
└── README.md
```

Los ejercicios son ejemplos independientes; consulta cada bloque para ver sus archivos, requisitos y datos de entrada. Algunos scripts generan archivos locales, como índices vectoriales o checkpoints, que no forman parte del código fuente.

## Configuración

Desde la raíz del repositorio, crea un entorno e instala las dependencias de este módulo:

```bash
python3.14 -m venv .venv
.venv/bin/python -m pip install -r MODULO_02/src/requirements.txt
```

En VS Code, selecciona `.venv/bin/python` con **Python: Select Interpreter**. Para los ejemplos que llaman a Gemini, copia la plantilla y agrega una clave válida:

```bash
cp MODULO_02/.env.example MODULO_02/.env
```

Configura `AI_API_KEY_GENAI` en `MODULO_02/.env` o define `GEMINI_API_KEY` en el entorno. No compartas ni subas el archivo `.env`; no incluyas claves en el código.

Ejemplo de ejecución desde la raíz:

```bash
.venv/bin/python MODULO_02/Bloque_19/enrutamiento.py
```

## Gate 2: referencia local reproducible

El servicio de referencia usa Chroma persistido, embeddings y un LLM simulados. Permite ensayar el flujo sin clave de API ni llamadas facturables. El índice local se crea en `MODULO_02/Gate_2/indice_gate2/`; se reutiliza en ejecuciones posteriores y Git lo ignora.

Desde la raíz del repositorio:

```bash
.venv/bin/python -m pip install -r MODULO_02/src/requirements.txt
.venv/bin/python -m MODULO_02.Gate_2.servicio_rag
.venv/bin/python -m MODULO_02.Gate_2.verificar_entorno
.venv/bin/python -m MODULO_02.Gate_2.servicio_rag
.venv/bin/python -m pytest -p no:cacheprovider test_gate2.py MODULO_02/Gate_2 -v
```

La primera ejecución crea el índice; la siguiente debe informar que lo reutilizó. El verificador comprueba paquetes, versión de Python e índice sin mostrar secretos. La clave Gemini es opcional para esta demo simulada; usa `--require-api-key` solo al validar un servicio que llame al modelo real. En este repositorio se acepta `AI_API_KEY_GENAI` o `GEMINI_API_KEY` en `MODULO_02/.env` o en el entorno.

La referencia no reemplaza la entrega propia: adapta el corpus, demuestra precisión/exhaustividad sobre tus consultas, documenta costo/latencia como real o simulado, y conecta los riesgos altos/críticos de tu matriz con supervisión concreta. No presentes los ejemplos sintéticos como métricas de tu proyecto.

## Consideraciones

- Los scripts que consultan servicios externos requieren conexión y pueden consumir cuota o generar costos.
- Algunos bloques contienen pruebas automatizadas; otros son demostraciones ejecutables. Revisa el archivo antes de correrlo y configura las credenciales solo cuando sean necesarias.
- Las métricas automáticas no garantizan por sí solas la calidad de las respuestas. Consulta [los límites de la evaluación por palabras](./Bloque_17/limites_metrica.md) y, para agentes, [los límites de autonomía](./Bloque_23/limites_autonomia.md).
- El material es educativo y no implica que los ejemplos estén listos para desplegarse en producción.
