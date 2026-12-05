"""Correctitud de V3 (efecto de vecinos): docs/03_variantes.md, sección V3."""
import itertools
import json
import os
import random

import pytest

from ada.casos_red import caso_red_sintetico, leer_caso_red
from ada.config import Supuestos
from ada.generadores import instancia_vecinos
from ada.parte1.voraz import voraz_heap
from ada.solucion_red import resolver_caso_red
from ada.utilidades import UtilidadConTope, UtilidadLog, UtilidadRaiz
from ada.variantes.vecinos import (cota_superior_continua, entradas_efectivas, exacto_vecinos, mejorar_transferencias,
                                   repartos_a_probar, resolver_caso_red_v3, utilidad_vecinos, voraz_vecinos)

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Contraejemplo de la sección V3.4: triángulo, α = 1/2, B = 2.
A_CE = [1, 2, 2]
VECINOS_CE = [[(1, 1.0), (2, 1.0)], [(0, 1.0), (2, 0.5)], [(0, 1.0), (1, 0.5)]]


def _pequena(semilla):
    rng = random.Random(semilla)
    k = rng.randint(1, 5)
    inst = instancia_vecinos(k, rng.uniform(0, k - 1), rng.randint(0, 12), rng.choice([0.1, 0.5, 1.0, 2.0]),
                             semilla=semilla)
    r = [rng.randint(0, 6) for _ in range(k)]
    return inst, r


def _enumerar(a, vecinos, alpha, r, B):
    """Juez independiente: prueba TODOS los repartos con Σ x <= B (no asume monotonía)."""
    mejor = -1.0
    for x in itertools.product(*[range(ri + 1) for ri in r]):
        if sum(x) <= B:
            mejor = max(mejor, utilidad_vecinos(x, a, vecinos, alpha))
    return mejor


def test_alpha_cero_coincide_con_el_voraz_de_la_parte1():
    for s in range(100):
        inst, r = _pequena(s)
        utilidades = [UtilidadConTope(UtilidadLog(ai), ri) for ai, ri in zip(inst.a, r)]
        x_base, v_base = voraz_heap(utilidades, inst.B)
        x, v = voraz_vecinos(inst.a, inst.vecinos, 0.0, r, inst.B)
        assert x == x_base and v == v_base


def test_sin_aristas_coincide_con_la_parte1_aunque_alpha_sea_grande():
    inst = instancia_vecinos(8, 0, 20, 5.0, semilla=1, r=6)
    x_base, _ = voraz_heap([UtilidadConTope(UtilidadLog(ai), 6) for ai in inst.a], 20)
    assert voraz_vecinos(inst.a, inst.vecinos, inst.alpha, inst.r, inst.B)[0] == x_base


def test_respeta_presupuesto_y_saldos():
    for s in range(200):
        inst, r = _pequena(s)
        x, v = voraz_vecinos(inst.a, inst.vecinos, inst.alpha, r, inst.B)
        assert sum(x) <= inst.B
        assert all(isinstance(xi, int) and 0 <= xi <= ri for xi, ri in zip(x, r))
        assert sum(x) == min(inst.B, sum(r))            # toda unidad aporta: usa todo lo que puede
        assert v == pytest.approx(utilidad_vecinos(x, inst.a, inst.vecinos, inst.alpha))


def test_exacto_coincide_con_enumerar_todo_y_el_voraz_cumple_la_cota():
    for s in range(150):
        inst, r = _pequena(s)
        x_opt, v_opt = exacto_vecinos(inst.a, inst.vecinos, inst.alpha, r, inst.B)
        assert v_opt == pytest.approx(_enumerar(inst.a, inst.vecinos, inst.alpha, r, inst.B))
        assert v_opt == pytest.approx(utilidad_vecinos(x_opt, inst.a, inst.vecinos, inst.alpha))
        _, v = voraz_vecinos(inst.a, inst.vecinos, inst.alpha, r, inst.B)
        m = min(inst.B, sum(r))
        cota = 1 - (1 - 1 / m) ** m if m else 1.0      # Teorema V3.1
        assert v <= v_opt + 1e-9
        assert v >= cota * v_opt - 1e-9


def test_cota_continua_no_baja_del_optimo_entero():
    for s in range(60):
        inst, r = _pequena(s)
        v_opt = exacto_vecinos(inst.a, inst.vecinos, inst.alpha, r, inst.B)[1]
        cota = cota_superior_continua(inst.a, inst.vecinos, inst.alpha, r, inst.B, iteraciones=200)
        assert cota >= v_opt - 1e-9


