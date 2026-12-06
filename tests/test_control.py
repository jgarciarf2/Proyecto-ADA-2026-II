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
