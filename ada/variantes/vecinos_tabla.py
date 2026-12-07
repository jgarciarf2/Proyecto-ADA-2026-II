"""
Variante V3 con utilidades en tabla: los subcasos "aditivo" y "competencia" del caso
casos/profesora/variante_3.json. Todos los nodos participan; solo se reparte el ruido B,
con xᵢ <= tope del nodo. vecinos[i] = lista de índices vecinos de i (grafo no dirigido).

SUPUESTOS (el caso no trae la fórmula; falta confirmarlos con la profesora):
  aditivo:      la unidad que recibe j le suma γ·h(xⱼ) a la utilidad de cada vecino:
                  U(x) = Σᵢ uᵢ(xᵢ) + γ · Σᵢ Σ_{j ∈ N(i)} h(xⱼ)
                Reordenando la doble suma, cada h(xⱼ) aparece una vez por vecino de j:
                  U(x) = Σⱼ vⱼ(xⱼ),  vⱼ(x) = uⱼ(x) + γ·grado(j)·h(x)
                vⱼ es suma de cóncavas, así que U sigue separable y cóncava y el voraz
                de la Parte 1 sigue siendo óptimo (mismo argumento de intercambio).
  competencia:  los vecinos le quitan entrada al nodo:
                  yᵢ = máx(0, xᵢ − γ · Σ_{j ∈ N(i)} xⱼ),   U(x) = Σᵢ uᵢ(yᵢ)
                U deja de ser separable y de ser cóncava en cada coordenada (dar una
                unidad a un nodo anulado no aporta, la siguiente sí), así que el voraz
                ya no tiene garantía; se compara con el óptimo por enumeración.
                heuristica_competencia (opcional) mejora el voraz probando además
                "todo el presupuesto a un solo nodo" (sección V3.16).
Las tablas se leen con interpolación lineal (yᵢ puede no ser entero si γ no lo es) y se
quedan constantes después del último valor.
"""
from math import comb


def tabla_aditiva(tabla, h, gamma, grado):
    """vⱼ(x) = uⱼ(x) + γ·grado·h(x) para x = 0..len(tabla)−1. O(len(tabla))."""
    return [u + gamma * grado * valor(h, x) for x, u in enumerate(tabla)]


def utilidad_aditiva(x, tablas, h, vecinos, gamma):
    """U(x) con la doble suma original, sin reordenar: sirve para comprobar el reordenamiento. O(N + aristas)."""
    return sum(valor(tablas[i], x[i]) + gamma * sum(valor(h, x[j]) for j in vecinos[i]) for i in range(len(x)))


def valor(tabla, y):
    """Tabla con interpolación lineal; constante después del último punto. O(1)."""
    if y >= len(tabla) - 1:
        return tabla[-1]
    base = int(y)
    return tabla[base] + (y - base) * (tabla[base + 1] - tabla[base])


def entradas_competencia(x, vecinos, gamma):
    """yᵢ = máx(0, xᵢ − γ·Σ_{j∈N(i)} xⱼ). O(N + aristas)."""
    return [max(0.0, x[i] - gamma * sum(x[j] for j in vecinos[i])) for i in range(len(x))]


def utilidad_competencia(x, tablas, vecinos, gamma):
    """U(x) = Σ uᵢ(yᵢ), calculada desde cero. O(N + aristas)."""
    return sum(valor(t, y) for t, y in zip(tablas, entradas_competencia(x, vecinos, gamma)))


def _ganancia_competencia(j, x, suma, tablas, vecinos, gamma):
    """
    Δⱼ = U(x + eⱼ) − U(x) mirando solo lo que cambia: yⱼ (sube xⱼ) y yᵢ de cada vecino i
    (sube su suma de vecinos). suma[i] = Σ_{l∈N(i)} xₗ. O(1 + grado(j)).
    """
    y = lambda i, xi, si: max(0.0, xi - gamma * si)
    d = valor(tablas[j], y(j, x[j] + 1, suma[j])) - valor(tablas[j], y(j, x[j], suma[j]))
    for i in vecinos[j]:
        d += valor(tablas[i], y(i, x[i], suma[i] + 1)) - valor(tablas[i], y(i, x[i], suma[i]))
    return d


