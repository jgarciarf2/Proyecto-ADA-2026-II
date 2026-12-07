"""
Páginas Cargar caso y Evidencias (el modo demo está en app/demo.py y los experimentos en
app/pagina_experimentos.py). Cada función dibuja una página completa.
"""
import glob
import json
import os

import pandas as pd
import streamlit as st

from ada.casos import CasoInvalido
from ada.casos_red import es_formato_red
from ada.casos_v3 import es_archivo_v3, subcasos
from ada.casos_variantes import es_formato_variante
from app.estilos import aviso, encabezado, nota
from app.vista_log import guardar_log_desde_interfaz, log_del_caso, logs_de_ejecucion
from app.vista_resultado import mostrar
from experimentos.casos import CARPETA_EJEMPLOS, ejecutar_caso, fila_resumen, guardar_evidencia, nombre_evidencia
from experimentos.comun import RAIZ

CARPETA_EVIDENCIAS = os.path.join(RAIZ, "resultados", "casos")
CARPETA_PROFESORA = os.path.join(RAIZ, "casos", "profesora")
CARPETA_CONTROL = os.path.join(RAIZ, "casos", "control")


SELECCION_UI = {"Voraz por ganancia (solución base)": "ganancia", "Algoritmo A · V1 (razón + mejor nodo)": "A",
                "Algoritmo B · V1 (enumeración parcial)": "B"}
VARIANTE_UI = {"Base": "base", "V2 · fallas": "V2", "V3 · vecinos": "V3"}
POLITICA_UI = {"B en cada ronda (sin política)": None, "Uniforme: B es el total, ⌊B/T⌋ por ronda": "uniforme",
               "Concentrado: B es el total, más en las primeras rondas": "concentrado"}


@st.cache_data(show_spinner=False)
def _resolver(texto_json, con_optimo, seleccion="ganancia", opciones_json="{}"):
    """Se cachea por el texto del caso y las opciones: volver a una página no repite el cálculo."""
    datos = json.loads(texto_json)
    return datos, ejecutar_caso(datos, con_optimo=con_optimo, seleccion=seleccion, **json.loads(opciones_json))


def _resolver_seguro(texto, nombre, con_optimo, seleccion="ganancia", opciones=None):
    try:
        datos = json.loads(texto)
        if isinstance(datos, dict):
            datos.setdefault("nombre", nombre)
        return _resolver(json.dumps(datos, sort_keys=True), con_optimo, seleccion,
                         json.dumps(opciones or {}, sort_keys=True))
    except json.JSONDecodeError as e:
        st.error(f"El archivo no es un JSON válido: {e}")
    except CasoInvalido as e:
        st.error(f"El caso no es válido: {e}")
    except ValueError as e:                     # por ejemplo, el algoritmo B con un caso demasiado grande
        st.error(f"No se pudo resolver con ese algoritmo: {e}")
    except Exception as e:                      # cualquier otro fallo se avisa sin mostrar la traza de Python
        st.error(f"Error inesperado al resolver el caso ({type(e).__name__}): {e}")
    return None, None


