# Guía de cambios rápidos (sustentación en vivo)

La profesora entrega casos, los ejecutamos ahí mismo y puede pedir cambios. Todo se corre desde la raíz del proyecto.

Para practicar la parte individual, con ejercicios y su resultado esperado, ver [practica_individual.md](practica_individual.md).

## 0. Antes de entrar (con internet)

```bash
git pull
python -m venv .venv
.venv\Scripts\activate                  # Windows (Linux o macOS: source .venv/bin/activate)
pip install -r requirements.txt -r requirements-app.txt
python -m pytest
```

Después de esto nada necesita internet.

## 1. Ejecutar un caso nuevo

```bash
mkdir -p casos/vivo                      # copiar aquí el JSON recibido
python -m experimentos.casos casos/vivo                                   # solución base
python -m experimentos.casos casos/vivo --seleccion A                     # V1 (A o B; B solo con N ≤ 50)
python -m experimentos.casos casos/vivo --variante V2 --probabilidad-falla 0.2 --semilla-fallas 7
python -m experimentos.casos casos/vivo --variante V2 --seleccion A --probabilidad-falla 0.2   # V1 + V2
python -m experimentos.casos casos/vivo --variante V2 --politica uniforme --probabilidad-falla 0.2   # B = total de las T rondas (o concentrado)
python -m experimentos.casos casos/vivo --variante V3 --alpha 0.5         # V3 (efecto de vecinos; α = 0 es la base)
```

La consola muestra f(S), U(x), tiempo, si cumple y, por ronda, la selección y el reparto. Si un archivo viene mal escrito o no es válido, se avisa y se sigue con los demás. La evidencia queda en `resultados/casos/<nombre>/` (con A, B, V2 o V3 el nombre lleva un sufijo). `<nombre>` es el campo `nombre` del JSON o, si no tiene, el nombre del archivo.

| Archivo | Qué mostrar |
|---|---|
| `traza_seleccion.csv` | Orden de la selección y ganancia marginal de cada paso |
| `traza_reparto.csv` | Cada unidad, su ganancia y los acumulados |
| `reparto.csv` | Unidades y utilidad por nodo y ronda |
| `verificacion.csv` | Cada restricción y si se cumple |
| `disponibilidad.csv` | V2: caídos, disponibles y elegidos |
| `reparto_v3.csv` | V3: por ronda, voraz contra óptimo y contra el reparto que no ve a los vecinos |
| `resultado.json` | Todo, con tiempos en segundos y supuestos |

**Logs para entregar** (sustentación grupal: "ejecutar con datos nuestros y mandar los logs y los resultados"):

| Archivo | Contenido |
|---|---|
| `resultados/casos/logs/log_<fecha>_<hora>.txt` | Fecha, comando, opciones, versión del código (commit) y toda la salida de la ejecución. **Este es el que se manda.** |
| `resultados/casos/<nombre>/log.txt` | Lo mismo, solo para ese caso, junto a su evidencia |

También se ven y se descargan en la interfaz (`streamlit run app/principal.py`): página **Evidencias**, pestaña **Logs de ejecución**. Para mandar los resultados, comprimir `resultados/casos/<nombre>/` de cada caso junto con el log.

En V3, `traza_reparto.csv` muestra en `efecto_vecinos` cuánto subió la entrada de cada vecino con cada unidad, y `verificacion.csv` trae la garantía del Teorema V3.1 por ronda. V3 respeta lo que se cambie en Config: con `UtilidadRaiz` usa aᵢ·√yᵢ y sin tope el saldo no limita.

## 2. Si la profesora pide un cambio

"Config" es la línea `SUPUESTOS = Supuestos()` al final de [ada/config.py](../ada/config.py).

