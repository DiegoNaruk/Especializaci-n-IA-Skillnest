import re
import sys
from pathlib import Path


DIRECTORIO = Path(__file__).resolve().parent
SECRETOS = re.compile(r"KEY|TOKEN|SECRET|PASSWORD", re.IGNORECASE)


def instrucciones(texto):
    resultado = []
    for linea in texto.replace("\\\n", " ").splitlines():
        linea = linea.strip()
        if linea and not linea.startswith("#"):
            partes = linea.split(maxsplit=1)
            resultado.append((partes[0].upper(), partes[1] if len(partes) > 1 else ""))
    return resultado


def base_fija(ins):
    imagenes = [valor.split()[0] for nombre, valor in ins if nombre == "FROM" and valor]
    if not imagenes:
        return False, "falta FROM"
    imagen = imagenes[0]
    nombre = imagen.rsplit("/", 1)[-1]
    fija = "@" in nombre or (":" in nombre and nombre.rsplit(":", 1)[1] != "latest")
    return fija, f"imagen base {imagen}"


def dependencias_antes(ins):
    requisitos = next((i for i, (n, v) in enumerate(ins) if n == "COPY" and "requirements" in v), None)
    instalacion = next((i for i, (n, v) in enumerate(ins) if n == "RUN" and "pip install" in v), None)
    codigo = next((i for i, (n, v) in enumerate(ins) if n in ("COPY", "ADD") and "requirements" not in v), None)
    ok = requisitos is not None and instalacion is not None and codigo is not None and requisitos < instalacion < codigo
    return ok, "requirements, instalacion y codigo en orden" if ok else "revisa el orden de COPY y pip install"


def escucha_afuera(ins):
    ok = any(n in ("CMD", "ENTRYPOINT") and "0.0.0.0" in v for n, v in ins)
    return ok, "escucha en 0.0.0.0" if ok else "no se encontro escucha en 0.0.0.0"


def usuario_comun(ins):
    usuarios = [v.split()[0] for n, v in ins if n == "USER" and v]
    ok = bool(usuarios) and usuarios[-1].split(":")[0] not in ("root", "0")
    return ok, f"usuario final: {usuarios[-1]}" if usuarios else "falta USER"


def sin_secretos(ins):
    nombres = []
    for nombre, valor in ins:
        if nombre in ("ENV", "ARG"):
            claves = re.findall(r"(?:^|\s)([A-Za-z_][A-Za-z0-9_]*)=", valor)
            if not claves and valor:
                claves = [valor.split()[0]]
            nombres.extend(clave for clave in claves if SECRETOS.search(clave))
    return not nombres, f"variables sospechosas: {', '.join(nombres)}" if nombres else "sin variables con nombres de secretos"


def ignora_lo_sensible(ruta):
    if not ruta.is_file():
        return False, f"no existe {ruta}"
    lineas = {linea.strip().rstrip("/") for linea in ruta.read_text(encoding="utf-8").splitlines()}
    faltan = [nombre for nombre in (".env", ".git", ".venv") if nombre not in lineas]
    return not faltan, f"faltan: {', '.join(faltan)}" if faltan else "excluye .env, .git y .venv"


def con_salud(ins):
    ok = any(n == "HEALTHCHECK" and v.upper() != "NONE" for n, v in ins)
    return ok, "HEALTHCHECK declarado" if ok else "falta HEALTHCHECK"


def ejecutar(ruta):
    if not ruta.is_file():
        print(f"No se encontro {ruta}.")
        return False
    ins = instrucciones(ruta.read_text(encoding="utf-8"))
    comprobaciones = [
        ("DF-1", "imagen base con version fija", base_fija(ins)),
        ("DF-2", "dependencias antes del codigo", dependencias_antes(ins)),
        ("DF-3", "servicio accesible desde fuera", escucha_afuera(ins)),
        ("DF-4", "usuario sin privilegios", usuario_comun(ins)),
        ("DF-5", "sin variables con nombres de secretos", sin_secretos(ins)),
        ("DF-6", ".dockerignore con lo sensible", ignora_lo_sensible(ruta.parent / ".dockerignore")),
        ("DF-7", "comprobacion de salud", con_salud(ins)),
    ]
    for identificador, descripcion, (ok, evidencia) in comprobaciones:
        print(f'{"PASA " if ok else "FALLA"} {identificador} {descripcion} -> {evidencia}')
    cumplidas = sum(ok for _, _, (ok, _) in comprobaciones)
    print(f"\n{cumplidas} de {len(comprobaciones)} reglas cumplidas")
    return cumplidas == len(comprobaciones)


if __name__ == "__main__":
    archivo = Path(sys.argv[1]) if len(sys.argv) > 1 else DIRECTORIO / "dockerfile"
    sys.exit(0 if ejecutar(archivo) else 1)
