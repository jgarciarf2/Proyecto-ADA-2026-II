"""
Variante V1 — costos de participación: |S| <= k y Σ_{i∈S} c_i <= P (docs/03_variantes.md).

Dos algoritmos con garantía cuando el cupo k no restringe (k >= k_max(P)):
  algoritmo_a: voraz por razón Δ/c + mejor nodo individual   -> ½(1 − 1/e)  (Krause y Guestrin, 2005)
  algoritmo_b: enumeración parcial de 3 nodos + voraz por razón -> (1 − 1/e)  (Sviridenko, 2004)
Si el cupo sí restringe: A >= f(O)/k y B >= f(O)/⌈k/3⌉ (Teorema V1.4).
"""
import math
import os
from itertools import combinations

from ada.parte2.influencia import INFLUENCIA, voraz_influencia


def garantia(algoritmo, k, kmax):
    """
    Régimen de la ronda y cota que aplica al algoritmo "A" o "B" (tabla de la sección V1.9).
    Devuelve (regimen, cota, texto): f(S) ≥ cota · f(O). O(1).
    """
    regimen = "solo presupuesto" if k >= kmax else "mixto"
    if algoritmo == "B" and k <= 3:
        return regimen, 1.0, "exacto (k ≤ 3)"
    if regimen == "solo presupuesto":
        return (regimen, (1 - 1 / math.e) / 2, "(1 − 1/e)/2") if algoritmo == "A" else (regimen, 1 - 1 / math.e, "1 − 1/e")
    return (regimen, 1 / k, "1/k") if algoritmo == "A" else (regimen, 1 / math.ceil(k / 3), "1/⌈k/3⌉")


def k_max(costos, P, candidatos=None):
    """
    Máximo número de nodos que caben en P: se toman los más baratos mientras quepan.
    Ordenar cuesta O(n log n) y recorrer, O(n).
    """
    candidatos = range(len(costos)) if candidatos is None else candidatos
    gastado, cuenta = 0, 0
    for c in sorted(costos[i] for i in candidatos):
        if gastado + c > P:
            break
        gastado, cuenta = gastado + c, cuenta + 1
    return cuenta


def _factibles(costos, P, candidatos):
    """Descarta los nodos que no caben solos en P (no están en ningún grupo factible). O(n)."""
    candidatos = range(len(costos)) if candidatos is None else candidatos
    return [i for i in candidatos if costos[i] <= P]


