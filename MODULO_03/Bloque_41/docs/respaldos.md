# Respaldo temporal de Friendly Flete

## Inventario y contrato

| Pieza | Estado | Respaldo |
|---|---|---|
| Interfaz y API HTTP | reales | No necesitan |
| Cotizaciones y estado de envíos | datos y reglas simulados por diseño | No necesitan |
| Cliente de modelo generativo | no integrado en la API | Motor de reglas existente, solo con permiso explícito |
| Recuperación RAG | no integrada en esta composición | No se usa |

La API actual no utiliza la cadena educativa independiente del Bloque 39.
Por eso el contrato adaptado es `responder(consulta) -> Respuesta`, que conserva
texto, tarifa, condiciones y fuentes, en lugar de afirmar que se ejecuta un
modelo de lenguaje. `MotorSimulado` y `MotorRespaldo` usan la misma lógica
existente; `MotorReal` declara que aún no está disponible y no hace llamadas
externas. Las tres pruebas del contrato real se omiten hasta implementarlo.

## Activación y visibilidad

| Configuración | Resultado |
|---|---|
| `MODELO=simulado` (por defecto) | Motor de reglas simulado; no depende del permiso de respaldo. |
| `MODELO=real`, `PERMITIR_RESPALDO=0` | HTTP 503; el motor real no está integrado. |
| `MODELO=real`, `PERMITIR_RESPALDO=1` | Motor de respaldo basado en reglas simuladas. |

La API informa `modelo_activo` en `/salud` y en la respuesta de consulta; en
modo respaldo, `/salud` también informa el motivo y la interfaz muestra una
advertencia. Las opciones inválidas producen 503 en lugar de seleccionar un
modo silenciosamente. La presencia de una clave no implementa el cliente ni
prueba el modelo real.

Para comprobar ambos modos desde la raíz, con Docker y las dependencias de
desarrollo instaladas:

```bash
MODELO=real PERMITIR_RESPALDO=1 GEMINI_API_KEY='' docker compose -p friendly-flete-bloque41 -f MODULO_03/Bloque_38/compose.yaml up -d --build --wait --wait-timeout 120
python -m MODULO_03.Bloque_40.ejecutar_escenarios --dos-veces
python -m MODULO_03.Bloque_40.ejecutar_escenarios --destino api --dos-veces
python -m MODULO_03.Bloque_41.registrar_ejecucion
MODELO=simulado PERMITIR_RESPALDO=0 GEMINI_API_KEY='' docker compose -p friendly-flete-bloque41 -f MODULO_03/Bloque_38/compose.yaml up -d --wait --wait-timeout 120
docker compose -p friendly-flete-bloque41 -f MODULO_03/Bloque_38/compose.yaml down
```

Para probar sin permiso, sustituye el primer comando por la misma configuración
con `PERMITIR_RESPALDO=0`: la API responderá 503 y Compose no superará la
comprobación de salud. No escribas claves en archivos versionados.

## Retiro

Integrar el cliente real con el mismo contrato, acreditar sus tres pruebas de
contrato sin omisiones y validar una ejecución real de extremo a extremo.
Entonces retirar el respaldo del flujo de producción o conservarlo únicamente
para pruebas explícitas. Hasta entonces, los resultados con respaldo no
demuestran calidad, disponibilidad ni comportamiento de un modelo real.
