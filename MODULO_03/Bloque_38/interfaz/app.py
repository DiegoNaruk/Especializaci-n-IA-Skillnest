import os
from typing import Annotated

import httpx2
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse, JSONResponse


app = FastAPI(title="Interfaz Friendly Flete")
API_URL = os.environ.get("API_URL", "http://api:8000").rstrip("/")

PAGINA = """<!doctype html>
<html lang="es">
<head><meta charset="utf-8"><title>Friendly Flete</title></head>
<body>
  <h1>Consulta de fletes</h1>
  <p>Tarifas simuladas para carga liviana entre Talagante y San Bernardo.</p>
  <form id="formulario">
    <label for="texto">Consulta</label>
    <input id="texto" name="texto" minlength="3" maxlength="500" required
      value="Cotiza un flete de carga liviana desde Talagante a San Bernardo">
    <button type="submit">Consultar</button>
  </form>
  <p id="resultado" role="status"></p>
  <script>
    document.getElementById("formulario").addEventListener("submit", async (event) => {
      event.preventDefault();
      const resultado = document.getElementById("resultado");
      resultado.textContent = "Consultando...";
      try {
        const texto = document.getElementById("texto").value;
        const respuesta = await fetch("/preguntar?" + new URLSearchParams({texto}));
        const datos = await respuesta.json();
        resultado.textContent = respuesta.ok
          ? datos.respuesta + " Fuentes: " + (datos.fuentes.join(", ") || "ninguna")
            + (datos.modelo_activo === "respaldo" ? " Respuesta de respaldo basada en reglas simuladas." : "")
          : (datos.codigo === "modelo_no_disponible"
              ? "El motor solicitado no está disponible."
              : "No se pudo completar la consulta.");
      } catch {
        resultado.textContent = "No se pudo conectar con la interfaz.";
      }
    });
  </script>
</body>
</html>"""


@app.get("/", response_class=HTMLResponse)
def inicio() -> str:
    return PAGINA


@app.get("/salud")
def salud() -> dict[str, str]:
    return {"estado": "ok"}


@app.get("/preguntar", response_model=None)
def preguntar(texto: Annotated[str, Query(min_length=3, max_length=500)]) -> dict[str, object] | JSONResponse:
    texto = texto.strip()
    if len(texto) < 3:
        raise HTTPException(status_code=422, detail="La consulta debe tener al menos 3 caracteres.")
    try:
        respuesta = httpx2.post(
            f"{API_URL}/consulta", json={"consulta": texto}, timeout=10, trust_env=False
        )
        if respuesta.status_code == 503:
            try:
                error = respuesta.json()
            except ValueError:
                error = None
            if isinstance(error, dict) and error.get("codigo") == "modelo_no_disponible":
                return JSONResponse(status_code=503, content={
                    "codigo": "modelo_no_disponible", "mensaje": "El motor solicitado no está disponible.",
                })
        respuesta.raise_for_status()
    except httpx2.HTTPError as error:
        raise HTTPException(status_code=502, detail="No se pudo consultar la API.") from error
    try:
        datos = respuesta.json()
    except ValueError as error:
        raise HTTPException(status_code=502, detail="La API devolvió una respuesta inválida.") from error
    if not isinstance(datos, dict) or not isinstance(datos.get("respuesta"), str) or not (
        isinstance(datos.get("fuentes"), list) and all(isinstance(fuente, str) for fuente in datos["fuentes"])
    ):
        raise HTTPException(status_code=502, detail="La API devolvió una respuesta inválida.")
    return datos