| Si pide... | Se cambia | Se comprueba con |
|---|---|---|
| Reparto con `a·√x` | Config: `Supuestos(utilidad_reparto=UtilidadRaiz)` | `tests/test_config.py -k reparto` |
| Otra fórmula de reparto | Clase nueva en [ada/utilidades.py](../ada/utilidades.py) (hereda de `Utilidad`, define `__call__`) y ponerla en Config | `tests/test_parte1.py` |
| Utilidad conjunta = suma de aᵢ | Config: `Supuestos(conjunta=SUMA)` e importar `SUMA` | `tests/test_config.py -k conjunta` |
| Otra utilidad conjunta | En [ada/parte2/influencia.py](../ada/parte2/influencia.py): `f`, un estado con `ganancia(i)` y `agregar(j)`, y un `UtilidadConjunta(...)`; ponerlo en Config | `tests/test_config.py`, `tests/test_red.py` |
| Quitar el cupo k | Config: `Supuestos(exigir_cupo=False)` | `tests/test_config.py -k restricciones` |
| Quitar el presupuesto de costos | Config: `Supuestos(exigir_costos=False)` | igual |
| Quitar el tope total por nodo | Config: `Supuestos(exigir_tope=False)` | igual |
| Agregar una restricción sobre qué nodos pueden participar | Filtro de `candidatos` en `_ronda`, [ada/solucion_red.py](../ada/solucion_red.py), y una fila `_registro(...)` en `verificaciones` | correr el caso y mirar `verificacion.csv` |
| Cambiar el desempate de la selección | La condición `i < mejor` en `voraz_general`, [ada/parte2/voraz.py](../ada/parte2/voraz.py) (hoy: gana el de menor índice) | `tests/test_red.py`, `tests/test_parte2.py` |
| Cambiar el desempate del reparto | La tupla `(-ganancia, i)` en `voraz_heap`, [ada/parte1/voraz.py](../ada/parte1/voraz.py), en los dos lugares donde aparece | `tests/test_parte1.py` |
| Ejecutar V1, V2, V3 o V1 con V2 o V3 | Solo las opciones del comando (sección 1) | `tests/test_variantes.py`, `tests/test_rondas.py`, `tests/test_vecinos.py` |
| El caso trae otros nombres de campos | `CAMPOS` en [ada/casos_red.py](../ada/casos_red.py): cambiar el texto de la derecha | `tests/test_config.py -k campos` |
| V2 con B total para las T rondas | Opción `--politica uniforme` o `--politica concentrado` (con `--variante V2`) | `tests/test_politicas.py`, `tests/test_control.py` |
| V3 competencia con la heurística | Opción `--heuristica-v3` | `tests/test_v3_profesora.py`, `tests/test_control.py` |
| No calcular el óptimo (tarda) | Opción `--sin-optimo` | no aplica |

**Deshacer un cambio:** `git restore ada/`. Hacerlo antes del siguiente caso.

## 3. Verificar después de un cambio

```bash
python -m pytest            # todo, en pocos segundos
```

Varias pruebas fijan los supuestos por defecto. Si el cambio pedido modifica una fórmula o el desempate, es esperable que fallen las pruebas que la fijan: leer cuál falló y explicar por qué.

| Prueba | Cubre |
|---|---|
| `test_parte1.py` | Reparto voraz contra programación dinámica |
| `test_parte2.py` | Selección, cota y reducción |
| `test_red.py` | Influencia, lector de casos y solución por rondas |
| `test_variantes.py` | V1 |
| `test_rondas.py` | V2 |
| `test_config.py` | Los cambios de la tabla anterior |
| `test_vecinos.py`, `test_v3_profesora.py` | V3 (modelo con α y caso de la profesora) |
| `test_variantes_profesora.py` | Casos `variante_1` y `variante_2` de la profesora |
| `test_registro.py` | Logs de la ejecución |
| `test_ronda.py`, `test_casos.py`, `test_csv.py` | Formato provisional y archivos de salida |

## 4. Qué decir de la garantía después de un cambio

- Políticas de V2: en el caso de la profesora el arrastre siempre es 0, porque cada ronda gasta todo lo que recibe; la política solo cambia cuánto le toca a cada ronda. La uniforme rinde más porque u es cóncava: repartir parejo entre rondas da más que concentrar al inicio (desigualdad de Jensen). Donde sí se ve el arrastre es en `casos/control/control_v2_politicas.json` (en la ronda 1 caen todos).
- Heurística de V3: nunca da menos que el voraz, pero no tiene garantía de aproximación (contraejemplo de la estrella en docs/03_variantes.md §V3.16).

- Reparto: el voraz solo es óptimo si la nueva u es creciente y cóncava.
- Selección: las cotas exigen f monótona y submodular. (1 − 1/e) solo vale con cupo y sin costos que restrinjan.
- Al cambiar fórmulas o quitar restricciones, repasar la cota antes de afirmarla.

## 5. Ensayo (Cristian Garcia Nastar, Juan Fernando Garcia Restrepo, Valentina Galvis Nieto)

Generar un caso que nadie haya visto (cambiar la semilla):

```bash
python -c "import json, os; from ada.casos_red import caso_red_sintetico as c; os.makedirs('casos/vivo', exist_ok=True); json.dump(c('ensayo', N=15, T=3, k=5, B=30, P=24, semilla=99), open('casos/vivo/ensayo.json', 'w'), indent=1)"
python -m experimentos.casos casos/vivo
```

| Integrante | Caso (semilla) | Cambios pedidos | Tiempo | Pasó pytest |
|---|---|---|---|---|
| Cristian | | | | |
| Juan Fernando | | | | |
| Valentina | | | | |

Definir antes: quién usa el teclado, quién explica y quién toma el relevo.
