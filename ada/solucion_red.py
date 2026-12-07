"""
Solución base para un caso de la profesora: T rondas; en cada una se eligen los
participantes (Parte 2, utilidad de influencia) y se reparte el presupuesto de ruido
entre ellos (Parte 1), sin pasar el presupuesto total de cada nodo.

Por ronda, con N nodos, cupo k y presupuesto B:
    selección  O(N · k · N)          voraz de influencia (cada ganancia cuesta O(N))
    reparto    O(k + B log k)        voraz con montículo sobre los elegidos
    verificar  O(N · k)              recalcular f(S) y U(x)
    T_total = O(T · (N²·k + B log k))

La selección se puede cambiar con seleccion= (variante V1, docs/03_variantes.md):
    "ganancia"  voraz por ganancia (solución base de la primera entrega), O(N²·k)
    "A"         voraz por razón + mejor nodo solo, O(N²·k)
    "B"         enumeración parcial de 3 nodos, O(N⁵·k): solo para N pequeño (LIMITE_ARRANQUES_B)
"""
import time
from math import comb

from ada import config
from ada.parte1.voraz import voraz_heap
from ada.parte2.fuerza_bruta import fuerza_bruta_general, subconjuntos_a_probar
from ada.parte2.influencia import voraz_influencia
from ada.utilidades import UtilidadConTope
from ada.variantes.costos import algoritmo_a, algoritmo_b, garantia, k_max
from ada.verificacion import (_registro, todas_cumplen, verificar_reparto, verificar_seleccion,
                              verificar_valor)

LIMITE_FUERZA_BRUTA = 200_000      # subconjuntos máximos para calcular el óptimo de una ronda
LIMITE_ARRANQUES_B = 20_000        # grupos de 3 nodos máximos para el algoritmo B (N ≈ 50)
SELECCIONES = {"ganancia": "voraz por ganancia", "A": "algoritmo A (voraz por razón + mejor nodo)",
               "B": "algoritmo B (enumeración parcial de 3 nodos)"}


def validar_seleccion(caso, seleccion):
    """Rechaza un algoritmo desconocido o un B demasiado grande. O(1)."""
    if seleccion not in SELECCIONES:
        raise ValueError(f"seleccion debe ser una de {list(SELECCIONES)}")
    if seleccion == "B" and comb(caso.N, 3) > LIMITE_ARRANQUES_B:
        raise ValueError(f"el algoritmo B revisaría C({caso.N}, 3) = {comb(caso.N, 3)} grupos; "
                         f"el límite es {LIMITE_ARRANQUES_B} (N ≤ 50)")


def resolver_caso_red(caso, con_optimo=True, seleccion="ganancia", supuestos=None, repartidor=None):
    """
    Devuelve un diccionario serializable con el resultado de cada ronda y los totales.
    supuestos (ada.config.Supuestos) cambia fórmulas o restricciones; None usa config.SUPUESTOS.
    repartidor cambia el reparto de la ronda (variante V3); por defecto es el voraz con
    montículo de la Parte 1 (_reparto_base).
    """
    s = supuestos or config.SUPUESTOS
    validar_seleccion(caso, seleccion)
    usado = [0] * caso.N
    rondas = []
    for t in range(1, caso.T + 1):
        rondas.append(_ronda(caso, t, usado, con_optimo, seleccion, supuestos=s, repartidor=repartidor))
    global_ok = [_registro("presupuesto total por nodo",
                           all(u <= p for u, p in zip(usado, caso.presupuesto_nodo)),
                           f"máximo usado = {max(usado)}, tope = {min(caso.presupuesto_nodo)}")] if s.exigir_tope else []
    verificaciones = [v for r in rondas for v in r["verificaciones"]] + global_ok
    return {
        "formato": "red", "caso": caso.nombre, "seleccion": SELECCIONES[seleccion],
        "N": caso.N, "T": caso.T, "k": caso.k, "B": caso.B, "P": caso.P,
        "rondas": rondas,
        "utilidad_conjunta_total": sum(r["utilidad_conjunta"] for r in rondas),
        "utilidad_reparto_total": sum(r["utilidad_reparto"] for r in rondas),
        "presupuesto_usado": [{"nodo": caso.ids[i], "usado": usado[i], "tope": caso.presupuesto_nodo[i]}
                              for i in range(caso.N)],
        "verificacion_global": global_ok,
        "cumple_todo": todas_cumplen(verificaciones),
        "tiempo_s": {"total": sum(r["tiempo_s"]["total"] for r in rondas)},
        "supuestos": [f"{s.texto_reparto()} en cada ronda", s.conjunta.texto, s.texto_restricciones(),
                      "solo participan nodos con presupuesto restante > 0" if s.exigir_tope
                      else "sin presupuesto total por nodo"],
    }


