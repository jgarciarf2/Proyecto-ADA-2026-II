"""
Caso de la variante V3 de la profesora (casos/profesora/variante_3.json): un archivo con dos
subcasos, "aditivo" y "competencia". Cada subcaso es un caso completo:
  parametros: variante ("grafo_aditivo" o "grafo_competencia"), numero_nodos,
              presupuesto_ruido_B, gamma
  h:          (solo aditivo) tabla del bono que da a sus vecinos el ruido de un nodo
  grafo:      lista de aristas {u, v} (no dirigidas)
  nodos:      {id, presupuesto_total_nodo, utilidad (tabla)}
Se lee como un CasoCobertura de una ronda en la que participan todos los nodos
(f(S) = |S|): lo único que se decide es el reparto. Leer cuesta O(N + aristas + Σ |tabla|).
"""
from ada.casos import CasoInvalido
from ada.casos_red import _numero

SUBCASOS = ("aditivo", "competencia")


def es_archivo_v3(datos):
    """True si el diccionario trae los dos subcasos de V3 juntos. O(1)."""
    return isinstance(datos, dict) and all(isinstance(datos.get(s), dict) for s in SUBCASOS)


def subcasos(datos):
    """
    Separa el archivo de V3 en sus dos subcasos, cada uno con su nombre (<caso>__aditivo, …).
    Cualquier otro caso se devuelve tal cual, solo. O(tamaño del caso).
    """
    if not es_archivo_v3(datos):
        return [datos]
    base = datos.get("caso", datos.get("nombre", "variante_3"))
    return [{"caso": f"{base}__{s}", **datos[s]} for s in SUBCASOS]


def leer_caso_v3(datos, nombre, parametro, nodos, clase):
    """
    Valida un subcaso y lo convierte en CasoCobertura (clase). parametro y nodos son los
    validadores de ada/casos_variantes.py (se pasan para no importarlos en círculo).
    """
    p = datos["parametros"]
    modo = "aditivo" if p["variante"] == "grafo_aditivo" else "competencia"
    N, B = parametro(p, "numero_nodos", 1), parametro(p, "presupuesto_ruido_B")
    gamma = p.get("gamma")
    if not (_numero(gamma) and gamma >= 0):
        raise CasoInvalido("parametros.gamma debe ser un número >= 0")
    ids, _, tablas, topes = nodos(datos, N, con_tabla=True, con_cubre=False)
    h = None
    if modo == "aditivo":
        h = datos.get("h")
        if not (isinstance(h, list) and h and all(_numero(v) for v in h) and h[0] == 0):
            raise CasoInvalido("el subcaso aditivo necesita 'h': una lista de números que empieza en 0")
        difs = [h[x + 1] - h[x] for x in range(len(h) - 1)]
        if any(d < 0 for d in difs) or any(difs[x + 1] > difs[x] + 1e-9 for x in range(len(difs) - 1)):
            raise CasoInvalido("'h' debe ser creciente y cóncava")
        h = [float(v) for v in h]
    vecinos = _grafo(datos.get("grafo"), ids)
    conjuntos = [frozenset([i]) for i in ids]        # f(S) = |S|: participan todos
    return clase(nombre, "V3", ids, conjuntos, {i: 1 for i in ids}, [0] * N, topes, tablas, [set()],
                 T=1, k=N, B=B, P=0, vecinos=vecinos, h=h, gamma=float(gamma), modo=modo)


def _grafo(aristas, ids):
    """Listas de adyacencia por índice, sin repetir aristas. O(N + aristas)."""
    if not isinstance(aristas, list):
        raise CasoInvalido("'grafo' debe ser una lista de aristas {u, v}")
    pos = {ident: i for i, ident in enumerate(ids)}
    vecinos = [set() for _ in ids]
    for e in aristas:
        if not (isinstance(e, dict) and e.get("u") in pos and e.get("v") in pos and e["u"] != e["v"]):
            raise CasoInvalido(f"arista {e}: u y v deben ser ids distintos de nodos existentes")
        vecinos[pos[e["u"]]].add(pos[e["v"]])
        vecinos[pos[e["v"]]].add(pos[e["u"]])
    return [sorted(v) for v in vecinos]
