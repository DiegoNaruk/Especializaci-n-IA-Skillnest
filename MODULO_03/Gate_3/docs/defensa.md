# Guion de defensa: Friendly Flete

## 1. Problema (1 min)

Friendly Flete aborda la espera para cotizar traslados de carga liviana entre
Talagante y San Bernardo. La ficha estima 90 solicitudes semanales y esperas
de 15 a 30 minutos; son estimaciones, no mediciones verificadas. La meta es
facilitar una cotización con información clara. Lo construido es una
demostración: responde consultas con reglas y datos simulados, muestra una
tarifa para un tramo concreto y permite consultar un envío ficticio. No reserva
un vehículo, no confirma disponibilidad ni procesa pagos. La arquitectura
planeada en la ficha es más amplia que la implementación actual.
Por eso presentaré por separado lo que ya responde la API, lo que se ensayó
en una cadena experimental y lo que sigue siendo una propuesta. Una respuesta
simulada no equivale a una cotización comercial confirmada.

## 2. Arquitectura (2 min)

La interfaz web y la API son servicios separados en Docker Compose (D-05).
La interfaz consulta por HTTP a FastAPI; Pydantic valida los datos de entrada
(D-03). La API reconoce palabras de cotización, el tramo y el tipo de carga
mediante reglas (D-01). Para el tramo simulado devuelve una tarifa y su fuente;
también ofrece salud y consulta de un envío. Este enfoque es reproducible, pero
no entiende todos los sinónimos ni la negación.

El motor simulado es el predeterminado (D-02). El motor externo no está
integrado y el respaldo simulado requiere permiso explícito. La referencia de
la API se genera a partir de OpenAPI y ejemplos ejecutados en memoria (D-06).
Los filtros y el detector de fundamentación del Bloque 43 pertenecen a una
cadena experimental separada: no protegen esta API (D-04). El registro reúne
6 decisiones, cada una con sus alternativas y costos. La batería seleccionada
reúne 83 pruebas que pasan.

Esta separación permite ejecutar la demostración sin depender de un proveedor
ni de una clave, pero no prueba la calidad de un modelo real. El servicio
valida las solicitudes y devuelve errores para entradas inválidas o recursos
inexistentes. El estado de salud tiene un cuerpo específico cuando el motor
solicitado no está disponible; no todos sus detalles están declarados en
OpenAPI. Los ejemplos de la referencia se ejecutan en memoria: ayudan a
mantener la documentación alineada con el servicio, pero no sustituyen una
instalación independiente ni una sesión de uso. La interfaz y la API tienen
configuración y arranque separados, con el costo de mantener ambos servicios.

## 3. Riesgos y límites (2 min)

La matriz contiene 7 riesgos con puntuaciones ilustrativas, no estadísticas de
producción. Los valores residuales más altos son 16 para R-01, inyección en la
consulta, y R-02, instrucciones hostiles en documentos recuperados. Sus
controles son parciales y experimentales. En el ensayo A-07 una instrucción
separada por guiones evade el filtro (LIM-03); solo se probó en una pregunta.
La revisión de documentos y variantes es una propuesta, sin responsables
asignados ni ejecución demostrada.

Después aparece R-05, con residual 15 y control pendiente: los ensayos no
demuestran que todos los registros y errores protejan las entradas. En la API,
LIM-01 describe el error con una negación y LIM-02 el sinónimo «valor» que no
se reconoce. Los detectores experimentales tampoco identifican una afirmación
añadida (LIM-04) ni una cifra escrita en letras (LIM-05). La prueba de
transferencia con una persona independiente aún no se ha realizado.

