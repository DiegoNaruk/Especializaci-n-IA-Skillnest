# Friendly Flete

## 1. Problema y alcance

- La ficha estima 90 solicitudes semanales y esperas de 15 a 30 minutos; no son mediciones verificadas.
- La demostración cotiza un tramo y consulta un envío con datos simulados.
- No reserva vehículos, confirma disponibilidad ni procesa pagos.

---

## 2. Arquitectura implementada

Interfaz web → API FastAPI → reglas de cotización y datos simulados.

- Compose configura servicios separados; Pydantic valida las entradas.
- El motor simulado es el predeterminado; el motor real no está integrado.
- Las defensas del Bloque 43 son experimentales y no protegen la API.

---

## 3. Decisiones y costos

| Decisión | Costo |
|---|---|
| D-01: reglas por palabras | No interpretan bien negaciones ni todos los sinónimos. |
| D-02: motor simulado y respaldo explícito | No demuestra disponibilidad de un proveedor real. |
| D-04: defensas experimentales separadas | No protegen la API. |
| D-05 y D-06: servicios separados y referencia generada | Exigen mantener configuración, conectividad y ejemplos. |

Detalle: [decisiones](../../Bloque_45/docs/decisiones.md).

---

## 4. Riesgos y límites

- R-01 y R-02 tienen residual ilustrativo 16; sus controles son parciales.
- A-07 evade un filtro experimental; se probó solo en una pregunta.
- R-05 tiene residual 15; la protección de registros y errores sigue pendiente.
- LIM-01 y LIM-02 afectan la interpretación de la API; LIM-03 a LIM-05 son límites de ensayos separados.

Detalle: [matriz de riesgos](../../Bloque_43/docs/matriz_riesgos.md) y
[limitaciones](../../Bloque_45/docs/limitaciones.md).

---

## 5. Demostración

1. Salud con motor simulado.
2. Cotización y fuente.
3. Envío ficticio.
4. Error de envío inexistente.
5. Ensayo experimental y límite A-07.
6. Sinónimo no reconocido.
7. Error 503 con motor real no disponible.

Si falla la ejecución en vivo: [respaldo del ensayo](demo_respaldo.md).
Su tiempo es estimado; falta el ensayo humano con cronómetro.

---

## 6. Cierre y siguientes pasos

- Mejorar interpretación de consultas y evaluar defensas antes de integrarlas.
- Realizar la prueba de transferencia y asignar responsables para supervisión.
- Confirmar vigencia de imágenes, origen de datos y presentación en vivo.
- Mantener visible cuándo no está disponible el motor solicitado.

Preguntas: [guion](defensa.md) e [informe del Gate](gate3.md).