def test_contraejemplo_de_la_seccion_v3_4():
    x, v = voraz_vecinos(A_CE, VECINOS_CE, 0.5, [2, 2, 2], 2)
    x_opt, v_opt = exacto_vecinos(A_CE, VECINOS_CE, 0.5, [2, 2, 2], 2)
    assert x == [2, 0, 0] and v == pytest.approx(3.8712, abs=1e-4)
    assert x_opt == [0, 1, 1] and v_opt == pytest.approx(3.9369, abs=1e-4)
    # la búsqueda local por transferencias no sale del óptimo local del voraz
    assert mejorar_transferencias(x, A_CE, VECINOS_CE, 0.5, [2, 2, 2])[0] == [2, 0, 0]


def test_entradas_efectivas_del_ejemplo():
    assert entradas_efectivas([0, 1, 1], VECINOS_CE, 0.5) == [1.0, 1.25, 1.25]


def test_rendimientos_decrecientes_lema_v3_2():
    rng = random.Random(5)
    for s in range(100):
        inst, r = _pequena(s)
        k = inst.N
        x = [rng.randint(0, 3) for _ in range(k)]
        x2 = [xi + rng.randint(0, 3) for xi in x]
        for j in range(k):
            e = [int(i == j) for i in range(k)]
            g = (utilidad_vecinos([a + b for a, b in zip(x, e)], inst.a, inst.vecinos, inst.alpha)
                 - utilidad_vecinos(x, inst.a, inst.vecinos, inst.alpha))
            g2 = (utilidad_vecinos([a + b for a, b in zip(x2, e)], inst.a, inst.vecinos, inst.alpha)
                  - utilidad_vecinos(x2, inst.a, inst.vecinos, inst.alpha))
            assert g > 0 and g2 <= g + 1e-12


def test_reevaluacion_perezosa_igual_al_voraz_que_recalcula_todo():
    """El voraz perezoso elige en cada unidad un nodo de ganancia máxima (sección V3.6)."""
    for s in range(100):
        inst, r = _pequena(s)
        traza = []
        voraz_vecinos(inst.a, inst.vecinos, inst.alpha, r, inst.B, traza=traza)
        x = [0] * inst.N
        for p in traza:
            base = utilidad_vecinos(x, inst.a, inst.vecinos, inst.alpha)
            ganancias = [utilidad_vecinos([xi + (i == j) for i, xi in enumerate(x)], inst.a, inst.vecinos,
                                          inst.alpha) - base for j in range(inst.N) if x[j] < r[j]]
            assert p["ganancia_marginal"] == pytest.approx(max(ganancias))
            x[p["nodo"]] += 1


def test_casos_limite():
    assert voraz_vecinos([], [], 0.5, [], 10) == ([], 0.0)
    assert voraz_vecinos([3, 4], [[(1, 1.0)], [(0, 1.0)]], 0.5, [5, 5], 0) == ([0, 0], 0.0)
    assert voraz_vecinos([3, 4], [[(1, 1.0)], [(0, 1.0)]], 0.5, [0, 0], 10) == ([0, 0], 0.0)
    assert voraz_vecinos([3, 4], [[(1, 1.0)], [(0, 1.0)]], 0.5, [2, 1], 10)[0] == [2, 1]
    assert repartos_a_probar([], 5) == 1 and exacto_vecinos([], [], 0.5, [], 5) == ([], 0.0)


def test_generador_reproducible_y_con_grado_controlado():
    a = instancia_vecinos(60, 6, 30, 0.5, semilla=4)
    assert a == instancia_vecinos(60, 6, 30, 0.5, semilla=4)
    assert a.grado_promedio == pytest.approx(6.0)
    assert instancia_vecinos(5, 10, 3, 0.5).grado_promedio == 4      # se satura en el grafo completo
    assert all(j != i for i, vs in enumerate(a.vecinos) for j, _ in vs)


def test_caso_profesora_con_alpha_cero_reproduce_la_solucion_base():
    from ada.solucion_red import resolver_caso_red
    with open(os.path.join(RAIZ, "casos", "profesora", "entrada_G2_red_15_nodos.json"), encoding="utf-8") as fh:
        caso = leer_caso_red(json.load(fh))
    base = resolver_caso_red(caso, con_optimo=False)
    v3 = resolver_caso_red_v3(caso, 0.0, con_optimo=False)
    assert [[(p["nodo"], p["unidades"]) for p in r["reparto"]] for r in v3["rondas"]] == \
           [[(p["nodo"], p["unidades"]) for p in r["reparto"]] for r in base["rondas"]]
    assert v3["utilidad_reparto_total"] == pytest.approx(base["utilidad_reparto_total"])


