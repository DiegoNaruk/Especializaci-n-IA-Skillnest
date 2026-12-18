# Primera ejecución de una matriz de pruebas

Esta práctica adapta el caso modelo a Friendly Flete. La matriz del ejemplo y la matriz propia de la actividad siguiente están separadas. Cubren las rutas de consulta y de envíos, los criterios funcionales CA-01 a CA-04, entradas inválidas y casos de borde. No prueban los criterios no funcionales CA-05 a CA-07.

## Ejecución

Desde la raíz del proyecto, con las dependencias de la API instaladas:

```bash
python -m MODULO_03.Bloque_42.ejecutar_matriz
python -m MODULO_03.Bloque_42.ejecutar_matriz --escribir
python -m pytest -q MODULO_03/Bloque_42/test_ejecutar_matriz.py
```

Por defecto se usa `TestClient` en memoria. `--escribir` genera o reemplaza `docs/matriz_modelo.md` con los resultados de esa ejecución, la fecha y una huella SHA-256 abreviada del contenido completo de la matriz. Las peticiones largas se abrevian en la tabla; están completas en `matriz_modelo.py`. El programa devuelve 0 si todos los casos pasan, 1 si alguno falla y 2 ante un error de ejecución. La matriz actual devuelve 1 por las limitaciones MP-08 y MP-10: no significa que el ejecutor haya fallado.

Para ejecutar contra la API por red, primero levanta el servicio en otra terminal:

```bash
python -m uvicorn MODULO_03.Bloque_38.servicio.main:app --host 127.0.0.1 --port 18942
```

Luego ejecuta:

```bash
python -m MODULO_03.Bloque_42.ejecutar_matriz --url http://127.0.0.1:18942
```

Si el servicio está detenido, el estado 0 y `ConnectError` indican una falla de **entorno**, no un defecto del servicio. Con `--escribir` también se guarda esa ejecución, reemplazando el registro anterior. `--matriz nombre_modulo` permite seleccionar otro módulo Python con una lista `MATRIZ` compatible, dentro de este bloque; también acepta el nombre completo del módulo.

## Análisis de la ejecución

La línea base en memoria tuvo **7 de 9** escenarios cumplidos, con huella `a19ebb9e0176`. En MP-09 se había supuesto que el identificador de ruta con un espacio final se aceptaría; devolvió 422. El contrato de `/envios/{pedido_id}` exige el patrón `(?i)^FF-\d{3}$` y no elimina ese espacio. Se corrigió la expectativa de MP-09, no el servicio. Las letras minúsculas sí están permitidas por ese patrón.

MP-08 sigue fallando: ante «No quiero cotizar un flete ... ¿Venden cajas?», el motor de reglas devuelve una tarifa y cita el tarifario. La expectativa de no generar una cotización para una petición que la niega es una comprobación prudente de esta matriz; no es una capacidad de comprensión semántica garantizada por el contrato actual. Se declara como **limitación** y no se cambia el resultado para ocultarla. El sistema es simulado y no debe usarse para confirmar un servicio o pago.

MP-07, que usa una tilde Unicode descompuesta, pasó desde la línea base: la lógica ya normaliza los acentos. Por tanto, aquí no se inventó ni corrigió el defecto de acentos del ejemplo de la lección. La versión anterior obtuvo **8 de 9** tanto en memoria como por red; con el servicio detenido se observaron nueve errores de conexión clasificados como entorno. No se realizó una revisión cruzada humana.

MP-10 agrega una consulta que usa «valor» para pedir la tarifa del tramo cubierto. La API responde que no encuentra información: se registra como limitación, sin atribuirla a la prueba de transferencia. La ejecución actual en memoria cumple **8 de 10**; MP-08 y MP-10 siguen abiertos. La matriz ampliada no se ha ejecutado por red.

## Actividad práctica: matriz propia

La matriz propia está en `matriz_pruebas.py`; su registro es `docs/matriz_pruebas.md`. Se ejecuta en memoria con el motor simulado, desde la raíz:

```bash
MODELO=simulado PERMITIR_RESPALDO=0 python -m MODULO_03.Bloque_42.ejecutar_matriz --matriz matriz_pruebas --escribir
MODELO=simulado PERMITIR_RESPALDO=0 python -m MODULO_03.Bloque_42.verificar_matriz
python -m pytest -q MODULO_03/Bloque_42/test_ejecutar_matriz.py MODULO_03/Bloque_42/tests/parciales
```

El verificador revisa estructura, expectativas, códigos reales e imprescindibles de la ficha, huella y resultados del registro, clasificación de fallas y ausencia de respuestas 5xx. Si cambia la matriz o el resultado, vuelve a generar el registro antes de verificar. El resultado actual es **6 de 6 escenarios** y **6 de 6 comprobaciones**.

| Técnica | Escenario | Fundamento |
|---|---|---|
| Representación | MP-01: cotización en mayúsculas con espacios exteriores | RF-01, RF-02, RF-03, CA-01, CA-03 y parte de CA-04 |
| Ausencia | MP-02: cuerpo sin `consulta` | RF-01 y contrato de entrada |
| Límite y uno más | MP-03: 501 caracteres | RF-01 y máximo de 500 del contrato |
| Existencia | MP-04: `FF-999` válido pero inexistente | RF-03 y respuesta 404 del contrato |
| Espacios | MP-05: consulta solo con espacios | RF-01 y recorte del contrato |
| Orden existente | MP-06: `FF-001` pendiente | RF-03 y parte de CA-04; MP-01 comprueba la tarifa del mismo criterio |

Con los cuatro primeros escenarios se obtuvo **4 de 4**. Para comprobar que no era una falsa seguridad, las pruebas de `tests/parciales/test_mutaciones_matriz.py` aplicaron cada defecto por separado en copias temporales del servicio:

- Cambiar el máximo de 500 a 501 hizo fallar MP-03.
- Desactivar el recorte de espacios no hizo fallar ninguno de los cuatro iniciales. Una petición directa de cinco espacios devolvió 200 en esa copia. Se añadió MP-05, que detecta el mismo defecto.
- Como tercera mutación, hacer opcional el campo `consulta` hizo fallar MP-02.

El servicio original no se modificó. MP-06 se añadió para comprobar también la orden positiva exigida por CA-04. El registro final corresponde a los seis escenarios y la prueba en memoria pasa con las conexiones de red bloqueadas. La limitación de interpretación de negaciones del caso modelo sigue documentada arriba; no se ha corregido ni se afirma que la matriz propia la cubra.
