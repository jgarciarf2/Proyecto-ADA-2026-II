"""
Partes de la vista de un caso que cambian con los casos de variantes de la profesora
(ada/casos_variantes.py): f(S) es la cobertura de 'cubre' y la utilidad del reparto viene
en tabla. El resto de la vista es la misma de app/vista_red.py.
"""
import pandas as pd
import streamlit as st

from ada import config
from ada.utilidades import UtilidadConTope, UtilidadTabla
from app.estilos import nota


def utilidad_nodo(caso, n, restante, es_cobertura):
    """Utilidad del reparto del nodo n con tope en lo que le quedaba: tabla del caso o la de los supuestos."""
    base = UtilidadTabla(caso.tablas[n]) if es_cobertura else config.SUPUESTOS.utilidad_reparto(caso.a[n])
    return UtilidadConTope(base, restante)


def panel_cobertura(caso, r):
    """Qué elementos cubre cada participante y cuáles cubre S en total (en vez del mapa de influencia)."""
    st.markdown("**¿Qué cubre cada participante?**")
    elegidos = [caso.ids.index(i) for i in r["seleccion"]]
    cubiertos = set().union(*[caso.conjuntos[i] for i in elegidos]) if elegidos else set()
    universo = set().union(*caso.conjuntos)
    nota(f"f(S) cuenta los elementos distintos que cubren los participantes: {len(cubiertos)} de "
         f"{len(universo)} elementos del caso.")
    st.dataframe(pd.DataFrame([{
        "Nodo": caso.ids[i], "Cubre": ", ".join(sorted(caso.conjuntos[i], key=_orden)),
        "Elementos": len(caso.conjuntos[i])} for i in elegidos]), hide_index=True, width="stretch")
    faltan = sorted(universo - cubiertos, key=_orden)
    nota(f"Sin cubrir: {', '.join(map(str, faltan))}." if faltan else "S cubre todos los elementos del caso.")


def datos_cobertura(caso, res, rondas):
    """Tabla de datos del caso: cubre, costo, tope y utilidad en tabla de cada nodo."""
    uso = {str(p["nodo"]): p["usado"] for p in res["presupuesto_usado"]}
    st.dataframe(pd.DataFrame([{
        "Nodo": i, "Cubre": ", ".join(sorted(caso.conjuntos[n], key=_orden)),
        **({"Costo cᵢ": caso.costos[n]} if caso.variante == "V1" else
           {"Utilidad uᵢ(0), uᵢ(1), …": ", ".join(f"{v:g}" for v in caso.tablas[n]),
            "Presupuesto total": caso.presupuesto_nodo[n], "Usado en total": uso[str(i)]}),
        "Rondas en que participó": sum(1 for x in rondas if str(i) in map(str, x["seleccion"]))}
        for n, i in enumerate(caso.ids)]), hide_index=True, width="stretch")


def _orden(e):
    """Ordena e1, e2, …, e10 por su número y no como texto."""
    texto = str(e)
    cifras = "".join(c for c in texto if c.isdigit())
    return (texto.rstrip("0123456789"), int(cifras) if cifras else 0, texto)
