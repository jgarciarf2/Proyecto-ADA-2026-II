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
    python -m experimentos.casos casos/profesora/entrada_G2_red_15_nodos.json --variante V2 --politica uniforme --probabilidad-falla 0.2
    (--politica uniforme o concentrado: B pasa a ser el total de las T rondas; la carpeta queda <nombre>__V2_uniforme_q0p2_s0)
    python -m experimentos.casos casos/profesora/entrada_G2_red_15_nodos.json --variante V3 --alpha 0.5    # efecto de vecinos
    (V3 también admite --seleccion A o B; la carpeta queda <nombre>__V3_a0p5)
    python -m experimentos.casos casos/profesora/variante_1.json --seleccion B   # casos de variantes
    (los casos con "parametros.variante" ya dicen su variante: V1 con costos, V2 con fallas fijadas)
    python -m experimentos.casos casos/profesora/variante_3.json --heuristica-v3   # competencia con la heurística
    (solo cambia el subcaso de competencia; la carpeta queda <nombre>__heuristica)

Salida en resultados/casos/<nombre>/:
    resultado.json, traza_seleccion.csv, traza_reparto.csv, reparto.csv
    y, en los casos de la profesora, verificacion.csv. Los CSV llevan una columna "ronda".
    Con V2 se agrega disponibilidad.csv; con V3, reparto_v3.csv (voraz, óptimo y sin ver vecinos).
