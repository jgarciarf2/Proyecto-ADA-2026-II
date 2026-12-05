"""Experimentos V3 (efecto de vecinos): tiempo al variar N y el grado, y calidad al variar alpha.

Ejecución desde la raíz: ``python -m experimentos.vecinos`` (unos 2 minutos).
Los CSV y las figuras se guardan en resultados/variantes/v3/.

Tiempo. VORAZ-VECINOS cuesta O(k'·d + Σ_t R_t·(d + log k')), con R_t las reevaluaciones de la
unidad t (sección V3.8). Contamos, con el contador opcional del algoritmo, E = evaluaciones de
la ganancia (las k' iniciales, las Σ R_t y las B reinserciones) y G = Σ (1 + grado) sobre esas
evaluaciones, que es lo que cuesta la línea 7 (la ganancia de j recorre sus vecinos). Cada
evaluación lleva además una operación del montículo, O(log k'). Como en la Parte 1, el O(·)
esconde dos constantes distintas: t ≈ c₁·G + c₂·E·log₂ k', ajustadas por mínimos cuadrados
con los dos barridos juntos. El peor caso, R_t = k', se compara aparte con las reevaluaciones
medidas.

Calidad. Contra el óptimo exacto (instancias pequeñas) y contra la cota superior continua
de Frank-Wolfe (instancias grandes, donde enumerar es imposible).
"""
import math
import os
import random
import statistics

import matplotlib.pyplot as plt
import numpy as np

from ada.generadores import instancia_vecinos
from ada.parte1.voraz import voraz_heap
from ada.utilidades import UtilidadConTope, UtilidadLog
from ada.variantes.vecinos import (cota_superior_continua, exacto_vecinos, mejorar_transferencias,
                                   utilidad_vecinos, voraz_vecinos)
from experimentos.comun import carpeta_salida, grafica_medido_vs_teoria, guardar_csv, medir_mediana

SALIDA = carpeta_salida("variantes/v3")
ALPHA_TIEMPO = 0.5
COTA = 1 - 1 / math.e


def _medir(nombre, pares):
    """pares = [(N, grado)]; B = 4N para que cada nodo reciba varias unidades."""
    filas = []
    for N, grado in pares:
        inst = instancia_vecinos(N, grado, 4 * N, ALPHA_TIEMPO, semilla=500 + N + grado)
        _, _, conteo = voraz_vecinos(inst.a, inst.vecinos, inst.alpha, inst.r, inst.B, contar=True)  # y calienta
        t = medir_mediana(lambda: voraz_vecinos(inst.a, inst.vecinos, inst.alpha, inst.r, inst.B), reps=7)
        E, G = conteo["evaluaciones"], conteo["terminos"]
        d = inst.grado_promedio
        reevaluaciones = (E - N - inst.B) / inst.B             # Σ R_t / B, promedio por unidad
        filas.append({"N": N, "grado_promedio": d, "B": inst.B, "alpha": inst.alpha, "tiempo_s": t,
                      "evaluaciones": E, "terminos_ganancia": G, "E_log2N": E * math.log2(N),
                      "reevaluaciones_por_unidad": reevaluaciones, "peor_caso_por_unidad": N})
        print(f"  N={N:>5} d={d:5.1f} B={inst.B:>6} t={t * 1e3:9.2f} ms  E={E:>7}  G={G:>8}  "
              f"R/unidad={reevaluaciones:5.2f} (peor caso {N})")
    return filas


