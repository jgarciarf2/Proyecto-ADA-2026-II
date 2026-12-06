"""
Partes de la vista de un caso que cambian con los casos de variantes de la profesora
(ada/casos_variantes.py): f(S) es la cobertura de 'cubre' y la utilidad del reparto viene
en tabla; en V3 participan todos y lo que importa es el efecto de los vecinos en el reparto.
El resto de la vista es la misma de app/vista_red.py.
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
    if caso.variante == "V3":
        _panel_vecinos(caso)
        return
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


def _panel_vecinos(caso):
    """V3: en vez de lo que cubre cada uno, sus vecinos en el grafo."""
    st.markdown("**Vecinos de cada nodo**")
    nota(f"En V3 participan todos los nodos con saldo; lo que cambia es el reparto: el ruido de un nodo "
         f"{'suma un bono γ·h(xⱼ) a cada vecino' if caso.modo == 'aditivo' else 'le quita entrada a cada vecino'} "
         f"(γ = {caso.gamma:g}). Grafo con {sum(map(len, caso.vecinos)) // 2} aristas.")
    st.dataframe(pd.DataFrame([{"Nodo": caso.ids[i], "Grado": len(v), "Vecinos": ", ".join(caso.ids[j] for j in v)}
                               for i, v in enumerate(caso.vecinos)]), hide_index=True, width="stretch")


def reparto_v3(caso, r):
    """V3 de la profesora: el reparto del voraz frente al óptimo y al de la Parte 1 que no ve a los vecinos."""
    opt, sin = r.get("optimo_reparto"), r["reparto_sin_vecinos"]
    st.markdown("**Reparto con el efecto de los vecinos**")
    if caso.modo == "aditivo":
        explica = ("Con el bono aditivo, U se reescribe como Σⱼ [uⱼ(xⱼ) + γ·grado(j)·h(xⱼ)]: sigue separable y "
                   "cóncava, así que el voraz de la Parte 1 sobre esas tablas es óptimo.")
    else:
        explica = ("Con competencia, U deja de ser separable y cóncava: el voraz por unidades no tiene garantía. "
                   "Dar ruido a dos vecinos puede anularlos.")
    texto_opt = f"el óptimo ({opt['metodo']}) vale {opt['valor']:g}" if opt else "el óptimo no se calculó"
    voraz = r.get("voraz_reparto")              # solo con la heurística de competencia (§V3.16)
    if voraz:
        explica += (" La heurística prueba además dar todo el presupuesto a un solo nodo y se queda con lo mejor; "
                    f"aquí gana: {r['heuristica']['gana']}.")
    metodo = (f"La heurística logra U = {r['utilidad_reparto']:g} (el voraz solo, {voraz['valor']:g})" if voraz
              else f"El voraz logra U = {r['utilidad_reparto']:g}")
    nota(f"{explica} {metodo}, {texto_opt} y el reparto de la Parte 1 que no ve a los vecinos lograría "
         f"{sin['valor']:g}.")
    efecto = "efecto_vecinos" if caso.modo == "aditivo" else "entrada_efectiva"
    st.dataframe(pd.DataFrame([{
        "Nodo": f["nodo"], "Unidades xᵢ": f["unidades"],
        **({"Bono de vecinos γ·Σh(xⱼ)": round(f[efecto], 3)} if caso.modo == "aditivo"
           else {"Entrada efectiva yᵢ": round(f[efecto], 3)}),
        "Utilidad uᵢ": round(f["utilidad"], 3),
        **({"Voraz solo": voraz["reparto"].get(str(f["nodo"]), 0)} if voraz else {}),
        "Sin ver vecinos": sin["reparto"].get(str(f["nodo"]), 0),
        **({"Óptimo": opt["reparto"].get(str(f["nodo"]), 0)} if opt else {})} for f in r["reparto"]]),
        hide_index=True, width="stretch")


def datos_cobertura(caso, res, rondas):
    """Tabla de datos del caso: cubre, costo, tope y utilidad en tabla de cada nodo."""
    if caso.variante == "V3":
        st.dataframe(pd.DataFrame([{
            "Nodo": i, "Utilidad uᵢ(0), uᵢ(1), …": ", ".join(f"{v:g}" for v in caso.tablas[n]),
            "Presupuesto total": caso.presupuesto_nodo[n], "Grado": len(caso.vecinos[n])}
            for n, i in enumerate(caso.ids)]), hide_index=True, width="stretch")
        if caso.h:
            nota(f"h(0), h(1), … = {', '.join(f'{v:g}' for v in caso.h)}; γ = {caso.gamma:g}.")
        return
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
