"""V3 de la profesora (casos/profesora/variante_3.json): subcasos aditivo y competencia."""
import copy
import json
import os
import random
from itertools import product

import pytest

from ada.casos import CasoInvalido
from ada.casos_v3 import subcasos
from ada.casos_variantes import leer_caso_variante
from ada.parte1.dp import exacto_dp
from ada.parte1.voraz import voraz_heap
from ada.solucion_variantes import resolver_caso_variante
from ada.utilidades import UtilidadConTope, UtilidadTabla
from ada.variantes import vecinos_tabla as v3

ARCHIVO = os.path.join(os.path.dirname(__file__), "..", "casos", "profesora", "variante_3.json")


def _sub(modo):
    with open(ARCHIVO, encoding="utf-8") as fh:
        return {s["caso"].rsplit("__", 1)[1]: s for s in subcasos(json.load(fh))}[modo]


def _resolver(modo):
    caso = leer_caso_variante(_sub(modo))
    return caso, resolver_caso_variante(caso)


def test_aditivo_el_voraz_es_optimo_y_ver_vecinos_mejora():
    caso, res = _resolver("aditivo")
    r = res["rondas"][0]
    assert res["cumple_todo"] and r["seleccion"] == caso.ids          # participan todos
    assert r["utilidad_reparto"] == r["optimo_reparto"]["valor"] == 118
    assert r["reparto_sin_vecinos"]["valor"] == 116
    assert sum(f["unidades"] for f in r["reparto"]) == caso.B


def test_aditivo_el_reordenamiento_da_la_misma_utilidad():
    """Σⱼ vⱼ(xⱼ) con vⱼ = uⱼ + γ·grado·h es la doble suma original, para cualquier reparto."""
    caso = leer_caso_variante(_sub("aditivo"))
    azar = random.Random(3)
    for _ in range(50):
        x = [azar.randint(0, 3) for _ in caso.ids]
        separable = sum(v3.tabla_aditiva(t, caso.h, caso.gamma, len(caso.vecinos[i]))[x[i]]
                        for i, t in enumerate(caso.tablas))
        assert separable == pytest.approx(v3.utilidad_aditiva(x, caso.tablas, caso.h, caso.vecinos, caso.gamma))


def test_aditivo_voraz_igual_a_dp_en_instancias_al_azar():
    azar = random.Random(11)
    for _ in range(100):
        N, B = azar.randint(1, 6), azar.randint(0, 10)
        tablas = [_concava(azar) for _ in range(N)]
        h, gamma = _concava(azar), azar.choice([0, 0.5, 1, 2])
        grados = [azar.randint(0, N - 1) for _ in range(N)]
        u = [UtilidadConTope(UtilidadTabla(v3.tabla_aditiva(t, h, gamma, g)), 3) for t, g in zip(tablas, grados)]
        assert voraz_heap(u, B)[1] == pytest.approx(exacto_dp(u, B)[1])


def test_competencia_el_voraz_no_llega_al_optimo():
    caso, res = _resolver("competencia")
    r = res["rondas"][0]
    assert res["cumple_todo"]
    assert r["utilidad_reparto"] == 16 and r["optimo_reparto"]["valor"] == 18
    assert r["optimo_reparto"]["reparto"]["N09"] == 2
    assert r["reparto_sin_vecinos"]["valor"] == 0        # N09 y N10 son vecinos y se anulan


def test_competencia_exacto_contra_enumeracion_propia():
    caso = leer_caso_variante(_sub("competencia"))
    mejor = max(v3.utilidad_competencia(x, caso.tablas, caso.vecinos, caso.gamma)
                for x in product(range(3), repeat=caso.N) if sum(x) <= caso.B)
    assert v3.exacto_competencia(caso.tablas, caso.vecinos, caso.gamma, caso.presupuesto_nodo, caso.B)[1] == mejor


def test_competencia_el_voraz_para_si_nada_aporta():
    tablas, vecinos = [[0, 5, 6], [0, 5, 6]], [[1], [0]]
    x, U = v3.voraz_competencia(tablas, vecinos, 2.0, [2, 2], 3)
    assert U == v3.utilidad_competencia(x, tablas, vecinos, 2.0) == 6 and sum(x) == 2