def ajustar_y_graficar(por_n, por_d):
    """Ajusta t = c₁·G + c₂·E·log₂N con todos los puntos, guarda los CSV y dibuja los dos barridos."""
    todas = por_n + por_d
    A = np.array([[f["terminos_ganancia"], f["E_log2N"]] for f in todas], dtype=float)
    t = np.array([f["tiempo_s"] for f in todas])
    (c1, c2), *_ = np.linalg.lstsq(A, t, rcond=None)
    r2 = 1 - float(np.sum((t - A @ np.array([c1, c2])) ** 2) / np.sum((t - t.mean()) ** 2))
    print(f"\nAjuste t = c1*G + c2*E*log2(N):  c1 = {c1:.2e} s/término,  c2 = {c2:.2e} s/nivel,  R² = {r2:.4f}")
    for nombre, filas, eje in (("variaN", por_n, "N"), ("variaD", por_d, "grado_promedio")):
        for f in filas:
            f["prediccion_s"] = c1 * f["terminos_ganancia"] + c2 * f["E_log2N"]
            f["medido_sobre_predicho"] = f["tiempo_s"] / f["prediccion_s"]
            f["c1"], f["c2"], f["R2"] = c1, c2, r2
        guardar_csv(os.path.join(SALIDA, f"{nombre}.csv"), filas)
        grafica_medido_vs_teoria(
            xs=[f[eje] for f in filas], medido_ms=[f["tiempo_s"] * 1e3 for f in filas],
            teoria_ms=[f["prediccion_s"] * 1e3 for f in filas],
            eje="N (participantes)" if eje == "N" else "grado promedio d",
            titulo=("V3: variando N (d = 8, B = 4N)" if eje == "N" else "V3: variando d (N = 800, B = 4N)"),
            etiqueta_teoria=r"$c_1 G + c_2 E \log_2 N$", ruta=os.path.join(SALIDA, f"{nombre}.png"), log2_x=True)
    return c1, c2, r2


def grafica_reevaluaciones(por_n, por_d):
    """Reevaluaciones por unidad medidas contra el peor caso R_t = N del análisis."""
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4))
    for ax, filas, eje, titulo in ((a1, por_n, "N", "Variando N (d = 8)"),
                                   (a2, por_d, "grado_promedio", "Variando d (N = 800)")):
        xs = [f[eje] for f in filas]
        ax.plot(xs, [f["reevaluaciones_por_unidad"] for f in filas], "o-", label="medido: Σ R_t / B")
        ax.plot(xs, [f["peor_caso_por_unidad"] for f in filas], "--", color="gray", label="peor caso: N")
        ax.set_xscale("log", base=2); ax.set_yscale("log")
        ax.set_xlabel("N (participantes)" if eje == "N" else "grado promedio d")
        ax.set_ylabel("reevaluaciones por unidad"); ax.set_title(titulo)
        ax.grid(alpha=.3); ax.legend()
    fig.suptitle("V3: la reevaluación perezosa queda muy lejos del peor caso")
    fig.tight_layout()
    fig.savefig(os.path.join(SALIDA, "reevaluaciones.png"), dpi=130)
    plt.close(fig)


def _ciego(a, r, B):
    """El voraz de la Parte 1 sin ver a los vecinos (como si alpha = 0)."""
    return voraz_heap([UtilidadConTope(UtilidadLog(ai), ri) for ai, ri in zip(a, r)], B)[0]


def calidad(alphas=(0.0, 0.1, 0.25, 0.5, 0.75, 1.0), instancias=300):
    """Brecha contra el óptimo exacto al variar alpha, en instancias pequeñas (k' de 2 a 5)."""
    filas = []
    for alpha in alphas:
        razones = {"ciego": [], "voraz": [], "busqueda_local": []}
        for s in range(instancias):
            rng = random.Random(7000 + s)                   # mismas instancias para todos los alpha
            k = rng.randint(2, 5)
            inst = instancia_vecinos(k, rng.uniform(1, k - 1), rng.randint(4, 14), alpha, semilla=7000 + s)
            r = [rng.randint(2, 10) for _ in range(k)]
            v_opt = exacto_vecinos(inst.a, inst.vecinos, alpha, r, inst.B)[1]
            x_g, v_g = voraz_vecinos(inst.a, inst.vecinos, alpha, r, inst.B)
            razones["voraz"].append(v_g / v_opt)
            razones["ciego"].append(utilidad_vecinos(_ciego(inst.a, r, inst.B), inst.a, inst.vecinos, alpha) / v_opt)
            razones["busqueda_local"].append(mejorar_transferencias(x_g, inst.a, inst.vecinos, alpha, r)[1] / v_opt)
        fila = {"alpha": alpha, "instancias": instancias}
        for nombre, rs in razones.items():
            fila[f"{nombre}_media"] = statistics.mean(rs)
            fila[f"{nombre}_peor"] = min(rs)
            fila[f"{nombre}_optimas"] = sum(1 for x in rs if x > 1 - 1e-9)
        filas.append(fila)
        print(f"  alpha={alpha:4} ciego: media {fila['ciego_media']:.4f} peor {fila['ciego_peor']:.4f} | "
              f"voraz: media {fila['voraz_media']:.5f} peor {fila['voraz_peor']:.4f} "
              f"óptimas {fila['voraz_optimas']}/{instancias} | +BL: óptimas {fila['busqueda_local_optimas']}")
    guardar_csv(os.path.join(SALIDA, "calidad_alpha.csv"), filas)
    return filas


