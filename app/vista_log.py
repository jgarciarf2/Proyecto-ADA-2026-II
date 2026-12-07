"""
Logs en la interfaz (issue #58): el log.txt de cada caso y los logs de ejecución de
resultados/casos/logs/, los mismos archivos que escribe python -m experimentos.casos.
También escribe el log.txt cuando se guarda la evidencia desde la página Cargar caso.
Solo lee y muestra archivos; no resuelve nada.
"""
import glob
import os

import streamlit as st

from app.estilos import nota
from experimentos.consola import mostrar_resumen
from experimentos.registro import capturar, encabezado, guardar_log_caso


def _leer(ruta):
    with open(ruta, encoding="utf-8") as fh:
        return fh.read()


def _ver(texto, nombre, clave):
    """El log en un bloque monoespaciado y un botón para descargarlo tal cual."""
    st.code(texto, language=None)
    st.download_button(f"Descargar {nombre}", texto, file_name=nombre, mime="text/plain", key=clave)


def log_del_caso(carpeta, caso, clave):
    """Muestra carpeta/log.txt, si existe."""
    st.divider()
    st.markdown("**Log de la ejecución**")
    ruta = os.path.join(carpeta, "log.txt")
    if not os.path.exists(ruta):
        nota("Este caso no tiene log.txt. Se crea al ejecutarlo con python -m experimentos.casos "
             "o al guardarlo como evidencia desde Cargar caso.")
        return
    _ver(_leer(ruta), f"{caso}_log.txt", f"{clave}-log")


def logs_de_ejecucion(carpeta_logs):
    """Lista los logs generales (el más reciente primero) y muestra el elegido."""
    rutas = sorted(glob.glob(os.path.join(carpeta_logs, "log_*.txt")), reverse=True)
    if not rutas:
        nota("Todavía no hay logs de ejecución. Se crean en resultados/casos/logs/ cada vez que se ejecuta "
             "python -m experimentos.casos.")
        return
    nombres = [os.path.basename(r) for r in rutas]
    elegido = st.selectbox("Ejecución", nombres, help="log_<fecha>_<hora>.txt; la más reciente aparece primero.")
    _ver(_leer(rutas[nombres.index(elegido)]), elegido, "log-ejecucion")


def guardar_log_desde_interfaz(carpeta, res, archivo, opciones):
    """Escribe carpeta/log.txt con el mismo formato que la consola."""
    with capturar() as bufer:
        mostrar_resumen(res)
    cabecera = encabezado("interfaz: Cargar caso, botón Guardar como evidencia", opciones)
    guardar_log_caso(carpeta, cabecera, archivo, bufer.getvalue())
