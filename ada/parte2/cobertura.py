"""
Parte 2 — Utilidad de cobertura ponderada (monótona y submodular, Lema 1 de
docs/02_parte2.md).
"""


def f(S, conjuntos, pesos):
    """Utilidad conjunta de un subconjunto S de nodos. Costo O(sum |D_i|)."""
    cubiertos = set()
    for i in S:
        cubiertos |= conjuntos[i]
    return sum(pesos[e] for e in cubiertos)


def ganancia_marginal(i, cubiertos, conjuntos, pesos):
    """
    f(S ∪ {i}) - f(S), sabiendo qué tipos ya cubre S.
    Recorre los d elementos de D_i con búsqueda O(1) en un set: tau = O(d).
    """
    return sum(pesos[e] for e in conjuntos[i] if e not in cubiertos)


class EstadoCobertura:
    """
    Estado para voraz_general (y para los algoritmos A y B de la V1): guarda los
    elementos que ya cubre S. ganancia(i) cuesta O(|D_i|) y agregar(j), O(|D_j|).
    """

    def __init__(self, conjuntos, pesos):
        self.conjuntos, self.pesos = conjuntos, pesos
        self.cubiertos = set()

    def ganancia(self, i):
        return float(ganancia_marginal(i, self.cubiertos, self.conjuntos, self.pesos))

    def agregar(self, j):
        self.cubiertos |= self.conjuntos[j]
