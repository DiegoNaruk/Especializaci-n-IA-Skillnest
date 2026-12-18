# Estructura de la defensa: Friendly Flete

Esta lección es de lectura y preparación para el **Gate 3 / Capstone**. El guion
medido y el ensayo completo corresponden a actividades posteriores.

## Qué se evalúa

| Criterio | Puntos |
|---|---:|
| Problema, requerimientos y arquitectura | 10 |
| Funcionamiento de punta a punta | 25 |
| Integración de IA, orquestación y RAG | 15 |
| Backend con FastAPI y Docker | 15 |
| QA y pruebas | 10 |
| Seguridad, riesgos y trazabilidad | 10 |
| Documentación técnica | 5 |
| Demo y defensa | 10 |
| **Total** | **100** |

El material indica que este Gate representa el 45 % de la nota final. La
existencia de un criterio no demuestra que este proyecto ya lo cumpla.

## Presupuesto de ocho minutos

| Parte | Tiempo | Referencia de palabras |
|---|---:|---:|
| Problema y alcance | 1 min | 130 |
| Arquitectura y decisiones | 2 min | 260 |
| Riesgos y límites | 2 min | 260 |
| Demostración | 2 min | Se ejecuta, no se lee |
| Cierre | 1 min | 130 |
| **Total** | **8 min** | **780 palabras habladas estimadas** |

La estimación usa 130 palabras por minuto. La demo también necesita tiempo
para escribir, esperar y comprobar respuestas; hay que cronometrarla.

## Problema y alcance

La [ficha funcional](../Bloque_33/ficha_diseno_funcional.md) estima unas
90 solicitudes semanales y esperas de 15 a 30 minutos por cotización manual
para vecinos y comercios de Talagante y San Bernardo. Son **estimaciones de la
ficha**, no mediciones verificadas. La meta planteada es reducir el tiempo de
obtención de una cotización.

Lo implementado es una demostración con una tarifa y un envío simulados. No
confirma disponibilidad ni pago, y no integra un modelo real. La arquitectura
planeada en la ficha no debe presentarse como la arquitectura implementada.

## Arquitectura: borrador para el autochequeo

Friendly Flete separa una interfaz web y una API, configuradas como servicios distintos en Docker Compose. La interfaz envía consultas por HTTP a FastAPI. La API valida el cuerpo con Pydantic y usa reglas para identificar una solicitud de tarifa, el tramo y el tipo de carga. Para el tramo simulado devuelve una estimación con su fuente; también permite consultar salud y el estado de un envío. El motor simulado es el predeterminado y el respaldo requiere permiso explícito. El modelo externo todavía no está integrado. Los filtros y la comprobación de fundamentación del Bloque 43 son experimentales y no protegen esta API. Las decisiones y sus costos están documentados.

El límite de esta sección es 260 palabras a la velocidad estimada. Si fuera
necesario recortarla, quitaría detalles secundarios de configuración antes que
el recorrido de la petición, las decisiones y la separación de las defensas.

Fuentes: [decisiones D-01 a D-06](../Bloque_45/docs/decisiones.md),
[composición](../Bloque_38/compose.yaml) y [referencia de la API](../../docs/api.md).

## Riesgos: empezar por el residual mayor

La [matriz de riesgos](../Bloque_43/docs/matriz_riesgos.md) sitúa primero
**R-01** y **R-02**, ambos con residual 16, clasificado como crítico. Sus
controles son parciales y experimentales; A-07 evade un filtro y solo se probó
en una pregunta. El siguiente es R-05, residual 15 y estado pendiente.
Las puntuaciones son estimaciones, no mediciones de producción; las revisiones
humanas están propuestas, no asignadas ni demostradas.

En la API, MP-08 muestra un error con una negación y MP-10 un sinónimo no
reconocido. En los ensayos separados, H-04 y H-05 muestran límites del detector
de fundamentación. Están descritos en [limitaciones](../Bloque_45/docs/limitaciones.md).

## Demostración propuesta: siete pasos

| Paso | Qué mostrar | Resultado o advertencia |
|---|---|---|
| 1 | `GET /salud` | HTTP 200 y motor simulado activo. |
| 2 | `POST /consulta` con el tramo cubierto | Tarifa simulada y fuente del tarifario. |
| 3 | `GET /envios/FF-001` | Pedido simulado existente. |
| 4 | `GET /envios/FF-999` | HTTP 404 para un identificador válido inexistente. |
| 5 | Verificación de mitigaciones del Bloque 43 | Ensayo separado; no demuestra que la API esté protegida. |
| 6 | Pregunta de MP-10 con «valor» | Mostrar la limitación: no encuentra la tarifa. |
| 7 | Servicio solicitado con motor real, sin clave ni respaldo | HTTP 503; requiere configurar y arrancar otra instancia. |

Los pasos y respuestas de la API están en la [referencia](../../docs/api.md);
el ensayo experimental se explica en [Bloque 43](../Bloque_43/README.md).
La secuencia completa **no se ha ensayado ni cronometrado**. Como apoyo si
falla la demo, se pueden mostrar las respuestas ejecutadas en memoria de la
referencia, indicando que no son una grabación de un ensayo en vivo. Antes de
la defensa debe prepararse un respaldo del ensayo real.

## Autochequeo

1. **Arquitectura:** el borrador tiene 110 palabras, contadas por espacios:
   cabe en el límite de 260 y equivale aproximadamente a 51 segundos a 130
   palabras por minuto. Falta medirlo en voz alta. Se recortan primero detalles
   secundarios, no las limitaciones ni el recorrido principal.
2. **Tres afirmaciones respaldadas:** D-02 está en el
   [registro de decisiones](../Bloque_45/docs/decisiones.md); MP-08 está en la
   [matriz de pruebas](../Bloque_42/docs/matriz_modelo.md); los residuales de
   R-01 y R-02 están en la [matriz de riesgos](../Bloque_43/docs/matriz_riesgos.md).
   La estimación de 90 solicitudes tiene como fuente la ficha, pero falta
   validarla con datos reales.
3. **Riesgos más altos:** R-01 y R-02, ambos con residual 16; aparecen primero
   en la sección de riesgos. Sus controles no protegen la API.
4. **Si faltan 30 segundos:** omitiría el paso 3, que consulta un pedido
   simulado. Mantendría la cotización del paso 2, porque muestra el propósito
   central, junto con al menos un error o límite para no ocultar el alcance.

La [prueba de transferencia](../../docs/prueba_transferencia.md) sigue
pendiente. No se debe afirmar que otra persona ya pudo instalar o ejecutar el
proyecto sin ayuda.
