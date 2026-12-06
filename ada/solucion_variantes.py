"""
Resuelve los casos de variantes de la profesora (ada/casos_variantes.py) con los mismos
algoritmos y verificaciones de la solución base; solo cambian los datos que reciben:

  V1: resolver_caso_red con f = cobertura, sin cupo (k = N) y P = W; una ronda sin reparto.
      La selección es el voraz por ganancia o los algoritmos A y B (ada/variantes/costos.py),
      con su garantía y el óptimo por fuerza bruta cuando hay pocos grupos.
  V2: resolver_caso_red_v2 con las fallas fijadas del caso, f = cobertura, sin costos y el
      reparto con la utilidad en tabla de cada nodo (voraz de la Parte 1, óptimo porque las
      tablas son cóncavas).
  V3: ada/solucion_v3.py (subcasos aditivo y competencia, con el efecto de los vecinos).

El resultado tiene la forma de los casos de la profesora ("formato": "red"), así que la
evidencia, el resumen y la consola son los mismos.
  T = O(T · (N·k·d + B log k)) con d = máx |cubreᵢ|, más la fuerza bruta si se pide el óptimo.
"""
import time

from ada.config import Supuestos
from ada.parte1.voraz import voraz_heap
from ada.parte2.influencia import COBERTURA
from ada.solucion_red import resolver_caso_red
from ada.utilidades import UtilidadConTope, UtilidadTabla
from ada.variantes.rondas import resolver_caso_red_v2

TEXTO_F = "f(S) = número de elementos distintos en la unión de 'cubre' de los nodos de S"


def _reparto_tablas(caso, S, restante, s):
    """
    Reparto de la ronda con la tabla de utilidad de cada elegido y tope en su saldo restante:
    voraz con montículo de la Parte 1. O(k + B log k). Mismo formato que _reparto_base.
    """
    utilidades = [UtilidadConTope(UtilidadTabla(caso.tablas[i]), restante[i]) for i in S]
    traza = []
    t0 = time.perf_counter()
    x, valor = voraz_heap(utilidades, caso.B, traza=traza)
    t = time.perf_counter() - t0
    return {"x": x, "valor": valor, "traza": traza, "tiempo": t,
            "recalculado": sum(u(xi) for u, xi in zip(utilidades, x)),
            "por_nodo": [{"utilidad": u(xi)} for u, xi in zip(utilidades, x)], "ronda": {}}


def resolver_caso_variante(caso, con_optimo=True, seleccion="ganancia", heuristica_v3=False):
    """
    Devuelve el resultado serializable del caso, con la variante y sus supuestos.
    heuristica_v3 (solo V3, subcaso de competencia) usa la heurística de §V3.16 en vez del voraz.
    """
    if caso.variante == "V3":
        if seleccion != "ganancia":
            raise ValueError("en V3 participan todos los nodos: los algoritmos A y B son de la variante V1")
        from ada.solucion_v3 import resolver_caso_v3
        return resolver_caso_v3(caso, con_optimo, heuristica_v3)
    if caso.variante == "V1":
        s = Supuestos(conjunta=COBERTURA, exigir_cupo=False, exigir_tope=False)
        res = resolver_caso_red(caso, con_optimo, seleccion, supuestos=s, repartidor=_reparto_tablas)
        res["variante"] = "V1"
        res["supuestos"] = [TEXTO_F, f"Σ cᵢ ≤ W = {caso.P}, sin cupo de participantes",
                            "una sola selección: el caso no trae reparto de ruido"]
        return res
    if seleccion != "ganancia":
        raise ValueError("este caso de V2 no tiene costos: los algoritmos A y B son de la variante V1")
    s = Supuestos(conjunta=COBERTURA, exigir_costos=False)
    res = resolver_caso_red_v2(caso, None, con_optimo=con_optimo, supuestos=s, fallas=caso.caidos,
                               repartidor=_reparto_tablas)
    res["supuestos"] = [TEXTO_F, f"|S| ≤ k = {caso.k} en cada ronda, sin costos de participación",
                        "uᵢ(x) dada en tabla por el caso; el reparto de cada ronda usa el voraz de la Parte 1",
                        *res["supuestos"][0:3],
                        "solo participan nodos disponibles con presupuesto restante > 0"]
    return res
