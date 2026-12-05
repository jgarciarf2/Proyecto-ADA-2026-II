"""
Genera los casos de casos/ejemplos/ (formato provisional) y casos/propios/ (formato de la
profesora), con semilla fija. Se usa con: python -m experimentos.casos --generar-ejemplos
"""
import os

from ada.casos import caso_sintetico
from ada.casos_red import CAMPOS, caso_red_sintetico
from experimentos.comun import RAIZ
from experimentos.evidencia import escribir_json

CARPETA_EJEMPLOS = os.path.join(RAIZ, "casos", "ejemplos")

EJEMPLOS = [  # nombre, N, M, d, k, B, semilla
    ("caso_01_pequeno", 12, 24, 5, 4, 20, 2),
    ("caso_02_mediano", 200, 400, 12, 10, 500, 1),
    ("caso_03_grande", 2000, 2000, 20, 20, 5000, 3),
]


def generar_ejemplos():
    os.makedirs(CARPETA_EJEMPLOS, exist_ok=True)
    for nombre, N, M, d, k, B, semilla in EJEMPLOS:
        caso = caso_sintetico(nombre, N, M, d, k, B, semilla)
        escribir_json(os.path.join(CARPETA_EJEMPLOS, f"{nombre}.json"), caso)
    # un caso con utilidades dadas como tabla, para mostrar ese formato
    tabla = caso_sintetico("caso_04_tablas", 8, 16, 4, 3, 12, 5)
    for i, nodo in enumerate(tabla["nodos"]):
        a = 2 + i
        nodo["utilidad"] = {"familia": "tabla", "valores": [round(a * (1 - 0.7 ** x), 4) for x in range(13)]}
    escribir_json(os.path.join(CARPETA_EJEMPLOS, "caso_04_tablas.json"), tabla)
    print(f"Ejemplos creados en {CARPETA_EJEMPLOS}")
    generar_propios()


# Casos propios en el formato de la profesora. Cada uno prueba una situación distinta.
CARPETA_PROPIOS = os.path.join(RAIZ, "casos", "propios")
PROPIOS = [  # nombre, argumentos de caso_red_sintetico, qué prueba
    ("propio_01_basico", dict(N=10, T=2, k=3, B=12, P=10, R=10, densidad=0.6, semilla=1),
     "caso pequeño y disperso; el óptimo se calcula en todas las rondas"),
    ("propio_02_como_profesora", dict(N=15, T=3, k=5, B=30, P=24, R=18, densidad=1.0, semilla=2),
     "mismos parámetros que el caso de la profesora, con otros datos"),
    ("propio_03_mediano", dict(N=40, T=3, k=6, B=40, P=20, R=25, densidad=0.4, semilla=3),
     "tamaño intermedio; ya no se calcula el óptimo (unos 4,6 millones de grupos, más que el límite)"),
    ("propio_04_grande", dict(N=150, T=5, k=10, B=100, P=40, R=60, densidad=0.2, semilla=4),
     "tamaño grande; sin óptimo de referencia (demasiados grupos)"),
    ("propio_05_costos_restrictivos", dict(N=12, T=2, k=5, B=15, P=6, R=15, densidad=0.7, costos=(2, 7), semilla=5),
     "el límite de costos deja elegir menos de k nodos"),
    ("propio_06_tope_agotado", dict(N=8, T=4, k=3, B=20, P=30, R=6, densidad=0.8, semilla=6),
     "los nodos agotan su presupuesto total y en rondas tardías cambian los participantes"),
    ("propio_07_sin_aristas", dict(N=10, T=2, k=4, B=10, P=20, R=10, densidad=0.0, semilla=7),
     "grafo sin aristas: la utilidad conjunta es la suma de los coeficientes"),
    ("propio_08_presupuesto_cero", dict(N=8, T=2, k=3, B=0, P=15, R=10, densidad=0.5, semilla=8),
     "B = 0: se eligen participantes pero no se reparte nada"),
    ("propio_09_nadie_cabe", dict(N=6, T=2, k=3, B=10, P=1, R=10, densidad=0.5, costos=(2, 7), semilla=9),
     "ningún costo cabe en P: la ronda queda sin participantes"),
    ("propio_10_presupuestos_distintos", dict(N=10, T=3, k=4, B=20, P=20, R=[0, 2, 4, 6, 8, 10, 12, 14, 16, 18],
                                              densidad=0.6, semilla=10),
     "presupuestos totales distintos, incluido un nodo con 0 que nunca puede participar"),
]


# Casos propios para la variante V3 (efecto de vecinos): nombre, argumentos, nodos sin aristas, qué prueba.
# Los casos límite α = 0 y grafo sin aristas usan el de la profesora y propio_07_sin_aristas.
PROPIOS_V3 = [
    ("propio_v3_nodos_aislados", dict(N=8, T=2, k=8, B=12, P=60, R=10, densidad=0.6, semilla=12),
     ["N02", "N05", "N07"],
     "todos participan; N02, N05 y N07 no tienen vecinos: su entrada efectiva es igual a sus unidades"),
]


def caso_con_nodos_aislados(nombre, aislados, **args):
    """caso_red_sintetico sin las aristas que tocan a los nodos de aislados. O(N + m)."""
    caso = caso_red_sintetico(nombre, **args)
    u, v = CAMPOS["u"], CAMPOS["v"]
    caso[CAMPOS["grafo"]] = [e for e in caso[CAMPOS["grafo"]] if e[u] not in aislados and e[v] not in aislados]
    return caso


def generar_propios():
    os.makedirs(CARPETA_PROPIOS, exist_ok=True)
    for nombre, args, _ in PROPIOS:
        escribir_json(os.path.join(CARPETA_PROPIOS, f"{nombre}.json"), caso_red_sintetico(nombre, **args))
    for nombre, args, aislados, _ in PROPIOS_V3:
        escribir_json(os.path.join(CARPETA_PROPIOS, f"{nombre}.json"), caso_con_nodos_aislados(nombre, aislados, **args))
    print(f"Casos propios creados en {CARPETA_PROPIOS}")
