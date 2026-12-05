"""
Variantes del enunciado (§4.4, todas obligatorias). Un módulo por variante:

  costos.py   -> V1: nodos con costo de participación y presupuesto de participación
                 (budgeted maximum coverage, Khuller, Moss y Naor, 1999)
  rondas.py   -> V2: repetir la selección en T rondas con fallas temporales reproducibles
  vecinos.py  -> V3: nodos en un grafo; el presupuesto de un nodo mueve la utilidad de sus vecinos

V3 cambia el reparto de cada ronda (voraz por unidades con cota 1 − 1/e); la selección es la base.
"""
