"""
Experimentos de las políticas de gasto de V2 (uniforme y concentrado al inicio):
  1. utilidad total contra la probabilidad de falla q, con las mismas semillas para las dos políticas;
  2. tiempo al variar N y T (6 tamaños cada uno) contra T(n) = c·T(N·k·τ + N + B log₂(k+1)), con τ = N.

Ejecución desde la raíz: ``python -m experimentos.politicas`` (~1 min).
Salida en resultados/variantes/v2/politicas_*.csv y .png.
"""
import math
import os
import statistics

import matplotlib.pyplot as plt

from ada.casos_red import caso_red_sintetico, leer_caso_red
from ada.variantes.rondas import POLITICAS, resolver_caso_red_v2
from experimentos.comun import carpeta_salida, grafica_medido_vs_teoria, guardar_csv, medir_mediana

SALIDA = carpeta_salida("variantes/v2")
COLORES = {"uniforme": "#2563eb", "concentrado": "#ea580c"}


def _caso(N, T, B, R, semilla):
    return leer_caso_red(caso_red_sintetico(f"pol_N{N}_T{T}", N, T, min(6, N), B, 30, R=R,
                                            densidad=0.35, semilla=semilla))


def calidad(qs=(0.0, 0.2, 0.4, 0.6, 0.8, 0.9), repeticiones=40, B=60, R=12):
    """
    Utilidad total (reparto y conjunta) y presupuesto sin gastar, media sobre `repeticiones` semillas
    pareadas. R = presupuesto total de cada nodo: es chico para que los topes limiten el gasto.
    """
    caso = _caso(15, 5, B, R, 2026)
    filas = []
    for q in qs:
        for politica in POLITICAS:
            res = [resolver_caso_red_v2(caso, q, semilla_fallas=s, con_optimo=False, politica=politica)
                   for s in range(repeticiones)]
            u = [r["utilidad_reparto_total"] for r in res]
            f = [r["utilidad_conjunta_total"] for r in res]
            libre = [B - sum(x["presupuesto"]["gastado"] for x in r["rondas"]) for r in res]
            filas.append({"q": q, "politica": politica, "repeticiones": repeticiones,
                          "U_media": statistics.mean(u), "U_desviacion": statistics.pstdev(u),
                          "f_media": statistics.mean(f), "sin_gastar_media": statistics.mean(libre)})
            print(f"  q={q:.1f} {politica:<11} U={filas[-1]['U_media']:8.3f} f={filas[-1]['f_media']:8.3f} "
                  f"sin gastar={filas[-1]['sin_gastar_media']:5.2f}")
    guardar_csv(os.path.join(SALIDA, "politicas_calidad.csv"), filas)
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    for politica in POLITICAS:
        sub = [f for f in filas if f["politica"] == politica]
        ax.errorbar([f["q"] for f in sub], [f["U_media"] for f in sub], yerr=[f["U_desviacion"] for f in sub],
                    marker="o", capsize=3, label=politica, color=COLORES[politica])
    ax.set_xlabel("Probabilidad de falla q")
    ax.set_ylabel("Utilidad del reparto total U (media ± desviación)")
    ax.set_title(f"V2: uniforme vs concentrado (N=15, T=5, B={B}, {repeticiones} semillas)")
    ax.grid(alpha=.3); ax.legend()
    fig.tight_layout(); fig.savefig(os.path.join(SALIDA, "politicas_calidad.png"), dpi=150); plt.close(fig)
    return filas


def _unidad(N, T, k, B):
    """T(N·k·τ + N + B log₂(k+1)) con τ = N: lo que predice la deducción del docstring de rondas.py."""
    return T * (N * k * N + N) + B * math.log2(k + 1)


def tiempo(nombre, pares, B=60):
    filas = []
    for N, T in pares:
        caso = _caso(N, T, B, 100, 700 + N + T)
        k = min(caso.k, N)
        t = medir_mediana(lambda: resolver_caso_red_v2(caso, 0.2, semilla_fallas=19, con_optimo=False,
                                                       politica="concentrado"), reps=5)
        unidad = _unidad(N, T, k, B)
        filas.append({"N": N, "T": T, "k": k, "B": B, "tiempo_s": t, "unidades_teoricas": unidad,
                      "t_sobre_teoria": t / unidad})
        print(f"  N={N:>4} T={T:>3} t={t*1e3:8.2f} ms t/teoría={t/unidad:.3e}")
    guardar_csv(os.path.join(SALIDA, f"politicas_{nombre}.csv"), filas)
    c = statistics.median(f["t_sobre_teoria"] for f in filas)
    eje = "N" if nombre == "variaN" else "T"
    grafica_medido_vs_teoria(
        xs=[f[eje] for f in filas], medido_ms=[f["tiempo_s"] * 1e3 for f in filas],
        teoria_ms=[c * f["unidades_teoricas"] * 1e3 for f in filas], eje=eje,
        titulo=f"V2 con política: variando {eje} ({'T = 4' if eje == 'N' else 'N = 60'})",
        etiqueta_teoria=r"$c\,[T(N^2k+N)+B\log_2(k+1)]$",
        ruta=os.path.join(SALIDA, f"politicas_{nombre}.png"))
    return filas


if __name__ == "__main__":
    print("Utilidad al variar q")
    calidad()
    print("\nTiempo al variar N (T = 4)")
    tiempo("variaN", [(N, 4) for N in (20, 30, 40, 50, 60, 80)])
    print("\nTiempo al variar T (N = 60)")
    tiempo("variaT", [(60, T) for T in (1, 2, 4, 8, 12, 16)])
    print(f"\nCSV y figuras en {SALIDA}")
