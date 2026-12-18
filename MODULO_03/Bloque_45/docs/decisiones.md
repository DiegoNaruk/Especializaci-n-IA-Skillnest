# Decisiones de arquitectura

Estas decisiones describen el estado actual del proyecto; las alternativas son opciones
razonables no implementadas, no un registro de deliberaciones históricas.

## D-01 Reglas de cotización por palabras

- **Estado:** vigente
- **Contexto:** La demostración necesita responder de manera repetible para un tarifario simulado pequeño.
- **Decisión:** La API reconoce palabras de cotización, el origen, el destino y el tipo de carga mediante reglas.
- **Alternativas descartadas:** Un modelo de lenguaje o recuperación semántica requerirían evaluación, infraestructura y controles adicionales que no se han incorporado.
- **Costo:** Las reglas no interpretan la negación ni todos los sinónimos; se reproducen LIM-01 y LIM-02.

## D-02 Motor simulado y respaldo explícito

- **Estado:** vigente
- **Contexto:** La ejecución local y las pruebas deben funcionar sin claves ni servicios externos.
- **Decisión:** El motor simulado es el predeterminado; solicitar el real sin disponibilidad falla, salvo que se permita el respaldo simulado.
- **Alternativas descartadas:** Exigir un servicio real impediría ejecutar la demostración sin credenciales; cambiar de motor silenciosamente ocultaría el fallo.
- **Costo:** El motor real no está integrado y el respaldo no demuestra calidad ni disponibilidad de un proveedor externo.

## D-03 Validación y errores de la API

- **Estado:** vigente
- **Contexto:** Las solicitudes y los identificadores pueden llegar con datos inválidos.
- **Decisión:** FastAPI y Pydantic validan las entradas; los errores de consulta usan un formato común, con un cuerpo específico para el 503 de salud.
- **Alternativas descartadas:** Dejar la validación a cada cliente permitiría entradas inconsistentes; devolver errores arbitrarios dificultaría manejarlos.
- **Costo:** Hay código y contratos adicionales que mantener; el esquema del 503 de salud no está declarado en OpenAPI.

## D-04 Defensas experimentales separadas

- **Estado:** vigente
- **Contexto:** Los ensayos de ataques y respuestas no fundamentadas necesitan una cadena controlada y reproducible.
- **Decisión:** Los filtros y la comprobación de fundamentación se ejecutan en la cadena experimental del Bloque 43, no en la API del Bloque 38.
- **Alternativas descartadas:** Integrarlos sin evaluar alteraría el comportamiento de la API; depender solo de instrucciones tampoco probaría controles.
- **Costo:** Las pruebas no protegen la API y los ensayos dejan los límites LIM-03, LIM-04 y LIM-05 sin resolver.

## D-05 API e interfaz en servicios separados

- **Estado:** vigente
- **Contexto:** La interfaz de demostración necesita consultar la aplicación mediante HTTP.
- **Decisión:** Compose define servicios distintos para la API y la interfaz, que se comunican por la red de la composición.
- **Alternativas descartadas:** Una única imagen simplificaría el despliegue, pero no ejercitaría la separación y comunicación entre servicios.
- **Costo:** Hay dos servicios y configuraciones que mantener, además de gestionar su arranque y conectividad.

## D-06 Referencia de API generada

- **Estado:** vigente
- **Contexto:** Una referencia escrita únicamente a mano puede dejar de coincidir con las respuestas reales.
- **Decisión:** La referencia combina OpenAPI y ejemplos ejecutados en memoria; un comando detecta cambios pendientes.
- **Alternativas descartadas:** Mantener solo ejemplos manuales puede dejarlos obsoletos; depender solo de la página interactiva no registra los escenarios controlados.
- **Costo:** Cada operación requiere ejemplos mantenidos y la documentación generada no sustituye una prueba con lectores reales.
