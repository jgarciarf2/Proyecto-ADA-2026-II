"""
Variante V3 — efecto de los nodos vecinos sobre el reparto (docs/03_variantes.md, sección V3).

Dentro de una ronda, con el grupo S ya elegido (k' = |S| nodos, renombrados 0..k'-1):

    y_i = x_i + alpha · Σ_{j vecino de i} w_ij · x_j        entrada efectiva del nodo i
    U(x) = Σ_i a_i · ln(1 + y_i)                            utilidad del reparto
    s.a.  Σ x_i <= B,  0 <= x_i <= r_i,  x_i entero

La forma g(y) = ln(1 + y) es la de los supuestos por defecto (ada/config.py). Las funciones
reciben g como parámetro (por defecto math.log1p), y resolver_caso_red_v3 la toma de
config.SUPUESTOS.utilidad_reparto; con UtilidadRaiz es g(y) = √y. Los Lemas V3.1 y V3.2 solo
usan que g sea creciente y cóncava sobre los reales y >= 0, así que la garantía no cambia.

Con alpha = 0 es exactamente la Parte 1. Con alpha > 0, U deja de ser separable y el
voraz deja de ser óptimo (contraejemplo de la sección V3.4), pero U es monótona y
DR-submodular (Lema V3.2), así que el voraz por unidades garantiza (1 − 1/e) (Teorema V3.1).

Los vecinos se pasan como listas de adyacencia: vecinos[j] = [(i, w_ij), ...] con i != j
y w_ij > 0. Con d = grado máximo dentro de S, cada ganancia cuesta O(1 + d).
"""
import heapq
import math
import time
from math import comb

from ada.verificacion import _registro, todas_cumplen

MAX_REPARTOS_EXACTO = 200_000      # repartos máximos que enumera el exacto de referencia


def vecinos_desde_matriz(W, S):
    """
    Listas de adyacencia locales del subgrafo de S, a partir de la matriz de influencia W
    (la diagonal no cuenta). Costo O(k'²) porque W es densa.
    """
    return [[(b, W[i][j]) for b, j in enumerate(S) if j != i and W[i][j] > 0] for i in S]


def entradas_efectivas(x, vecinos, alpha):
    """y = M·x, calculado desde cero. Costo O(k' + Σ grados) = O(k'·(1 + d))."""
    y = [float(v) for v in x]
    for j, xj in enumerate(x):
        if xj:
            for i, w in vecinos[j]:
                y[i] += alpha * w * xj
    return y


def utilidad_vecinos(x, a, vecinos, alpha, g=math.log1p):
    """U(x) recalculada desde cero, sin usar nada del algoritmo. Costo O(k'·(1 + d))."""
    return sum(ai * g(yi) for ai, yi in zip(a, entradas_efectivas(x, vecinos, alpha)))


def _ganancia(j, y, a, vecinos, alpha, g=math.log1p):
    """Δ_j(x) = U(x + e_j) − U(x) con el y actual (líneas 1-4 de GANANCIA). Costo O(1 + d)."""
    d = a[j] * g(y[j] + 1) - a[j] * g(y[j])     # misma forma que Utilidad.marginal
    for i, w in vecinos[j]:
        d += a[i] * (g(y[i] + alpha * w) - g(y[i]))
    return d