def _reparto_base(caso, S, restante, s):
    """
    Reparto de la Parte 1 entre los elegidos: voraz con montículo sobre uᵢ(x) (la de los
    supuestos s) con tope en el saldo restante de cada nodo. O(k + B log k).
    Devuelve un diccionario con x, el valor, la traza, el tiempo, el valor recalculado desde
    cero, la utilidad de cada nodo y los campos extra de la ronda (aquí ninguno).
    """
    utilidades = [UtilidadConTope(s.utilidad_reparto(caso.a[i]), restante[i]) for i in S]
    traza = []
    t0 = time.perf_counter()
    x, valor = voraz_heap(utilidades, caso.B, traza=traza)
    t = time.perf_counter() - t0
    return {"x": x, "valor": valor, "traza": traza, "tiempo": t,
            "recalculado": sum(u(xi) for u, xi in zip(utilidades, x)),
            "por_nodo": [{"utilidad": u(xi)} for u, xi in zip(utilidades, x)], "ronda": {}}


def _ronda(caso, t, usado, con_optimo, seleccion="ganancia", disponibles=None, supuestos=None, repartidor=None):
    s = supuestos or config.SUPUESTOS
    ids, f, (k, P) = caso.ids, s.conjunta.f, s.limites(caso)
    restante = ([p - u for p, u in zip(caso.presupuesto_nodo, usado)] if s.exigir_tope
                else [max(caso.B, 1)] * caso.N)
    candidatos = [i for i in range(caso.N) if restante[i] > 0
                  and (disponibles is None or i in disponibles)]

    traza_sel, partes_a = [], {}
    t0 = time.perf_counter()
    if seleccion == "ganancia":
        S, valor_f = voraz_influencia(caso.a, caso.W, k, candidatos=candidatos, costos=caso.costos,
                                      presupuesto=P, traza=traza_sel, estado=s.conjunta.estado(caso.a, caso.W))
    else:
        algoritmo = algoritmo_a if seleccion == "A" else algoritmo_b
        extra = {"partes": partes_a} if seleccion == "A" else {}     # las dos mitades de A, para la evidencia
        S, valor_f = algoritmo(caso.a, caso.W, k, caso.costos, P, candidatos=candidatos, conjunta=s.conjunta, **extra)
    t_sel = time.perf_counter() - t0
    if seleccion != "ganancia":
        traza_sel = _traza_en_orden(caso, S, f)

    rep = (repartidor or _reparto_base)(caso, S, restante, s)
    x, valor_U, traza_local, t_rep = rep["x"], rep["valor"], rep["traza"], rep["tiempo"]
    for i, xi in zip(S, x):
        usado[i] += xi

    costo = sum(caso.costos[i] for i in S)
    verificaciones = (
        verificar_seleccion(S, caso.N, k)
        + ([_registro("costo de participacion <= P", costo <= P, f"costo = {costo}, P = {P}")]
           if s.exigir_costos else [])
        + verificar_reparto(x, caso.B)
        + [_registro("x_i <= presupuesto restante", all(xi <= restante[i] for i, xi in zip(S, x)),
                     "ningún nodo pasa su presupuesto restante")]
        + verificar_valor("f(S)", valor_f, f(S, caso.a, caso.W))
        + verificar_valor("U(x)", valor_U, rep["recalculado"])
    )
    for v in verificaciones:
        v["restriccion"] = f"ronda {t}: {v['restriccion']}"

    optimo = None
    if con_optimo and subconjuntos_a_probar(len(candidatos), k) <= LIMITE_FUERZA_BRUTA:
        S_opt, v_opt = fuerza_bruta_general(lambda A: f(A, caso.a, caso.W), k, candidatos,
                                            costos=caso.costos, presupuesto=P)
        optimo = {"valor": v_opt, "seleccion": [ids[i] for i in S_opt], "metodo": "fuerza bruta"}

    v1 = None
    if seleccion != "ganancia":            # V1: régimen de la ronda y cota del algoritmo, con k_max sobre los candidatos
        kmax = k_max(caso.costos, P, candidatos)
        regimen, cota, texto = garantia(seleccion, k, kmax)
        v1 = {"k": k, "k_max": kmax, "regimen": regimen, "cota": cota, "cota_texto": texto}
        verificaciones.append(_registro_garantia(t, v1, valor_f, optimo))

    ultima = {}
    for r in traza_local:
        ultima[S[r["nodo"]]] = r["ganancia_marginal"]
    return {
        "ronda": t,
        "candidatos": [ids[i] for i in candidatos],
        "seleccion": [ids[i] for i in S],
        "costo_participacion": costo,
        "utilidad_conjunta": valor_f,
        "optimo": optimo,
        **({"garantia_v1": v1} if v1 else {}),      # solo con A o B: la evidencia base no cambia
        **({"partes_algoritmo_a": {nombre: {"seleccion": [ids[i] for i in sel], "valor": val}
                                   for nombre, (sel, val) in partes_a.items()}} if partes_a else {}),
        "reparto": [{"nodo": ids[i], "unidades": xi, **p, "ultima_ganancia": ultima.get(i),
                     "restante_antes": restante[i]} for i, xi, p in zip(S, x, rep["por_nodo"])],
        "utilidad_reparto": valor_U,
        **rep["ronda"],
        "verificaciones": verificaciones,
        "cumple_todo": todas_cumplen(verificaciones),
        "tiempo_s": {"seleccion": t_sel, "reparto": t_rep, "total": t_sel + t_rep},
        "traza_seleccion": [{**p, "nodo": ids[p["nodo"]]} for p in traza_sel],
        "traza_reparto": [{**p, "nodo": ids[S[p["nodo"]]]} for p in traza_local],
    }


