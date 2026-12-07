"""V2: resolver las rondas con fallas temporales y reproducibles.

El generador de fallas cuesta O(N) por ronda y usa O(N) memoria transitoria.
La resolución total reutiliza la selección y el reparto de ``ada.solucion_red``;
con influencia densa cuesta O(T * (N² k + B log(k + 1))).

POLÍTICAS DE GASTO (parámetro opcional ``politica``). Con politica=None, B es el presupuesto de
cada ronda (la V2 de siempre). Con "uniforme" o "concentrado", B es el presupuesto TOTAL de las
T rondas y se reparte entre ellas; lo que una ronda no gasta pasa a la siguiente:

    asignado_t = base_t + arrastre_{t-1}        arrastre_t = asignado_t − gastado_t
    uniforme:     base_t = ⌊B/T⌋                 (el resto de la división va a la última ronda)
    concentrado:  base_t = ⌊B·(T − t + 1) / (T(T+1)/2)⌋   (el resto va a la ronda 1)

En las dos, Σ base_t = B. Lo que sobra en la última ronda ya no tiene a dónde pasar.

Deducción de T(n) por ronda, con τ = costo de evaluar UNA ganancia marginal de la utilidad
conjunta (con influencia sobre el grafo, τ = O(N): se recorren los N nodos):
    generar las fallas y filtrar candidatos .......... O(N)
    selección: ≤ k pasos × ≤ N candidatos × τ ........ O(N·k·τ)
    reparto con montículo: heapify O(k) + una vuelta
      por unidad entregada, de costo O(log k) ........ O(k + b_t log k), con b_t ≤ asignado_t
    verificar y actualizar saldos .................... O(N + k)
  una ronda cuesta O(N·k·τ + N + b_t log k)   (el término O(k) cabe en N·k·τ)
Sumando T rondas, con Σ b_t ≤ B (cada unidad entregada se gasta una sola vez):
    T(n) = O(T(N·k·τ + N) + B log k) ⊆ O(T(N·k·τ + N + B log N))
La segunda forma es la cota gruesa (cada ronda "paga" todo B). Con τ = O(N) queda O(T(N²k + B log k)).
Las políticas no cambian el orden: solo reparten B entre rondas, y el arrastre cuesta O(1) por ronda.
"""
import random
import time
from dataclasses import replace

from ada import config
from ada.solucion_red import SELECCIONES, _ronda, validar_seleccion
from ada.verificacion import _registro, todas_cumplen


def generar_fallas(N, T, probabilidad, semilla):
    """Produce disponibilidad/caídas por ronda; las fallas son Bernoulli iid.

    La disponibilidad se conoce antes de resolver la ronda. Un nodo caído vuelve
    a ser candidato en rondas posteriores. Costo O(TN), espacio adicional O(N).
    """
    if not 0 <= probabilidad <= 1:
        raise ValueError("probabilidad debe estar entre 0 y 1")
    if not isinstance(semilla, int):
        raise ValueError("semilla debe ser un entero")
    rng = random.Random(semilla)
    for _ in range(T):
        caidos = {i for i in range(N) if rng.random() < probabilidad}
        yield {"disponibles": set(range(N)) - caidos, "caidos": caidos}


POLITICAS = ("uniforme", "concentrado")


