"""
Lo que experimentos.casos imprime de cada caso: una línea de resumen y, por ronda, la selección,
el reparto y lo que no se cumpla. Es la misma salida que va a la consola y a los logs
(experimentos/registro.py), también cuando se guarda la evidencia desde la interfaz.
Solo imprime: no calcula ni escribe archivos.
"""
from experimentos.evidencia import fila_resumen


def mostrar_rondas(res):
    """Selección y reparto de cada ronda en la consola, para leerlos sin abrir los archivos."""
    if res.get("formato") != "red":
        return
    for r in res["rondas"]:
        elegidos = ", ".join(map(str, r["seleccion"])) or "nadie"
        reparto = ", ".join(f"{x['nodo']}={x['unidades']}" for x in r["reparto"]) or "nada"
        caidos = f"  caídos: {', '.join(map(str, r['caidos'])) or 'ninguno'}" if "caidos" in r else ""
        print(f"      ronda {r['ronda']}: S = [{elegidos}]  reparto: {reparto}{caidos}")
        for c in r.get("intercambios", []):
            print(f"        regla 1: sale {c['sale']}, entra {c['entra']}: f(S) {c['antes']:.3f} -> {c['despues']:.3f}")
        if "presupuesto" in r:
            b = r["presupuesto"]
            print(f"        presupuesto: asignado {b['asignado']} (base {b['base']} + arrastre {b['arrastre_recibido']}), "
                  f"gastado {b['gastado']}, arrastrado {b['arrastrado']}")
        if "reparto_sin_vecinos" in r:
            opt = r.get("optimo_reparto")
            texto_opt = f"{opt['valor']:.4f}" if opt else "no calculado"
            metodo = (f"U heurística = {r['utilidad_reparto']:.4f} ({r['heuristica']['gana']}; voraz solo = "
                      f"{r['voraz_reparto']['valor']:.4f})" if "voraz_reparto" in r
                      else f"U voraz = {r['utilidad_reparto']:.4f}")
            print(f"        V3: {metodo}  óptimo = {texto_opt}  "
                  f"sin ver vecinos = {r['reparto_sin_vecinos']['valor']:.4f}")
        if "partes_algoritmo_a" in r:
            p = r["partes_algoritmo_a"]
            print(f"        A: voraz por razón = {p['voraz_razon']['valor']:.4f} {p['voraz_razon']['seleccion']}  "
                  f"mejor nodo = {p['mejor_nodo']['valor']:.4f} {p['mejor_nodo']['seleccion']}")
        for v in r["verificaciones"]:
            if not v["cumple"]:
                print(f"        NO CUMPLE {v['restriccion']}: {v['detalle']}")


def mostrar_resumen(res):
    """Imprime la línea del caso y sus rondas: es lo que va a la consola y a los logs (también desde la interfaz)."""
    f = fila_resumen(res)
    print(f"  {f['caso']:<18} N={f['N']:>5} k={f['k']:>3} B={f['B']:>6}  f(S)={f['f(S)']:>10.3f}  "
          f"U(x)={f['U(x)']:>9.3f}  t={f['t_total_ms']:>9.3f} ms  "
          f"{'cumple' if f['cumple_restricciones'] else 'NO CUMPLE'}")
    for n, o in res.get("opciones_regla", {}).items():
        nodos = f" {o['nodos']}" if "nodos" in o else ""
        elegida = "  <- se devuelve" if n == res["opcion_elegida"] else ""
        print(f"    regla {res['regla']}: {n}{nodos}  f(S) = {o['utilidad_conjunta']:.3f}  "
              f"U(x) = {o['utilidad_reparto']:.3f}{elegida}")
    mostrar_rondas(res)
