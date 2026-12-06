"""
Registro (log) de una ejecución de experimentos.casos, para entregarlo junto con la evidencia.

Lo que el programa imprime se sigue viendo en la consola igual que antes y, a la vez, se copia en:
  - el log general de la ejecución: resultados/casos/logs/log_<fecha>_<hora>.txt
    (encabezado con fecha, comando, opciones y versión del código, y todo lo impreso);
  - el log de cada caso: resultados/casos/<nombre>/log.txt (el mismo encabezado y solo las
    líneas de ese caso).
No cambia ningún resultado: solo duplica la salida de print hacia archivos.
"""
import contextlib
import datetime
import io
import os
import platform
import subprocess
import sys

from experimentos.comun import RAIZ


class _Copia(io.TextIOBase):
    """Flujo de texto que escribe lo mismo en varios destinos (consola y archivos)."""

    def __init__(self, *destinos):
        self.destinos = destinos

    def write(self, texto):
        for d in self.destinos:
            d.write(texto)
        return len(texto)

    def flush(self):
        for d in self.destinos:
            d.flush()


def _git(*args):
    return subprocess.run(["git", *args], cwd=RAIZ, capture_output=True, text=True, check=True).stdout.strip()


def version():
    """Commit actual del repositorio, con '+cambios' si hay archivos versionados modificados."""
    try:
        commit = _git("rev-parse", "--short", "HEAD")
        cambios = _git("status", "--porcelain", "--untracked-files=no")
    except (OSError, subprocess.CalledProcessError):
        return "desconocida (no es un repositorio git)"
    return commit + ("+cambios" if cambios else "")


def encabezado(comando, opciones):
    """Texto con el que empieza cada log: cuándo, cómo y con qué versión se ejecutó."""
    lineas = [f"Fecha:    {datetime.datetime.now():%Y-%m-%d %H:%M:%S}",
              f"Comando:  {comando}".rstrip(),
              "Opciones: " + ", ".join(f"{k}={v}" for k, v in sorted(opciones.items())
                                       if k not in ("rutas", "generar_ejemplos")),
              f"Versión:  {version()}",
              f"Python:   {platform.python_version()} ({platform.system()})"]
    return "\n".join(lineas) + "\n" + "-" * 72 + "\n"


@contextlib.contextmanager
def log_general(base, cabecera):
    """Copia todo lo impreso dentro del bloque en base/logs/log_<fecha>_<hora>.txt. Devuelve la ruta."""
    carpeta = os.path.join(base, "logs")
    os.makedirs(carpeta, exist_ok=True)
    ruta = os.path.join(carpeta, f"log_{datetime.datetime.now():%Y%m%d_%H%M%S}.txt")
    with open(ruta, "w", encoding="utf-8") as fh:
        fh.write(cabecera)
        with contextlib.redirect_stdout(_Copia(sys.stdout, fh)):
            yield ruta


@contextlib.contextmanager
def capturar():
    """Guarda en un búfer lo impreso dentro del bloque, sin dejar de imprimirlo."""
    bufer = io.StringIO()
    with contextlib.redirect_stdout(_Copia(sys.stdout, bufer)):
        yield bufer


def guardar_log_caso(carpeta, cabecera, archivo, texto):
    """Escribe carpeta/log.txt con el encabezado, el archivo de entrada y la salida del caso."""
    with open(os.path.join(carpeta, "log.txt"), "w", encoding="utf-8") as fh:
        fh.write(cabecera + f"Archivo:  {archivo}\n\n" + texto)
