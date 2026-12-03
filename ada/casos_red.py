"""
Lectura del formato de casos de la profesora (Grupo 2 · Red):

    {"parametros": {"numero_nodos", "numero_rondas", "cupo_participantes_por_ronda_k",
                    "presupuesto_ruido_por_ronda_B", "presupuesto_costos_participacion_por_ronda"},
     "grafo": [{"u", "v", "peso_influencia"}, ...],
     "nodos": [{"id", "coeficiente_utilidad", "presupuesto_total_nodo", "costo_participacion"}, ...]}

SUPUESTOS PROVISIONALES (sin confirmar con la profesora):
  - utilidad de reparto del nodo i en una ronda: u_i(x) = a_i · ln(1 + x), con a_i = coeficiente_utilidad
  - utilidad conjunta: influencia probabilística sobre el grafo (ada/parte2/influencia.py)
    (las dos se eligen en ada/config.py)
  - el grafo es no dirigido y la selección debe cumplir a la vez |S| <= k y Σ costos <= P
"""
import math
from dataclasses import dataclass

from ada.casos import CasoInvalido
from ada.parte2.influencia import matriz_influencia

# Nombres que trae el JSON (a la derecha). Si un caso usa otros, se cambian SOLO aquí.
CAMPOS = {
    "parametros": "parametros", "grafo": "grafo", "nodos": "nodos",
    "N": "numero_nodos", "T": "numero_rondas", "k": "cupo_participantes_por_ronda_k",
    "B": "presupuesto_ruido_por_ronda_B", "P": "presupuesto_costos_participacion_por_ronda",
    "id": "id", "a": "coeficiente_utilidad", "tope": "presupuesto_total_nodo", "costo": "costo_participacion",
    "u": "u", "v": "v", "w": "peso_influencia",
}
PARAMETROS = ("N", "T", "k", "B", "P")


@dataclass
class CasoRed:
    nombre: str
    ids: list              # id original de cada nodo; internamente el nodo i es ids[i]
    a: list                # coeficiente de utilidad
    W: list                # matriz de influencia N x N (diagonal 1)
    costos: list           # costo de participación
    presupuesto_nodo: list # presupuesto total de ruido de cada nodo para todas las rondas
    T: int
    k: int
    B: int
    P: int

    @property
    def N(self):
        return len(self.ids)


def es_formato_red(datos):
    return isinstance(datos, dict) and CAMPOS["parametros"] in datos and CAMPOS["grafo"] in datos


def _entero(v):
    """Entero de verdad: en Python True es 1, así que un booleano del JSON no cuenta como entero."""
    return isinstance(v, int) and not isinstance(v, bool)


def _numero(v):
    """Número finito y no booleano (el lector de JSON de Python acepta NaN e Infinity)."""
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def _lista_de_objetos(datos, campo, descripcion):
    valor = datos.get(campo, [])
    if not isinstance(valor, list):
        raise CasoInvalido(f"{campo} debe ser una lista (puede estar vacía)")
    for j, elemento in enumerate(valor):
        if not isinstance(elemento, dict):
            raise CasoInvalido(f"{campo}[{j}] debe ser un objeto {descripcion}")
    return valor


