"""
Experimentos: miden tiempos y operaciones, guardan CSV y grafican contra la teoría.
Se ejecutan como módulos desde la raíz del proyecto, por ejemplo:

    python -m experimentos.parte1
    python -m experimentos.parte2
"""
import sys

# La consola de Windows usa cp1252 cuando la salida va a un archivo, y los experimentos
# imprimen símbolos (−, ≥, ², ·) que ese código no tiene. Se fuerza UTF-8.
for _flujo in (sys.stdout, sys.stderr):
    if hasattr(_flujo, "reconfigure"):
        _flujo.reconfigure(encoding="utf-8")
