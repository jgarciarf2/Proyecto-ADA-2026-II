"""Experimentos de la heurística de competencia de V3 (docs/03_variantes.md §V3.16).

Ejecución desde la raíz: ``python -m experimentos.competencia`` (unos 30 segundos).
Los CSV y las figuras se guardan en resultados/variantes/v3/.

Tiempo. heuristica_competencia = voraz_competencia + N repartos concentrados evaluados desde
cero, así que T(N, d, B) = O(B·N·(1 + d) + N·(N + |E|)). El voraz puede parar antes de B
unidades si ninguna aporta, por eso se cuentan las unidades que realmente hizo (u) y se usan
    G₁ = (u + 1)·(N + 2|E|)   ganancias del voraz (cada unidad recorre todos los nodos y sus vecinos)
    G₂ = N·(N + 2|E|)         evaluaciones de los N repartos concentrados
Como en V2 y V3, el O(·) esconde dos constantes: t ≈ c₁·G₁ + c₂·G₂, por mínimos cuadrados
relativos (cada punto pesa 1/t, así se minimiza el error porcentual). Los tamaños se eligen para
que cada medición dure más de unos 100 ms: en un portátil con batería las mediciones cortas
cambian de 2 a 4 veces según el estado de energía del procesador.

Calidad. En instancias pequeñas, voraz y heurística contra el óptimo por enumeración.

Las instancias salen de un generador propio con su propia semilla (no se toca
ada/generadores.py, para no cambiar el orden de los números aleatorios de los demás).
"""
import os
import random
import statistics

import matplotlib.pyplot as plt
import numpy as np

from ada.variantes.vecinos_tabla import exacto_competencia, heuristica_competencia, voraz_competencia
from experimentos.comun import carpeta_salida, grafica_medido_vs_teoria, guardar_csv, medir_mediana

SALIDA = carpeta_salida("variantes/v3")


def instancia_competencia(N, grado, B, semilla, tope=3):
    """
    N nodos con tablas cóncavas de tope + 1 valores, un grafo al azar de grado promedio ≈ grado
    y γ = 1. Devuelve (tablas, vecinos, r, B, aristas). O(N·grado).
    """
    azar = random.Random(semilla)
    tablas = []
    for _ in range(N):
        difs = sorted((azar.randint(1, 12) for _ in range(tope)), reverse=True)
        tablas.append([0] + [sum(difs[:t]) for t in range(1, tope + 1)])
    vecinos, aristas = [set() for _ in range(N)], 0
    while N > 1 and aristas < N * grado // 2:
        i, j = azar.randrange(N), azar.randrange(N)
        if i != j and j not in vecinos[i]:
            vecinos[i].add(j); vecinos[j].add(i); aristas += 1
    return tablas, [sorted(v) for v in vecinos], [tope] * N, B, aristas


def _medir(pares, grado=4):
    """pares = [(N, B)]. Mide la heurística y cuenta G₁ y G₂ (ver el docstring del módulo)."""
    filas = []
    for N, B in pares:
        tablas, vecinos, r, B, E = instancia_competencia(N, grado, B, semilla=300 + N)
        _, U, origen = heuristica_competencia(tablas, vecinos, 1, r, B)      # y calienta
        traza = []
        voraz_competencia(tablas, vecinos, 1, r, B, traza=traza)
        unidades = len(traza)                  # unidades que hizo el voraz antes de parar
        t = medir_mediana(lambda: heuristica_competencia(tablas, vecinos, 1, r, B), reps=5)
        filas.append({"N": N, "grado_promedio": 2 * E / N, "B": B, "aristas": E, "unidades_voraz": unidades,
                      "G1": (unidades + 1) * (N + 2 * E), "G2": N * (N + 2 * E), "tiempo_s": t,
                      "U": U, "gana": "voraz" if origen == "voraz" else "concentrado"})
        print(f"  N={N:>4} |E|={E:>4} B={B:>4} unidades={unidades:>4} t={t * 1e3:8.2f} ms  gana: {filas[-1]['gana']}")
    return filas


