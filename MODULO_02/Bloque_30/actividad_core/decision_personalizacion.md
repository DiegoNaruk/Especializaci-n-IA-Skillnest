# Decision de personalizacion

## 1. El problema
En una muestra de 20 mensajes de clientes y conductores de fletes, 6 respuestas (30 %) no respetaron el esquema JSON con intencion y prioridad. El modelo identifica el caso, pero falla la consistencia del formato de salida.


## 2. Resultado del metodo de decision
- Fine-tuning completo: 3 puntos
- PEFT: 3 puntos
- RAG: 0 puntos

**Empate entre: Fine-tuning completo, PEFT**

## 3. Tecnica elegida y por que
Elijo PEFT para resolver el empate por costo y tiempo de iteración: con 200 ejemplos etiquetados (unas 16,7 horas a 5 minutos por ejemplo), entrenar un adaptador liviano es más económico y rápido de iterar que reentrenar todos los pesos del modelo, y descarto RAG porque el problema es de formato de salida y no de falta de documentos externos.

## 4. Que necesitarias para ejecutarla
Tengo 200 ejemplos etiquetados y revisé 20 al azar sin encontrar etiquetas contradictorias; para equilibrar la categoría menos representada (cambio_vehiculo, hoy con 14 ejemplos) quiero sumar 16 ejemplos más hasta llegar a 30 (unas 1,3 horas de etiquetado a 5 minutos por ejemplo), con un tope de 3 intentos de entrenamiento.