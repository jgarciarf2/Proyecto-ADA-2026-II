"""
Tabla resumen de la variante V1 por caso: solución base (voraz por ganancia), algoritmo A y
algoritmo B sobre los mismos casos, con su régimen y su cota (docs/03_variantes.md, V1.11).

Lee la evidencia ya guardada en resultados/casos/<caso>/, <caso>__A/ y <caso>__B/, así que
antes hay que ejecutar los casos:
    python -m experimentos.casos casos/profesora casos/propios
    python -m experimentos.casos casos/profesora casos/propios --seleccion A
    python -m experimentos.casos casos/profesora casos/propios --seleccion B

Uso:  python -m experimentos.tabla_v1     -> resultados/variantes/v1_casos.csv y la tabla en Markdown
"""
import glob
import json
import os

from ada.casos_red import CAMPOS
from ada.variantes.costos import k_max
from experimentos.comun import RAIZ, carpeta_salida, guardar_csv

CASOS = os.path.join(RAIZ, "resultados", "casos")
ALGORITMOS = [("", "voraz por ganancia"), ("__A", "algoritmo A"), ("__B", "algoritmo B")]


def _leer(nombre):
    ruta = os.path.join(CASOS, nombre, "resultado.json")
    if not os.path.exists(ruta):
        return None
    with open(ruta, encoding="utf-8") as fh:
        return json.load(fh)


def _regimenes(contenido):
    """Régimen de cada ronda con los candidatos de esa ronda (dependen de lo que gastó el algoritmo antes)."""
    entrada, res = contenido["entrada"], contenido["resultado"]
    costo = {n[CAMPOS["id"]]: n[CAMPOS["costo"]] for n in entrada[CAMPOS["nodos"]]}
    regimenes = []
    for r in res["rondas"]:
        kmax = k_max([costo[c] for c in r["candidatos"]], res["P"])
        regimenes.append("solo presupuesto" if res["k"] >= kmax else "mixto")
    return regimenes


def _unico(valores):
    distintos = list(dict.fromkeys(valores))
    return distintos[0] if len(distintos) == 1 else " / ".join(distintos)


def fila(caso, algoritmo, res, regimenes):
    """
    Una fila por caso y algoritmo; f(S) y el óptimo se suman sobre las rondas, como en resumen.csv.
    El óptimo de cada ronda usa los candidatos que dejó ESE algoritmo (dependen de su gasto en las
    rondas anteriores), así que optimo_rondas no se compara entre algoritmos: se compara la razón.
    """
    rondas = res["rondas"]
    f = sum(r["utilidad_conjunta"] for r in rondas)
    optimos = [r["optimo"]["valor"] for r in rondas if r["optimo"]]
    opt = sum(optimos) if len(optimos) == len(rondas) else None
    razones = [r["utilidad_conjunta"] / r["optimo"]["valor"] for r in rondas if r["optimo"] and r["optimo"]["valor"] > 0]
    if "garantia_v1" in rondas[0]:
        cota = _unico(r["garantia_v1"]["cota_texto"] for r in rondas)
    else:                                       # tabla V1.9: el voraz por ganancia solo tiene cota si el cupo restringe
        cota = _unico("1/k" if g == "mixto" else "ninguna constante" for g in regimenes)
    return {"caso": caso, "algoritmo": algoritmo, "rondas": len(rondas), "N": res["N"], "k": res["k"], "P": res["P"],
            "regimen": _unico(regimenes), "cota": cota,
            "f(S)": round(f, 4), "optimo_rondas": round(opt, 4) if opt is not None else "",
            "razon": round(f / opt, 4) if opt else ("1.0" if opt == 0 and f == 0 else ""),
            "peor_razon_ronda": round(min(razones), 4) if razones else "",
            "t_seleccion_ms": round(sum(r["tiempo_s"]["seleccion"] for r in rondas) * 1e3, 3),
            "t_total_ms": round(res["tiempo_s"]["total"] * 1e3, 3),
            "cumple": res["cumple_todo"]}


def tabla():
    filas = []
    for ruta in sorted(glob.glob(os.path.join(CASOS, "*__A", "resultado.json"))):
        caso = os.path.basename(os.path.dirname(ruta))[:-3]
        for sufijo, nombre in ALGORITMOS:
            contenido = _leer(caso + sufijo)
            if contenido is not None:
                filas.append(fila(caso, nombre, contenido["resultado"], _regimenes(contenido)))
    return filas


def markdown(filas):
    cols = ["caso", "algoritmo", "regimen", "cota", "f(S)", "optimo_rondas", "razon", "peor_razon_ronda",
            "t_seleccion_ms", "cumple"]
    lineas = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    lineas += ["| " + " | ".join(str(f[c]) if f[c] != "" else "—" for c in cols) + " |" for f in filas]
    return "\n".join(lineas)


if __name__ == "__main__":
    filas = tabla()
    destino = os.path.join(carpeta_salida("variantes"), "v1_casos.csv")
    guardar_csv(destino, filas)
    print(markdown(filas))
    print(f"\n{len(filas)} filas en {destino}")