def test_heuristica_llega_a_9_en_el_control_de_la_guia():
    """Control de la segunda entrega: dos vecinos, γ = 1, B = 2, uA = (0, 6, 7), uB = (0, 5, 9)."""
    tablas, vecinos, r = [[0, 6, 7], [0, 5, 9]], [[1], [0]], [2, 2]
    assert v3.voraz_competencia(tablas, vecinos, 1, r, 2) == ([2, 0], 7)
    traza = []
    x, U, origen = v3.heuristica_competencia(tablas, vecinos, 1, r, 2, traza=traza)
    assert (x, U, origen) == ([0, 2], 9, 1)
    assert v3.exacto_competencia(tablas, vecinos, 1, r, 2) == ([0, 2], 9)
    assert [p["nodo"] for p in traza] == [1, 1] and traza[-1]["utilidad_acumulada"] == 9


def test_heuristica_en_el_caso_de_la_profesora():
    caso = leer_caso_variante(_sub("competencia"))
    res = resolver_caso_variante(caso, heuristica_v3=True)
    r = res["rondas"][0]
    assert res["cumple_todo"] and res["reparto_v3"] == "heurística"
    assert r["utilidad_reparto"] == r["optimo_reparto"]["valor"] == 18
    assert r["voraz_reparto"]["valor"] == 16 and r["heuristica"]["gana"] == "todo a N09"
    assert sum(p["ganancia_marginal"] for p in r["traza_reparto"]) == 18


def test_heuristica_no_cambia_el_aditivo():
    caso = leer_caso_variante(_sub("aditivo"))
    con, sin = resolver_caso_variante(caso, heuristica_v3=True), resolver_caso_variante(caso)
    assert "reparto_v3" not in con
    assert con["rondas"][0]["reparto"] == sin["rondas"][0]["reparto"]


@pytest.mark.parametrize("hojas", [2, 4, 8])
def test_heuristica_sin_garantia_en_una_estrella(hojas):
    """Centro con u = (0, 3) y hojas con u = (0, 2), B = hojas: heurística 3, óptimo 2·hojas (§V3.16)."""
    tablas = [[0, 3]] + [[0, 2]] * hojas
    vecinos = [list(range(1, hojas + 1))] + [[0]] * hojas
    r, B = [1] * (hojas + 1), hojas
    assert v3.heuristica_competencia(tablas, vecinos, 1, r, B)[1] == 3
    assert v3.exacto_competencia(tablas, vecinos, 1, r, B)[1] == 2 * hojas     # razón 3 / (2·hojas) -> 0


def test_heuristica_entre_el_voraz_y_el_optimo_en_instancias_al_azar():
    azar = random.Random(23)
    for _ in range(200):
        N, B, gamma = azar.randint(1, 5), azar.randint(0, 5), azar.choice([0.5, 1, 2])
        tablas = [_concava(azar) for _ in range(N)]
        vecinos = [[] for _ in range(N)]
        for i in range(N):
            for j in range(i + 1, N):
                if azar.random() < 0.5:
                    vecinos[i].append(j); vecinos[j].append(i)
        r = [azar.randint(0, 3) for _ in range(N)]
        voraz = v3.voraz_competencia(tablas, vecinos, gamma, r, B)[1]
        traza = []
        x, U, _ = v3.heuristica_competencia(tablas, vecinos, gamma, r, B, traza=traza)
        optimo = v3.exacto_competencia(tablas, vecinos, gamma, r, B)[1]
        assert voraz - 1e-9 <= U <= optimo + 1e-9
        assert U == pytest.approx(v3.utilidad_competencia(x, tablas, vecinos, gamma))
        assert sum(x) <= B and all(xi <= ri for xi, ri in zip(x, r))
        assert sum(p["ganancia_marginal"] for p in traza) == pytest.approx(U)


def test_valor_interpola_y_satura():
    assert v3.valor([0, 4, 6], 0.5) == 2 and v3.valor([0, 4, 6], 7) == 6


@pytest.mark.parametrize("cambio, mensaje", [
    (lambda d: d.update(h=[0, 1, 5]), "cóncava"),
    (lambda d: d["grafo"].append({"u": "N01", "v": "N99"}), "arista"),
    (lambda d: d["parametros"].update(gamma=-1), "gamma"),
])
def test_v3_valida_la_entrada(cambio, mensaje):
    datos = copy.deepcopy(_sub("aditivo"))
    cambio(datos)
    with pytest.raises(CasoInvalido, match=mensaje):
        leer_caso_variante(datos)


def _concava(azar):
    difs = sorted((azar.randint(0, 6) for _ in range(3)), reverse=True)
    return [0, difs[0], difs[0] + difs[1], sum(difs)]
