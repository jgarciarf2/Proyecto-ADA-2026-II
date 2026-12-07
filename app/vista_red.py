"""
Vista del resultado de un caso con el formato de la profesora: varias rondas, grafo de
influencia, costos de participación y presupuesto total por nodo.
"""
import json
from types import SimpleNamespace

import pandas as pd
import streamlit as st

from ada import config
from ada.casos_red import leer_caso_red
from ada.casos_variantes import es_formato_variante, leer_caso_variante
from app import graficas
from app.vista_cobertura import datos_cobertura, panel_cobertura, reparto_v3, utilidad_nodo
from app.estilos import AZUL, ROJO, VERDE, aviso, chips_verificacion, metricas, nota


def _f(v, d=3):
    return f"{v:,.{d}f}".replace(",", " ")


def mostrar_red(entrada, res, clave):
    es_cobertura = es_formato_variante(entrada)      # casos de variantes de la profesora (V1 y V2)
    caso = leer_caso_variante(entrada, res["caso"]) if es_cobertura else leer_caso_red(entrada, res["caso"])
    rondas = res["rondas"]
    todas = [v for r in rondas for v in r["verificaciones"]] + res["verificacion_global"]
    n_ok = sum(v["cumple"] for v in todas)
    iguales = sum(1 for r in rondas if r["optimo"] and abs(r["utilidad_conjunta"] - r["optimo"]["valor"]) < 1e-9)
    con_opt = sum(1 for r in rondas if r["optimo"])

    st.markdown(f"#### {res['caso']}")
    sin_costos = es_cobertura and res.get("variante") in ("V2", "V3")
    solo_seleccion = es_cobertura and res.get("variante") == "V1"      # V1 de la profesora: sin reparto
    politica = res.get("politica")                   # V2 con política: B es el total de las T rondas
    texto_B = f"B = {res['B']} en total ({politica})" if politica else f"B = {res['B']} por ronda"
    nota(f"N = {res['N']} nodos · {res['T']} rondas · k = {res['k']} por ronda · {texto_B} · "
         + ("sin costos de participación" if sin_costos else f"presupuesto de participación P = {res['P']} por ronda")
         + f" · selección: {res.get('seleccion', 'voraz por ganancia')}")
    es_v3 = res.get("variante") == "V3" and not es_cobertura      # V3 del modelo con α
    v3_tabla = es_cobertura and res.get("variante") == "V3"         # V3 de la profesora (aditivo o competencia)
    if es_cobertura:
        aviso(f"<b>{res['variante']} · caso de variante de la profesora</b>. " + "; ".join(res["supuestos"]) + ".")
    elif res.get("variante") == "V2":
        aviso(f"<b>V2 · probabilidad de falla p = {res['probabilidad_falla']:.2f}"
              + (f" · política {politica}" if politica else "") + "</b>. "
              + "; ".join(res["supuestos"]) + ".")
    elif es_v3:
        aviso(f"<b>V3 · efecto de vecinos α = {res['alpha']:.2f}</b>. " + "; ".join(res["supuestos"]) + ".")
    else:
        aviso("<b>Supuestos del modelo base</b> (falta confirmarlos con la profesora): "
              + "; ".join(res["supuestos"]) + ".")

    metricas([
        ("objetivo", f"Utilidad conjunta ({res['T']} rondas)", _f(res["utilidad_conjunta_total"]),
         f"igual al óptimo en {iguales} de {con_opt} rondas<br>óptimo por fuerza bruta en cada ronda", AZUL),
        (("capas", "Costo de participación", f"{rondas[0]['costo_participacion']:g} / {res['P']}",
          "Σ cᵢ ≤ W<br>el caso no reparte ruido (B = 0)", AZUL) if solo_seleccion else
         ("capas", f"Utilidad del reparto ({res['T']} rondas)", _f(res["utilidad_reparto_total"]),
          (_subtitulo_v3(rondas) if es_v3 else _subtitulo_v3_tabla(rondas[0]) if v3_tabla
           else f"{texto_B}<br>reparto óptimo (voraz exacto)"), AZUL)),
        ("reloj", "Tiempo de la solución", f"{_f(res['tiempo_s']['total'] * 1e3)} ms",
         (f"{res['T']} rondas<br>fallas + selección + reparto" if res.get("variante") == "V2"
          else f"{res['T']} rondas<br>selección + reparto"), "#0f172a"),
        ("escudo", "Restricciones", f"{n_ok} / {len(todas)}",
         ("todas se cumplen" if res["cumple_todo"] else "hay restricciones que NO se cumplen")
         + "<br>detalle al final de la página", VERDE if res["cumple_todo"] else ROJO),
    ])

    st.markdown("**Resumen por ronda**")
    st.dataframe(pd.DataFrame([{
        "Ronda": r["ronda"], "Participantes": ", ".join(map(str, r["seleccion"])),
        **({} if sin_costos else {"Costo (≤ P)": f"{r['costo_participacion']} / {res['P']}"}),
        "f(S)": round(r["utilidad_conjunta"], 3),
        "Óptimo f(S)": round(r["optimo"]["valor"], 3) if r["optimo"] else "—",
        "U(x)": round(r["utilidad_reparto"], 3),
        **({"Óptimo U(x)": round(r["optimo_reparto"]["valor"], 3) if r["optimo_reparto"] else "—",
            "U sin ver vecinos": round(r["reparto_sin_vecinos"]["valor"], 3)} if es_v3 or v3_tabla else {}),
        **({"Asignado (base + arrastre)": f"{r['presupuesto']['asignado']} ({r['presupuesto']['base']} + "
                                          f"{r['presupuesto']['arrastre_recibido']})"} if politica else {}),
        "Presupuesto repartido": f"{sum(f['unidades'] for f in r['reparto'])} / "
                                 f"{r['presupuesto']['asignado'] if politica else res['B']}",
        **({"Nodos caídos": ", ".join(map(str, r.get("caidos", []))) or "ninguno"}
           if res.get("variante") == "V2" else {}),
        "Tiempo (ms)": round(r["tiempo_s"]["total"] * 1e3, 3)} for r in rondas]),
        hide_index=True, width="stretch")

    if not solo_seleccion:
        st.markdown("**Presupuesto de ruido usado por nodo**")
        nota("Cada color es una ronda. Ningún nodo puede pasar su presupuesto total (en rojo): cuando a un nodo "
             "le queda poco, el reparto de la ronda le da como mucho lo que le queda.")
        st.plotly_chart(graficas.presupuesto_por_nodo(res["presupuesto_usado"], rondas), width="stretch",
                        key=f"{clave}-uso")

    st.divider()
    t = st.segmented_control("Ver el detalle de la ronda", [r["ronda"] for r in rondas],
                             format_func=lambda x: f"Ronda {x}", default=1, key=f"{clave}-ronda") or 1
    r = rondas[t - 1]
    tab_sel, tab_rep, tab_traza, tab_datos = st.tabs(["Selección", "Reparto", "Traza", "Datos del caso"])

    with tab_sel:
        izq, der = st.columns([1, 1.15], gap="large")
        with izq:
            st.markdown("**¿Cómo eligió el voraz?**")
            if v3_tabla:
                nota("En V3 participan todos los nodos con saldo: cada uno aporta 1 a f(S) = |S| y la "
                     "decisión que importa es el reparto (pestaña Reparto).")
            elif res.get("variante") == "V2" and es_cobertura:
                nota("Barras: lo que aportó cada nodo al entrar. Naranja: utilidad acumulada. Verde: óptimo de "
                     f"esta ronda. Sin costos, solo con |S| ≤ {res['k']}, el voraz garantiza (1 − 1/e) del óptimo "
                     "de cada ronda entre los nodos disponibles; no se afirma contra una política global.")
            elif res.get("variante") == "V2":
                nota("Barras: lo que aportó cada nodo al entrar. Naranja: utilidad acumulada. Verde: óptimo de "
                     f"esta ronda. Con fallas observadas, la cota es local al estado de cada ronda: 1/k = "
                     f"1/{res['k']} si el límite de costo P = {res['P']} puede restringir; no se afirma una "
                     "garantía contra una política dinámica global.")
            elif "garantia_v1" in r:
                nota("Barras: lo que aportó cada nodo al entrar. Naranja: utilidad acumulada. Verde: el óptimo de la "
                     f"ronda. Con el límite de costo P = {res['P']} la cota del algoritmo es "
                     f"{r['garantia_v1']['cota_texto']} ({r['garantia_v1']['regimen']}); se comprueba en las "
                     "verificaciones.")
            else:
                nota("Barras: lo que aportó cada nodo al entrar. Naranja: utilidad acumulada. Verde: el óptimo de la "
                     f"ronda. Con el límite de costo P = {res['P']} la cota (1 − 1/e) no está garantizada (variante V1), "
                     "por eso no se dibuja.")
            st.plotly_chart(graficas.seleccion(r, con_garantia=False), width="stretch", key=f"{clave}-sel")
        with der:
            if es_cobertura:
                panel_cobertura(caso, r)
            else:
                st.markdown("**¿A quién influye cada participante?**")
                nota("Color = peso de influencia del participante sobre cada nodo. La última fila es la probabilidad "
                     "de que el nodo quede influido por algún participante; f(S) suma esas probabilidades por aᵥ.")
                st.plotly_chart(graficas.influencia(caso.ids, caso.W, r["seleccion"]), width="stretch",
                                key=f"{clave}-inf")

    with tab_rep:
        if es_v3:
            _reparto_v3(r, res, clave)
        elif v3_tabla:
            reparto_v3(caso, r)
        else:
            _reparto_base(caso, r, clave, es_cobertura)

    with tab_traza:
        if res.get("variante") == "V2":
            st.markdown(f"**Disponibilidad antes de la selección, ronda {t}**")
            nota(f"Disponibles: {', '.join(map(str, r['disponibles'])) or 'ninguno'}. "
                 f"Caídos: {', '.join(map(str, r['caidos'])) or 'ninguno'}. "
                 "Los nodos caídos no participan ni gastan presupuesto de ruido.")
            st.dataframe(pd.DataFrame([{
                "Nodo": i, "Estado": "caído" if i in set(r["caidos"]) else "disponible",
                "Candidato con saldo": "sí" if i in set(r["candidatos"]) else "",
                "Seleccionado": "sí" if i in set(r["seleccion"]) else ""}
                for i in caso.ids]), hide_index=True, width="stretch")
        st.markdown(f"**Traza de la selección, ronda {t}**")
        st.dataframe(pd.DataFrame(r["traza_seleccion"]).rename(columns={
            "paso": "Paso", "nodo": "Nodo elegido", "ganancia_marginal": "Ganancia marginal",
            "utilidad_acumulada": "Utilidad acumulada", "candidatos_evaluados": "Candidatos evaluados",
            "costo_acumulado": "Costo acumulado"}), hide_index=True, width="stretch")
        st.markdown(f"**Traza del reparto, ronda {t}**")
        st.dataframe(pd.DataFrame(r["traza_reparto"]).rename(columns={
            "unidad": "Unidad", "nodo": "Nodo", "ganancia_marginal": "Ganancia marginal",
            "unidades_acumuladas": "Unidades acumuladas", "utilidad_acumulada": "Utilidad acumulada",
            "reevaluaciones": "Reevaluaciones", "efecto_vecinos": "Aumento de yᵢ en los vecinos"}),
            hide_index=True, width="stretch", height=280)
        st.download_button("Descargar resultado.json", json.dumps({"entrada": entrada, "resultado": res},
                           ensure_ascii=False, indent=1), file_name=f"{res['caso']}_resultado.json",
                           mime="application/json", key=f"{clave}-dj")

    with tab_datos:
        if es_cobertura:
            datos_cobertura(caso, res, rondas)
        else:
            _datos_influencia(caso, res, rondas)

    st.write("")
    st.markdown(f"**Verificación de restricciones, ronda {t}**")
    nota("Pasa el mouse sobre cada etiqueta para ver el detalle.")
    chips_verificacion([{**v, "restriccion": v["restriccion"].split(": ", 1)[1]} for v in r["verificaciones"]])
    st.write("")
    st.markdown("**Verificación de todas las rondas juntas**")
    chips_verificacion(res["verificacion_global"])