def voraz_vecinos(a, vecinos, alpha, r, B, traza=None, contar=False, g=math.log1p):
    """
    VORAZ-VECINOS (sección V3.6): una unidad a la vez al nodo de mayor ganancia real Δ_j,
    con un montículo de máximos y reevaluación perezosa (Minoux, 1978). Los valores guardados
    son cotas superiores de las ganancias actuales (Lema V3.2): basta reevaluar el máximo y
    aceptarlo si sigue siendo mayor o igual que el siguiente.

    Costo, con k' nodos, grado máximo d y R_t reevaluaciones en la unidad t (1 <= R_t <= k'):
      iniciar x, y y el montículo:        k' ganancias de O(1 + d) + heapify O(k')
      cada unidad: R_t veces extraer, reevaluar y reinsertar  O(R_t · (d + log k'))
                   actualizar y de j y sus vecinos              O(1 + d)
      T(k', d, B) = O(k'·d + Σ_t R_t·(d + log k')) <= O(k'·d + B·k'·(d + log k'))
    Con alpha = 0 o sin aristas, R_t = 1 y T = O(k' + B log k'), igual que la Parte 1.

    Si se pasa una lista en traza, se agrega un registro por unidad:
    {"unidad", "nodo", "ganancia_marginal", "unidades_acumuladas", "utilidad_acumulada",
     "reevaluaciones", "efecto_vecinos": [(i, aumento de y_i)]}.
    Devuelve (x, U) o, con contar=True, (x, U, conteo), donde conteo = {"evaluaciones": llamadas a
    la ganancia, "terminos": Σ (1 + grado) de esas llamadas}, que es el trabajo real de la línea 7.
    """
    k = len(a)
    x, y = [0] * k, [0.0] * k
    evaluaciones = k
    terminos = sum(1 + len(vecinos[j]) for j in range(k)) if contar else 0
    heap = [(-_ganancia(j, y, a, vecinos, alpha, g), j) for j in range(k) if r[j] > 0]
    heapq.heapify(heap)
    total = 0.0
    for unidad in range(1, B + 1):
        elegido, reevaluaciones = None, 0
        while heap:
            _, j = heapq.heappop(heap)
            gan = _ganancia(j, y, a, vecinos, alpha, g)
            evaluaciones += 1
            reevaluaciones += 1
            terminos += 1 + len(vecinos[j])
            if not heap or gan >= -heap[0][0]:
                elegido = j
                break
            heapq.heappush(heap, (-gan, j))
        if elegido is None or gan <= 0:           # todos llegaron a su saldo (o nada aporta)
            break
        j = elegido
        x[j] += 1
        y[j] += 1.0
        for i, w in vecinos[j]:
            y[i] += alpha * w
        total += gan
        if traza is not None:
            traza.append({"unidad": unidad, "nodo": j, "ganancia_marginal": gan, "unidades_acumuladas": x[j],
                          "utilidad_acumulada": total, "reevaluaciones": reevaluaciones,
                          "efecto_vecinos": [(i, alpha * w) for i, w in vecinos[j] if alpha * w > 0]})
        if x[j] < r[j]:
            heapq.heappush(heap, (-_ganancia(j, y, a, vecinos, alpha, g), j))
            evaluaciones += 1
            terminos += 1 + len(vecinos[j])
    conteo = {"evaluaciones": evaluaciones, "terminos": terminos}
    return (x, total, conteo) if contar else (x, total)


def repartos_a_probar(r, B):
    """Cota del número de repartos que enumera el exacto: C(m + k' − 1, k' − 1), m = mín(B, Σ r)."""
    m = min(B, sum(r))
    return comb(m + len(r) - 1, len(r) - 1) if r else 1


def exacto_vecinos(a, vecinos, alpha, r, B, g=math.log1p):
    """
    Óptimo de referencia por enumeración (sección V3.9). Como toda unidad tiene ganancia
    positiva (Lema V3.2), algún óptimo usa exactamente m = mín(B, Σ r_i) unidades: se prueban
    todos los repartos con Σ x_i = m y 0 <= x_i <= r_i. La entrada y se mantiene al bajar en
    la recursión, así que cada reparto completo cuesta O(k') al evaluarlo.
      T = O(C(B + k' − 1, k' − 1) · k'·(1 + d))
    Devuelve (x, U). Solo para instancias pequeñas: ver repartos_a_probar.
    """
    k = len(a)
    if k == 0:
        return [], 0.0
    m = min(B, sum(r))
    resto = [0] * (k + 1)                       # resto[i] = Σ_{l >= i} r_l
    for i in range(k - 1, -1, -1):
        resto[i] = resto[i + 1] + r[i]
    x, y = [0] * k, [0.0] * k
    mejor = [-1.0, None]

    def bajar(i, quedan):
        if i == k - 1:
            t = quedan                          # el último nodo recibe lo que queda
            _poner(i, t)
            # sumar y restar t deja restos de redondeo (-1e-16 donde va 0); √y no los acepta
            v = sum(ai * g(yi if yi > 0 else 0.0) for ai, yi in zip(a, y))
            if v > mejor[0] + 1e-12:
                mejor[0], mejor[1] = v, list(x)
            _poner(i, -t)
            return
        for t in range(max(0, quedan - resto[i + 1]), min(r[i], quedan) + 1):
            _poner(i, t)
            bajar(i + 1, quedan - t)
            _poner(i, -t)

    def _poner(i, t):
        x[i] += t
        y[i] += t
        for l, w in vecinos[i]:
            y[l] += alpha * w * t

    bajar(0, m)
    return mejor[1], mejor[0]