def voraz_competencia(tablas, vecinos, gamma, r, B, traza=None):
    """
    Voraz por unidades: cada unidad va al nodo de mayor ganancia real Δⱼ, recalculada para
    todos los nodos (aquí las ganancias pueden SUBIR cuando un vecino recibe, así que la
    reevaluación perezosa de V3 no es válida). Se detiene si ninguna unidad aporta (Δ <= 0):
    en competencia dar más puede bajar U, por eso Σ xᵢ <= B y no = B.
      por unidad: N ganancias de O(1 + d)  ->  T(N, d, B) = O(B · N · (1 + d))
    traza: un registro por unidad, como el voraz de la Parte 1. Devuelve (x, U).
    """
    N = len(tablas)
    x, suma, total = [0] * N, [0] * N, 0.0
    for unidad in range(1, B + 1):
        mejor, j_mejor = 0.0, None
        for j in range(N):
            if x[j] < r[j]:
                d = _ganancia_competencia(j, x, suma, tablas, vecinos, gamma)
                if d > mejor + 1e-12:
                    mejor, j_mejor = d, j
        if j_mejor is None:
            break
        x[j_mejor] += 1
        for i in vecinos[j_mejor]:
            suma[i] += 1
        total += mejor
        if traza is not None:
            traza.append({"unidad": unidad, "nodo": j_mejor, "ganancia_marginal": mejor,
                          "unidades_acumuladas": x[j_mejor], "utilidad_acumulada": total})
    return x, total


def heuristica_competencia(tablas, vecinos, gamma, r, B, traza=None):
    """
    HEURÍSTICA DE COMPETENCIA (sección V3.16): el mejor entre el voraz por unidades y
    "todo el presupuesto a un solo nodo" (min(B, rᵢ) unidades a i, nada a los demás), la
    misma idea del algoritmo A de V1. El voraz se equivoca cuando la mejor primera unidad
    no es la mejor jugada a dos o más unidades; concentrar evita que dos vecinos se anulen.

    Costo, con N nodos, B unidades y |E| aristas (d = grado máximo):
      voraz_competencia:                     O(B · N · (1 + d))
      N repartos concentrados, cada uno con
      utilidad_competencia desde cero:       O(N · (N + |E|))
      traza del concentrado (si gana):       O(B · (N + |E|))
      T(N, d, B) = O(B·N·(1 + d) + N·(N + |E|))
    Nunca da menos que el voraz. Sin garantía de aproximación (ver V3.16).

    traza: como en voraz_competencia, pero de la solución que gana. Devuelve (x, U, origen),
    con origen = "voraz" o el índice del nodo que recibió todo el presupuesto.
    """
    traza_voraz = []
    x, U = voraz_competencia(tablas, vecinos, gamma, r, B, traza=traza_voraz)
    origen = "voraz"
    base = utilidad_competencia([0] * len(tablas), tablas, vecinos, gamma)    # 0 si uᵢ(0) = 0; el voraz suma ganancias
    for i in range(len(tablas)):
        c = [0] * len(tablas)
        c[i] = min(B, r[i])
        v = utilidad_competencia(c, tablas, vecinos, gamma) - base
        if v > U + 1e-12:
            x, U, origen = c, v, i
    if traza is not None:
        traza.extend(traza_voraz if origen == "voraz" else _traza_concentrada(origen, x[origen], tablas, vecinos, gamma))
    return x, U, origen


def _traza_concentrada(i, t, tablas, vecinos, gamma):
    """Una fila por unidad dada a i: U con u unidades menos U con u − 1. O(t · (N + |E|))."""
    filas, previo, c = [], utilidad_competencia([0] * len(tablas), tablas, vecinos, gamma), [0] * len(tablas)
    total = 0.0
    for u in range(1, t + 1):
        c[i] = u
        actual = utilidad_competencia(c, tablas, vecinos, gamma)
        total += actual - previo
        filas.append({"unidad": u, "nodo": i, "ganancia_marginal": actual - previo,
                      "unidades_acumuladas": u, "utilidad_acumulada": total})
        previo = actual
    return filas


def repartos_competencia(r, B):
    """Cota de repartos con Σ xᵢ <= B: C(B + N, N) (sin contar los topes). O(1)."""
    return comb(min(B, sum(r)) + len(r), len(r))


def exacto_competencia(tablas, vecinos, gamma, r, B):
    """
    Óptimo por enumeración de todos los repartos con Σ xᵢ <= B y 0 <= xᵢ <= rᵢ (no basta
    con Σ = B porque una unidad puede restar). Cada reparto se evalúa desde cero.
      T = O(C(B + N, N) · (N + aristas))
    Solo para instancias pequeñas (ver repartos_competencia). Devuelve (x, U).
    """
    N = len(tablas)
    x, mejor = [0] * N, [utilidad_competencia([0] * N, tablas, vecinos, gamma), [0] * N]

    def bajar(i, quedan):
        if i == N:
            v = utilidad_competencia(x, tablas, vecinos, gamma)
            if v > mejor[0] + 1e-12:
                mejor[0], mejor[1] = v, list(x)
            return
        for t in range(min(r[i], quedan) + 1):
            x[i] = t
            bajar(i + 1, quedan - t)
        x[i] = 0

    bajar(0, B)
    return mejor[1], mejor[0]