@pytest.mark.parametrize("alpha", [0.25, 1.0])
def test_caso_con_vecinos_verifica_todo_y_se_serializa(alpha):
    datos = caso_red_sintetico("v3_prueba", N=10, T=3, k=4, B=12, P=20, R=10, densidad=0.6, semilla=3)
    res = resolver_caso_red_v3(leer_caso_red(datos), alpha)
    assert res["variante"] == "V3" and res["alpha"] == alpha and res["cumple_todo"]
    for r in res["rondas"]:
        assert sum(p["unidades"] for p in r["reparto"]) <= 12
        assert r["optimo_reparto"] is not None
        assert r["utilidad_reparto"] <= r["optimo_reparto"]["valor"] + 1e-9
        assert all("entrada_efectiva" in p for p in r["reparto"])
        assert all("efecto_vecinos" in p for p in r["traza_reparto"])
    assert all(p["usado"] <= p["tope"] for p in res["presupuesto_usado"])
    json.dumps(res)


def test_rechaza_alpha_negativo():
    datos = caso_red_sintetico("v3_prueba", N=6, T=1, k=3, B=5, P=20, semilla=1)
    with pytest.raises(ValueError, match="alpha"):
        resolver_caso_red_v3(leer_caso_red(datos), -0.1)


def _reparto(res):
    return [[(p["nodo"], p["unidades"]) for p in r["reparto"]] for r in res["rondas"]]


def test_respeta_la_utilidad_de_los_supuestos():
    """Con uᵢ = aᵢ·√x (ada/config.py), V3 usa g(y) = √y: con α = 0 es la base, con α > 0 sigue verificando."""
    raiz = Supuestos(utilidad_reparto=UtilidadRaiz)
    caso = leer_caso_red(caso_red_sintetico("v3_raiz", N=10, T=3, k=4, B=12, P=20, R=10, densidad=0.6, semilla=3))
    base = resolver_caso_red(caso, con_optimo=False, supuestos=raiz)
    v3 = resolver_caso_red_v3(caso, 0.0, con_optimo=False, supuestos=raiz)
    assert _reparto(v3) == _reparto(base)
    assert v3["utilidad_reparto_total"] == pytest.approx(base["utilidad_reparto_total"])
    res = resolver_caso_red_v3(caso, 0.5, supuestos=raiz)
    assert res["cumple_todo"] and "√yᵢ" in res["supuestos"][-3]
    for r in res["rondas"]:
        a = {i: caso.a[caso.ids.index(i)] for i in r["seleccion"]}
        assert all(p["utilidad"] == pytest.approx(a[p["nodo"]] * p["entrada_efectiva"] ** 0.5) for p in r["reparto"])
        assert (1 - 1 / 2.718281828) * r["optimo_reparto"]["valor"] <= r["utilidad_reparto"] + 1e-9
        assert r["utilidad_reparto"] <= r["optimo_reparto"]["valor"] + 1e-9


def test_sin_tope_por_nodo_como_la_base():
    """Con exigir_tope=False el saldo no limita: V3 con α = 0 coincide con la base sin tope."""
    sin_tope = Supuestos(exigir_tope=False)
    caso = leer_caso_red(caso_red_sintetico("v3_tope", N=8, T=4, k=3, B=10, P=20, R=6, densidad=0.6, semilla=5))
    base = resolver_caso_red(caso, con_optimo=False, supuestos=sin_tope)
    v3 = resolver_caso_red_v3(caso, 0.0, con_optimo=False, supuestos=sin_tope)
    assert _reparto(v3) == _reparto(base) and v3["verificacion_global"] == [] and v3["cumple_todo"]
    assert any(p["usado"] > p["tope"] for p in v3["presupuesto_usado"])     # el tope de verdad no se exigió


# --- Evidencia por caso (issue #33): experimentos.casos con --variante V3 ---------------------------

def _leer(nombre):
    with open(os.path.join(RAIZ, "casos", *nombre), encoding="utf-8") as fh:
        return json.load(fh)


