"""
Resuelve un subcaso de V3 de la profesora (ada/casos_v3.py) con resolver_caso_red: una ronda
en la que participan todos los nodos con saldo (f(S) = |S|) y un repartidor propio según el
modo (fórmulas y supuestos en ada/variantes/vecinos_tabla.py):

  aditivo:      U es separable con vⱼ(x) = uⱼ(x) + γ·grado(j)·h(x): voraz con montículo de la
                Parte 1, óptimo; se comprueba con la programación dinámica exacto_dp.
                T = O(N + aristas + B log N) más O(N·B²) de la comprobación.
  competencia:  voraz por unidades, sin garantía, y óptimo por enumeración si hay pocos
                repartos. T = O(B·N·(1 + d)) más O(C(B + N, N)·(N + aristas)).
                Con heuristica=True usa heuristica_competencia (el mejor entre el voraz y
                "todo a un nodo", §V3.16), que suma O(N·(N + aristas)); el voraz solo se sigue
                reportando en la ronda ("voraz_reparto"). Por defecto, False: el resultado no cambia.

En los dos se guarda también el reparto de la Parte 1 que no ve a los vecinos (solo uᵢ),
evaluado con el efecto, para medir cuánto cambia la decisión al tenerlos en cuenta.
"""
import time

from ada.config import Supuestos
from ada.parte1.dp import exacto_dp
from ada.parte1.voraz import voraz_heap
from ada.parte2.influencia import COBERTURA
from ada.solucion_red import resolver_caso_red
from ada.utilidades import UtilidadConTope, UtilidadTabla
from ada.variantes import vecinos_tabla as v3

MAX_REPARTOS = 200_000         # repartos máximos que enumera el óptimo de competencia


def _ids(caso, S, x):
    return {caso.ids[i]: xi for i, xi in zip(S, x)}


def _global(caso, S, x):
    """Reparto local (sobre S) llevado a los N nodos. O(N)."""
    completo = [0] * caso.N
    for i, xi in zip(S, x):
        completo[i] = xi
    return completo


def _reparto_aditivo(caso, S, restante, _s):
    g = [len(caso.vecinos[i]) for i in S]
    utilidades = [UtilidadConTope(UtilidadTabla(v3.tabla_aditiva(caso.tablas[i], caso.h, caso.gamma, gi)), restante[i])
                  for i, gi in zip(S, g)]
    traza = []
    t0 = time.perf_counter()
    x, valor = voraz_heap(utilidades, caso.B, traza=traza)
    t = time.perf_counter() - t0
    x_dp, v_dp = exacto_dp(utilidades, caso.B)
    U = lambda x_local: v3.utilidad_aditiva(_global(caso, S, x_local), caso.tablas, caso.h, caso.vecinos, caso.gamma)
    ciego, _ = voraz_heap([UtilidadConTope(UtilidadTabla(caso.tablas[i]), restante[i]) for i in S], caso.B)
    xg = _global(caso, S, x)
    return {"x": x, "valor": valor, "traza": traza, "tiempo": t, "recalculado": U(x),
            "por_nodo": [{"utilidad": v3.valor(caso.tablas[i], xg[i]),
                          "efecto_vecinos": caso.gamma * sum(v3.valor(caso.h, xg[j]) for j in caso.vecinos[i])}
                         for i in S],
            "ronda": {"optimo_reparto": {"valor": v_dp, "reparto": _ids(caso, S, x_dp), "metodo": "programación dinámica"},
                      "reparto_sin_vecinos": {"valor": U(ciego), "reparto": _ids(caso, S, ciego)}}}


