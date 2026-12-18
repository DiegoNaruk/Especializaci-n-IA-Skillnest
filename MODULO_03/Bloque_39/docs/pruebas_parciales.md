# Plan de pruebas parciales

La cadena del Bloque 39 es un ejemplo simulado, independiente de la API. Las
pruebas de configuración y envíos ejercitan directamente la lógica existente
del Bloque 38; no usan su aplicación HTTP. Las variables de entorno se fijan
con valores ficticios y los pedidos se sustituyen por datos de prueba.

| Componente | Entrada | Salida | Doble | Archivo | Defecto introducido | Detectado |
|---|---|---|---|---|---|---|
| recuperar | pregunta | lista de diccionarios con fuente y texto | manual simulado en memoria | MODULO_03/Bloque_39/Tests/parciales/test_recuperar.py | renombrar texto a contenido | sí |
| construir_prompt | pregunta y fragmentos | texto del prompt | fragmentos escritos a mano | MODULO_03/Bloque_39/Tests/parciales/test_prompt.py | omitir contexto | sí |
| generar | prompt | texto de respuesta | modelo simulado y prompts de prueba | MODULO_03/Bloque_39/Tests/parciales/test_modelo.py | devolver un diccionario | sí |
| empaquetar | respuesta y fragmentos | tupla con texto y lista de fuentes únicas | fragmentos escritos a mano | MODULO_03/Bloque_39/Tests/parciales/test_empaquetar.py | repetir fuentes | sí |
| configuración | variables de entorno | entorno, presencia y acceso a clave | monkeypatch con valores ficticios | MODULO_03/Bloque_39/Tests/parciales/test_config.py | permitir acceso a clave ausente | sí |
| estado_envio | identificador | EstadoEnvio o None | pedidos simulados con monkeypatch | MODULO_03/Bloque_39/Tests/parciales/test_envios.py | devolver estado para pedido inexistente | sí |

## Resultados de los defectos

Cada defecto se introdujo por separado en una copia temporal; el archivo
original de pruebas se ejecutó primero para confirmar que estaba en verde.
Fallaron respectivamente 3, 2, 2, 1, 3 y 1 pruebas de su propio componente.
Se probó además un segundo defecto en recuperación: devolver siempre una
lista vacía. Lo detectaron 2 pruebas.

La suite parcial pasó con una clave ficticia y sin la variable: 36 pruebas en
ambos casos. También pasó bloqueando las conexiones de sockets de Python para
el proceso de prueba; no se desconectó la red del equipo.

El verificador del plan informó 5 de 5: seis componentes con sus archivos,
seis archivos con al menos tres pruebas y contrato, aislamiento estático,
26 pruebas de componentes aprobadas y seis defectos detectados. Las otras
10 pruebas parciales corresponden a cadena y guardias de contrato.

## Cómo reproducir

Desde la raíz del repositorio, con el entorno virtual activado y las
dependencias de desarrollo del Bloque 38 instaladas:

```bash
python MODULO_03/Bloque_39/verificar_parciales.py
python -m pytest -q MODULO_03/Bloque_39/Tests/parciales
```

Los siguientes comandos reproducen cada defecto, sin editar el proyecto:

```bash
python MODULO_03/Bloque_39/verificar_defectos.py MODULO_03/Bloque_39/cadena.py '"texto": entrada["texto"]' '"contenido": entrada["texto"]' MODULO_03/Bloque_39/Tests/parciales/test_recuperar.py
python MODULO_03/Bloque_39/verificar_defectos.py MODULO_03/Bloque_39/cadena.py '{contexto}' '' MODULO_03/Bloque_39/Tests/parciales/test_prompt.py
python MODULO_03/Bloque_39/verificar_defectos.py MODULO_03/Bloque_39/cadena.py 'return lineas[0] if lineas else SIN_INFORMACION' 'return {"respuesta": lineas[0]} if lineas else SIN_INFORMACION' MODULO_03/Bloque_39/Tests/parciales/test_modelo.py
python MODULO_03/Bloque_39/verificar_defectos.py MODULO_03/Bloque_39/cadena.py 'if fragmento["fuente"] not in fuentes:' 'if True:' MODULO_03/Bloque_39/Tests/parciales/test_empaquetar.py
python MODULO_03/Bloque_39/verificar_defectos.py MODULO_03/Bloque_38/servicio/config.py 'if not clave:' 'if False:' MODULO_03/Bloque_39/Tests/parciales/test_config.py
python MODULO_03/Bloque_39/verificar_defectos.py MODULO_03/Bloque_38/servicio/logica.py 'estado = PEDIDOS.get(codigo)' 'estado = PEDIDOS.get(codigo, "desconocido")' MODULO_03/Bloque_39/Tests/parciales/test_envios.py
python MODULO_03/Bloque_39/verificar_defectos.py MODULO_03/Bloque_39/cadena.py 'if any(palabra in consulta for palabra in entrada["palabras"])' 'if False' MODULO_03/Bloque_39/Tests/parciales/test_recuperar.py
```

El verificador de defectos devuelve 0 si se detectó, 1 si pasó inadvertido y 2
si la prueba original falla o hay un error de ejecución o de argumentos. El
verificador del plan revisa los patrones de aislamiento indicados en la
actividad; una comprobación estática no sustituye la revisión de las pruebas.