def calidad_grande(tamanos=(25, 50, 100, 200, 400), alphas=(0.25, 0.5, 1.0), repeticiones=5):
    """Voraz contra la cota superior continua (Frank-Wolfe) en instancias donde enumerar es imposible."""
    filas = []
    for N in tamanos:
        for alpha in alphas:
            rs = []
            for s in range(repeticiones):
                inst = instancia_vecinos(N, 8, 4 * N, alpha, semilla=900 + N + s, r=10)
                v = voraz_vecinos(inst.a, inst.vecinos, alpha, inst.r, inst.B)[1]
                rs.append(v / cota_superior_continua(inst.a, inst.vecinos, alpha, inst.r, inst.B))
            filas.append({"N": N, "alpha": alpha, "repeticiones": repeticiones,
                          "razon_minima_garantizada": min(rs), "razon_media_garantizada": statistics.mean(rs)})
            print(f"  N={N:>4} alpha={alpha:4}  voraz / cota continua >= {min(rs):.5f} (media {statistics.mean(rs):.5f})")
    guardar_csv(os.path.join(SALIDA, "calidad_grande.csv"), filas)
    return filas


def grafica_calidad(filas, grandes):
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11.5, 4.2))
    alphas = [f["alpha"] for f in filas]
    for nombre, etiqueta, color in (("ciego", "Parte 1 sin vecinos", "#94a3b8"), ("voraz", "voraz V3", "#2563eb"),
                                    ("busqueda_local", "voraz V3 + búsqueda local", "#16a34a")):
        a1.plot(alphas, [f[f"{nombre}_media"] for f in filas], "o-", color=color, label=f"{etiqueta} (media)")
        a1.plot(alphas, [f[f"{nombre}_peor"] for f in filas], "v--", color=color, alpha=.75,
                label=f"{etiqueta} (peor)")
    a1.axhline(COTA, color="#dc2626", lw=1, ls=":", label="cota 1 − 1/e")
    a1.set_ylim(0.6, 1.01); a1.set_xlabel("α"); a1.set_ylabel("U / óptimo exacto")
    a1.set_title(f"Instancias pequeñas ({filas[0]['instancias']} por α)"); a1.grid(alpha=.3)
    a1.legend(fontsize=7.5, loc="lower left")
    for alpha in sorted({g["alpha"] for g in grandes}):
        sub = [g for g in grandes if g["alpha"] == alpha]
        a2.plot([g["N"] for g in sub], [g["razon_minima_garantizada"] for g in sub], "o-", label=f"α = {alpha}")
    a2.axhline(1, color="gray", lw=.8)
    a2.set_xscale("log", base=2); a2.set_xlabel("N (participantes)")
    a2.set_ylabel("U / cota continua (peor de 5)"); a2.set_title("Instancias grandes: cota de Frank-Wolfe")
    a2.grid(alpha=.3); a2.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(SALIDA, "calidad.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    print("V3: tiempo al variar N, d = 8")
    por_n = _medir("variaN", [(N, 8) for N in (100, 200, 400, 800, 1600, 3200)])
    print("\nV3: tiempo al variar el grado promedio, N = 800")
    por_d = _medir("variaD", [(800, d) for d in (2, 4, 8, 16, 32, 64)])
    ajustar_y_graficar(por_n, por_d)
    grafica_reevaluaciones(por_n, por_d)
    print("\nV3: calidad contra el óptimo exacto al variar alpha")
    filas = calidad()
    print("\nV3: calidad contra la cota continua en instancias grandes")
    grandes = calidad_grande()
    grafica_calidad(filas, grandes)
    print(f"\nCSV y figuras en {SALIDA}")
