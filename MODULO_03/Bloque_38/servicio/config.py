import os


class ConfiguracionIncompleta(Exception):
    """Falta una variable de entorno obligatoria."""


def entorno() -> str:
    return os.environ.get("ENTORNO", "desarrollo")


def modelo_configurado() -> bool:
    return bool(os.environ.get("GEMINI_API_KEY"))


def clave_modelo() -> str:
    clave = os.environ.get("GEMINI_API_KEY")
    if not clave:
        raise ConfiguracionIncompleta("Falta la variable de entorno GEMINI_API_KEY.")
    return clave