def _datos_influencia(caso, res, rondas):
    """Datos del caso de 15 nodos: coeficiente, costo, presupuesto total y uso de cada nodo."""
    uso = {str(p["nodo"]): p["usado"] for p in res["presupuesto_usado"]}
    st.dataframe(pd.DataFrame([{
        "Nodo": i, "Coeficiente aᵢ": caso.a[n], "Costo cᵢ": caso.costos[n],
        "Presupuesto total": caso.presupuesto_nodo[n], "Usado en total": uso[str(i)],
        "Rondas en que participó": sum(1 for x in rondas if str(i) in map(str, x["seleccion"]))}
        for n, i in enumerate(caso.ids)]), hide_index=True, width="stretch")
    nota(f"Grafo de influencia con {sum(1 for u in range(caso.N) for v in range(u + 1, caso.N) if caso.W[u][v] > 0)} "
         "aristas (no dirigido).")


def _reparto_base(caso, r, clave, es_cobertura=False):
    """Parte 1: el presupuesto de la ronda como nivel de agua sobre utilidades separables."""
    if caso.B == 0:
        nota("Este caso no reparte presupuesto de ruido (B = 0): solo se elige el grupo.")
        return
    restante = {str(f["nodo"]): f["restante_antes"] for f in r["reparto"]}
    utilidades = [utilidad_nodo(caso, n, restante.get(str(i), caso.presupuesto_nodo[n]), es_cobertura)
                  for n, i in enumerate(caso.ids)]
    fig, nivel, siguiente = graficas.reparto(SimpleNamespace(ids=caso.ids, utilidades=utilidades), r)
    st.markdown("**El presupuesto de la ronda como nivel de agua**")
    detalle = ""
    if nivel is not None and siguiente is not None:
        detalle = (f" La unidad entregada más baja vale {nivel:.4f} y la mejor que quedó sin entregar "
                   f"vale {siguiente:.4f}.")
    formula = "uᵢ(x) dada en tabla por el caso" if es_cobertura else config.SUPUESTOS.texto_reparto()
    nota(f"Cada barra es una unidad para ese nodo, con {formula}. Si al nodo se le acaba su presupuesto "
         "total, sus siguientes unidades valen 0 y no aparecen." + detalle)
    st.plotly_chart(fig, width="stretch", key=f"{clave}-rep")
    st.dataframe(pd.DataFrame(r["reparto"]).rename(columns={
        "nodo": "Nodo", "unidades": "Unidades", "utilidad": "Utilidad uᵢ(xᵢ)",
        "ultima_ganancia": "Última ganancia", "restante_antes": "Le quedaban"}), hide_index=True, width="stretch")


