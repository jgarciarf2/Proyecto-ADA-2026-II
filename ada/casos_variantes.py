"""
Casos de las variantes que envió la profesora (casos/profesora/variante_*.json). Son
distintos del caso de 15 nodos: f(S) es la cobertura de la Parte 2 (cuántos elementos
distintos cubren los nodos de S) y, en V2, las utilidades del reparto vienen en tabla.

  V1 ("costos_participacion"): una ronda, sin cupo k y sin reparto; Σ cᵢ <= W.
  V2 ("rondas_con_fallas"):    T rondas, cupo k, B por ronda, tope total por nodo y los
                               nodos caídos de cada ronda fijados en el caso.
  V3 ("grafo_aditivo", "grafo_competencia"): una ronda, participan todos y se reparte el
                               ruido con el efecto de los vecinos (ada/casos_v3.py). El
                               archivo trae los dos subcasos juntos: se separan con subcasos().

Leer un caso cuesta O(N + Σ |cubreᵢ| + Σ |tablaᵢ|).
"""
from dataclasses import dataclass

from ada.casos import CasoInvalido
from ada.casos_red import _entero, _lista_de_objetos, _numero
from ada.casos_v3 import es_archivo_v3, leer_caso_v3

VARIANTES = {"costos_participacion": "V1", "rondas_con_fallas": "V2",
             "grafo_aditivo": "V3", "grafo_competencia": "V3"}


@dataclass
class CasoCobertura:
    """
    Mismos atributos que CasoRed, para reutilizar _ronda de ada/solucion_red.py. La utilidad
    conjunta recibe (a, W): aquí a son los conjuntos que cubre cada nodo y W sus pesos (1).
    """
    nombre: str
    variante: str            # "V1", "V2" o "V3"
    ids: list
    conjuntos: list          # conjuntos[i] = frozenset de los elementos que cubre el nodo i
    pesos: dict              # peso de cada elemento (1: f es la cardinalidad de la unión)
    costos: list
    presupuesto_nodo: list
    tablas: list             # utilidad del reparto en tabla: u_i(x) = tablas[i][x]
    caidos: list             # V2: conjunto de índices caídos en cada ronda
    T: int
    k: int
    B: int
    P: int
    vecinos: list = None     # V3: vecinos[i] = índices de los vecinos de i
    h: list = None           # V3 aditivo: tabla del bono a los vecinos
    gamma: float = 0.0       # V3: intensidad del efecto de los vecinos
    modo: str = ""           # V3: "aditivo" o "competencia"

    @property
    def N(self):
        return len(self.ids)

    @property
    def a(self):
        return self.conjuntos

    @property
    def W(self):
        return self.pesos


def es_formato_variante(datos):
    """True si el diccionario es uno de los casos de variantes de la profesora. O(1)."""
    if not isinstance(datos, dict):
        return False
    p = datos.get("parametros")
    return (isinstance(p, dict) and p.get("variante") in VARIANTES) or es_archivo_v3(datos)


def _parametro(p, campo, minimo=0):
    v = p.get(campo)
    if not (_entero(v) and v >= minimo):
        raise CasoInvalido(f"parametros.{campo} debe ser un entero >= {minimo}")
    return v


