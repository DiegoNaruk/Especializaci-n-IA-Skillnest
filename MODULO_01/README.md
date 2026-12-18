# Módulo 1: fundamentos de integración con modelos de lenguaje

Este módulo reúne ejercicios progresivos para configurar un entorno de desarrollo, consumir una API de IA generativa y diseñar prompts para tareas estructuradas. Los ejemplos culminan en una miniaplicación de fletes y en una evaluación repetida de respuestas.

## Contenidos

| Bloques | Temas |
| --- | --- |
| [Bloque 04](./Bloque_04/) | Variables de entorno y configuración inicial. |
| [Bloque 05](./Bloque_05/) | Peticiones HTTP, encabezados, payloads y pruebas de conexión. |
| [Bloque 06](./Bloque_06/), [07](./Bloque_07/), [08](./Bloque_08/) | Consumo de Gemini, manejo de respuestas y evolución de un ejemplo monolítico a funciones reutilizables. |
| [Bloque 09](./Bloque_09/) | Comparación de modelos y decisión de arquitectura para una miniaplicación de fletes. |
| [Bloque 10](./Bloque_10/) | Banco de prompts, respuestas JSON estructuradas y registro de resultados de validación. |

## Estructura

```text
MODULO_01/
├── Bloque_04/       # Configuración y variables de entorno
├── Bloque_05/       # Peticiones HTTP
├── Bloque_06/       # Primeros ejemplos de consumo de Gemini
├── Bloque_07/       # Manejo de errores y separación de funciones
├── Bloque_08/       # Uso y costo de tokens
├── Bloque_09/       # Comparativa y decisión de arquitectura
├── Bloque_10/       # Prompts estructurados y evaluación
├── src/
│   └── requirements.txt
└── README.md
```

Los scripts y ejercicios se mantienen organizados por bloque; algunos hacen llamadas reales a Gemini y pueden consumir cuota de la API.

## Configuración

Ejecuta estos comandos desde la raíz del repositorio:

```bash
python3.14 -m venv .venv
.venv/bin/python -m pip install -r MODULO_01/src/requirements.txt
cp MODULO_01/.env.example MODULO_01/.env
```

Edita `MODULO_01/.env` y reemplaza el valor de ejemplo por tu propia clave. Los ejemplos usan principalmente `AI_API_KEY_GENAI` y, según el bloque, `AI_MODEL`. No compartas ni subas el archivo `.env`; el archivo `.env.example` sirve como plantilla.

Para ejecutar un ejemplo desde la raíz:

```bash
.venv/bin/python MODULO_01/Bloque_06/consumir_gemini.py
```

Revisa el script antes de ejecutarlo: los ejercicios que llaman a la API necesitan conexión y pueden generar consumo. El ejemplo de [variables_entorno.py](./Bloque_04/variables_entorno.py) imprime los valores cargados; no lo ejecutes con una clave real en una terminal o salida compartida.

## Notas

- Los resultados del banco de prompts se generan dentro de `Bloque_10/prompts/`.
- Los ejemplos tienen fines educativos y pueden usar modelos, formatos o precios configurados específicamente para cada ejercicio.
- La comparación de modelos y la decisión de arquitectura están documentadas en [decision_arquitectura.md](./Bloque_09/decision_arquitectura.md).