def cota_superior_continua(a, vecinos, alpha, r, B, iteraciones=400):
    """
    Cota superior del óptimo entero para instancias grandes, donde enumerar es imposible
    (sección V3.5, relajación continua). Sobre los reales, U es cóncava (Lema V3.1), y el
    método de Frank-Wolfe da en cada iteración la brecha dual
        brecha(x) = máx_{s factible} ∇U(x)·(s − x) >= U*_continuo − U(x) >= OPT_entero − U(x),
    así que U(x) + brecha(x) es una cota superior válida (Jaggi, 2013). Se devuelve la menor.
    El paso lineal es fácil: dar B unidades a los nodos de mayor gradiente hasta su saldo.
    Cada iteración cuesta O(k'·(1 + d) + k' log k'). Solo para g(y) = ln(1 + y): con √y el
    gradiente no está acotado en y = 0 y el método no arranca desde x = 0.
    """
    k = len(a)
    if k == 0 or B == 0 or sum(r) == 0:
        return 0.0
    x = [0.0] * k
    mejor = math.inf
    for t in range(iteraciones):
        y = entradas_efectivas(x, vecinos, alpha)
        valor = sum(ai * math.log1p(yi) for ai, yi in zip(a, y))
        inv = [ai / (1.0 + yi) for ai, yi in zip(a, y)]          # a_i / (1 + y_i)
        grad = [inv[j] + alpha * sum(inv[i] * w for i, w in vecinos[j]) for j in range(k)]
        s, quedan = [0.0] * k, float(B)
        for j in sorted(range(k), key=lambda j: -grad[j]):     # todos los gradientes son > 0
            s[j] = min(float(r[j]), quedan)
            quedan -= s[j]
            if quedan <= 0:
                break
        brecha = sum(g * (sj - xj) for g, sj, xj in zip(grad, s, x))
        mejor = min(mejor, valor + max(0.0, brecha))
        paso = 2.0 / (t + 2)
        x = [xj + paso * (sj - xj) for xj, sj in zip(x, s)]
    return mejor


def mejorar_transferencias(x, a, vecinos, alpha, r, g=math.log1p):
    """
    Búsqueda local opcional (sección V3.5): mueve una unidad de un nodo i a otro j mientras
    la utilidad suba. No agrega garantía, y el ejemplo de la sección V3.4 muestra que puede
    quedarse en un óptimo local. Cada pasada prueba O(k'²) movimientos de costo O(k'·(1 + d)).
    Devuelve (x, U, movimientos hechos).
    """
    x = list(x)
    valor = utilidad_vecinos(x, a, vecinos, alpha, g)
    movimientos, mejora = 0, True
    while mejora:
        mejora = False
        for i in range(len(x)):
            for j in range(len(x)):
                if i == j or x[i] == 0 or x[j] >= r[j]:
                    continue
                x[i] -= 1
                x[j] += 1
                nuevo = utilidad_vecinos(x, a, vecinos, alpha, g)
                if nuevo > valor + 1e-12:
                    valor, movimientos, mejora = nuevo, movimientos + 1, True
                else:
                    x[i] += 1
                    x[j] -= 1
    return x, valor, movimientos


def garantia_teorema(r, B):
    """
    Cota del Teorema V3.1 para una ronda: m = mín(B, Σ rᵢ) unidades que se pueden dar y
    U_voraz >= (1 − (1 − 1/m)^m)·OPT, que es al menos 1 − 1/e. Con m = 0 no hay nada que repartir. O(k').
    """
    m = min(B, sum(r))
    return {"m": m, "cota": 1 - (1 - 1 / m) ** m if m > 0 else 1.0}


def _registro_garantia(ronda):
    """Fila de verificacion.csv con la garantía del Teorema V3.1; se comprueba solo si hay óptimo. O(1)."""
    g, opt, valor = ronda["garantia_v3"], ronda["optimo_reparto"], ronda["utilidad_reparto"]
    nombre = f"ronda {ronda['ronda']}: garantía V3 (U(x) ≥ cota · OPT)"
    detalle = f"m = {g['m']} unidades posibles; cota 1 − (1 − 1/m)^m = {g['cota']:.4f}; "
    if opt is None:
        return _registro(nombre, True, detalle + "sin óptimo calculado: la garantiza el teorema, no se comprobó")
    razon = valor / opt["valor"] if opt["valor"] > 0 else 1.0
    return _registro(nombre, valor >= g["cota"] * opt["valor"] - 1e-9 and valor <= opt["valor"] + 1e-9,
                     detalle + f"U(x)/OPT = {razon:.4f}")