def _registro_garantia(t, v1, valor_f, optimo):
    """Fila de verificacion.csv con el régimen y la cota; se comprueba solo si hay óptimo. O(1)."""
    signo = "<" if v1["regimen"] == "mixto" else "≥"
    detalle = (f"régimen {v1['regimen']} (k = {v1['k']} {signo} kₘₐₓ(P) = {v1['k_max']}); "
               f"cota {v1['cota_texto']} = {v1['cota']:.4f}; ")
    nombre = f"ronda {t}: garantía V1 (f(S) ≥ cota · OPT)"
    if optimo is None:
        return _registro(nombre, True, detalle + "sin óptimo calculado: la garantiza el teorema, no se comprobó")
    opt = optimo["valor"]
    razon = valor_f / opt if opt > 0 else 1.0
    return _registro(nombre, valor_f >= v1["cota"] * opt - 1e-9, detalle + f"f(S)/OPT = {razon:.4f}")


def _traza_en_orden(caso, S, f):
    """
    Traza de los algoritmos A y B: los nodos en el orden en que entraron al grupo, con la
    ganancia marginal de cada uno en ese orden. En B entran primero los 3 nodos del grupo
    inicial (en orden de índice) y después los que agrega el voraz por razón; en A, si gana
    el mejor nodo solo, hay un único paso. No tienen "candidatos evaluados" por paso,
    porque A compara dos soluciones y B prueba muchos arranques. O(|S| · N · |S|).
    """
    traza, previo, gastado = [], 0.0, 0
    for paso, i in enumerate(S, 1):
        valor = f(S[:paso], caso.a, caso.W)
        gastado += caso.costos[i]
        traza.append({"paso": paso, "nodo": i, "ganancia_marginal": valor - previo, "utilidad_acumulada": valor,
                      "candidatos_evaluados": None, "costo_acumulado": gastado})
        previo = valor
    return traza
