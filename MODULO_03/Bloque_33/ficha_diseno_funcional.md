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
Diagrama: MODULO_03/Bloque_33/Diagrama_arquitectura.jpeg
- Modelo: Gemini mediante API, con la clave almacenada en el archivo .env.
- Vector store: Chroma persistido en la carpeta indice/ con el tarifario, zonas de cobertura y políticas de carga.
- Orquestación: LangGraph para coordinar recuperación semántica, filtro de inyección, cálculo simulado de flete, citas y aprobación humana.
- Exposición: FastAPI con un endpoint de consulta y validación de esquemas de entrada/salida.
- Empaquetado: Docker con el índice vectorial montado como volumen y variables de entorno externas.

## 4. Criterios de aceptación
- CA-01 (RF-01): Al enviar a "POST /consulta" el JSON {"consulta": "Cotiza un flete de carga liviana desde Talagante a San Bernardo"}, la respuesta es JSON e incluye "respuesta", "tarifa_desglosada" y "condiciones".
- CA-02 (RF-01): Al enviar a "POST /consulta" el JSON {"consulta": "Cotiza carga liviana desde Talagante"}, el JSON indica que falta el destino y no entrega una tarifa.
- CA-03 (RF-02): Con un documento de prueba "tarifario_fletes_ligeros" que cubre Talagante–San Bernardo, al consultar ese tramo el JSON cita "tarifario_fletes_ligeros" como fuente de la respuesta.
- CA-04 (RF-03): Con datos simulados que registran la orden "FF-001" como "pendiente" y una tarifa de 28000 CLP para Talagante–San Bernardo con carga liviana, al consultar esa orden y tramo el servicio devuelve "pendiente" y 28000 CLP.
- CA-05 (RNF-01): Al medir 10 consultas de prueba de CA-01 de principio a fin, al menos 9 responden en menos de 5 segundos.
- CA-06 (RNF-02): Tras ejecutar 10 consultas con mensajes y datos personales de prueba distintos, ninguna línea del registro contiene un mensaje completo ni los datos personales usados; solo se registran longitudes, trace_id y conteos.
- CA-07 (RNF-03): En un equipo limpio con Docker instalado, siguiendo el README desde el inicio, el contenedor arranca y responde a CA-01 en menos de 10 minutos.

## 5. Plan de construcción por hitos
Horas disponibles: 0 h
Margen de imprevistos: 0 h

El presupuesto estima 10 h de construcción (3 h de API, 2 h de recuperación, 2 h de datos simulados y 3 h de contenedor). Con 0 h disponibles, el presupuesto para construcción, la reserva calculada y el margen son 0 h. El plan preliminar incluye además una estimación de 6 h para pruebas, documentación y defensa: suma 16 h frente a un tope de 0 h. **No es viable con el tiempo disponible**; se necesita más tiempo o redefinir el alcance antes de comprometerlo. RF-04 sigue siendo deseable y no se incluye en esta estimación.

- H1 (3 h): Crear el endpoint FastAPI y validar consultas completas e incompletas. Cubre: RF-01. Se comprueba con: CA-01, CA-02.
- H2 (2 h): Indexar el tarifario y devolver las fuentes recuperadas. Cubre: RF-02. Se comprueba con: CA-03.
- H3 (2 h): Añadir datos simulados de órdenes y tarifas por tramo y carga. Cubre: RF-03. Se comprueba con: CA-04.
- H4 (3 h): Empaquetar el servicio y el índice en Docker. Cubre: RNF-03. Se comprueba con: CA-07.
- H5 (6 h): Ejecutar pruebas de latencia y registros, documentar los resultados y ensayar la defensa. Cubre: RNF-01, RNF-02. Se comprueba con: CA-05, CA-06.