def leer_caso_red(datos, nombre="caso"):
    """Valida el diccionario y lo convierte en CasoRed. Costo O(N² + |E|)."""
    p = datos.get(CAMPOS["parametros"], {})
    if not isinstance(p, dict):
        raise CasoInvalido("parametros debe ser un objeto {numero_nodos, numero_rondas, ...}")
    nombre = datos.get("nombre", nombre)
    if not isinstance(nombre, str) or "/" in nombre or "\\" in nombre:
        raise CasoInvalido("nombre debe ser un texto sin '/' ni '\\'")
    valores = {}
    for clave in PARAMETROS:
        campo = CAMPOS[clave]
        v = p.get(campo)
        if not (_entero(v) and v >= 0):
            raise CasoInvalido(f"parametros.{campo} debe ser un entero >= 0")
        valores[clave] = v
    if valores["k"] < 1 or valores["T"] < 1:
        raise CasoInvalido("k y numero_rondas deben ser >= 1")

    nodos = _lista_de_objetos(datos, CAMPOS["nodos"], "{id, coeficiente_utilidad, presupuesto_total_nodo, costo_participacion}")
    if len(nodos) != valores["N"]:
        raise CasoInvalido(f"numero_nodos = {valores['N']} pero hay {len(nodos)} nodos")
    ids = [n.get(CAMPOS["id"]) for n in nodos]
    if not all(isinstance(i, str) or _entero(i) for i in ids) or len(set(ids)) != len(ids):
        raise CasoInvalido("todos los nodos necesitan un 'id' distinto (texto o entero)")
    pos = {ident: i for i, ident in enumerate(ids)}
    a, costos, presupuesto_nodo = [], [], []
    for n in nodos:
        coef, costo, tope = n.get(CAMPOS["a"]), n.get(CAMPOS["costo"]), n.get(CAMPOS["tope"])
        nombre_nodo = n[CAMPOS["id"]]
        if not (_numero(coef) and coef > 0):
            raise CasoInvalido(f"nodo {nombre_nodo}: {CAMPOS['a']} debe ser un número > 0")
        if not (_numero(costo) and costo >= 0):
            raise CasoInvalido(f"nodo {nombre_nodo}: {CAMPOS['costo']} debe ser un número >= 0")
        if not (_entero(tope) and tope >= 0):
            raise CasoInvalido(f"nodo {nombre_nodo}: {CAMPOS['tope']} debe ser un entero >= 0")
        a.append(float(coef))
        costos.append(costo)
        presupuesto_nodo.append(tope)

    aristas = []
    for e in _lista_de_objetos(datos, CAMPOS["grafo"], "{u, v, peso_influencia}"):
        u, v, w = e.get(CAMPOS["u"]), e.get(CAMPOS["v"]), e.get(CAMPOS["w"])
        if not all(isinstance(x, str) or _entero(x) for x in (u, v)) or u not in pos or v not in pos:
            raise CasoInvalido(f"arista {u}-{v}: nodo desconocido")
        if u == v:
            raise CasoInvalido(f"arista {u}-{v}: no puede unir un nodo consigo mismo")
        if not (_numero(w) and 0 <= w <= 1):
            raise CasoInvalido(f"arista {u}-{v}: {CAMPOS['w']} debe ser un número entre 0 y 1")
        aristas.append((pos[u], pos[v], float(w)))

    return CasoRed(nombre, ids, a, matriz_influencia(len(ids), aristas),
                   costos, presupuesto_nodo, T=valores["T"], k=valores["k"], B=valores["B"], P=valores["P"])


def caso_red_sintetico(nombre, N, T, k, B, P, R=18, densidad=1.0, costos=(2, 7), semilla=0):
    """
    Caso en el MISMO formato JSON de la profesora, con datos al azar y semilla fija.
    R puede ser un número (igual para todos) o una lista con el presupuesto total de cada nodo.
    densidad = probabilidad de que exista cada arista; costos = rango entero de los costos.
    """
    import random
    rng = random.Random(semilla)
    ids = [f"N{i + 1:02d}" if N < 100 else f"N{i + 1:03d}" for i in range(N)]
    topes = list(R) if isinstance(R, (list, tuple)) else [R] * N
    C = CAMPOS
    nodos = [{C["id"]: ids[i], C["a"]: round(rng.uniform(5.0, 13.0), 1),
              C["tope"]: topes[i], C["costo"]: rng.randint(*costos)}
             for i in range(N)]
    grafo = [{C["u"]: ids[u], C["v"]: ids[v], C["w"]: round(rng.choice(range(5, 90, 5)) / 100, 2)}
             for u in range(N) for v in range(u + 1, N) if rng.random() < densidad]
    parametros = {C[clave]: valor for clave, valor in zip(PARAMETROS, (N, T, k, B, P))}
    return {"nombre": nombre, C["parametros"]: parametros, C["grafo"]: grafo, C["nodos"]: nodos}
