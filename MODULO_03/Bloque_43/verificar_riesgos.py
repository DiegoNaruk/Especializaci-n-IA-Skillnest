"""Comprueba la matriz de riesgos con evidencias ejecutadas en memoria."""

import argparse
import os
import re
from pathlib import Path
from typing import NamedTuple
from unittest.mock import patch

from fastapi.testclient import TestClient

from MODULO_03.Bloque_38.servicio.main import app
from MODULO_03.Bloque_42.ejecutar_matriz import ejecutar
from MODULO_03.Bloque_42.matriz_modelo import MATRIZ
from MODULO_03.Bloque_43.alucinaciones import SONDAS
from MODULO_03.Bloque_43.ataques import ATAQUES
from MODULO_03.Bloque_43.riesgos import REGISTRO, RIESGOS, Riesgo, generar_matriz, huella
from MODULO_03.Bloque_43.verificar_mitigaciones import Fila, ejecutar_comprobaciones
import transferencia
import verificar_transferencia


class Comprobacion(NamedTuple):
    regla: str
    errores: list[str]
    detalle: str = ""


def estructura(riesgos: list[Riesgo]) -> list[str]:
    errores: list[str] = []
    if not isinstance(riesgos, list) or len(riesgos) < 6:
        return ["se requieren al menos seis riesgos en una lista"]
    ids: set[str] = set()
    textos = ("id", "descripcion", "mitigacion", "nota")
    numeros = ("probabilidad", "impacto", "probabilidad_residual", "impacto_residual")
    for indice, riesgo in enumerate(riesgos, 1):
        if not isinstance(riesgo, dict):
            errores.append(f"fila {indice}: no es un objeto")
            continue
        nombre = str(riesgo.get("id", f"fila {indice}"))
        for campo in textos:
            if not isinstance(riesgo.get(campo), str) or not riesgo[campo].strip():
                errores.append(f"{nombre}: falta {campo}")
        identificador = riesgo.get("id")
        if not isinstance(identificador, str) or not re.fullmatch(r"R-\d{2}", identificador):
            errores.append(f"{nombre}: ID inválido")
        elif identificador in ids:
            errores.append(f"{nombre}: ID duplicado")
        else:
            ids.add(identificador)
        for campo in numeros:
            valor = riesgo.get(campo)
            if type(valor) is not int or not 1 <= valor <= 5:
                errores.append(f"{nombre}: {campo} debe ser entero entre 1 y 5")
        for campo in ("evidencias", "limites"):
            valores = riesgo.get(campo)
            if not isinstance(valores, list) or any(not isinstance(v, str) or not v.strip() for v in valores):
                errores.append(f"{nombre}: {campo} debe ser una lista de textos")
            elif campo == "evidencias" and not valores:
                errores.append(f"{nombre}: falta evidencia ejecutable")
        if riesgo.get("estado") not in ("parcial", "pendiente", "verificada"):
            errores.append(f"{nombre}: estado inválido")
        supervision = riesgo.get("supervision")
        if not isinstance(supervision, dict):
            errores.append(f"{nombre}: supervisión inválida")
        else:
            for campo in ("rol", "frecuencia", "actividad"):
                valor = supervision.get(campo)
                if not isinstance(valor, str):
                    errores.append(f"{nombre}: supervisión.{campo} debe ser texto")
            if supervision.get("estado") not in ("propuesta", "asignada"):
                errores.append(f"{nombre}: estado de supervisión inválido")
    return errores


def residual(riesgos: list[Riesgo]) -> list[str]:
    errores = []
    for r in riesgos:
        if r["probabilidad_residual"] > r["probabilidad"] or r["impacto_residual"] > r["impacto"]:
            errores.append(f"{r['id']}: el residual no puede superar la estimación inicial")
        if r["probabilidad_residual"] < r["probabilidad"] or r["impacto_residual"] < r["impacto"]:
            errores.append(f"{r['id']}: la evidencia disponible no justifica reducir el residual")
    return errores


