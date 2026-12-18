# Ficha de Diseño Funcional — MVP Friendly Flete

## 1. Visión y propuesta de valor
* **Qué es:** mini app / flujo de cotización y despacho automatizado por WhatsApp para fletes livianos a medianos y mudanzas locales (con extensión a traslados/grúa bajo la línea Friendly Grúas).
* **Problema que resuelve:** cotizaciones lentas, dispersas y manuales por mensajería, sin cálculo estandarizado de distancia ni registro ordenado de solicitudes y pagos.
* **Propuesta de valor:** cotización inmediata con cálculo de ruta/distancia, confirmación ágil, enlace de pago y registro centralizado de cada servicio para clientes y operadores.
* **Zona inicial de operación:** Talagante y San Bernardo (con base operativa cercana en Isla de Maipo), enfocada en rutas cortas y de alta recurrencia local.

---

## 2. Roles y actores del sistema
* **Cliente (persona o comercio local):** solicita cotización indicando origen, destino, tipo de carga/vehículo y ventana horaria; recibe precio estimativo, confirma el viaje y realiza el pago.
* **Operador / Despachador:** revisa solicitudes entrantes, asigna unidad/vehículo disponible, valida estados del servicio y consulta métricas diarias de operación.
* **Conductor / Unidad de reparto o traslado:** recibe la orden confirmada con dirección, contacto y detalles de carga; reporta avance (en camino, cargado, entregado/finalizado).
* **Sistema de automatización y datos:** orquesta conversaciones, calcula distancias, guarda estados y dispara notificaciones o reportes.

---

## 3. Alcance del MVP (In / Out)

### Incluido en el MVP

* Cálculo automático de distancia y estimación de tarifa según reglas configurables (tarifa base + costo por km + recargos simples, p. ej., ayuda en carga/urgencia o tramo).
* Generación de resumen de cotización y enlace de cobro vía Mercado Pago.
* Persistencia de solicitudes, cotizaciones y estados en base de datos relacional (Supabase / PostgreSQL).
* Notificación de despacho al conductor/operador y reporte diario resumido de KPIs (solicitudes, convertidas, ingresos estimados).

### Fuera del alcance del MVP (v2+)
* Flujo guiado en WhatsApp para capturar datos mínimos de cotización y reserva.
* App nativa iOS/Android independiente con seguimiento GPS en tiempo real segundo a segundo.
* Subasta dinámica de precios o asignación algorítmica compleja multi-flota.
* Facturación electrónica compleja integrada o conciliación contable avanzada.
* Tarifario multi-región con reglas complejas de peajes dinámicos o seguros especializados por carga de alto valor.

---

## 4. Flujo funcional end-to-end

1. **Inicio y captura de solicitud:** el cliente escribe por WhatsApp y el flujo solicita origen, destino, descripción breve de carga (o tipo de servicio) y fecha/hora deseada.
2. **Validación y cálculo de ruta:** el sistema normaliza ubicaciones y calcula distancia/tiempo usando servicios de mapas (Mapbox / Google Maps Distance Matrix).
3. **Cotización y confirmación:** calcula el monto según reglas de negocio y presenta al cliente el desglose claro, vigencia de la cotización y botón/enlace para confirmar y pagar.
4. **Pago y reserva:** al aprobarse el pago en Mercado Pago (vía webhook/confirmación), el pedido pasa a estado **Confirmado** y se genera un identificador único de servicio.
5. **Despacho y ejecución:** se envía la ficha operativa al conductor/operador; el servicio avanza por estados claros (`Confirmado` -> `En camino al origen` -> `En ruta` -> `Completado` o `Cancelado/Reprogramado`).
6. **Cierre y reporte:** al finalizar, se registra el cierre y se alimenta el resumen diario de operación para seguimiento.

---

## 5. Reglas de negocio y estados clave
* **Campos obligatorios para cotizar:** punto de origen, punto de destino y tipo/tamaño de carga; si falta algún dato, el bot repregunta de forma breve antes de calcular.
* **Vigencia de cotización:** toda cotización tiene tiempo acotado (por ejemplo, 30–60 minutos) para evitar desfasajes por tráfico o disponibilidad.
* **Estados del pedido:** `Borrador/Cotizado`, `Pendiente de pago`, `Confirmado`, `En curso`, `Finalizado`, `Cancelado`.
* **Excepciones básicas:** si la distancia excede el radio operativo definido para el MVP o no se encuentra ruta válida, se deriva a atención manual del operador en lugar de fallar en silencio.

---

## 6. Arquitectura funcional y datos mínimos
* **Canal de interacción:** WhatsApp conectado a motor de flujos (n8n) para manejo conversacional y webhooks.
* **Servicios geográficos y pagos:** APIs de mapas para distancia/ruta y Mercado Pago para enlaces de cobro y notificación de estado de pago.
* **Almacenamiento (Supabase / PostgreSQL):**
  * `clientes`: teléfono/identificador, nombre, historial de pedidos.
  * `servicios`: `id_servicio`, `cliente_id`, `origen`, `destino`, `distancia_km`, `monto_clp`, `estado`, `fecha_programada`, `creado_en`.
  * `pagos`: `id_pago`, `servicio_id`, `estado_pago`, `monto`, `actualizado_en`.
* **Observabilidad básica:** registro de errores de webhook o APIs externas con alerta al operador para reintento o gestión manual.

---

## 7. Criterios de aceptación y métricas del MVP
* **Tasa de cotizaciones completadas:** un usuario con datos válidos obtiene precio y enlace de pago en menos de 1–2 minutos sin bucles infinitos.
* **Consistencia de estados:** un pago aprobado actualiza el estado del pedido a `Confirmado` sin duplicar órdenes.
* **Trazabilidad operativa:** el operador puede ver al final del día cuántas cotizaciones se emitieron, cuántas se pagaron/confirmaron y el total generado.
* **Resiliencia:** ante caída temporal de un servicio externo o dirección ambigua, el sistema informa amablemente y ofrece paso a operador humano.