# ---------------------------------------------------------------------------
def cargar_caso():
    encabezado("Cargar caso", "Sube un caso en JSON o elige uno guardado. Se resuelve en el momento con el "
                              "algoritmo de selección que elijas y el reparto óptimo.", "archivo")
    # primero los casos de la profesora, luego los de control de la guía y después los ejemplos sintéticos
    rutas = (sorted(glob.glob(os.path.join(CARPETA_PROFESORA, "*.json")))
             + sorted(glob.glob(os.path.join(CARPETA_CONTROL, "*.json")))
             + sorted(glob.glob(os.path.join(CARPETA_EJEMPLOS, "*.json"))))
    etiquetas = {f"{os.path.basename(os.path.dirname(r))} / {os.path.splitext(os.path.basename(r))[0]}": r
                 for r in rutas}
    izq, der = st.columns([1.4, 1], gap="large")
    with izq:
        archivo = st.file_uploader("Archivo del caso (.json)", type=["json"])
    with der:
        nombres = ["Ninguno"] + list(etiquetas)
        elegido = st.selectbox("O usa un caso guardado", nombres, index=1 if len(nombres) > 1 else 0,
                               disabled=archivo is not None)
        etiqueta = st.selectbox("Algoritmo de selección", list(SELECCION_UI),
                                help="Solo para casos con el formato de la profesora. A y B son los algoritmos "
                                     "de la variante V1 (docs/03_variantes.md); B solo admite N ≤ 50.")
        con_optimo = st.toggle("Comparar con el óptimo", value=True,
                               help="Calcula el óptimo por fuerza bruta solo si hay pocos subconjuntos por revisar "
                                    "(≤ 200 000). Si no, se muestra el techo que da la cota (1−1/e).")

    if archivo is not None:
        try:
            texto, nombre = archivo.getvalue().decode("utf-8-sig"), os.path.splitext(archivo.name)[0]
        except UnicodeDecodeError:
            st.error("El archivo no está codificado en UTF-8; guárdalo de nuevo como UTF-8 e inténtalo otra vez.")
            return
    elif elegido != "Ninguno":
        nombre = os.path.splitext(os.path.basename(etiquetas[elegido]))[0]
        with open(etiquetas[elegido], encoding="utf-8") as fh:
            texto = fh.read()
    else:
        aviso("Sube un archivo o elige un ejemplo para ver el resultado.")
        return

    texto = _elegir_subcaso(texto, nombre)
    opciones = _opciones_variante(texto)
    datos, res = _resolver_seguro(texto, nombre, con_optimo, SELECCION_UI[etiqueta], opciones)
    if res is None:
        return
    st.divider()
    mostrar(datos, res, clave="cargar")
    st.divider()
    if st.button("Guardar como evidencia", type="primary"):
        carpeta = nombre_evidencia(res, SELECCION_UI[etiqueta], opciones.get("variante", "base"),
                                   opciones.get("probabilidad_falla", 0.0), opciones.get("semilla_fallas", 0),
                                   opciones.get("alpha", 0.5))       # el mismo nombre que en la consola
        destino = os.path.join(CARPETA_EVIDENCIAS, carpeta)
        guardar_evidencia(datos, {**res, "caso": carpeta}, destino)
        guardar_log_desde_interfaz(destino, {**res, "caso": carpeta},
                                   archivo.name if archivo is not None else f"{nombre}.json",
                                   {"seleccion": SELECCION_UI[etiqueta], "con_optimo": con_optimo, **opciones})
        st.success(f"Guardado en resultados/casos/{carpeta}/")


def _opciones_variante(texto):
    """
    Controles de V2 y V3 para el caso elegido; solo aparecen cuando aplican. Devuelve los
    argumentos extra de ejecutar_caso (vacío = solución base, como antes).
    """
    try:
        datos = json.loads(texto)
    except json.JSONDecodeError:
        return {}                               # el error se muestra al resolver
    if not isinstance(datos, dict):
        return {}
    if es_formato_variante(datos):
        if datos.get("parametros", {}).get("variante") != "grafo_competencia":
            return {}
        usar = st.toggle("Usar la heurística (mejor entre el voraz y todo a un solo nodo)", value=False,
                         key="heuristica-v3", help="Solo en competencia de V3 (docs/03_variantes.md §V3.16). "
                                                   "No tiene garantía, pero nunca da menos que el voraz.")
        return {"heuristica_v3": True} if usar else {}
    if not es_formato_red(datos):
        return {}
    variante = VARIANTE_UI[st.segmented_control("Variante", list(VARIANTE_UI), default="Base",
                                                key="variante-cargar") or "Base"]
    if variante == "V2":
        c1, c2 = st.columns(2, gap="large")
        with c1:
            q = st.slider("Probabilidad de falla (q)", 0.0, 1.0, 0.2, step=0.05, key="q-cargar")
        with c2:
            semilla = st.number_input("Semilla de las fallas", 0, 10_000, 7, step=1, key="semilla-cargar")
        politica = POLITICA_UI[st.selectbox(
            "Política de gasto", list(POLITICA_UI), key="politica-cargar",
            help="Con una política, B es el presupuesto total de las T rondas y lo que una ronda no "
                 "gasta pasa a la siguiente (docs/03_variantes.md §V2.8).")]
        return {"variante": "V2", "probabilidad_falla": float(q), "semilla_fallas": int(semilla),
                **({"politica": politica} if politica else {})}
    if variante == "V3":
        alpha = st.slider("Fuerza del efecto de los vecinos (α)", 0.0, 1.0, 0.5, step=0.05, key="alpha-cargar",
                          help="yᵢ = xᵢ + α·Σⱼ wᵢⱼ·xⱼ; con α = 0 es la solución base.")
        return {"variante": "V3", "alpha": float(alpha)}
    return {}