def _nodos(datos, N, con_tabla, con_cubre=True):
    """Valida ids distintos, 'cubre' (no en V3) y, en V2 y V3, el tope y la tabla. O(N + Σ |cubre| + Σ |tabla|)."""
    nodos = _lista_de_objetos(datos, "nodos", "{id, cubre, ...}" if con_cubre else "{id, utilidad, ...}")
    if len(nodos) != N:
        raise CasoInvalido(f"numero_nodos = {N} pero hay {len(nodos)} nodos")
    ids = [n.get("id") for n in nodos]
    if not all(isinstance(i, str) or _entero(i) for i in ids) or len(set(ids)) != len(ids):
        raise CasoInvalido("todos los nodos necesitan un 'id' distinto (texto o entero)")
    conjuntos, tablas, topes = [], [], []
    for n in nodos:
        cubre = n.get("cubre") if con_cubre else []
        if not (isinstance(cubre, list) and all(isinstance(e, (str, int)) for e in cubre)):
            raise CasoInvalido(f"nodo {n['id']}: 'cubre' debe ser una lista de elementos")
        conjuntos.append(frozenset(cubre))
        if con_tabla:
            tope, tabla = n.get("presupuesto_total_nodo"), n.get("utilidad")
            if not (_entero(tope) and tope >= 0):
                raise CasoInvalido(f"nodo {n['id']}: presupuesto_total_nodo debe ser un entero >= 0")
            if not (isinstance(tabla, list) and tabla and all(_numero(v) for v in tabla) and tabla[0] == 0):
                raise CasoInvalido(f"nodo {n['id']}: 'utilidad' debe ser una lista de números que empieza en 0")
            difs = [tabla[x + 1] - tabla[x] for x in range(len(tabla) - 1)]
            if any(d < 0 for d in difs) or any(difs[x + 1] > difs[x] + 1e-9 for x in range(len(difs) - 1)):
                raise CasoInvalido(f"nodo {n['id']}: la utilidad debe ser creciente y cóncava")
            topes.append(tope)
            tablas.append([float(v) for v in tabla])
    return ids, conjuntos, tablas, topes


def leer_caso_variante(datos, nombre="caso"):
    """Valida el diccionario y lo convierte en CasoCobertura."""
    if es_archivo_v3(datos):
        raise CasoInvalido("el archivo de V3 trae dos subcasos (aditivo y competencia): sepáralos con "
                           "ada.casos_v3.subcasos y resuelve cada uno")
    p = datos["parametros"]
    nombre = datos.get("caso", datos.get("nombre", nombre))
    if not isinstance(nombre, str) or "/" in nombre or "\\" in nombre:
        raise CasoInvalido("el nombre del caso debe ser un texto sin '/' ni '\\'")
    variante = VARIANTES[p["variante"]]
    if variante == "V3":
        return leer_caso_v3(datos, nombre, _parametro, _nodos, CasoCobertura)
    N = _parametro(p, "numero_nodos", 1)
    ids, conjuntos, tablas, topes = _nodos(datos, N, con_tabla=(variante == "V2"))
    pesos = {e: 1 for c in conjuntos for e in c}
    if variante == "V1":
        if "f" in p and "cardinalidad" not in str(p["f"]):
            raise CasoInvalido(f"f = '{p['f']}': solo se reconoce la cardinalidad de la unión de 'cubre'")
        costos = [n.get("costo_participacion") for n in datos["nodos"]]
        if not all(_numero(c) and c >= 0 for c in costos):
            raise CasoInvalido("cada nodo necesita costo_participacion >= 0")
        W = _parametro(p, "presupuesto_participacion_W")
        return CasoCobertura(nombre, "V1", ids, conjuntos, pesos, costos, [0] * N, [[0.0]] * N,
                             [set()], T=1, k=N, B=0, P=W)
    T, k, B = (_parametro(p, "numero_rondas", 1), _parametro(p, "cupo_participantes_por_ronda_k", 1),
               _parametro(p, "presupuesto_ruido_B"))
    fallas = datos.get("fallas")
    if not (isinstance(fallas, dict) and fallas.get("modo") == "fijadas" and isinstance(fallas.get("por_ronda"), list)):
        raise CasoInvalido("V2 necesita 'fallas' con modo 'fijadas' y la lista 'por_ronda'")
    if len(fallas["por_ronda"]) != T:
        raise CasoInvalido(f"fallas.por_ronda tiene {len(fallas['por_ronda'])} rondas y numero_rondas = {T}")
    pos = {ident: i for i, ident in enumerate(ids)}
    caidos = []
    for t, ronda in enumerate(fallas["por_ronda"], 1):
        if not isinstance(ronda, list) or any(c not in pos for c in ronda):
            raise CasoInvalido(f"fallas de la ronda {t}: deben ser ids de nodos existentes")
        caidos.append({pos[c] for c in ronda})
    return CasoCobertura(nombre, "V2", ids, conjuntos, pesos, [0] * N, topes, tablas, caidos,
                         T=T, k=k, B=B, P=0)