Cada carpeta lleva también log.txt con lo que se imprimió para ese caso, y toda la ejecución
queda en resultados/casos/logs/log_<fecha>_<hora>.txt (comando, opciones, versión y salida).
Además, un resumen de todos los casos en resultados/casos/resumen.csv. Con --seleccion A o B la
evidencia va a resultados/casos/<nombre>__A/ (o __B/), para no pisar la de la solución base.
"""
import argparse
import glob
import json
import os
import sys
import traceback

from ada.casos import leer_caso, optimo_si_es_factible, resultado_a_dict
from ada.casos_red import es_formato_red, leer_caso_red
from ada.casos_variantes import es_formato_variante, leer_caso_variante
from ada.ronda import resolver_ronda
from ada.solucion_red import resolver_caso_red
from ada.solucion_variantes import resolver_caso_variante
from ada.variantes.rondas import resolver_caso_red_v2
from ada.variantes.vecinos import resolver_caso_red_v3
from ada.casos_v3 import subcasos
from experimentos.comun import carpeta_salida
from experimentos.ejemplos import CARPETA_EJEMPLOS, generar_ejemplos
from experimentos.consola import mostrar_resumen
from experimentos.evidencia import actualizar_resumen, fila_resumen, guardar_evidencia
from experimentos.registro import capturar, encabezado, guardar_log_caso, log_general


def ejecutar_caso(datos, con_optimo=True, seleccion="ganancia", variante="base",
                  probabilidad_falla=0.0, semilla_fallas=0, alpha=0.5, heuristica_v3=False, politica=None,
                  regla=None):
    """
    Resuelve un caso (diccionario) y devuelve el resultado serializable.
    Reconoce los dos formatos: el de la profesora (con "parametros" y "grafo") y el provisional.
    seleccion ("ganancia", "A" o "B") solo aplica al formato de la profesora
    (variante V1; también se puede combinar con V2 o V3). alpha es la fuerza del efecto en V3
    (modelo de docs/03_variantes.md §V3.2).
    Los casos de variantes de la profesora traen su variante en el archivo; con ellos solo
    cuentan con_optimo y seleccion (A y B, solo en V1); alpha no se usa. heuristica_v3 cambia el
    reparto del subcaso de competencia de V3 por la heurística de docs/03_variantes.md §V3.16.
    politica ("uniforme" o "concentrado") solo aplica a V2 con un caso de red: B pasa a ser el
    presupuesto total de las T rondas (docs/03_variantes.md §V2.8).
    """
    if politica and (variante != "V2" or es_formato_variante(datos) or not es_formato_red(datos)):
        raise ValueError("politica solo se puede usar con --variante V2 y un caso en el formato de red")
    if regla and (variante != "V2" or es_formato_variante(datos) or not es_formato_red(datos)):
        raise ValueError("regla solo se puede usar con --variante V2 y un caso en el formato de red")
    if es_formato_variante(datos):
        caso = leer_caso_variante(datos, datos.get("nombre", "caso"))
        if variante not in ("base", caso.variante):
            raise ValueError(f"el caso es de la variante {caso.variante}: no se puede resolver como {variante}")
        return resolver_caso_variante(caso, con_optimo, seleccion, heuristica_v3)
    if es_formato_red(datos):
        caso = leer_caso_red(datos, datos.get("nombre", "caso"))
        if variante == "V2":
            return resolver_caso_red_v2(caso, probabilidad_falla, semilla_fallas, con_optimo, seleccion,
                                        politica=politica, regla=regla)
        if variante == "V3":
            return resolver_caso_red_v3(caso, alpha, con_optimo, seleccion)
        if variante != "base":
            raise ValueError("variante debe ser 'base', 'V2' o 'V3'")
        return resolver_caso_red(caso, con_optimo, seleccion)
    if variante != "base":
        raise ValueError(f"{variante} requiere un caso en el formato de la profesora")
    caso = leer_caso(datos)
    r = resolver_ronda(caso.conjuntos, caso.pesos, caso.k, caso.utilidades, caso.B)
    optimo = optimo_si_es_factible(caso) if con_optimo else None
    return resultado_a_dict(caso, r, optimo)


def nombre_evidencia(res, seleccion="ganancia", variante="base", probabilidad_falla=0.0, semilla_fallas=0,
                     alpha=0.5):
    """
    Nombre de la carpeta de evidencia: el del caso más un sufijo por cada opción que cambia el
    resultado (A o B, V2 con su q, semilla y política, V3 con α, heurística de V3), para no pisar
    la evidencia de la solución base. Lo usan la consola y la interfaz. O(1).
    """
    nombre = res["caso"]
    if seleccion != "ganancia" and res.get("formato") == "red":
        nombre = f"{nombre}__{seleccion}"
    if variante == "V2" and "probabilidad_falla" in res:          # no en V2 con fallas fijadas
        p_etiqueta = f"{probabilidad_falla:g}".replace(".", "p")
        if res.get("politica"):
            nombre = f"{nombre}__V2_{res['politica']}_q{p_etiqueta}_s{semilla_fallas}"
        else:
            nombre = f"{nombre}__V2_p{p_etiqueta}_s{semilla_fallas}"
    if variante == "V3" and "alpha" in res:                        # no en el caso V3 de la profesora (usa γ)
        nombre = f"{nombre}__V3_a{f'{alpha:g}'.replace('.', 'p')}"
    if res.get("reparto_v3") == "heurística":                      # no pisa la evidencia del voraz
        nombre = f"{nombre}__heuristica"
    if res.get("regla"):
        nombre = f"{nombre}__regla{res['regla']}"
    return nombre


def _archivos(rutas):
    archivos = []
    for r in rutas:
        archivos += sorted(glob.glob(os.path.join(r, "*.json"))) if os.path.isdir(r) else [r]
    return archivos


def _procesar(datos, a, base, filas, archivo, cabecera):
    """Resuelve un caso, guarda su evidencia y su log.txt, y lo muestra en la consola."""
    with capturar() as bufer:
        carpeta = _resolver_y_mostrar(datos, a, base, filas, archivo)
    if carpeta:
        guardar_log_caso(carpeta, cabecera, archivo, bufer.getvalue())


def _resolver_y_mostrar(datos, a, base, filas, archivo):
    """Resuelve el caso, guarda la evidencia e imprime el resumen. Devuelve la carpeta, o None si falló."""
    try:
        res = ejecutar_caso(datos, con_optimo=not a.sin_optimo, seleccion=a.seleccion, variante=a.variante,
                            probabilidad_falla=a.probabilidad_falla, semilla_fallas=a.semilla_fallas, alpha=a.alpha,
                            heuristica_v3=getattr(a, "heuristica_v3", False),    # opciones nuevas: faltan en Namespace viejos
                            politica=getattr(a, "politica", None), regla=getattr(a, "regla", None))
    except ValueError as e:     # caso inválido o, por ejemplo, el algoritmo B con N > 50
        print(f"  {archivo}: no se pudo resolver: {e}")
        return None
    except Exception as e:      # error inesperado: queda en el log y se sigue con los demás casos
        print(f"  {archivo}: error inesperado ({type(e).__name__}): {e}")
        traceback.print_exc(file=sys.stdout)
        return None
    res["caso"] = nombre_evidencia(res, a.seleccion, a.variante, a.probabilidad_falla, a.semilla_fallas, a.alpha)
    carpeta = os.path.join(base, res["caso"])
    guardar_evidencia(datos, res, carpeta)
    filas.append(fila_resumen(res))
    mostrar_resumen(res)
    return carpeta


def _ejecutar(a, base, filas, cabecera):
    """Lee cada archivo, resuelve sus casos (con su log.txt) y rehace el resumen."""
    for archivo in _archivos(a.rutas):
        try:            # JSON mal escrito o mala codificación son ValueError: se avisa y se sigue
            with open(archivo, encoding="utf-8-sig") as fh:
                datos = json.load(fh)
            if isinstance(datos, dict):
                datos.setdefault("nombre", os.path.splitext(os.path.basename(archivo))[0])
        except (ValueError, OSError) as e:     # JSON mal escrito, mala codificación o archivo inexistente
            print(f"  {os.path.basename(archivo)}: no se pudo leer: {e}")
            continue
        for sub in subcasos(datos):             # el archivo de V3 trae dos subcasos
            _procesar(sub, a, base, filas, os.path.basename(archivo), cabecera)
    if filas:
        todas = actualizar_resumen(base)
        print(f"\nEvidencia de {len(filas)} casos en {base} (resumen.csv con {todas} casos guardados)")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Ejecuta casos (solución base, V1, V2 o V3) y guarda la evidencia.")
    p.add_argument("rutas", nargs="*", default=[CARPETA_EJEMPLOS], help="archivos .json o carpetas")
    p.add_argument("--sin-optimo", action="store_true", help="no calcular el óptimo por fuerza bruta")
    p.add_argument("--seleccion", choices=["ganancia", "A", "B"], default="ganancia",
                   help="algoritmo de selección en los casos de la profesora (A y B son de la variante V1)")
    p.add_argument("--variante", choices=["base", "V2", "V3"], default="base",
                   help="resolver con la solución base, con V2 (fallas temporales) o con V3 (efecto de vecinos)")
    p.add_argument("--probabilidad-falla", type=float, default=0.0,
                   help="probabilidad independiente de falla por nodo y ronda para V2")
    p.add_argument("--semilla-fallas", type=int, default=0,
                   help="semilla reproducible para generar las fallas de V2")
    p.add_argument("--politica", choices=["uniforme", "concentrado"], default=None,
                   help="V2: gasto del presupuesto total B entre las rondas, con arrastre de lo no gastado")
    p.add_argument("--regla", type=int, choices=[1, 2, 3], default=None,
                   help="V2: regla para elegir los participantes de la ronda (1, 2 o 3)")
    p.add_argument("--alpha", type=float, default=0.5,
                   help="fuerza del efecto de los vecinos en V3 (alpha >= 0; con 0 es la solución base)")
    p.add_argument("--heuristica-v3", action="store_true",
                   help="V3 de la profesora, subcaso de competencia: el mejor entre el voraz y todo a un nodo")
    p.add_argument("--generar-ejemplos", action="store_true", help="crear casos/ejemplos/ (formato provisional) y casos/propios/ (formato de la profesora)")
    a = p.parse_args()
    if a.generar_ejemplos:
        generar_ejemplos()
    else:
        base = carpeta_salida("casos")
        cabecera = encabezado("python -m experimentos.casos " + " ".join(sys.argv[1:]), vars(a))
        with log_general(base, cabecera) as ruta_log:
            _ejecutar(a, base, [], cabecera)
        print(f"Log de la ejecución: {os.path.relpath(ruta_log)}")
