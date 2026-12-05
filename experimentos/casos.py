"""
Ejecuta casos de prueba con la solución base y guarda la evidencia de cada uno:
resultado, tiempo, traza de la selección, traza del reparto y verificación de restricciones.

Uso:
    python -m experimentos.casos                      # todos los casos de casos/ejemplos/
    python -m experimentos.casos casos/profesora/     # una carpeta con archivos .json
    python -m experimentos.casos caso_01.json caso_02.json
    python -m experimentos.casos casos/propios/       # los casos propios en el formato de la profesora
    python -m experimentos.casos --generar-ejemplos   # vuelve a crear casos/ejemplos/ y casos/propios/
    python -m experimentos.casos casos/profesora/ --seleccion A   # selección con el algoritmo A o B de la V1
    python -m experimentos.casos casos/profesora/ --variante V2 --probabilidad-falla 0.2 --semilla-fallas 7
    (V2 admite además --seleccion A o B; la carpeta queda <nombre>__A__V2_...)
    python -m experimentos.casos casos/profesora/variante_1.json --seleccion B   # casos de variantes
    (los casos con "parametros.variante" ya dicen su variante: V1 con costos, V2 con fallas fijadas)

Salida en resultados/casos/<nombre>/:
    resultado.json, traza_seleccion.csv, traza_reparto.csv, reparto.csv
    y, en los casos de la profesora, verificacion.csv. Los CSV llevan una columna "ronda".
Además, un resumen de todos los casos en resultados/casos/resumen.csv. Con --seleccion A o B la
evidencia va a resultados/casos/<nombre>__A/ (o __B/), para no pisar la de la solución base.
"""
import argparse
import glob
import json
import os

from ada.casos import leer_caso, optimo_si_es_factible, resultado_a_dict
from ada.casos_red import es_formato_red, leer_caso_red
from ada.casos_variantes import es_formato_variante, leer_caso_variante
from ada.ronda import resolver_ronda
from ada.solucion_red import resolver_caso_red
from ada.solucion_variantes import resolver_caso_variante
from ada.variantes.rondas import resolver_caso_red_v2
from ada.casos_v3 import subcasos
from experimentos.comun import carpeta_salida
from experimentos.ejemplos import CARPETA_EJEMPLOS, generar_ejemplos
from experimentos.evidencia import actualizar_resumen, fila_resumen, guardar_evidencia


def ejecutar_caso(datos, con_optimo=True, seleccion="ganancia", variante="base",
                  probabilidad_falla=0.0, semilla_fallas=0):
    """
    Resuelve un caso (diccionario) y devuelve el resultado serializable.
    Reconoce los dos formatos: el de la profesora (con "parametros" y "grafo") y el provisional.
    seleccion ("ganancia", "A" o "B") solo aplica al formato de la profesora
    (variante V1; también se puede combinar con V2).
    Los casos de variantes de la profesora traen su variante en el archivo; con ellos solo
    cuentan con_optimo y seleccion (A y B, solo en V1).
    """
    if es_formato_variante(datos):
        caso = leer_caso_variante(datos, datos.get("nombre", "caso"))
        if variante not in ("base", caso.variante):
            raise ValueError(f"el caso es de la variante {caso.variante}: no se puede resolver como {variante}")
        return resolver_caso_variante(caso, con_optimo, seleccion)
    if es_formato_red(datos):
        if variante == "V2":
            return resolver_caso_red_v2(leer_caso_red(datos, datos.get("nombre", "caso")),
                                        probabilidad_falla, semilla_fallas, con_optimo, seleccion)
        if variante != "base":
            raise ValueError("variante debe ser 'base' o 'V2'")
        return resolver_caso_red(leer_caso_red(datos, datos.get("nombre", "caso")), con_optimo, seleccion)
    if variante != "base":
        raise ValueError("V2 requiere un caso en el formato de la profesora")
    caso = leer_caso(datos)
    r = resolver_ronda(caso.conjuntos, caso.pesos, caso.k, caso.utilidades, caso.B)
    optimo = optimo_si_es_factible(caso) if con_optimo else None
    return resultado_a_dict(caso, r, optimo)


def _archivos(rutas):
    archivos = []
    for r in rutas:
        archivos += sorted(glob.glob(os.path.join(r, "*.json"))) if os.path.isdir(r) else [r]
    return archivos