En concreto, el ensayo del filtro sí rechaza algunos patrones conocidos, pero
eso no permite extrapolar a todas las variantes. Para R-02 se utiliza el mismo
detector en fragmentos, aunque la evasión mencionada se probó solo en una
pregunta. Por tanto, no corresponde afirmar que el ataque en documentos haya
sido reproducido con esa variante. La negación y el sinónimo son fallos de
interpretación de la API basada en reglas, no respuestas observadas de un
modelo generativo. Las revisiones humanas propuestas para el detector tampoco
se han realizado. Los valores residuales se mantienen porque los ensayos
sintéticos no justifican reducirlos.

## 4. Demo (2 min)

- PASO-1 Servicio vivo
- PASO-2 Cotización y fuente
- PASO-3 Envío simulado
- PASO-4 Envío inexistente
- PASO-5 Mitigaciones experimentales
- PASO-6 Limitación de sinónimos
- PASO-7 Motor no disponible

## 5. Cierre (1 min)

La entrega permite recorrer una cotización y un envío con datos simulados y
dispone de evidencia reproducible para sus decisiones y límites. No demuestra
que el servicio esté listo para producción. Con más tiempo priorizaría medir
el comportamiento con consultas reales autorizadas, mejorar la interpretación
de negaciones y sinónimos, y evaluar controles integrados antes de afirmar que
protegen la API. También realizaría la prueba de transferencia con una persona
independiente. La decisión que mantendría es hacer visible la falta del motor
solicitado, en lugar de cambiarlo sin permiso. Antes de una puesta en marcha
también sería necesario acordar responsables, revisar los registros con datos
de prueba adecuados y volver a evaluar los riesgos. Ninguna de esas acciones
está presentada como completada. Quedo disponible para preguntas.

## Diapositivas

| N | Sección | Qué muestra |
|---|---|---|
| 1 | Problema | Estimaciones de la ficha y alcance de la demostración |
| 2 | Arquitectura | Interfaz, API, reglas y motor simulado |
| 3 | Arquitectura | Decisiones, costos y separación de la cadena experimental |
| 4 | Riesgos | Riesgos residuales más altos y límites conocidos |
| 5 | Demo | Secuencia de consultas y verificaciones |
| 6 | Cierre | Mejoras propuestas y preguntas |

## Preparación y verificación

Desde la raíz del repositorio y con el entorno virtual instalado:

```bash
.venv/bin/python MODULO_03/Gate_3/medir_guion.py
.venv/bin/python -m pytest -q MODULO_03/Gate_3/tests/parciales/test_guion.py
```

La cifra de pruebas se refiere únicamente a la batería que ejecuta el medidor
cuando el guion la menciona: pruebas de la API, del Bloque 43, del registro de
decisiones y del medidor. No representa todas las pruebas del repositorio.

La [referencia de API](../../../docs/api.md) contiene las peticiones y sus
respuestas simuladas; la [presentación](presentacion.md) reúne las seis
diapositivas. El [README principal](../../../README.md) explica cómo
arrancar la API. El ensayo separado se ejecuta con
`.venv/bin/python -m MODULO_03.Bloque_43.verificar_mitigaciones`. La consulta
de «valor» corresponde a MP-10 de la
[matriz de pruebas](../../Bloque_42/docs/matriz_modelo.md); el caso del motor
no disponible requiere otra configuración, descrita en la referencia de API.
Conviene preparar ambas instancias y un respaldo antes de la presentación.

El medidor comprueba presencia y coincidencias, no el sentido de las citas ni
la naturalidad del texto. Los 130 términos por minuto son una estimación:
queda pendiente leer en voz alta con cronómetro, ensayar la demo y pedir a
otra persona que explique el problema y el riesgo principal. No se afirma que
esas actividades humanas ya se hayan hecho.

Fuentes: [ficha funcional](../../Bloque_33/ficha_diseno_funcional.md),
[decisiones](../../Bloque_45/docs/decisiones.md),
[limitaciones](../../Bloque_45/docs/limitaciones.md),
[matriz de riesgos](../../Bloque_43/docs/matriz_riesgos.md) y
[prueba de transferencia](../../../docs/prueba_transferencia.md).
