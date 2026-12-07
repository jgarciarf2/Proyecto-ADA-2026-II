# Práctica individual (sustentación)

En la parte individual a cada uno le piden un cambio específico en la solución, y puede ser en una parte que no trabajó. Esta guía sirve para practicar solo: cada ejercicio dice qué cambiar, qué debe salir y cómo deshacerlo. Los resultados esperados se calcularon con el código de esta versión; si a usted le sale otro número, algo quedó distinto.

Complementa a [guia_cambios.md](guia_cambios.md) (dónde se cambia cada cosa) y a [guia_estudio.md](guia_estudio.md) (la teoría).

## 1. Cómo practicar un ejercicio

1. Hacer el cambio.
2. Ejecutar el caso: `python -m experimentos.casos casos/profesora/entrada_G2_red_15_nodos.json` (o el que diga el ejercicio).
3. Comparar la línea del caso con el resultado esperado: f(S) total, U(x) total y si cumple.
4. Correr `python -m pytest`. Si falla alguna prueba, leer cuál es y explicar por qué (varias fijan los supuestos por defecto, así que fallar puede ser lo correcto).
5. Deshacer: `git restore ada/ casos/` y borrar `casos/vivo/` si lo creó. Comprobar con `git status` que no quedó nada.

Punto de partida, sin cambios: **f = 436,74, U = 262,74, cumple (28 de 28)**, con S = {N11, N14, N09, N15, N13} en las tres rondas.

## 2. Mapa rápido del código

| Qué | Dónde |
|---|---|
| Voraz del reparto (Parte 1) | `voraz_heap` en `ada/parte1/voraz.py` |
| Verificador exacto del reparto | `exacto_dp` en `ada/parte1/dp.py` |
| Voraz de selección (Parte 2) | `voraz_general` en `ada/parte2/voraz.py` (la condición de desempate está en la línea 47) |
| Utilidad de influencia f(S) | `ada/parte2/influencia.py` |
| Fuerza bruta de la selección | `ada/parte2/fuerza_bruta.py` |
| V1: algoritmos A y B | `algoritmo_a` y `algoritmo_b` en `ada/variantes/costos.py` |
| V2: fallas por ronda | `ada/variantes/rondas.py` |
| V3: efecto de vecinos | `voraz_vecinos` en `ada/variantes/vecinos.py`; el caso de la profesora, en `ada/variantes/vecinos_tabla.py` |
| Una ronda completa (candidatos, selección, reparto, verificación) | `_ronda` en `ada/solucion_red.py` |
| Restricciones que se verifican | `ada/verificacion.py` y la lista `verificaciones` de `_ronda` |
| Supuestos que se pueden cambiar | la línea `SUPUESTOS = Supuestos()` al final de `ada/config.py` |
| Cómo se mide el tiempo de un caso | `time.perf_counter()` alrededor de la selección y del reparto en `_ronda` |
| Cómo se mide el tiempo en los experimentos | `medir_mediana` en `experimentos/comun.py` (mediana de varias repeticiones) |

## 3. Ejercicios con su resultado esperado

Todos sobre el caso de la profesora, salvo que se diga otra cosa.

### 3.1 Cambiar un supuesto (una línea en `ada/config.py`)

| Cambio | Línea `SUPUESTOS = ...` | f(S) | U(x) | Qué explicar |
|---|---|---|---|---|
| Reparto con a·√x | `Supuestos(utilidad_reparto=UtilidadRaiz)` | 436,74 | **330,13** | La selección no cambia, solo el reparto. √x sigue siendo cóncava, así que el voraz sigue siendo óptimo |
| Utilidad conjunta = suma de aᵢ | `Supuestos(conjunta=SUMA)` (agregar `SUMA` al `import` de `ada.parte2.influencia`) | **141,90** | 266,13 | Ahora gana el que tiene aᵢ alto: S = {N10, N04, N12, N06}. La suma es modular y el voraz por ganancia sigue sin garantía con costos |
| Quitar el cupo k | `Supuestos(exigir_cupo=False)` | 436,74 | 262,74 | No cambia nada: en este caso manda el presupuesto de costos P, no k |
| Quitar el presupuesto de costos | `Supuestos(exigir_costos=False)` | 436,74 | 262,74 | Mismo grupo; pasa de 28 a **25** verificaciones porque desaparece la de costos |
| Quitar el tope por nodo | `Supuestos(exigir_tope=False)` | 436,74 | **265,69** | Sin tope, el reparto de la ronda 3 ya no está limitado por lo que gastaron antes; 27 verificaciones |

### 3.2 Cambiar los datos del caso (copiar el JSON a `casos/vivo/` y editarlo)

| Cambio en `parametros` | f(S) | U(x) | Qué explicar |
|---|---|---|---|
| `presupuesto_ruido_por_ronda_B`: 40 | 435,36 | **296,01** | Más ruido por ronda; en la ronda 3 los topes obligan a cambiar el grupo (N11, N07, N12, N13, N05) |
| `cupo_participantes_por_ronda_k`: 3 | **406,61** | 194,98 | Ahora sí manda el cupo: 3 nodos por ronda, y en la ronda 3 entran otros (N07, N12, N05) |
| `presupuesto_costos_participacion_por_ronda`: 15 | **424,73** | 237,50 | Caben menos nodos: 4 por ronda |
| `numero_rondas`: 5 | **719,83** | 464,56 | En las rondas 4 y 5 los primeros ya no tienen saldo y entran N07, N12, N05, N10 y N08; 46 verificaciones |

### 3.3 Ejecutar otra variante (solo opciones del comando)

