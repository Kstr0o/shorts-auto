"""Texto de un error listo para guardar o imprimir: los de la API de YouTube llevan la URL con la clave (key=...)."""
import re


def texto(e):
    return re.sub(r'key=[^&\s"\']+', 'key=***', str(e))
