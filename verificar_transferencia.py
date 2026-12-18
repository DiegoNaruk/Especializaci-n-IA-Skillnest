"""Comprueba la evidencia y el registro de la prueba de transferencia."""

from datetime import date
import math
from pathlib import Path
import re

import registrar_transferencia as reg
import transferencia as t


RAIZ = Path(__file__).resolve().parent


def estructura() -> tuple[bool, str]:
    problemas: list[str] = []
    if not isinstance(t.LECTOR, str) or not t.LECTOR.strip():
        problemas.append("falta identificar al lector (puede ser anónimo)")
    if not t.PASADAS:
        problemas.append("no hay pasadas reales registradas")
    numeros: set[int] = set()
    anterior = 0
    for pasada in t.PASADAS:
        numero = pasada.get("numero")
        if type(numero) is not int or numero <= anterior:
            problemas.append("los números de pasada deben ser enteros crecientes")
        else:
            numeros.add(numero)
            anterior = numero
        try:
            date.fromisoformat(pasada.get("fecha", ""))
        except (ValueError, TypeError):
            problemas.append(f"pasada {numero}: fecha inválida")
        if not isinstance(pasada.get("revision"), str) or not pasada["revision"].strip():
            problemas.append(f"pasada {numero}: falta revisión probada")
        minutos = pasada.get("minutos")
        if type(minutos) not in (int, float) or not math.isfinite(minutos) or minutos < 0:
            problemas.append(f"pasada {numero}: tiempo inválido")
        preguntas = pasada.get("preguntas_al_autor")
        if type(preguntas) is not int or preguntas < 0:
            problemas.append(f"pasada {numero}: número de preguntas inválido")
        if type(pasada.get("llego_a_respuesta")) is not bool:
            problemas.append(f"pasada {numero}: falta indicar si llegó a una respuesta")
    ids: set[str] = set()
    for observacion in t.OBSERVACIONES:
        identificador = observacion.get("id")
        if not isinstance(identificador, str) or not re.fullmatch(r"T-\d{2,}", identificador):
            problemas.append(f"identificador inválido: {identificador!r}")
        elif identificador in ids:
            problemas.append(f"{identificador}: identificador repetido")
        else:
            ids.add(identificador)
        if type(observacion.get("pasada")) is not int or observacion.get("pasada") not in numeros:
            problemas.append(f"{identificador}: pasada inexistente")
        for campo in ("momento", "que_paso", "arreglo"):
            valor = observacion.get(campo)
            if not isinstance(valor, str) or not valor.strip():
                problemas.append(f"{identificador}: falta {campo}")
        if type(observacion.get("pregunto")) is not bool:
            problemas.append(f"{identificador}: falta indicar si preguntó")
        if observacion.get("causa") not in t.CAUSAS:
            problemas.append(f"{identificador}: causa inválida")
        if observacion.get("estado") not in t.ESTADOS:
            problemas.append(f"{identificador}: estado inválido")
    if problemas:
        return False, "; ".join(problemas)
    return True, f"{len(t.PASADAS)} pasadas y {len(t.OBSERVACIONES)} observaciones completas"


def meta_cumplida() -> tuple[bool, str]:
    if len(t.PASADAS) < 2:
        return False, "se necesitan al menos dos pasadas reales"
    ultima = t.PASADAS[-1]
    if reg.cumple(ultima):
        return True, f"pasada {ultima['numero']}: {ultima['minutos']} min y {ultima['preguntas_al_autor']} preguntas"
    return False, f"pasada {ultima['numero']}: no cumple la meta"


def preguntas_coherentes() -> tuple[bool, str]:
    if not t.PASADAS:
        return False, "no hay pasadas para contrastar"
    problemas = []
    for pasada in t.PASADAS:
        contadas = sum(o["pregunto"] for o in t.OBSERVACIONES if o["pasada"] == pasada["numero"])
        if contadas != pasada["preguntas_al_autor"]:
            problemas.append(f"pasada {pasada['numero']}: declara {pasada['preguntas_al_autor']} y suma {contadas}")
    return (False, "; ".join(problemas)) if problemas else (True, "preguntas coherentes")


def arreglos_aplicados() -> tuple[bool, str]:
    problemas = []
    for observacion in t.OBSERVACIONES:
        if observacion["causa"] == "producto":
            continue
        identificador = observacion["id"]
        verificacion = observacion.get("verificacion")
        if (not isinstance(verificacion, (tuple, list)) or len(verificacion) != 2
                or not all(isinstance(valor, str) and valor.strip() for valor in verificacion)):
            problemas.append(f"{identificador}: falta archivo y frase de verificación")
            continue
        if observacion["estado"] != "resuelta":
            problemas.append(f"{identificador}: arreglo no resuelto")
        archivo, frase = verificacion
        ruta = RAIZ / archivo
        try:
            contenido = ruta.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as error:
            problemas.append(f"{identificador}: no se puede leer {archivo}: {error}")
            continue
        if frase not in contenido:
            problemas.append(f"{identificador}: {archivo} no contiene {frase!r}")
    return (False, "; ".join(problemas)) if problemas else (True, "arreglos documentales comprobados")


def productos_declarados() -> tuple[bool, str]:
    problemas = []
    for observacion in t.OBSERVACIONES:
        if observacion["causa"] != "producto":
            continue
        referencia = observacion.get("ref")
        if not isinstance(referencia, str) or not re.fullmatch(r"LIM-\d{2,}", referencia):
            problemas.append(f"{observacion['id']}: falta referencia LIM-xx")
        if observacion["estado"] != "declarada":
            problemas.append(f"{observacion['id']}: debe quedar declarada")
    return (False, "; ".join(problemas)) if problemas else (True, "limitaciones de producto declaradas")


def registro_vigente() -> tuple[bool, str]:
    try:
        contenido = reg.REGISTRO.read_text(encoding="utf-8")
        esperado = reg.documento()
    except (OSError, UnicodeError) as error:
        return False, f"no se puede leer el registro: {error}"
    except (KeyError, TypeError, ValueError) as error:
        return False, f"no se puede generar el registro con los datos actuales: {error}"
    if contenido != esperado:
        return False, "registro desactualizado o editado; ejecuta registrar_transferencia.py --escribir"
    return True, f"registro vigente: {reg.huella()[:12]}"


def main() -> int:
    valido, evidencia = estructura()
    comprobaciones = [("TRA-1", "estructura", (valido, evidencia))]
    for codigo, nombre, comprobar in (
        ("TRA-2", "meta cumplida", meta_cumplida),
        ("TRA-3", "preguntas", preguntas_coherentes),
        ("TRA-4", "arreglos aplicados", arreglos_aplicados),
        ("TRA-5", "producto declarado", productos_declarados),
    ):
        resultado = comprobar() if valido else (False, "primero completa los datos de TRA-1")
        comprobaciones.append((codigo, nombre, resultado))
    comprobaciones.append(("TRA-6", "registro vigente", registro_vigente()))
    for codigo, nombre, (ok, detalle) in comprobaciones:
        print(f"{'PASA' if ok else 'FALLA'} {codigo} {nombre} -> {detalle}")
    cumplidas = sum(ok for _, _, (ok, _) in comprobaciones)
    print(f"\n{cumplidas} de {len(comprobaciones)} comprobaciones cumplidas")
    return 0 if cumplidas == len(comprobaciones) else 1


if __name__ == "__main__":
    raise SystemExit(main())
