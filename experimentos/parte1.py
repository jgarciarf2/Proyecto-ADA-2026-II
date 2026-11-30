"""
Experimentos de la Parte 1 (la correctitud voraz == DP está en tests/test_parte1.py).

1) Tiempos: se varía N con B fijo y B con N fijo, se mide el tiempo real
   (mediana de varias repeticiones) y se compara contra T(N,B) = c1·N + c2·B log2 N.
   En cada punto también se cuentan las comparaciones, y cache.png muestra el tiempo
   por comparación contra la memoria de la instancia: explica la desviación al variar N.
2) Conteo de comparaciones del montículo contra las cotas teóricas 2N y 2·B·log2 N.

Uso:  python -m experimentos.parte1
"""
import math
import os
import tracemalloc

import matplotlib.pyplot as plt
import numpy as np

from ada.generadores import instancia_reparto
from ada.parte1 import ContadorComparaciones, voraz_heap
from experimentos.comun import carpeta_salida, grafica_medido_vs_teoria, guardar_csv, medir_mediana

SALIDA = carpeta_salida("parte1")
# Cachés de la máquina donde se midió (Intel Core i5-12450H). Solo se usan para
# marcar la figura cache.png; en otra máquina hay que cambiarlas.
L2_MB, L3_MB = 1.25, 12


def teoria(N, B):
    return N + B * math.log2(max(N, 2))


def bytes_por_nodo(N=50_000):
    """
    Memoria que ocupa cada nodo durante el voraz: su utilidad, su par en el montículo
    y su casilla de x. Se mide con tracemalloc (unos 220 bytes en CPython).
    """
    tracemalloc.start()
    inst = instancia_reparto(N, 1, semilla=0)
    heap = [(-u.marginal(0), i) for i, u in enumerate(inst.utilidades)]
    x = [0] * N
    usados = tracemalloc.get_traced_memory()[0]
    tracemalloc.stop()
    del heap, x
    return usados / N


def barrido(nombre, pares, bpn):
    """
    Además del tiempo cuenta las comparaciones del montículo en una ejecución aparte
    (el contador agrega costo, así que no se cronometra). El tiempo por comparación
    separa las dos causas posibles de una desviación: más operaciones o
    operaciones más caras.
    """
    filas = []
    for N, B in pares:
        inst = instancia_reparto(N, B, semilla=N * 1000 + B)
        t = medir_mediana(lambda: voraz_heap(inst.utilidades, inst.B))
        c = ContadorComparaciones()
        voraz_heap(inst.utilidades, inst.B, contador=c)
        filas.append({"N": N, "B": B, "tiempo_s": t, "teoria": teoria(N, B),
                      "ratio": t / teoria(N, B), "comparaciones": c.total,
                      "ns_por_comparacion": t / c.total * 1e9, "memoria_MB": N * bpn / 2**20})
        print(f"  N={N:>7}  B={B:>8}  t={t*1e3:9.2f} ms  t/(N+B log N)={filas[-1]['ratio']:.3e}"
              f"  {filas[-1]['ns_por_comparacion']:6.1f} ns/comparación  {filas[-1]['memoria_MB']:7.1f} MB")
    guardar_csv(os.path.join(SALIDA, f"{nombre}.csv"), filas)
    return filas


def graficar_cache(filas):
    """
    Tiempo por comparación contra la memoria que ocupa la instancia. Si la desviación
    al variar N viniera de hacer más operaciones, esta curva sería plana.
    """
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot([r["memoria_MB"] for r in filas], [r["ns_por_comparacion"] for r in filas], "o-",
            label="tiempo medido / comparaciones contadas")
    for mb, nombre in ((L2_MB, "L2 de un núcleo"), (L3_MB, "L3")):
        ax.axvline(mb, color="gray", ls="--", lw=.8)
        ax.text(mb * 1.08, 0.04, f"{nombre}\n{mb:g} MB", fontsize=8, color="gray",
                transform=ax.get_xaxis_transform())
    for r in filas:
        ax.annotate(f"N={r['N']:,}".replace(",", " "), (r["memoria_MB"], r["ns_por_comparacion"]),
                    textcoords="offset points", xytext=(-10, 8), fontsize=7.5)
    ax.set_xscale("log", base=2); ax.set_ylim(0, max(r["ns_por_comparacion"] for r in filas) * 1.18)
    ax.set_xlabel("memoria de la instancia (MB, escala log)"); ax.set_ylabel("ns por comparación")
    ax.set_title("Parte 1: costo de cada comparación al crecer N (B = 200 000)")
    ax.legend(loc="upper left"); ax.grid(alpha=.3)
    fig.tight_layout(); fig.savefig(os.path.join(SALIDA, "cache.png"), dpi=130); plt.close(fig)


