"""
Escritura de la evidencia de un caso: resultado.json, las trazas en CSV, la verificación,
la disponibilidad de V2 y el resumen de todos los casos. Costo lineal en el tamaño del resultado.
"""
import glob
import json
import os

from experimentos.comun import guardar_csv


def guardar_evidencia(datos, res, salida):
    """Escribe resultado.json (con el caso de entrada incluido) y las trazas en CSV."""
    os.makedirs(salida, exist_ok=True)
    escribir_json(os.path.join(salida, "resultado.json"), {"entrada": datos, "resultado": res})
    rondas = res["rondas"] if res.get("formato") == "red" else [res]
    con_ronda = lambda clave: [{"ronda": r.get("ronda", 1), **fila} for r in rondas for fila in r[clave]]
    # columnas fijas: si una ronda no tiene participantes, el CSV queda con encabezado y sin filas
    guardar_csv(os.path.join(salida, "traza_seleccion.csv"), con_ronda("traza_seleccion"),
                ["ronda", "paso", "nodo", "ganancia_marginal", "utilidad_acumulada", "candidatos_evaluados",
                 "costo_acumulado"])
    guardar_csv(os.path.join(salida, "traza_reparto.csv"), con_ronda("traza_reparto"),
                ["ronda", "unidad", "nodo", "ganancia_marginal", "unidades_acumuladas",
                 "utilidad_acumulada"])
    guardar_csv(os.path.join(salida, "reparto.csv"), con_ronda("reparto"),
                ["ronda", "nodo", "unidades", "utilidad", "ultima_ganancia", "restante_antes"])
    if res.get("formato") == "red":
        guardar_csv(os.path.join(salida, "verificacion.csv"),
                    [*[v for r in rondas for v in r["verificaciones"]], *res["verificacion_global"]])
        if res.get("variante") == "V2":
            _guardar_disponibilidad(res, rondas, salida)


def _guardar_disponibilidad(res, rondas, salida):
    """V2: estado de cada nodo en cada ronda. O(T·N)."""
    nodos = [p["nodo"] for p in res["presupuesto_usado"]]
    filas = []
    for r in rondas:
        disponibles, caidos = set(r["disponibles"]), set(r["caidos"])
        candidatos, elegidos = set(r["candidatos"]), set(r["seleccion"])
        for nodo in nodos:
            filas.append({"ronda": r["ronda"], "nodo": nodo,
                          "disponible": nodo in disponibles, "fallo": nodo in caidos,
                          "candidato_con_saldo": nodo in candidatos, "elegido": nodo in elegidos})
    guardar_csv(os.path.join(salida, "disponibilidad.csv"), filas,
                ["ronda", "nodo", "disponible", "fallo", "candidato_con_saldo", "elegido"])


def fila_resumen(res):
    """Una fila por caso, con las mismas columnas para los dos formatos (en red se suman las rondas)."""
    rondas = res["rondas"] if res.get("formato") == "red" else [res]
    optimos = [r["optimo"]["valor"] for r in rondas if r["optimo"]]
    suma = lambda clave: sum(r["tiempo_s"][clave] for r in rondas) * 1e3
    return {"caso": res["caso"], "variante": res.get("variante", "base"),
            "probabilidad_falla": res.get("probabilidad_falla", ""),
            "rondas": len(rondas), "N": res["N"], "k": res["k"], "B": res["B"],
            "f(S)": round(sum(r["utilidad_conjunta"] for r in rondas), 4),
            "optimo_f": round(sum(optimos), 4) if len(optimos) == len(rondas) else "",
            "U(x)": round(sum(r["utilidad_reparto"] for r in rondas), 4),
            "t_seleccion_ms": round(suma("seleccion"), 4), "t_reparto_ms": round(suma("reparto"), 4),
            "t_total_ms": round(suma("total"), 4), "cumple_restricciones": res["cumple_todo"]}


def escribir_json(ruta, obj):
    """Con sangría si es pequeño (se lee a mano); compacto si es grande."""
    texto = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    if len(texto) < 50_000:
        texto = json.dumps(obj, ensure_ascii=False, indent=1)
    with open(ruta, "w", encoding="utf-8") as fh:
        fh.write(texto)


def actualizar_resumen(base):
    """Rehace resumen.csv con todos los casos guardados en base/, no solo los de esta ejecución."""
    filas = []
    for ruta in sorted(glob.glob(os.path.join(base, "*", "resultado.json"))):
        with open(ruta, encoding="utf-8") as fh:
            filas.append(fila_resumen(json.load(fh)["resultado"]))
    if filas:
        guardar_csv(os.path.join(base, "resumen.csv"), filas)
    return len(filas)
