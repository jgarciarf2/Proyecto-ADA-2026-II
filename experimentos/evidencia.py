"""
Escritura de la evidencia de un caso: resultado.json, las trazas en CSV, la verificación,
la disponibilidad de V2, la comparación del reparto de V3 y el resumen de todos los casos. Costo lineal en el tamaño del resultado.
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
    v3 = res.get("variante") == "V3"            # el modelo con α (§V3.2) y el caso V3 de la profesora (con γ)
    # columnas fijas: si una ronda no tiene participantes, el CSV queda con encabezado y sin filas.
    # En V3 la traza agrega reevaluaciones y efecto_vecinos (cuánto sube y en cada vecino) y el
    # reparto agrega entrada_efectiva yᵢ.
    guardar_csv(os.path.join(salida, "traza_seleccion.csv"), con_ronda("traza_seleccion"),
                ["ronda", "paso", "nodo", "ganancia_marginal", "utilidad_acumulada", "candidatos_evaluados",
                 "costo_acumulado"])
    guardar_csv(os.path.join(salida, "traza_reparto.csv"), con_ronda("traza_reparto"),
                ["ronda", "unidad", "nodo", "ganancia_marginal", "unidades_acumuladas",
                 "utilidad_acumulada"] + (["reevaluaciones", "efecto_vecinos"] if v3 else []))
    guardar_csv(os.path.join(salida, "reparto.csv"), con_ronda("reparto"),
                ["ronda", "nodo", "unidades", "utilidad"] + (["entrada_efectiva"] if v3 else [])
                + ["ultima_ganancia", "restante_antes"])
    if res.get("formato") == "red":
        guardar_csv(os.path.join(salida, "verificacion.csv"),
                    [*[v for r in rondas for v in r["verificaciones"]], *res["verificacion_global"]])
        if res.get("variante") == "V2":
            _guardar_disponibilidad(res, rondas, salida)
            if res.get("politica"):
                _guardar_presupuesto(rondas, salida)
        if v3:
            _guardar_reparto_v3(res, rondas, salida)


def _guardar_reparto_v3(res, rondas, salida):
    """
    V3: por ronda, el voraz contra el óptimo (si se calculó), la cota del Teorema V3.1 y el
    reparto de la Parte 1 que no ve a los vecinos, evaluado con el efecto. O(T).
    En el caso V3 de la profesora (modelo con γ, §V3.15) no hay α ni cota: esas columnas quedan vacías.
    """
    filas = []
    for r in rondas:
        opt, sin, g = r.get("optimo_reparto"), r["reparto_sin_vecinos"], r.get("garantia_v3")
        voraz = r["utilidad_reparto"]
        filas.append({"ronda": r["ronda"], "alpha": res.get("alpha", ""), "unidades_posibles": g["m"] if g else "",
                      "U_voraz": voraz, "U_optimo": opt["valor"] if opt else "",
                      "voraz_sobre_optimo": (voraz / opt["valor"] if opt["valor"] > 0 else 1.0) if opt else "",
                      "cota_teorema": g["cota"] if g else "", "U_sin_ver_vecinos": sin["valor"],
                      "ganancia_por_ver_vecinos": voraz - sin["valor"],
                      "reparto_voraz": " ".join(f"{p['nodo']}={p['unidades']}" for p in r["reparto"]),
                      "reparto_optimo": " ".join(f"{n}={x}" for n, x in opt["reparto"].items()) if opt else "",
                      "reparto_sin_ver_vecinos": " ".join(f"{n}={x}" for n, x in sin["reparto"].items()),
                      "t_reparto_ms": r["tiempo_s"]["reparto"] * 1e3,
                      **({"U_voraz_solo": r["voraz_reparto"]["valor"], "gana_heuristica": r["heuristica"]["gana"]}
                         if "voraz_reparto" in r else {})})        # solo con --heuristica-v3
    guardar_csv(os.path.join(salida, "reparto_v3.csv"), filas)


def _guardar_presupuesto(rondas, salida):
    """V2 con política: lo asignado, gastado y arrastrado de cada ronda. O(T)."""
    guardar_csv(os.path.join(salida, "presupuesto_rondas.csv"),
                [{"ronda": r["ronda"], **r["presupuesto"]} for r in rondas],
                ["ronda", "base", "arrastre_recibido", "asignado", "gastado", "arrastrado"])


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
            "probabilidad_falla": res.get("probabilidad_falla", ""), "alpha": res.get("alpha", ""),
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