def _elegir_subcaso(texto, nombre):
    """El archivo de V3 trae dos subcasos (aditivo y competencia): se elige cuál resolver."""
    try:
        datos = json.loads(texto)
    except json.JSONDecodeError:
        return texto                            # el error se muestra al resolver
    if not es_archivo_v3(datos):
        return texto
    datos.setdefault("caso", nombre)
    opciones = {sub["caso"].rsplit("__", 1)[1]: sub for sub in subcasos(datos)}
    elegido = st.segmented_control("Subcaso de V3", list(opciones), default="aditivo",
                                   format_func=str.capitalize, key="subcaso-v3") or "aditivo"
    return json.dumps(opciones[elegido])


# ---------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def _leer_evidencias(_marca):
    filas, todos = [], {}
    for ruta in sorted(glob.glob(os.path.join(CARPETA_EVIDENCIAS, "*", "resultado.json"))):
        with open(ruta, encoding="utf-8") as fh:
            contenido = json.load(fh)
        r = contenido["resultado"]
        todos[r["caso"]] = contenido
        f = fila_resumen(r)          # mismas columnas para los dos formatos (en red se suman las rondas)
        variante = f["variante"] + (f" (α = {f['alpha']:g})" if f["alpha"] != "" else "")
        filas.append({"Caso": f["caso"], "Variante": variante, "Rondas": f["rondas"], "N": f["N"], "k": f["k"], "B": f["B"],
                      "f(S)": f["f(S)"],
                      "f(S) / óptimo": _razon(f["f(S)"], f["optimo_f"]),
                      "U(x)": f["U(x)"], "Tiempo (ms)": f["t_total_ms"],
                      "Restricciones": "cumple" if f["cumple_restricciones"] else "NO cumple"})
    return filas, todos


def _razon(valor, optimo):
    """f(S)/óptimo como texto. Sin óptimo calculado: "—". Óptimo 0 (nadie pudo participar): 1 si f(S) también es 0."""
    if optimo == "":
        return "—"
    if optimo == 0:
        return "1.0000" if valor == 0 else "—"
    return f"{valor / optimo:.4f}"


def evidencias():
    encabezado("Evidencias", "Casos ya ejecutados con su resultado, tiempo y traza. Selecciona una fila "
                             "para ver el detalle.", "carpeta")
    aviso("Para generar o actualizar la evidencia de una carpeta de casos, desde la raíz del proyecto:<br>"
          "<code>python -m experimentos.casos casos/profesora</code>", icono="terminal")
    casos, logs = st.tabs(["Casos", "Logs de ejecución"])
    with logs:
        logs_de_ejecucion(os.path.join(CARPETA_EVIDENCIAS, "logs"))
    with casos:
        _tabla_evidencias()


def _tabla_evidencias():
    """Tabla de casos guardados y, al elegir uno, su detalle y su log."""
    marca = max((os.path.getmtime(p) for p in glob.glob(os.path.join(CARPETA_EVIDENCIAS, "*", "resultado.json"))),
                default=0)
    filas, todos = _leer_evidencias(marca)
    if not filas:
        nota("Todavía no hay evidencias guardadas.")
        return
    seleccion = st.dataframe(pd.DataFrame(filas), hide_index=True, width="stretch",
                             on_select="rerun", selection_mode="single-row", key="tabla-evidencias")
    filas_sel = seleccion.selection.rows
    if not filas_sel:
        nota("Selecciona un caso en la tabla para ver su detalle.")
        return
    contenido = todos[filas[filas_sel[0]]["Caso"]]
    st.divider()
    mostrar(contenido["entrada"], contenido["resultado"], clave="evid")
    caso = contenido["resultado"]["caso"]
    log_del_caso(os.path.join(CARPETA_EVIDENCIAS, caso), caso, "evid")


# ---------------------------------------------------------------------------