| Comando (agregar al de la sección 1) | f(S) | U(x) | Qué explicar |
|---|---|---|---|
| `--seleccion A` | 435,32 | 259,85 | El mejor entre el voraz por razón y el mejor nodo; garantía (1 − 1/e)/2; 31 verificaciones (agrega la de garantía por ronda) |
| `--seleccion B` | 435,75 | 249,38 | Enumeración de 3 nodos más el voraz; garantía (1 − 1/e); tarda unas 100 veces más |
| `--variante V2 --probabilidad-falla 0.5 --semilla-fallas 3` | 433,33 | 264,47 | Caen 8, 5 y 7 nodos en las rondas 1, 2 y 3; la selección es óptima sobre los disponibles. Con la misma semilla sale siempre igual |
| `--variante V3 --alpha 0.25` | 436,74 | **301,68** | Misma selección; el reparto aprovecha el efecto de los vecinos. Con α = 0 vuelve a 262,74 |
| `--variante V2 --probabilidad-falla 0.2 --semilla-fallas 7 --politica uniforme` | 431,77 | 159,61 | B = 30 es ahora el total: 10 por ronda. El arrastre es 0 porque cada ronda gasta todo |
| la misma con `--politica concentrado` | 431,77 | 156,28 | Bases 15, 10, 5. Misma selección; U baja porque u es cóncava (repartir parejo rinde más) |

### 3.4 Cambiar el caso `variante_3` de la profesora (copiarlo a `casos/vivo/` y cambiar `gamma` en los dos subcasos)

| γ | Aditivo: voraz / óptimo / sin ver vecinos | Competencia: voraz / óptimo / sin ver vecinos |
|---|---|---|
| 1 (el del caso) | 118 / 118 / 116 | 16 / 18 / 0 |
| 0,5 | 83,5 / 83,5 / 83,5 | 16 / 18 / 11,5 |
| 2 | 192 / 192 / 181 | 16 / 18 / 0 |

Qué explicar: en el aditivo el voraz siempre llega al óptimo (U sigue separable y cóncava). En competencia no hay garantía, y el voraz se queda en 16 aunque cambie γ. Con `--heuristica-v3` la competencia llega a 18 (todo a N09): la heurística prueba también "todo el presupuesto a un nodo", pero sigue sin garantía.

### 3.4.1 Casos de control

Los tres controles de `casos/control/` tienen el comando y el resultado esperado en la sección "Casos de control" del README, y los comprueba `tests/test_control.py`. El de V2 es el que mejor muestra el arrastre: en la ronda 1 caen los tres nodos y todo lo asignado pasa a la ronda 2 (uniforme 4, 8, 4 con U = 47,030; concentrado 6, 10, 2 con U = 43,425).

### 3.5 Cambiar el código

| Cambio | Dónde | f(S) | U(x) | pytest | Qué explicar |
|---|---|---|---|---|---|
| Desempatar la selección por **mayor** índice | `ada/parte2/voraz.py`, línea 47: `i < mejor` → `i > mejor` | 436,74 | 262,74 | **2 fallan** (`test_v1_llega_al_optimo_y_respeta_w[ganancia]` y `test_aditivo_el_voraz_es_optimo_y_ver_vecinos_mejora`) | El caso de la profesora no tiene empates. Las dos pruebas que fallan fijan qué nodo se elige cuando hay empate en los casos de variantes, así que fallar es lo esperado |
| Prohibir que participe N11 | `ada/solucion_red.py`, en `_ronda`: agregar `and caso.ids[i] != "N11"` a la condición de `candidatos` | **434,21** | **295,19** | 147 pasan | Sin N11 entran N09, N14, N07, N15 y N10. f baja poco porque N09 cubre casi lo mismo; U sube porque esos nodos tienen coeficientes más altos |

## 4. Un caso que no haya visto

```bash
python -c "import json, os; from ada.casos_red import caso_red_sintetico as c; os.makedirs('casos/vivo', exist_ok=True); json.dump(c('nuevo', N=12, T=3, k=4, B=20, P=15, semilla=2026), open('casos/vivo/nuevo.json', 'w'), indent=1)"
python -m experimentos.casos casos/vivo
```

Cambie la semilla para que nadie conozca el resultado de antemano. Sobre la salida, cada uno debe poder explicar sin mirar el código:

- **Selección:** el orden de `traza_seleccion.csv` y por qué la ganancia marginal baja paso a paso (submodularidad).
- **Reparto:** en `traza_reparto.csv`, cada unidad va al nodo con la mayor ganancia marginal y las ganancias no suben (concavidad). Esa es la idea del argumento de intercambio.
- **Tiempos:** en qué unidad están (segundos en `resultado.json`, milisegundos en la consola y el resumen) y qué T(n) los explica.
- **Verificaciones:** qué revisa cada fila de `verificacion.csv` y qué pasaría si una diera falso.
- **Log:** dónde quedó (`resultados/casos/logs/`) para mandarlo.

## 5. Repaso cruzado

Cada uno practica lo que **no** hizo y luego se lo explica a los demás:

| Integrante | Practica | Le explica al grupo |
|---|---|---|
| Cristian Garcia Nastar | 3.3 (V2 y V3) y 3.4 | V3: modelo, contraejemplo y garantía |
| Juan Fernando Garcia Restrepo | 3.1, 3.5 y 3.4 | Parte 1: intercambio y T(n) del voraz con montículo |
| Valentina Galvis Nieto | 3.2, 3.3 (A, B y V2) | V1: por qué el voraz simple falla con costos y la cota (1 − 1/e)/2 |

## 6. Lista de control

| Integrante | Caso nuevo explicado solo | Cambio en una parte ajena (cuál) | pytest después del cambio | Explicó una parte ajena |
|---|---|---|---|---|
| Cristian | | | | |
| Juan Fernando | | | | |
| Valentina | | | | |
