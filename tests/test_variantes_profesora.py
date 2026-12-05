"""Casos de variantes de la profesora (casos/profesora/variante_*.json): V1 y V2 con cobertura; V3 en test_v3_profesora.py."""
import copy
import json
import os
from itertools import combinations

import pytest

from ada.casos import CasoInvalido
from ada.casos_v3 import subcasos
from ada.casos_variantes import es_formato_variante, leer_caso_variante
from ada.parte2.cobertura import EstadoCobertura, f
from ada.solucion_variantes import resolver_caso_variante
from experimentos.casos import ejecutar_caso

CARPETA = os.path.join(os.path.dirname(__file__), "..", "casos", "profesora")


def _datos(nombre):
    with open(os.path.join(CARPETA, f"{nombre}.json"), encoding="utf-8") as fh:
        return json.load(fh)


def test_estado_cobertura_da_la_ganancia_de_f():
    conjuntos = [frozenset("abc"), frozenset("cd"), frozenset("e")]
    pesos = {e: 1 for e in "abcde"}
    estado = EstadoCobertura(conjuntos, pesos)
    estado.agregar(0)
    assert estado.ganancia(1) == f([0, 1], conjuntos, pesos) - f([0], conjuntos, pesos) == 1


@pytest.mark.parametrize("seleccion", ["ganancia", "A", "B"])
def test_v1_llega_al_optimo_y_respeta_w(seleccion):
    caso = leer_caso_variante(_datos("variante_1"))
    ronda = resolver_caso_variante(caso, seleccion=seleccion)["rondas"][0]
    S = [caso.ids.index(n) for n in ronda["seleccion"]]
    assert sum(caso.costos[i] for i in S) <= caso.P == 12
    # óptimo calculado aparte: todos los grupos que caben en W
    optimo = max(f(G, caso.conjuntos, caso.pesos) for r in range(caso.N + 1)
                 for G in combinations(range(caso.N), r) if sum(caso.costos[i] for i in G) <= caso.P)
    assert ronda["utilidad_conjunta"] == ronda["optimo"]["valor"] == optimo == 12
    assert ronda["cumple_todo"]


def test_v1_a_y_b_registran_su_garantia():
    for seleccion, cota in (("A", "(1 − 1/e)/2"), ("B", "1 − 1/e")):
        res = resolver_caso_variante(leer_caso_variante(_datos("variante_1")), seleccion=seleccion)
        garantia = [v for v in res["rondas"][0]["verificaciones"] if "garantía V1" in v["restriccion"]]
        assert len(garantia) == 1 and garantia[0]["cumple"] and cota in garantia[0]["detalle"]


def test_v2_usa_las_fallas_fijadas_y_las_tablas():
    res = resolver_caso_variante(leer_caso_variante(_datos("variante_2")))
    assert res["variante"] == "V2" and res["cumple_todo"]
    esperado = [(["N01", "N02", "N03", "N04"], 30, 30, {"N09", "N10"}),
                (["N05", "N06", "N07", "N08"], 14, 232, {"N01", "N02", "N03", "N04", "N10"}),
                (["N10", "N09"], 7, 127, {"N01", "N02", "N03", "N04"})]
    for r, (S, valor_f, valor_u, caidos) in zip(res["rondas"], esperado):
        assert r["seleccion"] == S and set(r["caidos"]) == caidos
        assert r["utilidad_conjunta"] == r["optimo"]["valor"] == valor_f
        assert r["utilidad_reparto"] == valor_u
    usado = {p["nodo"]: p["usado"] for p in res["presupuesto_usado"]}
    assert all(usado[p["nodo"]] <= p["tope"] for p in res["presupuesto_usado"])


def test_v2_rechaza_a_y_b_porque_no_hay_costos():
    with pytest.raises(ValueError, match="no tiene costos"):
        resolver_caso_variante(leer_caso_variante(_datos("variante_2")), seleccion="A")


@pytest.mark.parametrize("cambio, mensaje", [
    (lambda d: d["fallas"]["por_ronda"].pop(), "rondas"),
    (lambda d: d["fallas"]["por_ronda"][0].append("N99"), "ids de nodos"),
    (lambda d: d["nodos"][4].update(utilidad=[0, 10, 30, 31]), "cóncava"),
    (lambda d: d["nodos"][0].pop("cubre"), "cubre"),
])
def test_v2_valida_la_entrada(cambio, mensaje):
    datos = copy.deepcopy(_datos("variante_2"))
    cambio(datos)
    with pytest.raises(CasoInvalido, match=mensaje):
        leer_caso_variante(datos)


def test_v3_el_archivo_completo_se_separa_en_subcasos():
    datos = _datos("variante_3")
    assert es_formato_variante(datos)
    with pytest.raises(CasoInvalido, match="dos subcasos"):
        leer_caso_variante(datos)
    assert [s["caso"] for s in subcasos(datos)] == ["variante_3__aditivo", "variante_3__competencia"]


def test_ejecutar_caso_reconoce_la_variante_del_archivo():
    assert ejecutar_caso(_datos("variante_1"), seleccion="B")["variante"] == "V1"
    with pytest.raises(ValueError, match="variante V1"):
        ejecutar_caso(_datos("variante_1"), variante="V2")


def test_v2_con_probabilidad_sigue_igual_que_antes():
    """Ampliar V2 con fallas fijadas no cambia el V2 de siempre (p y semilla en el resultado)."""
    with open(os.path.join(CARPETA, "entrada_G2_red_15_nodos.json"), encoding="utf-8") as fh:
        res = ejecutar_caso(json.load(fh), variante="V2", probabilidad_falla=0.2, semilla_fallas=7)
    assert res["probabilidad_falla"] == 0.2 and res["semilla_fallas"] == 7 and "fallas" not in res
    assert res["supuestos"][0].startswith("fallas Bernoulli")