def tiempo():
    """Dos barridos (N con B fijo y B con N fijo) para separar las dos constantes; se ajustan juntos."""
    print("  variando N con B = 100:")
    por_n = _medir([(N, 100) for N in (100, 150, 200, 300, 400)])
    print("  variando B con N = 200:")
    por_b = _medir([(200, B) for B in (40, 80, 120, 160, 200)])
    todas = por_n + por_b
    A = np.array([[f["G1"], f["G2"]] for f in todas], dtype=float)
    ts = np.array([f["tiempo_s"] for f in todas])
    (c1, c2), *_ = np.linalg.lstsq(A / ts[:, None], np.ones_like(ts), rcond=None)     # ajuste relativo
    r2 = 1 - float(np.sum((ts - A @ np.array([c1, c2])) ** 2) / np.sum((ts - ts.mean()) ** 2))
    print(f"\nAjuste relativo t = c1*G1 + c2*G2:  c1 = {c1:.2e} s,  c2 = {c2:.2e} s,  R² = {r2:.4f}")
    for nombre, filas, eje, titulo in (("variaN", por_n, "N", "variando N (d ≈ 4, B = 100)"),
                                       ("variaB", por_b, "B", "variando B (N = 200, d ≈ 4)")):
        for f in filas:
            f["prediccion_s"] = c1 * f["G1"] + c2 * f["G2"]
            f["medido_sobre_predicho"] = f["tiempo_s"] / f["prediccion_s"]
            f["c1"], f["c2"], f["R2"] = c1, c2, r2
        guardar_csv(os.path.join(SALIDA, f"competencia_{nombre}.csv"), filas)
        grafica_medido_vs_teoria(
            xs=[f[eje] for f in filas], medido_ms=[f["tiempo_s"] * 1e3 for f in filas],
            teoria_ms=[f["prediccion_s"] * 1e3 for f in filas], eje="N (nodos)" if eje == "N" else "B (unidades)",
            titulo=f"Heurística de competencia: {titulo}", etiqueta_teoria=r"$c_1 G_1 + c_2 G_2$",
            ruta=os.path.join(SALIDA, f"competencia_{nombre}.png"), log2_x=True)
    return por_n, por_b


def calidad(instancias=500):
    """Voraz y heurística contra el óptimo por enumeración, con N de 2 a 6 y B de 1 a 6."""
    filas, peor = [], None
    for gamma in (0.5, 1.0, 2.0):
        rv, rh = [], []
        for s in range(instancias):
            azar = random.Random(4000 + s)
            N = azar.randint(2, 6)
            tablas, vecinos, r, B, _ = instancia_competencia(N, azar.uniform(1, N - 1), azar.randint(1, 6),
                                                             semilla=4000 + s)
            opt = exacto_competencia(tablas, vecinos, gamma, r, B)[1]
            v = voraz_competencia(tablas, vecinos, gamma, r, B)[1] / opt
            h = heuristica_competencia(tablas, vecinos, gamma, r, B)[1] / opt
            rv.append(v); rh.append(h)
            if peor is None or h < peor[0]:
                peor = (h, gamma, tablas, vecinos, B)
        fila = {"gamma": gamma, "instancias": instancias,
                "voraz_media": statistics.mean(rv), "voraz_peor": min(rv),
                "voraz_optimas": sum(1 for x in rv if x > 1 - 1e-9),
                "heuristica_media": statistics.mean(rh), "heuristica_peor": min(rh),
                "heuristica_optimas": sum(1 for x in rh if x > 1 - 1e-9)}
        filas.append(fila)
        print(f"  γ={gamma:3}  voraz: media {fila['voraz_media']:.4f} peor {fila['voraz_peor']:.4f} "
              f"óptimas {fila['voraz_optimas']}/{instancias} | heurística: media {fila['heuristica_media']:.4f} "
              f"peor {fila['heuristica_peor']:.4f} óptimas {fila['heuristica_optimas']}/{instancias}")
    guardar_csv(os.path.join(SALIDA, "competencia_calidad.csv"), filas)
    print(f"  peor caso de la heurística: razón {peor[0]:.4f}, γ = {peor[1]}, B = {peor[4]}, "
          f"tablas = {peor[2]}, vecinos = {peor[3]}")
    fig, ax = plt.subplots(figsize=(7, 4))
    xs = np.arange(len(filas))
    for d, nombre, color in ((-0.2, "voraz", "#94a3b8"), (0.2, "heuristica", "#2563eb")):
        ax.bar(xs + d, [f[f"{nombre}_media"] for f in filas], 0.38, color=color,
               label=f"{'voraz' if nombre == 'voraz' else 'heurística'} (media)")
        ax.plot(xs + d, [f[f"{nombre}_peor"] for f in filas], "v", color="#0f172a", ms=7)
    ax.plot([], [], "v", color="#0f172a", label="peor instancia")
    ax.set_xticks(xs, [f"γ = {f['gamma']:g}" for f in filas]); ax.set_ylim(0, 1.05)
    ax.set_ylabel("U / óptimo"); ax.set_title(f"Competencia: {instancias} instancias pequeñas por γ")
    ax.grid(alpha=.3, axis="y"); ax.legend(loc="lower right")
    fig.tight_layout()
    fig.savefig(os.path.join(SALIDA, "competencia_calidad.png"), dpi=130)
    plt.close(fig)
    return filas


if __name__ == "__main__":
    print("V3 competencia: tiempo de la heurística al variar N")
    tiempo()
    print("\nV3 competencia: calidad contra el óptimo por enumeración")
    calidad()
    print(f"\nCSV y figuras en {SALIDA}")
