"""
Datos de cada instancia, agrupados en dataclasses.

Los algoritmos reciben los campos sueltos (como en el pseudocódigo del documento);
estas clases sirven para generar, guardar y pasar instancias completas. Las variantes
agregan sus propios campos (costos, rondas, grafo) en clases nuevas.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class InstanciaReparto:
    """Parte 1: N utilidades cóncavas crecientes y un presupuesto entero B."""
    utilidades: list
    B: int

    @property
    def N(self):
        return len(self.utilidades)


@dataclass(frozen=True)
class InstanciaCobertura:
    """
    Parte 2: el nodo i cubre el conjunto conjuntos[i] de tipos de datos
    (enteros 0..M-1) y el tipo e pesa pesos[e] > 0.
    """
    conjuntos: list
    pesos: list

    @property
    def N(self):
        return len(self.conjuntos)

    @property
    def M(self):
        return len(self.pesos)


@dataclass(frozen=True)
class InstanciaInfluencia:
    """
    Parte 2 con la utilidad de influencia: coeficientes a[v], matriz simétrica W de
    pesos de influencia (diagonal 1) y costos de participación.
    """
    a: list
    W: list
    costos: list

    @property
    def N(self):
        return len(self.a)


@dataclass
class InstanciaCostos:
    """
    Variante V1: la instancia de influencia con un cupo k y un presupuesto de
    participación P. 'regimen' dice si el cupo restringe ("mixto") o no ("presupuesto").
    """
    a: list
    W: list
    costos: list
    k: int
    P: int
    regimen: str

    @property
    def N(self):
        return len(self.a)


@dataclass(frozen=True)
class InstanciaVecinos:
    """
    Variante V3: reparto de B unidades entre k' participantes con efecto de vecinos.
    vecinos[j] = [(i, w_ij), ...] con i != j (listas de adyacencia simétricas), alpha >= 0
    es la fuerza del efecto y r[i] el saldo de cada nodo.
    """
    a: list
    vecinos: list
    alpha: float
    r: list
    B: int

    @property
    def N(self):
        return len(self.a)

    @property
    def grado_promedio(self):
        return sum(len(v) for v in self.vecinos) / len(self.vecinos) if self.vecinos else 0.0
