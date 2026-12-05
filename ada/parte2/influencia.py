"""
Parte 2 con el formato de la profesora: utilidad conjunta por influencia en un grafo.

Cada nodo v tiene un coeficiente a_v > 0 y cada arista {u, v} un peso de influencia
w_uv en [0, 1]. Tomamos w_vv = 1 (un nodo elegido se cuenta completo) y

    f(S) = Σ_v a_v · (1 − Π_{u∈S} (1 − w_uv))

es decir, cada nodo v aporta a_v multiplicado por la probabilidad de que al menos un
nodo de S lo influya. Es una cobertura probabilística: f(∅) = 0, es monótona (agregar
u solo multiplica el producto por (1 − w_uv) <= 1) y submodular (la ganancia de agregar
i es Σ_v a_v · q_v · w_iv con q_v = Π_{u∈S}(1 − w_uv), y q_v solo baja cuando S crece).
Por eso el voraz conserva la cota (1 − 1/e) cuando la única restricción es |S| <= k.

SUPUESTO PROVISIONAL: la profesora no ha confirmado esta fórmula.
Cuál utilidad conjunta se usa se elige en ada/config.py.
"""
from collections.abc import Callable
from dataclasses import dataclass

from ada.parte2 import cobertura
from ada.parte2.voraz import voraz_general


def matriz_influencia(N, aristas):
    """aristas = [(u, v, w)] con índices 0..N-1. Grafo no dirigido, diagonal 1. Costo O(N² + |E|)."""
    W = [[0.0] * N for _ in range(N)]
    for u, v, w in aristas:
        W[u][v] = W[v][u] = w
    for v in range(N):
        W[v][v] = 1.0
    return W


def f_influencia(S, a, W):
    """Utilidad conjunta de S. Costo O(N · |S|)."""
    total = 0.0
    for v in range(len(a)):
        q = 1.0
        for u in S:
            q *= 1.0 - W[u][v]
        total += a[v] * (1.0 - q)
    return total


class EstadoInfluencia:
    """
    Guarda q_v = Π_{u∈S}(1 − w_uv) para el S actual.
    ganancia(i) = Σ_v a_v · q_v · w_iv     -> tau = O(N)
    agregar(j): q_v *= (1 − w_jv)           -> O(N)
    """

    def __init__(self, a, W):
        self.a, self.W = a, W
        self.q = [1.0] * len(a)

    def ganancia(self, i):
        fila = self.W[i]
        return sum(av * qv * w for av, qv, w in zip(self.a, self.q, fila))

    def agregar(self, j):
        fila = self.W[j]
        self.q = [qv * (1.0 - w) for qv, w in zip(self.q, fila)]


def voraz_influencia(a, W, k, candidatos=None, costos=None, presupuesto=None, contar=False, traza=None,
                     razon=False, estado=None):
    """
    Voraz sobre f_influencia. Con n candidatos: T(n, k) = O(n · k · N), porque cada
    evaluación de la ganancia recorre los N nodos. Si además hay costos, solo se
    consideran los nodos cuyo costo cabe en el presupuesto de participación.
    razon=True elige por Δᵢ/cᵢ (variante V1). Se puede pasar un estado ya iniciado
    (con algunos nodos agregados) para continuar el voraz desde ese grupo.
    """
    estado = estado or EstadoInfluencia(a, W)
    return voraz_general(len(a), k, estado.ganancia, estado.agregar, candidatos=candidatos,
                         costos=costos, presupuesto=presupuesto, contar=contar, traza=traza, razon=razon)


@dataclass(frozen=True)
class UtilidadConjunta:
    """Lo que necesitan los algoritmos de la Parte 2: f(S) y un estado con ganancia(i) y agregar(j)."""
    nombre: str
    texto: str
    f: Callable          # f(S, a, W)
    estado: Callable     # estado(a, W)


class EstadoSuma:
    """f(S) = Σᵤ∈S a_u (ignora el grafo). Ganancia y actualización en O(1)."""

    def __init__(self, a, W):
        self.a = a

    def ganancia(self, i):
        return self.a[i]

    def agregar(self, j):
        pass


def f_suma(S, a, W):
    """Suma de los coeficientes de S: modular, así que también monótona y submodular. O(|S|)."""
    return float(sum(a[u] for u in S))


INFLUENCIA = UtilidadConjunta("influencia", "f(S) = Σᵥ aᵥ·(1 − Πᵤ∈S (1 − wᵤᵥ)), con wᵥᵥ = 1",
                              f_influencia, EstadoInfluencia)
SUMA = UtilidadConjunta("suma", "f(S) = Σᵤ∈S aᵤ", f_suma, EstadoSuma)


def f_cobertura(S, conjuntos, pesos):
    """Cobertura ponderada de la Parte 2 (monótona y submodular, Lema 1). O(Σ |D_i|)."""
    return float(cobertura.f(S, conjuntos, pesos))


# Casos de V1 y V2 de la profesora: aquí "a" son los conjuntos que cubre cada nodo y "W" los pesos.
COBERTURA = UtilidadConjunta("cobertura", "f(S) = |∪ᵢ∈S cubreᵢ| (elementos distintos cubiertos)",
                             f_cobertura, cobertura.EstadoCobertura)