def _reparto_competencia(caso, S, restante, _s, con_optimo=True, heuristica=False):
    pos = {i: l for l, i in enumerate(S)}                # vecinos dentro de S, con índices locales
    vecinos = [[pos[j] for j in caso.vecinos[i] if j in pos] for i in S]
    tablas, r = [caso.tablas[i] for i in S], [restante[i] for i in S]
    traza = []
    t0 = time.perf_counter()
    if heuristica:
        x, valor, origen = v3.heuristica_competencia(tablas, vecinos, caso.gamma, r, caso.B, traza=traza)
    else:
        x, valor = v3.voraz_competencia(tablas, vecinos, caso.gamma, r, caso.B, traza=traza)
    t = time.perf_counter() - t0
    extra = {}
    if heuristica:                  # fuera del tiempo medido: el voraz solo, para comparar
        x_v, v_v = v3.voraz_competencia(tablas, vecinos, caso.gamma, r, caso.B)
        extra = {"voraz_reparto": {"valor": v_v, "reparto": _ids(caso, S, x_v)},
                 "heuristica": {"gana": "voraz" if origen == "voraz" else f"todo a {caso.ids[S[origen]]}"}}
    optimo = None
    if con_optimo and v3.repartos_competencia(r, caso.B) <= MAX_REPARTOS:
        x_opt, v_opt = v3.exacto_competencia(tablas, vecinos, caso.gamma, r, caso.B)
        optimo = {"valor": v_opt, "reparto": _ids(caso, S, x_opt), "metodo": "enumeración"}
    ciego, _ = voraz_heap([UtilidadConTope(UtilidadTabla(t_), ri) for t_, ri in zip(tablas, r)], caso.B)
    y = v3.entradas_competencia(x, vecinos, caso.gamma)
    return {"x": x, "valor": valor, "traza": traza, "tiempo": t,
            "recalculado": v3.utilidad_competencia(x, tablas, vecinos, caso.gamma),
            "por_nodo": [{"utilidad": v3.valor(t_, yi), "entrada_efectiva": yi} for t_, yi in zip(tablas, y)],
            "ronda": {"optimo_reparto": optimo,
                      "reparto_sin_vecinos": {"valor": v3.utilidad_competencia(ciego, tablas, vecinos, caso.gamma),
                                              "reparto": _ids(caso, S, ciego)}, **extra}}


def resolver_caso_v3(caso, con_optimo=True, heuristica=False):
    """
    Devuelve el resultado serializable del subcaso, con su modelo y supuestos.
    heuristica solo cambia el subcaso de competencia (en el aditivo el voraz ya es óptimo).
    """
    s = Supuestos(conjunta=COBERTURA, exigir_cupo=False, exigir_costos=False)
    if caso.modo == "aditivo":
        repartidor = _reparto_aditivo
        modelo = [f"U(x) = Σᵢ uᵢ(xᵢ) + γ·Σᵢ Σⱼ∈N(i) h(xⱼ), γ = {caso.gamma:g}: el ruido de un nodo suma "
                  "h(xⱼ) a la utilidad de cada vecino",
                  "reordenada, U = Σⱼ [uⱼ(xⱼ) + γ·grado(j)·h(xⱼ)] es separable y cóncava: el voraz de la "
                  "Parte 1 es óptimo (se comprueba con programación dinámica)"]
    else:
        repartidor = lambda c, S, r, s_: _reparto_competencia(c, S, r, s_, con_optimo, heuristica)
        modelo = [f"U(x) = Σᵢ uᵢ(yᵢ) con yᵢ = máx(0, xᵢ − γ·Σⱼ∈N(i) xⱼ), γ = {caso.gamma:g}: el ruido de los "
                  "vecinos le quita entrada al nodo",
                  "U no es separable ni cóncava: el voraz por unidades no tiene garantía y se compara con el "
                  "óptimo por enumeración"]
        if heuristica:
            modelo.append("reparto con la heurística: el mejor entre el voraz y todo el presupuesto a un solo "
                          "nodo (§V3.16), sin garantía")
    res = resolver_caso_red(caso, con_optimo, supuestos=s, repartidor=repartidor)
    res["variante"], res["modo_v3"], res["gamma"] = "V3", caso.modo, caso.gamma
    if heuristica and caso.modo == "competencia":
        res["reparto_v3"] = "heurística"
    res["seleccion"] = "participan todos los nodos con saldo"
    res["supuestos"] = ["SUPUESTO sin confirmar con la profesora (el caso no trae la fórmula)", *modelo,
                        "participan todos los nodos: f(S) = |S| y solo se decide el reparto de B",
                        f"{'uᵢ y h dadas' if caso.h else 'uᵢ dada'} en tabla por el caso; xᵢ ≤ presupuesto_total_nodo"]
    return res
