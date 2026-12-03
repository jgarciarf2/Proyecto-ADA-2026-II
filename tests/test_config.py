"""Cambios que se pueden pedir en vivo: supuestos (ada/config.py), nombres de campos y V2 con A/B."""
import json

import pytest

from ada import casos_red
from ada.casos_red import caso_red_sintetico, es_formato_red, leer_caso_red
from ada.config import Supuestos
from ada.parte2.influencia import SUMA
from ada.solucion_red import resolver_caso_red
from ada.utilidades import UtilidadRaiz
from ada.variantes.rondas import resolver_caso_red_v2


def _caso(**cambios):
    args = dict(N=9, T=3, k=3, B=12, P=10, R=6, densidad=0.6, semilla=11)
    return leer_caso_red(caso_red_sintetico("prueba", **{**args, **cambios}))


def test_otra_utilidad_de_reparto():
    res = resolver_caso_red(_caso(), supuestos=Supuestos(utilidad_reparto=UtilidadRaiz))
    assert res["cumple_todo"]
    assert "√x" in res["supuestos"][0]
    assert res["utilidad_reparto_total"] != resolver_caso_red(_caso())["utilidad_reparto_total"]


@pytest.mark.parametrize("seleccion", ["ganancia", "A", "B"])
def test_otra_utilidad_conjunta_en_todos_los_algoritmos(seleccion):
    caso = _caso()
    res = resolver_caso_red(caso, seleccion=seleccion, supuestos=Supuestos(conjunta=SUMA))
    assert res["cumple_todo"]
    for r in res["rondas"]:
        suma = sum(caso.a[caso.ids.index(i)] for i in r["seleccion"])
        assert r["utilidad_conjunta"] == pytest.approx(suma)
        assert r["utilidad_conjunta"] <= r["optimo"]["valor"] + 1e-9


def test_quitar_restricciones():
    caso = _caso(k=2, P=3, R=2)
    base = resolver_caso_red(caso)
    libre = resolver_caso_red(caso, supuestos=Supuestos(exigir_cupo=False, exigir_costos=False,
                                                        exigir_tope=False))
    assert libre["cumple_todo"] and libre["verificacion_global"] == []
    assert all(len(r["seleccion"]) == caso.N for r in libre["rondas"])
    assert libre["utilidad_conjunta_total"] > base["utilidad_conjunta_total"]


def test_casos_con_otros_nombres_de_campos(monkeypatch):
    original = caso_red_sintetico("prueba", N=6, T=2, k=2, B=5, P=8, semilla=3)
    texto = json.dumps(original).replace("coeficiente_utilidad", "coef").replace("peso_influencia", "peso")
    otro = json.loads(texto.replace('"nodos"', '"vertices"'))
    for clave, nombre in {"a": "coef", "w": "peso", "nodos": "vertices"}.items():
        monkeypatch.setitem(casos_red.CAMPOS, clave, nombre)
    assert es_formato_red(otro)
    leido = leer_caso_red(otro)
    monkeypatch.undo()
    assert leido == leer_caso_red(original)


@pytest.mark.parametrize("seleccion", ["A", "B"])
def test_v2_combinada_con_v1(seleccion):
    caso = _caso()
    res = resolver_caso_red_v2(caso, 0, seleccion=seleccion)
    base = resolver_caso_red(caso, seleccion=seleccion)
    assert res["cumple_todo"] and res["seleccion"] == base["seleccion"]
    assert [r["seleccion"] for r in res["rondas"]] == [r["seleccion"] for r in base["rondas"]]


def test_v2_con_algoritmo_desconocido():
    with pytest.raises(ValueError):
        resolver_caso_red_v2(_caso(), 0.2, seleccion="C")