def _mostrar_rondas(res):
    """Selección y reparto de cada ronda en la consola, para leerlos sin abrir los archivos."""
    if res.get("formato") != "red":
        return
    for r in res["rondas"]:
        elegidos = ", ".join(map(str, r["seleccion"])) or "nadie"
        reparto = ", ".join(f"{x['nodo']}={x['unidades']}" for x in r["reparto"]) or "nada"
        caidos = f"  caídos: {', '.join(map(str, r['caidos'])) or 'ninguno'}" if "caidos" in r else ""
        print(f"      ronda {r['ronda']}: S = [{elegidos}]  reparto: {reparto}{caidos}")
        for v in r["verificaciones"]:
            if not v["cumple"]:
                print(f"        NO CUMPLE {v['restriccion']}: {v['detalle']}")


def _procesar(datos, a, base, filas, archivo):
    """Resuelve un caso, guarda su evidencia y lo muestra en la consola."""
    try:
        res = ejecutar_caso(datos, con_optimo=not a.sin_optimo, seleccion=a.seleccion, variante=a.variante,
                            probabilidad_falla=a.probabilidad_falla, semilla_fallas=a.semilla_fallas)
    except ValueError as e:     # caso inválido o, por ejemplo, el algoritmo B con N > 50
        print(f"  {archivo}: no se pudo resolver: {e}")
        return
    if a.seleccion != "ganancia" and res.get("formato") == "red":
        res["caso"] = f"{res['caso']}__{a.seleccion}"
    if a.variante == "V2" and "probabilidad_falla" in res:      # no en V2 con fallas fijadas
        p_etiqueta = f"{a.probabilidad_falla:g}".replace(".", "p")
        res["caso"] = f"{res['caso']}__V2_p{p_etiqueta}_s{a.semilla_fallas}"
    guardar_evidencia(datos, res, os.path.join(base, res["caso"]))
    filas.append(fila_resumen(res))
    f = filas[-1]
    print(f"  {f['caso']:<18} N={f['N']:>5} k={f['k']:>3} B={f['B']:>6}  f(S)={f['f(S)']:>10.3f}  "
          f"U(x)={f['U(x)']:>9.3f}  t={f['t_total_ms']:>9.3f} ms  "
          f"{'cumple' if f['cumple_restricciones'] else 'NO CUMPLE'}")
    _mostrar_rondas(res)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Ejecuta casos con la solución base y guarda la evidencia.")
    p.add_argument("rutas", nargs="*", default=[CARPETA_EJEMPLOS], help="archivos .json o carpetas")
    p.add_argument("--sin-optimo", action="store_true", help="no calcular el óptimo por fuerza bruta")
    p.add_argument("--seleccion", choices=["ganancia", "A", "B"], default="ganancia",
                   help="algoritmo de selección en los casos de la profesora (A y B son de la variante V1)")
    p.add_argument("--variante", choices=["base", "V2"], default="base",
                   help="resolver con la solución base o con V2 (fallas temporales)")
    p.add_argument("--probabilidad-falla", type=float, default=0.0,
                   help="probabilidad independiente de falla por nodo y ronda para V2")
    p.add_argument("--semilla-fallas", type=int, default=0,
                   help="semilla reproducible para generar las fallas de V2")
    p.add_argument("--generar-ejemplos", action="store_true", help="crear casos/ejemplos/ (formato provisional) y casos/propios/ (formato de la profesora)")
    a = p.parse_args()
    if a.generar_ejemplos:
        generar_ejemplos()
    else:
        base = carpeta_salida("casos")
        filas = []
        for archivo in _archivos(a.rutas):
            try:            # JSON mal escrito o mala codificación son ValueError: se avisa y se sigue
                with open(archivo, encoding="utf-8-sig") as fh:
                    datos = json.load(fh)
                if isinstance(datos, dict):
                    datos.setdefault("nombre", os.path.splitext(os.path.basename(archivo))[0])
            except ValueError as e:     # JSON mal escrito o mala codificación
                print(f"  {os.path.basename(archivo)}: no se pudo leer: {e}")
                continue
            for sub in subcasos(datos):             # el archivo de V3 trae dos subcasos
                _procesar(sub, a, base, filas, os.path.basename(archivo))
        if filas:
            todas = actualizar_resumen(base)
            print(f"\nEvidencia de {len(filas)} casos en {base} (resumen.csv con {todas} casos guardados)")
