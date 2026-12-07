"""V2 con política de gasto (uniforme / concentrado): presupuesto total, arrastre y reproducibilidad."""
import json

import pytest

from ada.casos_red import caso_red_sintetico, leer_caso_red
from ada.variantes.rondas import POLITICAS, presupuesto_base, resolver_caso_red_v2
from experimentos.casos import ejecutar_caso


def _caso(B=40, T=4, N=10, R=100):
    datos = caso_red_sintetico("pol", N=N, T=T, k=4, B=B, P=40, R=R, densidad=0.5, semilla=5)
    return leer_caso_red(datos), datos


@pytest.mark.parametrize("politica", POLITICAS)
@pytest.mark.parametrize("B,T", [(40, 4), (41, 4), (7, 5), (3, 6), (0, 3), (100, 1)])
def test_lo_asignado_suma_exactamente_B(politica, B, T):
    base = presupuesto_base(B, T, politica)
    assert len(base) == T and sum(base) == B and min(base) >= 0


def test_forma_de_cada_politica():
    assert presupuesto_base(41, 4, "uniforme") == [10, 10, 10, 11]
    assert presupuesto_base(40, 4, "concentrado") == [16, 12, 8, 4]       # pesos 4, 3, 2, 1
    assert presupuesto_base(41, 4, "concentrado") == [17, 12, 8, 4]       # el resto va a la ronda 1


def test_politica_desconocida():
    with pytest.raises(ValueError, match="politica"):
        presupuesto_base(10, 3, "otra")
    with pytest.raises(ValueError, match="politica"):
        resolver_caso_red_v2(_caso()[0], 0.0, politica="otra")


@pytest.mark.parametrize("politica", POLITICAS)
def test_el_arrastre_pasa_lo_no_gastado_a_la_ronda_siguiente(politica):
    caso, _ = _caso(B=60, R=3)          # topes muy chicos: casi siempre sobra presupuesto
    res = resolver_caso_red_v2(caso, 0.3, semilla_fallas=4, con_optimo=False, politica=politica)
    pres = [r["presupuesto"] for r in res["rondas"]]
    assert any(p["arrastrado"] > 0 for p in pres), "la prueba necesita que sobre algo"
    previo = 0
    for p in pres:
        assert p["arrastre_recibido"] == previo
        assert p["asignado"] == p["base"] + previo
        assert p["gastado"] + p["arrastrado"] == p["asignado"]
        previo = p["arrastrado"]
    assert sum(p["gastado"] for p in pres) <= caso.B
    assert res["cumple_todo"] and res["B"] == 60


@pytest.mark.parametrize("politica", POLITICAS)
def test_con_q_cero_y_saldo_de_sobra_se_gasta_todo(politica):
    caso, _ = _caso(B=40, R=100)
    res = resolver_caso_red_v2(caso, 0.0, con_optimo=False, politica=politica)
    assert sum(r["presupuesto"]["gastado"] for r in res["rondas"]) == 40
    assert res["rondas"][-1]["presupuesto"]["arrastrado"] == 0


@pytest.mark.parametrize("politica", POLITICAS)
def test_la_semilla_reproduce_el_resultado(politica):
    caso, _ = _caso()

    def sin_tiempos(o):
        if isinstance(o, dict):
            return {k: sin_tiempos(v) for k, v in o.items() if k != "tiempo_s"}
        return [sin_tiempos(v) for v in o] if isinstance(o, list) else o

    a = resolver_caso_red_v2(caso, 0.3, semilla_fallas=11, con_optimo=False, politica=politica)
    b = resolver_caso_red_v2(caso, 0.3, semilla_fallas=11, con_optimo=False, politica=politica)
    assert sin_tiempos(a) == sin_tiempos(b)


def test_sin_politica_todo_sigue_igual():
    caso, _ = _caso(B=8)
    res = resolver_caso_red_v2(caso, 0.3, semilla_fallas=2, con_optimo=False)
    assert "politica" not in res and all("presupuesto" not in r for r in res["rondas"])
    assert all(sum(x["unidades"] for x in r["reparto"]) <= 8 for r in res["rondas"])


def test_la_politica_solo_vale_con_v2_y_formato_de_red():
    _, datos = _caso()
    with pytest.raises(ValueError, match="politica"):
        ejecutar_caso(datos, politica="uniforme")
    res = ejecutar_caso(json.loads(json.dumps(datos)), variante="V2", politica="concentrado",
                        probabilidad_falla=0.1, con_optimo=False)
    assert res["politica"] == "concentrado" and res["cumple_todo"]