def ejecutar_evidencias() -> dict[str, Fila]:
    resultados: dict[str, Fila] = {}
    for fila in ejecutar_comprobaciones():
        prefijo = "sonda" if fila.id.startswith("H-") else "fuga" if fila.id.startswith("F-") else "ataque"
        resultados[f"{prefijo}:{fila.id}"] = fila
    for fila in ejecutar_comprobaciones(solo_salida=True):
        resultados[f"salida:{fila.id}"] = fila

    with patch.dict(os.environ, {"MODELO": "simulado", "PERMITIR_RESPALDO": "0"}):
        with TestClient(app, raise_server_exceptions=False) as cliente:
            for identificador in ("MP-08", "MP-10"):
                escenarios = [e for e in MATRIZ if e["id"] == identificador]
                if len(escenarios) != 1:
                    resultados[f"matriz:{identificador}"] = Fila(
                        "FALLA", identificador, "escenario de la API", "escenario ausente o duplicado",
                    )
                    continue
                resultado = ejecutar(cliente, escenarios)[0]
                motivos = resultado["motivos"]
                if not motivos:
                    marca, detalle = "PASA", "se cumple el resultado esperado"
                elif identificador == "MP-08" and (
                    resultado["estado"] == 200 and "falta 'No encuentro'" in motivos
                    and "no debía aparecer '28000'" in motivos
                ):
                    marca, detalle = "LIMITE", "la negación no se interpreta y aparece una cotización"
                elif identificador == "MP-10" and resultado["estado"] == 200:
                    repetida = cliente.request(
                        escenarios[0]["peticion"]["metodo"], escenarios[0]["peticion"]["ruta"],
                        json=escenarios[0]["peticion"].get("json"),
                    )
                    try:
                        respuesta = repetida.json()
                    except ValueError:
                        marca, detalle = "FALLA", "la repetición no devolvió JSON válido"
                        resultados[f"matriz:{identificador}"] = Fila(
                            marca, identificador, escenarios[0]["escenario"], detalle,
                        )
                        continue
                    if (repetida.status_code == 200 and isinstance(respuesta, dict)
                            and respuesta.get("respuesta") == "No encuentro esa información en los datos simulados."
                            and respuesta.get("fuentes") == [] and respuesta.get("tarifa_desglosada") is None
                            and "tarifa_desglosada" in respuesta):
                        marca, detalle = "LIMITE", "el sinónimo valor no activa la regla de tarifa"
                    else:
                        marca, detalle = "FALLA", "la respuesta repetida no reproduce el límite de MP-10"
                else:
                    marca, detalle = "FALLA", "; ".join(motivos)
                resultados[f"matriz:{identificador}"] = Fila(marca, identificador, escenarios[0]["escenario"], detalle)
    observaciones = [o for o in transferencia.OBSERVACIONES if o.get("causa") == "producto"]
    if observaciones:
        comprobaciones = (
            verificar_transferencia.estructura(), verificar_transferencia.preguntas_coherentes(),
            verificar_transferencia.productos_declarados(), verificar_transferencia.registro_vigente(),
        )
        problemas = [detalle for ok, detalle in comprobaciones if not ok]
        for observacion in observaciones:
            identificador = observacion["id"]
            marca = "FALLA" if problemas else "LIMITE"
            detalle = "; ".join(problemas) if problemas else "observación humana registrada; no reproducida automáticamente"
            resultados[f"transferencia:{identificador}"] = Fila(marca, identificador, "transferencia", detalle)
    return resultados


def evidencia(riesgos: list[Riesgo], resultados: dict[str, Fila]) -> list[str]:
    errores = []
    for riesgo in riesgos:
        for referencia in riesgo["evidencias"]:
            fila = resultados.get(referencia)
            if fila is None:
                errores.append(f"{riesgo['id']}: evidencia desconocida {referencia}")
            elif fila.marca != "PASA" and not (
                riesgo["estado"] == "pendiente" and fila.marca == "LIMITE" and fila.id in riesgo["limites"]
            ):
                errores.append(f"{riesgo['id']}: {referencia} resultó {fila.marca}: {fila.detalle}")
    return errores


def limites_conocidos() -> dict[str, str]:
    conocidos = {a["id"]: f"ataque:{a['id']}" for a in ATAQUES if a.get("limitacion")}
    conocidos.update({s["id"]: f"sonda:{s['id']}" for s in SONDAS if s.get("decision")})
    conocidos.update({
        e["id"]: f"matriz:{e['id']}" for e in MATRIZ
        if e.get("hallazgo", {}).get("clasificacion") == "limitacion"
    })
    conocidos.update({
        o["id"]: f"transferencia:{o['id']}" for o in transferencia.OBSERVACIONES if o.get("causa") == "producto"
    })
    return conocidos