def algoritmo_a(a, W, k, costos, P, candidatos=None, contar=False, conjunta=INFLUENCIA, partes=None):
    """
    ALGORITMO-A (sección V1.5): el mejor entre el voraz por razón y el mejor nodo solo.

    Con n candidatos y m = min(k, k_max(P)) <= n pasos:
      voraz por razón: paso t evalúa <= n - t ganancias de costo O(N)  -> O(n · m · N)
      mejor nodo solo: n utilidades f({i}) = Σ_v a_v w_iv de costo O(N) -> O(n · N)
      T_A(N, k) = O(N² · k)   (n <= N), el mismo orden que el voraz de la solución base.
    Devuelve (S, valor) o, con contar=True, (S, valor, evaluaciones de la ganancia).
    Si se pasa un diccionario en partes, se anota el resultado de cada mitad
    ({"voraz_razon": (S, valor), "mejor_nodo": (S, valor)}) sin cambiar lo que se devuelve.

    SUSTENTACIÓN INDIVIDUAL: la variable de entorno REGLA (1, 2 o 3) cambia cómo se arma
    el conjunto. Sin REGLA, el algoritmo es el entregado.
      1: con el conjunto armado, sacar un nodo y meter otro que quepa; si f sube, se acepta.
         Se repite hasta que ningún cambio suba f.   + O(M · m · n) evaluaciones (M = cambios)
      2: en cada paso se guardan los dos nodos de mejor razón y se arman dos conjuntos: uno
         sigue siempre la mejor razón (así nunca queda peor que sin la regla) y el otro es la
         mejor de las demás extensiones. Se devuelve el de mayor f.  mismo orden: O(n · m · N)
      3: los nodos se parten en dos mitades, el algoritmo A corre en cada una con el mismo
         presupuesto P y se devuelve el conjunto de mayor f.          O(n · m · N)
    """
    regla = int(os.environ.get("REGLA", "0"))
    V = _factibles(costos, P, candidatos)
    evaluaciones = 0

    def f(S):
        nonlocal evaluaciones
        evaluaciones += 1
        return conjunta.f(S, a, W)

    def razon_voraz(nodos):
        """El voraz por razón de siempre sobre 'nodos'."""
        nonlocal evaluaciones
        S, valor, ev = voraz_influencia(a, W, k, candidatos=nodos, costos=costos, presupuesto=P,
                                        contar=True, razon=True, estado=conjunta.estado(a, W))
        evaluaciones += ev
        return list(S), valor

    def razon_dos_conjuntos(nodos):
        """Regla 2: dos conjuntos vivos."""
        def extensiones(S):                       # las dos de mejor razón Δ/c que caben
            gasto, base = sum(costos[i] for i in S), f(S)
            opciones = []
            for i in nodos:
                if i not in S and len(S) < k and gasto + costos[i] <= P:
                    d = f(S + [i]) - base
                    opciones.append((-(d / costos[i] if costos[i] > 0 else math.inf), i, base + d))
            return [(S + [i], v) for _, i, v in sorted(opciones)[:2]]

        vivos, mejor = [([], 0.0)], ([], 0.0)
        while vivos:
            hijos = [extensiones(S) for S, _ in vivos]
            principal = hijos[0][:1] or hijos[-1][:1]          # el camino del voraz por razón
            if not principal:
                break
            resto = [h for grupo in hijos for h in grupo if set(h[0]) != set(principal[0][0])]
            vivos = principal + sorted(resto, key=lambda h: (-h[1], sum(costos[i] for i in h[0])))[:1]
            mejor = max([mejor] + vivos, key=lambda h: h[1])
        return list(mejor[0]), mejor[1]

    def algoritmo(nodos, voraz):
        """Algoritmo A: el mejor entre el voraz y el mejor nodo solo."""
        S, valor = voraz(nodos)
        if not nodos:
            return S, valor, ([], 0.0), (S, valor)
        solo = max(nodos, key=lambda i: (conjunta.f([i], a, W), -i))
        valor_solo = f([solo])
        del_voraz = (list(S), valor)
        if valor_solo > valor:
            S, valor = [solo], valor_solo
        return S, valor, ([solo], valor_solo), del_voraz

    if regla == 3:
        mitad = len(V) // 2
        S, valor, solo, del_voraz = max((algoritmo(V[:mitad], razon_voraz), algoritmo(V[mitad:], razon_voraz)),
                                        key=lambda r: r[1])
    else:
        S, valor, solo, del_voraz = algoritmo(V, razon_dos_conjuntos if regla == 2 else razon_voraz)

    if regla == 1:
        valor, subio = f(S), True
        while subio:
            subio = False
            for sale in list(S):
                resto = [i for i in S if i != sale]
                gasto = sum(costos[i] for i in resto)
                for entra in V:
                    if entra not in S and gasto + costos[entra] <= P:
                        v = f(resto + [entra])
                        if v > valor + 1e-9:
                            S, valor, subio = resto + [entra], v, True
                            break
                if subio:
                    break

    if partes is not None and V:
        partes["voraz_razon"], partes["mejor_nodo"] = del_voraz, solo
    return (S, valor, evaluaciones) if contar else (S, valor)


def algoritmo_b(a, W, k, costos, P, candidatos=None, contar=False, conjunta=INFLUENCIA):
    """
    ALGORITMO-B (sección V1.6): prueba los grupos factibles de 1 y 2 nodos y completa
    cada grupo factible de 3 nodos con el voraz por razón.

    Con n candidatos:
      grupos de 1 y 2: O(n²) grupos, cada f(G) cuesta O(N)               -> O(n² · N)
      grupos de 3: C(n, 3) = O(n³) arranques; preparar q cuesta O(N) y
                   completar con el voraz, O(n · k · N)                  -> O(n³ · n · k · N)
      T_B(N, k) = O(N⁵ · k)
    Si k <= 3 revisa todos los grupos factibles y es exacto.
    Devuelve (S, valor) o, con contar=True, (S, valor, evaluaciones de la ganancia).
    """
    V = _factibles(costos, P, candidatos)
    mejor, mejor_v, evaluaciones = [], 0.0, 0
    for tam in (1, 2):
        if tam > k:
            break
        for G in combinations(V, tam):
            if sum(costos[i] for i in G) <= P:
                v = conjunta.f(list(G), a, W)
                evaluaciones += 1
                if v > mejor_v:
                    mejor, mejor_v = list(G), v
    if k >= 3:
        for G in combinations(V, 3):
            costo_G = sum(costos[i] for i in G)
            if costo_G > P:
                continue
            estado = conjunta.estado(a, W)
            for i in G:
                estado.agregar(i)
            resto = [i for i in V if i not in G]
            S, extra, ev = voraz_influencia(a, W, k - 3, candidatos=resto, costos=costos,
                                            presupuesto=P - costo_G, contar=True, razon=True, estado=estado)
            v = conjunta.f(list(G), a, W) + extra       # el voraz devuelve solo lo que agrega a f(G)
            evaluaciones += ev + 1
            if v > mejor_v:
                mejor, mejor_v = list(G) + S, v
    return (mejor, mejor_v, evaluaciones) if contar else (mejor, mejor_v)
