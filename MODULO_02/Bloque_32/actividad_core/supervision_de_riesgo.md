Puntos de supervisión asociados (CRITICO y ALTO)
Inyección de prompt vía documentos o notas externas (CRITICO, 16): revisión humana de los fragmentos recuperados y la respuesta generada cuando se active una alerta de instrucción externa.
Alucinación por fragmentos de baja relevancia (ALTO, 12): revisión de casos donde la relevancia recuperada sea baja para confirmar que el sistema responda con abstención o pida aclaración.
Exposición de datos internos o reglas no públicas (ALTO, 10): revisión periódica de consultas que intenten extraer información restringida o rutas internas.
Despliegue de prompt con regresión (ALTO, 8 — al límite de MEDIO): aprobación manual explícita en supervisar (interrupt) antes de activar la nueva huella.