def _csv(ruta):
    import csv
    with open(ruta, encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def test_garantia_del_teorema_en_cada_ronda():
    """Cada ronda trae la fila de la garantía; se cumple con óptimo y sin él."""
    from ada.variantes.vecinos import garantia_teorema
    assert garantia_teorema([5, 5], 0) == {"m": 0, "cota": 1.0}
    assert garantia_teorema([1, 1], 10)["m"] == 2 and garantia_teorema([1, 1], 10)["cota"] == pytest.approx(0.75)
    caso = leer_caso_red(_leer(["propios", "propio_v3_nodos_aislados.json"]))
    for con_optimo in (True, False):
        res = resolver_caso_red_v3(caso, 0.5, con_optimo=con_optimo)
        filas = [v for r in res["rondas"] for v in r["verificaciones"] if "garantía V3" in v["restriccion"]]
        assert len(filas) == len(res["rondas"]) and all(v["cumple"] for v in filas) and res["cumple_todo"]
        assert all(("U(x)/OPT" in v["detalle"]) == con_optimo for v in filas)


def test_ejecutar_caso_v3_con_alpha_cero_es_la_base():
    from experimentos.casos import ejecutar_caso
    datos = _leer(["profesora", "entrada_G2_red_15_nodos.json"])
    base = ejecutar_caso(datos, con_optimo=False)
    v3 = ejecutar_caso(datos, con_optimo=False, variante="V3", alpha=0.0)
    assert v3["variante"] == "V3" and v3["alpha"] == 0.0
    assert _reparto(v3) == _reparto(base)
    assert [r["seleccion"] for r in v3["rondas"]] == [r["seleccion"] for r in base["rondas"]]


def test_nodos_sin_vecinos_tienen_entrada_igual_a_sus_unidades():
    from experimentos.casos import ejecutar_caso
    datos = _leer(["propios", "propio_v3_nodos_aislados.json"])
    con_aristas = {e["u"] for e in datos["grafo"]} | {e["v"] for e in datos["grafo"]}
    res = ejecutar_caso(datos, variante="V3", alpha=1.0)
    aislados = 0
    for r in res["rondas"]:
        for p in r["reparto"]:
            if p["nodo"] not in con_aristas:
                aislados += 1
                assert p["entrada_efectiva"] == p["unidades"]
    assert aislados > 0 and res["cumple_todo"]


def test_grafo_sin_aristas_da_el_reparto_base_con_cualquier_alpha():
    from experimentos.casos import ejecutar_caso
    datos = _leer(["propios", "propio_07_sin_aristas.json"])
    base = ejecutar_caso(datos, con_optimo=False)
    for alpha in (0.5, 2.0):
        assert _reparto(ejecutar_caso(datos, con_optimo=False, variante="V3", alpha=alpha)) == _reparto(base)


def test_guardar_evidencia_v3_escribe_los_csv(tmp_path):
    from experimentos.casos import ejecutar_caso
    from experimentos.evidencia import fila_resumen, guardar_evidencia
    datos = _leer(["profesora", "entrada_G2_red_15_nodos.json"])
    res = ejecutar_caso(datos, variante="V3", alpha=0.5)
    guardar_evidencia(datos, res, str(tmp_path))
    traza = _csv(tmp_path / "traza_reparto.csv")
    assert {"reevaluaciones", "efecto_vecinos"} <= set(traza[0]) and traza[0]["efecto_vecinos"]
    assert sum(1 for f in traza if f["ronda"] == "1") <= res["B"]
    assert "entrada_efectiva" in _csv(tmp_path / "reparto.csv")[0]
    v3 = _csv(tmp_path / "reparto_v3.csv")
    assert len(v3) == res["T"]
    for f, r in zip(v3, res["rondas"]):
        assert float(f["U_voraz"]) == pytest.approx(r["utilidad_reparto"])
        assert float(f["cota_teorema"]) <= float(f["voraz_sobre_optimo"]) <= 1 + 1e-9
        assert float(f["ganancia_por_ver_vecinos"]) >= -1e-9
    assert any("garantía V3" in f["restriccion"] for f in _csv(tmp_path / "verificacion.csv"))
    assert fila_resumen(res)["alpha"] == 0.5


def test_v3_rechaza_el_formato_provisional_y_variantes_desconocidas():
    from experimentos.casos import ejecutar_caso
    with open(os.path.join(RAIZ, "casos", "ejemplos", "caso_01_pequeno.json"), encoding="utf-8") as fh:
        provisional = json.load(fh)
    with pytest.raises(ValueError, match="V3 requiere"):
        ejecutar_caso(provisional, variante="V3")
    with pytest.raises(ValueError, match="'base', 'V2' o 'V3'"):
        ejecutar_caso(_leer(["profesora", "entrada_G2_red_15_nodos.json"]), variante="V4")