def presupuesto_base(B, T, politica):
    """
    Lo que cada ronda recibe de B antes de sumarle el arrastre; suma exactamente B. O(T).
    uniforme: ⌊B/T⌋ y el resto a la última ronda. concentrado: proporcional a T − t + 1
    (la ronda 1 pesa T y la última pesa 1), con el resto a la ronda 1.
    """
    if politica not in POLITICAS:
        raise ValueError(f"politica debe ser una de {list(POLITICAS)} (o None)")
    if politica == "uniforme":
        base = [B // T] * T
        base[-1] += B - sum(base)
    else:
        suma_pesos = T * (T + 1) // 2
        base = [B * (T - t) // suma_pesos for t in range(T)]
        base[0] += B - sum(base)
    return base


def resolver_caso_red_v2(caso, probabilidad_falla, semilla_fallas=0, con_optimo=True,
                         seleccion="ganancia", supuestos=None, fallas=None, repartidor=None,
                         politica=None, regla=None, grupo=None):
    """Resuelve un caso con fallas temporales conocidas al inicio de cada ronda.

    Cada ronda reutiliza la selección pedida (voraz por ganancia, o A y B de la V1)
    con las restricciones k y P, y luego el reparto óptimo de ruido con topes por nodo. El tiempo total medido
    incluye generar fallas, seleccionar y repartir en cada ronda, igual que el
    cronómetro base excluye la serialización y la escritura de archivos.

    fallas: lista con el conjunto de nodos caídos de cada ronda (índices), cuando el caso
    las trae fijadas; entonces no se usan probabilidad_falla ni semilla_fallas.
    repartidor: el reparto de cada ronda, como en resolver_caso_red (None = el de la Parte 1).
    politica: None, "uniforme" o "concentrado" (ver el docstring del módulo). Con una política,
    caso.B es el presupuesto total de las T rondas y cada ronda guarda su "presupuesto" asignado,
    gastado y arrastrado.
    """
    if regla not in (None, 1, 2, 3):
        raise ValueError("regla debe ser 1, 2 o 3")
    if regla in (2, 3):
        comunes = dict(con_optimo=con_optimo, seleccion=seleccion, supuestos=supuestos, fallas=fallas,
                       repartidor=repartidor)
        partes = {}
        if regla == 2:
            opciones = {p: resolver_caso_red_v2(caso, probabilidad_falla, semilla_fallas, politica=p, **comunes)
                        for p in POLITICAS}
        else:
            mitad = caso.N // 2
            partes = {"primera mitad": set(range(mitad)), "segunda mitad": set(range(mitad, caso.N))}
            opciones = {n: resolver_caso_red_v2(replace(caso, B=caso.B // 2), probabilidad_falla, semilla_fallas,
                                                politica=politica, grupo=g, **comunes)
                        for n, g in partes.items()}
        mejor = max(opciones, key=lambda n: (opciones[n]["utilidad_conjunta_total"],
                                             opciones[n]["utilidad_reparto_total"]))
        res = opciones[mejor]
        res["regla"] = regla
        res["opcion_elegida"] = mejor
        res["opciones_regla"] = {
            n: {"utilidad_conjunta": o["utilidad_conjunta_total"], "utilidad_reparto": o["utilidad_reparto_total"],
                **({"nodos": [caso.ids[i] for i in sorted(partes[n])]} if partes else {})}
            for n, o in opciones.items()}
        return res
    fijadas = fallas is not None
    if not fijadas:
        if not 0 <= probabilidad_falla <= 1:
            raise ValueError("probabilidad_falla debe estar entre 0 y 1")
        if not isinstance(semilla_fallas, int):
            raise ValueError("semilla_fallas debe ser un entero")
    elif len(fallas) != caso.T:
        raise ValueError(f"fallas tiene {len(fallas)} rondas y el caso tiene T = {caso.T}")
    s = supuestos or config.SUPUESTOS
    validar_seleccion(caso, seleccion)
    base = presupuesto_base(caso.B, caso.T, politica) if politica else None
    arrastre = 0

    usado = [0] * caso.N
    rondas = []
    fallas_por_ronda = (iter(generar_fallas(caso.N, caso.T, probabilidad_falla, semilla_fallas)) if not fijadas
                        else iter({"disponibles": set(range(caso.N)) - set(c), "caidos": set(c)} for c in fallas))
    for t in range(1, caso.T + 1):
        t0 = time.perf_counter()
        fallas = next(fallas_por_ronda)
        t_fallas = time.perf_counter() - t0
        disponibles = fallas["disponibles"] if grupo is None else fallas["disponibles"] & grupo
        caidos = fallas["caidos"]
        if politica:
            asignado = base[t - 1] + arrastre
            caso_ronda = replace(caso, B=asignado)       # el reparto de la ronda usa lo asignado, no B
        else:
            caso_ronda = caso
        usado_antes = list(usado)
        res = _ronda(caso_ronda, t, usado, con_optimo, seleccion, disponibles=disponibles, supuestos=s,
                     repartidor=repartidor)
        if regla == 1:
            P = s.limites(caso_ronda)[1]
            f = s.conjunta.f
            S = [caso.ids.index(n) for n in res["seleccion"]]
            valor = f(S, caso.a, caso.W)
            libres = [j for j in sorted(disponibles)
                      if not s.exigir_tope or caso.presupuesto_nodo[j] - usado_antes[j] > 0]
            intercambios = []
            mejora = True
            while mejora:
                mejora = False
                for i in list(S):
                    for j in libres:
                        if j in S:
                            continue
                        nuevo = [j if x == i else x for x in S]
                        if s.exigir_costos and sum(caso.costos[x] for x in nuevo) > P:
                            continue
                        v = f(nuevo, caso.a, caso.W)
                        if v > valor + 1e-12:
                            intercambios.append({"sale": caso.ids[i], "entra": caso.ids[j],
                                                 "antes": valor, "despues": v})
                            S, valor, mejora = nuevo, v, True
                            break
                    if mejora:
                        break
            if intercambios:
                usado[:] = usado_antes
                nuevo_res = _ronda(caso_ronda, t, usado, con_optimo, seleccion, disponibles=set(S), supuestos=s,
                                   repartidor=repartidor)
                if set(nuevo_res["seleccion"]) == {caso.ids[x] for x in S}:
                    nuevo_res["candidatos"], nuevo_res["optimo"] = res["candidatos"], res["optimo"]
                    nuevo_res["seleccion_voraz"] = res["seleccion"]
                    res = nuevo_res
                else:
                    usado[:] = usado_antes
                    res = _ronda(caso_ronda, t, usado, con_optimo, seleccion, disponibles=disponibles,
                                 supuestos=s, repartidor=repartidor)
                    intercambios = []
            res["intercambios"] = intercambios
        if politica:
            gastado = sum(x["unidades"] for x in res["reparto"])
            res["presupuesto"] = {"base": base[t - 1], "arrastre_recibido": arrastre,
                                  "asignado": asignado, "gastado": gastado, "arrastrado": asignado - gastado}
            arrastre = asignado - gastado
        res["disponibles"] = [caso.ids[i] for i in sorted(disponibles)]
        res["caidos"] = [caso.ids[i] for i in sorted(caidos)]
        seleccionados = set(res["seleccion"])
        caidos_ids = {caso.ids[i] for i in caidos}
        sin_caidos = not (seleccionados & caidos_ids)
        res["verificaciones"].append(_registro(
            f"ronda {t}: nodos caidos no seleccionados", sin_caidos,
            "ningún nodo caído fue seleccionado" if sin_caidos else "se seleccionó un nodo caído"))
        res["cumple_todo"] = todas_cumplen(res["verificaciones"])
        res["tiempo_s"]["fallas"] = max(0.0, t_fallas)
        res["tiempo_s"]["total"] += res["tiempo_s"]["fallas"]
        rondas.append(res)

    global_ok = [_registro(
        "presupuesto total por nodo",
        all(u <= p for u, p in zip(usado, caso.presupuesto_nodo)),
        "ningún nodo supera su presupuesto total")] if s.exigir_tope else []
    if politica:
        gasto = sum(r["presupuesto"]["gastado"] for r in rondas)
        global_ok += [
            _registro("Σ base de las rondas = B", sum(base) == caso.B, f"Σ base = {sum(base)}, B = {caso.B}"),
            _registro("gasto total <= B", gasto <= caso.B, f"gastado = {gasto}, B = {caso.B}"),
            _registro("arrastre correcto (asignado = base + arrastre anterior)",
                      all(r["presupuesto"]["asignado"] == r["presupuesto"]["base"] + r["presupuesto"]["arrastre_recibido"]
                          and r["presupuesto"]["arrastrado"] == r["presupuesto"]["asignado"] - r["presupuesto"]["gastado"]
                          for r in rondas), "cada ronda recibe lo no gastado de la anterior")]
    todas = [v for r in rondas for v in r["verificaciones"]] + global_ok
    return {
        "formato": "red", "variante": "V2", "caso": caso.nombre,
        # solo con A o B: así la evidencia V2 con el voraz no cambia
        **({"seleccion": SELECCIONES[seleccion]} if seleccion != "ganancia" else {}),
        "N": caso.N, "T": caso.T, "k": caso.k, "B": caso.B, "P": caso.P,
        **({"politica": politica} if politica else {}),     # solo con política: la evidencia V2 no cambia
        **({"regla": regla} if regla else {}),
        **({"probabilidad_falla": probabilidad_falla, "semilla_fallas": semilla_fallas} if not fijadas
           else {"fallas": "fijadas en el caso"}),
        "rondas": rondas,
        "utilidad_conjunta_total": sum(r["utilidad_conjunta"] for r in rondas),
        "utilidad_reparto_total": sum(r["utilidad_reparto"] for r in rondas),
        "presupuesto_usado": [
            {"nodo": caso.ids[i], "usado": usado[i], "tope": caso.presupuesto_nodo[i]}
            for i in range(caso.N)],
        "verificacion_global": global_ok, "cumple_todo": todas_cumplen(todas),
        "tiempo_s": {"total": sum(r["tiempo_s"]["total"] for r in rondas)},
        "supuestos": [
            "fallas Bernoulli independientes entre nodos y rondas, con probabilidad común p" if not fijadas
            else "fallas fijadas en el caso: los nodos caídos de cada ronda vienen en la entrada",
            "fallas temporales conocidas al inicio de la ronda; el nodo vuelve en la siguiente",
            "una falla no consume el presupuesto acumulado de ruido del nodo",
            f"{s.texto_reparto()} y utilidad de {s.conjunta.nombre} según el modelo base",
            *([f"política {politica}: B es el presupuesto total de las {caso.T} rondas y lo no gastado "
               "pasa a la ronda siguiente"] if politica else [])],
    }
