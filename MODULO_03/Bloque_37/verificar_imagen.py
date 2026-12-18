import subprocess
import sys
import time

import httpx2

from casos import CASOS, ejecutar_caso


IMAGEN = "friendly-flete:0.2"


def docker(*args):
    return subprocess.run(
        ["docker", *args], check=True, capture_output=True, text=True
    ).stdout.strip()


def esperar_salud(base, segundos=30):
    limite = time.monotonic() + segundos
    with httpx2.Client(base_url=base, timeout=2, trust_env=False) as cliente:
        while time.monotonic() < limite:
            try:
                if cliente.get("/salud").status_code == 200:
                    return True
            except httpx2.TransportError:
                pass
            time.sleep(0.5)
    return False


def esperar_estado(contenedor, segundos=30):
    limite = time.monotonic() + segundos
    while time.monotonic() < limite:
        estado = docker("inspect", "-f", "{{if .State.Health}}{{.State.Health.Status}}{{else}}sin healthcheck{{end}}", contenedor)
        if estado in ("healthy", "unhealthy", "sin healthcheck"):
            return estado
        time.sleep(1)
    return estado


def ejecutar(imagen):
    contenedor = None
    cumplidas = 0
    limpieza_ok = True
    try:
        docker("image", "inspect", imagen)
        print(f"PASA  IMG-1 la imagen existe -> {imagen}")
        cumplidas += 1
        contenedor = docker("run", "-d", "--rm", "-p", "127.0.0.1::8000", imagen)
        puerto = docker("port", contenedor, "8000/tcp").rsplit(":", 1)[1]
        base = f"http://127.0.0.1:{puerto}"
        if esperar_salud(base):
            print(f"PASA  IMG-2 el contenedor responde -> {base}/salud")
            cumplidas += 1
        else:
            raise RuntimeError(f"IMG-2 el contenedor no responde -> {base}/salud")

        uid = docker("exec", contenedor, "id", "-u")
        ok = uid.isdecimal() and int(uid) != 0
        print(f'{"PASA " if ok else "FALLA"} IMG-3 usuario sin privilegios -> uid {uid}')
        cumplidas += ok

        busqueda = (
            "import os; "
            "print('\\n'.join(os.path.join(r,n) for r,ds,fs in os.walk('/app') "
            "for n in ds+fs if n == '.git' or n == '.env' or n.startswith('.env.')))"
        )
        encontrados = docker("exec", contenedor, "python", "-c", busqueda)
        ok = not encontrados
        print(f'{"PASA " if ok else "FALLA"} IMG-4 sin archivos .env ni .git -> {encontrados or "ninguno"}')
        cumplidas += ok

        with httpx2.Client(base_url=base, timeout=10, trust_env=False) as cliente:
            resultados = [(caso["id"], ejecutar_caso(cliente, caso)) for caso in CASOS]
        fallidos = [identificador for identificador, (ok, _, _) in resultados if not ok]
        ok = not fallidos
        print(f'{"PASA " if ok else "FALLA"} IMG-5 tabla de casos -> {len(CASOS) - len(fallidos)} de {len(CASOS)}' +
              (f"; fallan: {', '.join(fallidos)}" if fallidos else ""))
        cumplidas += ok

        estado = esperar_estado(contenedor)
        ok = estado == "healthy"
        print(f'{"PASA " if ok else "FALLA"} IMG-6 salud del contenedor -> {estado}')
        cumplidas += ok
    except subprocess.CalledProcessError as error:
        print(f"FALLA Docker: {error.stderr.strip() or error.stdout.strip()}", file=sys.stderr)
    except (OSError, httpx2.HTTPError, RuntimeError) as error:
        print(f"FALLA verificacion: {error}", file=sys.stderr)
    finally:
        if contenedor:
            try:
                docker("rm", "-f", contenedor)
            except subprocess.CalledProcessError as error:
                print(f"No se pudo eliminar el contenedor {contenedor}: {error.stderr.strip()}", file=sys.stderr)
                limpieza_ok = False
        print(f"\n{cumplidas} de 6 comprobaciones cumplidas")
    return cumplidas == 6 and limpieza_ok


if __name__ == "__main__":
    sys.exit(0 if ejecutar(sys.argv[1] if len(sys.argv) > 1 else IMAGEN) else 1)
