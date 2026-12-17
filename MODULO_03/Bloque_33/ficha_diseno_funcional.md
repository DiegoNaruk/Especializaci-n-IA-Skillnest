# Ficha de Diseño Funcional

## 1. Problema de negocio
Los comercios locales y vecinos de Talagante y San Bernardo que necesitan trasladar carga liviana o mediana realizan unas 90 solicitudes semanales (estimación) por mensajes dispersos, esperando entre 15 y 30 minutos por una cotización manual. El cálculo improvisado de distancias y tarifas provoca pérdida de clientes por demora y desorden en los cobros y reservas. Se espera que cualquier usuario obtenga una cotización tarifada con condiciones claras de servicio y enlace de pago en menos de un minuto.

## 2. Requerimientos y alcance (MVP)
### Requerimientos funcionales
- RF-01: El usuario envía una consulta o solicitud de flete en texto a un endpoint de consulta y recibe en JSON el desglose de tarifa, condiciones aplicables y respuesta fundamentada.
- RF-02: Cada respuesta sobre tarifas, cobertura o políticas de carga incluye al menos una fuente citada con el nombre del documento operativo o tarifario correspondiente.
- RF-03: El servicio consulta el estado de una orden de flete y calcula el valor estimativo según tramo y tipo de carga usando datos simulados.
- RF-04: Un operador humano aprueba o rechaza mediante punto de supervisión antes de confirmar un servicio con carga especial o fuera de radio estándar.
- RF-05: Una interfaz web muestra el panel administrativo de solicitudes y el historial completo de viajes.
- RF-06: El servicio se conecta directamente a pasarelas de pago productivas y APIs de tráfico en tiempo real con flota activa.

### Requerimientos no funcionales
- RNF-01: El endpoint de consulta responde en menos de 5 segundos en al menos 9 de cada 10 solicitudes de prueba.
- RNF-02: En los registros de las 10 consultas de prueba, ninguna línea contiene el texto completo del mensaje ni datos personales del cliente, solo longitudes, trace_id y conteos.
- RNF-03: El servicio levanta desde cero en un contenedor Docker, siguiendo el README, en menos de 10 minutos.

### Alcance
Imprescindible: RF-01, RF-02, RF-03
Deseable: RF-04
Fuera de alcance: RF-05 (no hay frontend web en el alcance del programa), RF-06 (requiere credenciales bancarias y operación comercial en vivo)

## 3. Arquitectura de la solución
Diagrama: docs/diagrama_arquitectura.png
- Modelo: Gemini mediante API, con la clave almacenada en el archivo .env.
- Vector store: Chroma persistido en la carpeta indice/ con el tarifario, zonas de cobertura y políticas de carga.
- Orquestación: LangGraph para coordinar recuperación semántica, filtro de inyección, cálculo simulado de flete, citas y aprobación humana.
- Exposición: FastAPI con un endpoint de consulta y validación de esquemas de entrada/salida.
- Empaquetado: Docker con el índice vectorial montado como volumen y variables de entorno externas.

## 4. Criterios de aceptación
[PENDIENTE: se completa en el Bloque 34]

## 5. Plan de construcción por hitos
[PENDIENTE: se completa en el Bloque 34]