def ajustar_constantes(filas):
    """
    O(N + B log N) esconde DOS constantes distintas: t ≈ c1*N + c2*B*log2(N).
    c1 = costo por nodo al construir el heap; c2 = costo por paso del heap.
    Se estiman por mínimos cuadrados (sin intercepto) con todas las mediciones.
    """
    A = np.array([[r["N"], r["B"] * math.log2(r["N"])] for r in filas])
    t = np.array([r["tiempo_s"] for r in filas])
    (c1, c2), *_ = np.linalg.lstsq(A, t, rcond=None)
    pred = A @ np.array([c1, c2])
    r2 = 1 - ((t - pred) ** 2).sum() / ((t - t.mean()) ** 2).sum()
    return c1, c2, r2


def graficar(filas, eje, titulo, archivo, c1, c2):
    grafica_medido_vs_teoria(
        xs=[r[eje] for r in filas],
        medido_ms=[r["tiempo_s"] * 1e3 for r in filas],
        teoria_ms=[(c1 * r["N"] + c2 * r["B"] * math.log2(r["N"])) * 1e3 for r in filas],
        eje=eje, titulo=titulo, etiqueta_teoria=r"$c_1 N + c_2 B\log_2 N$ (ajuste)",
        ruta=os.path.join(SALIDA, archivo), log2_x=(eje == "N"))


def conteo_operaciones():
    """
    Cuenta comparaciones reales del heap y las compara con las cotas teóricas:
      heapify:  <= 2N comparaciones
      cada paso (heapreplace): <= 2*log2(N) comparaciones  -> total <= 2 B log2 N
    """
    filas = []
    for N in (2**k for k in range(6, 19, 2)):         # 64 ... 262 144
        B = 20 * N
        inst = instancia_reparto(N, B, semilla=N)
        c = ContadorComparaciones()
        voraz_heap(inst.utilidades, inst.B, contador=c)
        ch, cp = c.heapify, c.pasos
        filas.append({"N": N, "B": B, "cmp_heapify": ch, "cmp_pasos": cp,
                      "heapify/N": ch / N, "pasos/(B log2 N)": cp / (B * math.log2(N))})
        print(f"  N={N:>7}  B={B:>8}  heapify: {ch/N:.2f}·N   pasos: {cp/(B*math.log2(N)):.2f}·B·log2N")
    guardar_csv(os.path.join(SALIDA, "conteo.csv"), filas)
    fig, ax = plt.subplots(figsize=(6.5, 4))
    ax.plot([r["N"] for r in filas], [r["heapify/N"] for r in filas], "o-", label="comparaciones heapify / N")
    ax.plot([r["N"] for r in filas], [r["pasos/(B log2 N)"] for r in filas], "s-", label=r"comparaciones pasos / $(B\log_2 N)$")
    ax.axhline(2, color="gray", ls="--", lw=.8, label="cota teórica = 2")
    ax.set_xscale("log", base=2); ax.set_ylim(0, 2.5); ax.set_xlabel("N (B = 20N)")
    ax.set_title("Conteo de operaciones vs. cota teórica"); ax.legend(); ax.grid(alpha=.3)
    fig.tight_layout(); fig.savefig(os.path.join(SALIDA, "conteo.png"), dpi=130); plt.close(fig)


if __name__ == "__main__":
    bpn = bytes_por_nodo()
    print(f"Memoria por nodo: {bpn:.0f} bytes")
    print("Barrido 1: B fijo = 200 000, N creciente")
    f1 = barrido("variaN", [(N, 200_000) for N in (1_000, 4_000, 16_000, 64_000, 256_000, 1_024_000)], bpn)
    graficar_cache(f1)

    print("\nBarrido 2: N fijo = 10 000, B creciente")
    f2 = barrido("variaB", [(10_000, B) for B in (50_000, 100_000, 200_000, 400_000, 800_000, 1_600_000)], bpn)

    c1, c2, r2 = ajustar_constantes(f1 + f2)
    print(f"\nAjuste t = c1*N + c2*B*log2(N):  c1 = {c1:.2e} s/nodo,  c2 = {c2:.2e} s/paso,  R² = {r2:.4f}")
    graficar(f1, "N", "Variando N (B = 200 000)", "variaN.png", c1, c2)
    graficar(f2, "B", "Variando B (N = 10 000)", "variaB.png", c1, c2)

    print("\nConteo de comparaciones del montículo (independiente de la máquina)")
    conteo_operaciones()
    print(f"\nGráficas y CSV en {SALIDA}")