def resolver_caso_red_v3(caso, alpha, con_optimo=True, seleccion="ganancia", max_repartos=MAX_REPARTOS_EXACTO,
                         supuestos=None):
    """
    Caso de la profesora con la variante V3: la selección de cada ronda es la de la solución
    base (o la de V1 con seleccion="A"/"B") y el reparto usa VORAZ-VECINOS con el efecto de
    los vecinos dentro de S. Con con_optimo=True también se calcula el reparto óptimo por
    enumeración cuando hay a lo sumo max_repartos repartos (unos 0,2 s cada 50 000).
    Cada ronda guarda además el reparto de la Parte 1 (sin ver a los vecinos) evaluado con el
    efecto, para medir cuánto se gana al tenerlos en cuenta.
    supuestos (ada.config.Supuestos, None = config.SUPUESTOS) da la forma g de la utilidad,
    las restricciones de la selección y si se exige el presupuesto total por nodo.
      T_total = O(T · (N²·k + k·d + B·k·(d + log k)))
    """
    import re

    from ada import config
    from ada.parte1.voraz import voraz_heap
    from ada.solucion_red import resolver_caso_red      # import local: solucion_red no depende de V3
    from ada.utilidades import UtilidadConTope, UtilidadLog

    if not (isinstance(alpha, (int, float)) and alpha >= 0):
        raise ValueError("alpha debe ser un número >= 0")
    alpha = float(alpha)
    s = supuestos or config.SUPUESTOS
    # g(y) = u(y) con a = 1: ln(1 + y) o √y. Con la de por defecto se usa math.log1p directamente.
    g = math.log1p if s.utilidad_reparto is UtilidadLog else s.utilidad_reparto(1.0)

    def repartir(caso, S, restante, _s):
        a = [caso.a[i] for i in S]
        r = [restante[i] for i in S]
        vecinos = vecinos_desde_matriz(caso.W, S)
        traza = []
        t0 = time.perf_counter()
        x, valor = voraz_vecinos(a, vecinos, alpha, r, caso.B, traza=traza, g=g)
        t = time.perf_counter() - t0
        y = entradas_efectivas(x, vecinos, alpha)
        for p in traza:                                   # el efecto con los ids originales
            p["efecto_vecinos"] = ", ".join(f"{caso.ids[S[i]]} +{d:.3f}" for i, d in p["efecto_vecinos"])
        optimo = None
        if con_optimo and repartos_a_probar(r, caso.B) <= max_repartos:
            x_opt, v_opt = exacto_vecinos(a, vecinos, alpha, r, caso.B, g=g)
            optimo = {"valor": v_opt, "reparto": {caso.ids[S[i]]: xi for i, xi in enumerate(x_opt)},
                      "metodo": "enumeración"}
        # referencia: el reparto de la Parte 1, que no ve a los vecinos, evaluado con el efecto
        x_ciego, _ = voraz_heap([UtilidadConTope(s.utilidad_reparto(ai), ri) for ai, ri in zip(a, r)], caso.B)
        sin_vecinos = {"valor": utilidad_vecinos(x_ciego, a, vecinos, alpha, g),
                       "reparto": {caso.ids[S[i]]: xi for i, xi in enumerate(x_ciego)}}
        return {"x": x, "valor": valor, "traza": traza, "tiempo": t,
                "recalculado": utilidad_vecinos(x, a, vecinos, alpha, g),
                "por_nodo": [{"utilidad": ai * g(yi), "entrada_efectiva": yi} for ai, yi in zip(a, y)],
                "ronda": {"optimo_reparto": optimo, "reparto_sin_vecinos": sin_vecinos,
                          "garantia_v3": garantia_teorema(r, caso.B)}}

    res = resolver_caso_red(caso, con_optimo=con_optimo, seleccion=seleccion, supuestos=s, repartidor=repartir)
    for r in res["rondas"]:                       # la garantía del Teorema V3.1, una fila más por ronda
        r["verificaciones"].append(_registro_garantia(r))
        r["cumple_todo"] = todas_cumplen(r["verificaciones"])
    res["cumple_todo"] = all(r["cumple_todo"] for r in res["rondas"]) and todas_cumplen(res["verificacion_global"])
    res["variante"] = "V3"
    res["alpha"] = alpha
    formula = re.sub(r"\bx\b", "yᵢ", s.texto_reparto())      # la fórmula de los supuestos con yᵢ en vez de x
    res["supuestos"] = res["supuestos"][1:] + [
        f"{formula} con yᵢ = xᵢ + α·Σⱼ wᵢⱼ·xⱼ sobre los vecinos j dentro de S, α = {alpha:g}",
        "el efecto de los vecinos no gasta el presupuesto de ningún nodo; el tope se aplica a xᵢ",
        "el reparto usa el voraz por unidades con cota (1 − 1/e); con α = 0 es el de la solución base"]
    return res