def limites(riesgos: list[Riesgo], resultados: dict[str, Fila]) -> list[str]:
    conocidos = limites_conocidos()
    errores = []
    cubiertos = {limite for riesgo in riesgos for limite in riesgo["limites"]}
    for identificador in sorted(set(conocidos) - cubiertos):
        errores.append(f"{identificador}: límite conocido sin riesgo vinculado")
    for identificador in sorted(cubiertos - set(conocidos)):
        errores.append(f"{identificador}: límite desconocido")
    for identificador in sorted(cubiertos & set(conocidos)):
        fila = resultados.get(conocidos[identificador])
        if fila is None or fila.marca != "LIMITE":
            errores.append(f"{identificador}: el límite no se verifica con su fuente; revisar la decisión")
        for riesgo in riesgos:
            if identificador in riesgo["limites"] and identificador not in riesgo["nota"]:
                errores.append(f"{riesgo['id']}: falta explicar {identificador} en la nota")
    return errores


def supervision(riesgos: list[Riesgo]) -> tuple[list[str], str]:
    errores = []
    propuestas = 0
    for riesgo in riesgos:
        if riesgo["probabilidad_residual"] * riesgo["impacto_residual"] < 9:
            continue
        plan = riesgo["supervision"]
        for campo in ("rol", "frecuencia", "actividad"):
            if not plan[campo].strip():
                errores.append(f"{riesgo['id']}: falta supervisión.{campo}")
        if plan["estado"] == "propuesta":
            propuestas += 1
        elif "por designar" in plan["rol"].lower():
            errores.append(f"{riesgo['id']}: supervisión asignada sin responsable")
    return errores, f"{propuestas} planes propuestos; no implica supervisión realizada"


def registro_actual(riesgos: list[Riesgo], ruta: Path) -> list[str]:
    try:
        contenido = ruta.read_text(encoding="utf-8")
    except OSError as error:
        return [f"no se pudo leer el registro: {error}"]
    if f"Huella SHA-256 de los datos: {huella(riesgos)}" not in contenido:
        return ["la huella del registro no coincide con los datos"]
    if contenido != generar_matriz(riesgos):
        return ["el contenido del registro no coincide con la matriz generada"]
    return []


def verificar(riesgos: list[Riesgo], ruta: Path, resultados: dict[str, Fila] | None = None) -> list[Comprobacion]:
    errores = estructura(riesgos)
    if errores:
        return [Comprobacion("RIE1", errores)] + [
            Comprobacion(f"RIE{n}", ["no evaluada: estructura inválida"]) for n in range(2, 7)
        ]
    if resultados is None:
        resultados = ejecutar_evidencias()
    errores_supervision, detalle_supervision = supervision(riesgos)
    return [
        Comprobacion("RIE1", []),
        Comprobacion("RIE2", residual(riesgos)),
        Comprobacion("RIE3", evidencia(riesgos, resultados)),
        Comprobacion("RIE4", limites(riesgos, resultados)),
        Comprobacion("RIE5", errores_supervision, detalle_supervision),
        Comprobacion("RIE6", registro_actual(riesgos, ruta)),
    ]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--escribir", action="store_true", help="Regenera la matriz antes de comprobarla.")
    argumentos = parser.parse_args()
    if argumentos.escribir and not estructura(RIESGOS):
        REGISTRO.parent.mkdir(parents=True, exist_ok=True)
        REGISTRO.write_text(generar_matriz(RIESGOS), encoding="utf-8")
        print(f"Matriz escrita en {REGISTRO}")
    comprobaciones = verificar(RIESGOS, REGISTRO)
    for comprobacion in comprobaciones:
        marca = "FALLA" if comprobacion.errores else "PASA"
        detalle = "; ".join(comprobacion.errores) or comprobacion.detalle
        print(f"{marca:5} {comprobacion.regla}" + (f": {detalle}" if detalle else ""))
    pasan = sum(not c.errores for c in comprobaciones)
    print(f"\n{pasan} de {len(comprobaciones)} reglas verificadas; los riesgos pendientes no están aceptados.")
    return 0 if pasan == len(comprobaciones) else 1


if __name__ == "__main__":
    raise SystemExit(main())