def _subtitulo_v3(rondas):
    con_opt = [x for x in rondas if x.get("optimo_reparto")]
    iguales = sum(1 for x in con_opt if abs(x["utilidad_reparto"] - x["optimo_reparto"]["valor"]) < 1e-9)
    if con_opt:
        return f"igual al óptimo en {iguales} de {len(con_opt)} rondas<br>voraz con vecinos, cota 1 − 1/e"
    return "voraz con vecinos, cota 1 − 1/e<br>óptimo no calculado (demasiados repartos)"


def _subtitulo_v3_tabla(r):
    opt = r.get("optimo_reparto")
    if not opt:
        return "voraz por unidades<br>óptimo no calculado"
    return f"óptimo = {opt['valor']:g}<br>sin ver vecinos = {r['reparto_sin_vecinos']['valor']:g}"


def _reparto_v3(r, res, clave):
    """V3: unidades propias y aporte de los vecinos; aquí no hay nivel de agua porque U no es separable."""
    st.markdown("**Unidades propias y aporte de los vecinos**")
    opt = r.get("optimo_reparto")
    sin = r["reparto_sin_vecinos"]
    detalle = (f" El óptimo de la ronda vale {opt['valor']:.4f}." if opt else
               " El óptimo no se calcula: hay demasiados repartos posibles.")
    nota(f"Azul: lo que recibió el nodo y descuenta de su presupuesto. Naranja: lo que le llega de sus vecinos con "
         f"α = {res['alpha']:.2f}, sin gastar su presupuesto. El voraz V3 logra U = {r['utilidad_reparto']:.4f}; el "
         f"reparto de la Parte 1, que no ve a los vecinos, lograría {sin['valor']:.4f}." + detalle)
    st.plotly_chart(graficas.reparto_vecinos(r), width="stretch", key=f"{clave}-rep")
    st.dataframe(pd.DataFrame([{
        "Nodo": f["nodo"], "Unidades xᵢ": f["unidades"], "Entrada efectiva yᵢ": round(f["entrada_efectiva"], 3),
        "Utilidad uᵢ(yᵢ)": round(f["utilidad"], 4), "Última ganancia": f["ultima_ganancia"],
        "Le quedaban": f["restante_antes"], "Sin ver vecinos": sin["reparto"].get(str(f["nodo"]), 0),
        **({"Óptimo": opt["reparto"].get(str(f["nodo"]), 0)} if opt else {})} for f in r["reparto"]]),
        hide_index=True, width="stretch")
