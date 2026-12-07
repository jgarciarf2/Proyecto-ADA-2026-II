"""Casos de control de la segunda entrega (issue #57): los números deben ser los de la guía."""
import json
import os

from ada.casos_v3 import subcasos
from experimentos.casos import ejecutar_caso
from experimentos.comun import RAIZ

CONTROL = os.path.join(RAIZ, "casos", "control")


def _leer(nombre):
    with open(os.path.join(CONTROL, nombre), encoding="utf-8") as fh:
        return json.load(fh)


def _reparto(ronda):
    return tuple(x["unidades"] for x in ronda["reparto"])


def test_control_v3_competencia_voraz_7_optimo_9():
    """Guía G2 · variante 3: γ = 1, B = 2, uA = (0, 6, 7), uB = (0, 5, 9)."""
    (sub,) = subcasos(_leer("control_v3_competencia.json"))
    ronda = ejecutar_caso(sub)["rondas"][0]
    assert _reparto(ronda) == (2, 0) and ronda["utilidad_reparto"] == 7
    assert ronda["optimo_reparto"]["reparto"] == {"A": 0, "B": 2}
    assert ronda["optimo_reparto"]["valor"] == 9
    assert ronda["cumple_todo"]


def test_control_v1_mejor_nodo_rescata_al_voraz_por_razon():
    """Guía G2 · variante 1: el algoritmo A entrega el mejor entre el voraz por razón y el mejor nodo."""
    res = ejecutar_caso(_leer("control_v1_razon_vs_mejor_nodo.json"), seleccion="A")
    ronda = res["rondas"][0]
    partes = ronda["partes_algoritmo_a"]
    assert partes["voraz_razon"] == {"seleccion": ["N01"], "valor": 1}
    assert partes["mejor_nodo"] == {"seleccion": ["N02"], "valor": 9}
    assert ronda["seleccion"] == ["N02"] and ronda["utilidad_conjunta"] == 9
    assert ronda["optimo"]["valor"] == 9
    assert ronda["garantia_v1"]["cota_texto"] == "(1 − 1/e)/2"
    assert ronda["cumple_todo"]


def test_partes_no_cambian_la_seleccion_base():
    """Sin --seleccion A no aparecen las partes: la evidencia de la solución base no cambia."""
    ronda = ejecutar_caso(_leer("control_v1_razon_vs_mejor_nodo.json"))["rondas"][0]
    assert "partes_algoritmo_a" not in ronda


def test_control_v3_competencia_heuristica_llega_a_9():
    """Guía G2 · variante 3: la heurística (mejor entre el voraz y todo a un nodo) llega al óptimo 9."""
    (sub,) = subcasos(_leer("control_v3_competencia.json"))
    ronda = ejecutar_caso(sub, heuristica_v3=True)["rondas"][0]
    assert _reparto(ronda) == (0, 2) and ronda["utilidad_reparto"] == 9
    assert ronda["voraz_reparto"] == {"valor": 7, "reparto": {"A": 2, "B": 0}}
    assert ronda["heuristica"]["gana"] == "todo a B"
    assert ronda["optimo_reparto"]["valor"] == 9
    assert ronda["cumple_todo"]


def _v2(politica):
    return ejecutar_caso(_leer("control_v2_politicas.json"), variante="V2", probabilidad_falla=0.5,
                         semilla_fallas=41, politica=politica)


def test_control_v2_ronda_1_sin_nadie_arrastra_todo():
    """Semilla 41: en la ronda 1 caen los tres nodos, nadie gasta y lo asignado pasa a la ronda 2."""
    for politica, asignados in (("uniforme", [4, 8, 4]), ("concentrado", [6, 10, 2])):
        res = _v2(politica)
        r1, r2, r3 = res["rondas"]
        assert r1["caidos"] == ["N01", "N02", "N03"] and r1["seleccion"] == []
        assert [r["presupuesto"]["asignado"] for r in res["rondas"]] == asignados
        assert r2["presupuesto"]["arrastre_recibido"] == asignados[0]
        assert sum(r["presupuesto"]["gastado"] for r in res["rondas"]) == 12
        assert r2["seleccion"] == ["N02", "N01"] and r3["seleccion"] == ["N01", "N03"]
        assert res["cumple_todo"]


def test_control_v2_uniforme_rinde_mas_que_concentrado():
    """Misma selección (f = 19,8 + 21,2 = 41) y, como u es cóncava, repartir parejo da más U."""
    uni, con = _v2("uniforme"), _v2("concentrado")
    assert abs(uni["utilidad_conjunta_total"] - 41.0) < 1e-9 and abs(con["utilidad_conjunta_total"] - 41.0) < 1e-9
    assert [x["unidades"] for x in uni["rondas"][1]["reparto"]] == [3, 5]
    assert [x["unidades"] for x in con["rondas"][1]["reparto"]] == [4, 6]
    assert round(uni["utilidad_reparto_total"], 3) == 47.030
    assert round(con["utilidad_reparto_total"], 3) == 43.425
