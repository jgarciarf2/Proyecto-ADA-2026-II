<p align="center">
  <img src="assets/portada.svg" alt="Proyecto Red: reparto de presupuesto y selección de participantes" width="100%">
</p>

Una red de **N nodos** entrena un modelo durante **T rondas**. En cada ronda hay que decidir **qué nodos participan** y **cuánto presupuesto de ruido recibe cada uno**. Este repositorio tiene los algoritmos, la validación experimental, los casos de prueba con su evidencia y una interfaz web para explorar los resultados.

Proyecto semestral de **Análisis y Diseño de Algoritmos**, Universidad de Caldas, 2026-II. Profesora: Luz Enith Guerrero.

## Autores

| Integrante | GitHub |
|---|---|
| Cristian Garcia Nastar | [@CristianGarcia21](https://github.com/CristianGarcia21) |
| Juan Fernando Garcia Restrepo | [@jgarciarf2](https://github.com/jgarciarf2) |
| Valentina Galvis Nieto | [@valentinagn13](https://github.com/valentinagn13) |

## Contenido

1. [Cómo ejecutar, paso a paso](#1-cómo-ejecutar-paso-a-paso)
2. [El problema](#2-el-problema)
3. [Resultados](#3-resultados)
4. [Cómo funciona la solución](#4-cómo-funciona-la-solución)
5. [Estructura del repositorio](#5-estructura-del-repositorio)
6. [Ejecutar casos desde la consola](#6-ejecutar-casos-desde-la-consola)
7. [Experimentos](#7-experimentos)
8. [Formato de los casos](#8-formato-de-los-casos)
9. [Pruebas](#9-pruebas)
10. [Documentación](#10-documentación)

---

## 1. Cómo ejecutar, paso a paso

<p align="center">
  <img src="assets/pasos.svg" alt="Cuatro pasos: clonar, entorno virtual, dependencias y ejecutar" width="100%">
</p>

**Requisitos:** Python 3.10 o más reciente y git. Funciona en Windows, Linux y macOS.

**1. Clonar el repositorio**

```bash
git clone https://github.com/jgarciarf2/Proyecto-ADA-2026-II.git
cd Proyecto-ADA-2026-II
```

**2. Crear y activar el entorno virtual**

```bash
python -m venv .venv
.venv\Scripts\activate         # Windows
source .venv/bin/activate      # Linux o macOS
```

**3. Instalar las dependencias**

```bash
pip install -r requirements.txt       # núcleo, experimentos y pruebas
pip install -r requirements-app.txt   # interfaz web
```

**4. Comprobar la instalación**

```bash
python -m pytest
```

Debe terminar con `182 passed` en pocos segundos.

**5. Abrir la interfaz**

```bash
streamlit run app/principal.py
```

El navegador se abre en `http://localhost:8501`. La página **Cargar caso** ya trae resuelto el caso de la profesora. Desde ahí se puede subir cualquier otro JSON, cambiar el algoritmo y guardar la evidencia. Para cerrarla, presione `Ctrl + C` en la terminal.

> Todos los comandos se ejecutan desde la carpeta raíz y con el entorno virtual activado.

---

## 2. El problema

| Parte | Problema | Algoritmo | Complejidad |
|---|---|---|---|
| **1. Reparto** | Repartir B unidades de ruido entre los participantes, con utilidades cóncavas | Voraz con montículo; óptimo por intercambio | `O(N + B log N)` |
| **2. Selección** | Elegir hasta k nodos que maximicen una utilidad submodular f(S) | Voraz submodular con cota `1 − 1/e` | NP-difícil (reducción desde Cobertura Máxima) |
| **V1. Costos** | Cada nodo cuesta cᵢ y se exige Σ cᵢ ≤ P | Algoritmo A (razón + mejor nodo) y B (enumeración de 3 nodos) | `O(N²k)` y `O(N⁵k)` |
| **V2. Fallas** | Nodos que fallan al inicio de una ronda y vuelven en la siguiente | T rondas con fallas reproducibles y presupuesto acumulado por nodo | `O(T·(N²k + B log k))` |
| **V3. Vecinos** | El presupuesto de un nodo mejora la utilidad de sus vecinos | Voraz por unidades con reevaluación perezosa, cota `1 − 1/e` | `O(k'·d + B·k'·(d + log k'))` |

Las demostraciones, las reducciones y las funciones de eficiencia están en [docs/formulacion.md](docs/formulacion.md) y [docs/03_variantes.md](docs/03_variantes.md).

---

## 3. Resultados

**Caso de la profesora** (`entrada_G2_red_15_nodos`, 15 nodos, 3 rondas, k = 5, B = 30, P = 24):

| Métrica | Valor |
|---|---|
| Utilidad conjunta f(S), suma de las 3 rondas | **436,74**, igual al óptimo por fuerza bruta en las 3 rondas |
| Utilidad del reparto U(x) | **262,74**, óptima (voraz verificado con programación dinámica) |
| Verificaciones de restricciones | **28 de 28** se cumplen |

**Casos de variantes de la profesora** (`casos/profesora/variante_*.json`):

| Caso | Resultado |
|---|---|
| `variante_1` (costos) | El voraz, A y B llegan al óptimo: 12 elementos cubiertos con costo 12 |
| `variante_2` (fallas fijadas) | f = 51 y U = 389 en las 3 rondas |
| `variante_3`, subcaso aditivo | U = 118, óptimo (116 si se reparte sin ver a los vecinos) |
| `variante_3`, subcaso competencia | Voraz 16 frente a un óptimo de 18 (0 sin ver a los vecinos); con la heurística (`--heuristica-v3`) llega a 18 |

**Comparación de modelos en el caso de la profesora** (`entrada_G2_red_15_nodos`, mismas 3 rondas). El tiempo es el de una ejecución en nuestro equipo y cambia entre corridas; "—" indica que la fuerza bruta no aplica a ese modelo.

| Modelo | f(S) total | Óptimo de f | U(x) total | Tiempo | Verificaciones |
|---|---|---|---|---|---|
| Solución base | 436,74 | 436,74 | 262,74 | 0,43 ms | 28 de 28 |
| V1, algoritmo A | 435,32 | 436,74 | 259,85 | 0,54 ms | 31 de 31 |
| V1, algoritmo B | 435,75 | 436,74 | 249,38 | 54,65 ms | 31 de 31 |
| V2, p = 0 (semilla 7) | 436,74 | 436,74 | 262,74 | 0,43 ms | 31 de 31 |
| V2, p = 0,2 (semilla 7) | 431,77 | 431,77 | 282,79 | 0,32 ms | 31 de 31 |
| V2, p = 0,2, B total con gasto uniforme | 431,77 | — | 159,61 | 0,25 ms | 34 de 34 |
| V2, p = 0,2, B total con gasto concentrado | 431,77 | — | 156,28 | 0,25 ms | 34 de 34 |
| V3, α = 0 | 436,74 | — | 262,74 | 0,61 ms | 31 de 31 |
| V3, α = 0,5 | 435,74 | 436,59 | 340,38 | 1,33 ms | 31 de 31 |
| V3, α = 1 | 434,36 | 436,14 | 392,70 | 1,66 ms | 31 de 31 |

Con las políticas, B = 30 es el presupuesto de las 3 rondas y no el de cada una, por eso U baja; la uniforme rinde más que la concentrada porque u es cóncava. En V2 con p = 0,2 el óptimo de f es el del estado de fallas observado.

**Ganancia de tener en cuenta a los vecinos (V3)**, en el mismo caso: el reparto de la V3 contra el de la Parte 1 (que no ve a los vecinos), evaluados los dos con U_α.

| α | U del voraz de V3 | U sin ver a los vecinos | Ganancia | Óptimo (3 rondas) |
|---|---|---|---|---|
| 0 | 262,74 | 262,74 | 0 % | 262,74 |
| 0,25 | 301,68 | 301,58 | 0,03 % | 301,68 |
| 0,5 | 340,38 | 339,42 | 0,28 % | 340,38 |
| 1 | 392,70 | 387,43 | 1,36 % | 392,70 |

El voraz de V3 llega al óptimo en los cuatro casos. En este caso la ganancia es pequeña y crece con α.

**Validación experimental:** el tiempo medido de cada algoritmo se compara con su función de eficiencia ajustada en al menos 5 tamaños de entrada, y el cociente medido/predicho se mantiene alrededor de 1. Con solo el cupo k, el voraz de selección nunca quedó por debajo de la cota `1 − 1/e` frente al óptimo. Las gráficas están en `resultados/` y en la página **Experimentos** de la interfaz.

> **Supuestos.** Los casos de la profesora no traen la fórmula de f ni de uᵢ. Usamos uᵢ(x) = aᵢ·ln(1 + x) y una influencia probabilística f(S) = Σᵥ aᵥ·(1 − Πᵤ∈S (1 − wᵤᵥ)), que es monótona y submodular. En `variante_3`, las fórmulas de h y γ también son supuestos nuestros. Todos están reunidos en [ada/config.py](ada/config.py) y justificados en [docs/03_variantes.md](docs/03_variantes.md).

---

## 4. Cómo funciona la solución

<p align="center">
  <img src="assets/flujo_ronda.svg" alt="Flujo: caso JSON, selección, reparto, verificación y evidencia, repetido en cada ronda" width="100%">
</p>

En cada ronda, la **Parte 2** elige el grupo S respetando el cupo k y el presupuesto de participación P. Luego, la **Parte 1** reparte B unidades de ruido entre los elegidos, sin que ningún nodo pase su presupuesto total acumulado. Después se revisan todas las restricciones y se recalculan f(S) y U(x) desde cero. El resultado se guarda con las trazas de los dos voraces (nodo elegido o unidad entregada y su ganancia marginal en cada paso).

---

## 5. Estructura del repositorio

<p align="center">
  <img src="assets/arquitectura.svg" alt="Capas: app, experimentos y tests sobre el núcleo ada; casos de entrada y resultados de salida" width="100%">
</p>

```
Proyecto-ADA-2026-II/
├── ada/                   núcleo: solo calcula, no imprime ni escribe archivos
│   ├── parte1/            voraz con montículo y verificador por programación dinámica
│   ├── parte2/            cobertura, influencia, voraz submodular, fuerza bruta y reducción
│   ├── variantes/         costos.py (V1), rondas.py (V2), vecinos.py y vecinos_tabla.py (V3)
│   ├── casos_red.py       lector del formato de la profesora
│   ├── solucion_red.py    solución por rondas (selección + reparto)
│   ├── verificacion.py    revisión de restricciones
│   └── config.py          supuestos del modelo
├── experimentos/          ejecución de casos, mediciones de tiempo y gráficas
├── app/                   interfaz web en Streamlit
├── tests/                 pruebas de correctitud con pytest
├── casos/                 entradas: profesora/, propios/, control/ y ejemplos/
├── resultados/            CSV, gráficas y evidencia de cada caso
├── docs/                  formulación, variantes, manual técnico e informe final
└── assets/                imágenes de este README
```

Cada algoritmo existe en una sola versión. El conteo de operaciones y las trazas se activan con parámetros opcionales (`contador=`, `traza=`), y el docstring de cada uno deduce su T(n) paso a paso. La descripción completa de cada módulo está en el [manual técnico](docs/manual_tecnico.md).

---

## 6. Ejecutar casos desde la consola

```bash
python -m experimentos.casos casos/profesora/                     # casos de la profesora
python -m experimentos.casos casos/propios/                       # casos propios (situaciones límite)
python -m experimentos.casos casos/profesora/ --seleccion A       # V1 con el algoritmo A (o B)
python -m experimentos.casos casos/propios/ --variante V2 --probabilidad-falla 0.2 --semilla-fallas 7
python -m experimentos.casos casos/propios/ --variante V3 --alpha 0.5
python -m experimentos.casos casos/profesora/variante_3.json      # V3 de la profesora: sus dos subcasos
```

| Opción | Efecto |
|---|---|
| `--seleccion {ganancia,A,B}` | Algoritmo de selección (por defecto, voraz por ganancia) |
| `--variante {base,V2,V3}` | Solución base, con fallas (V2) o con efecto de vecinos (V3) |
| `--probabilidad-falla p` · `--semilla-fallas s` | Fallas reproducibles de V2 |
| `--politica {uniforme,concentrado}` | V2: B pasa a ser el presupuesto total de las T rondas; lo que una ronda no gasta pasa a la siguiente |
| `--heuristica-v3` | Competencia de V3: el mejor entre el voraz y todo el presupuesto a un solo nodo |
| `--alpha α` | Fuerza del efecto de vecinos en V3 (con 0 es la solución base) |
| `--sin-optimo` | No calcula el óptimo por fuerza bruta |

Cada caso crea `resultados/casos/<nombre>/` con `resultado.json`, `traza_seleccion.csv`, `traza_reparto.csv`, `reparto.csv` y `verificacion.csv`, y actualiza `resultados/casos/resumen.csv`. Las variantes agregan un sufijo a la carpeta (`__A`, `__V2_p0p2_s7`, `__V2_uniforme_q0p2_s7`, `__V3_a0p5`, `__heuristica`) para no sobrescribir la evidencia base. La interfaz genera exactamente la misma evidencia, en la misma carpeta, con el botón **Guardar como evidencia**: en **Cargar caso** se elige la variante (Base, V2 con q, semilla y política, o V3 con α) y, en competencia de V3, si se usa la heurística.

### Ejecutar datos externos y entregar los logs

Para resolver una carpeta de casos recibida (por ejemplo, los datos de la sustentación):

```bash
python -m experimentos.casos ruta/a/los/datos/
```

Cada ejecución deja dos registros, además de lo que se ve en la consola:

| Archivo | Contenido |
|---|---|
| `resultados/casos/logs/log_<fecha>_<hora>.txt` | Fecha, comando, opciones, versión del código (commit) y toda la salida de la ejecución |
| `resultados/casos/<nombre>/log.txt` | El mismo encabezado y solo las líneas de ese caso, junto a su evidencia |

Si un archivo está mal escrito o no es válido, el error queda en el log y la ejecución sigue con los demás casos.

Los dos logs también se ven en la interfaz, en la página **Evidencias**: la pestaña **Logs de ejecución** lista cada ejecución (la más reciente primero), y el detalle de cada caso termina con su `log.txt`. Los dos se pueden descargar. Guardar un caso desde **Cargar caso** también escribe su `log.txt`.

### Casos de control de la segunda entrega

Los controles de la guía están en `casos/control/`. Cada comando deja el resultado, el tiempo, las trazas y el log en `resultados/casos/<control>/`, y `tests/test_control.py` comprueba que los números sean los de la guía (V1 y V3) y los calculados a mano (V2).

| Variante | Comando | Resultado esperado |
|---|---|---|
| V1 · costos distintos | `python -m experimentos.casos casos/control/control_v1_razon_vs_mejor_nodo.json --seleccion A` | Voraz por razón solo: {N01} con 1. Mejor nodo: {N02} con 9. El algoritmo A entrega {N02} con 9, igual al óptimo; garantía (1 − 1/e)/2 |
| V2 · gasto uniforme | `python -m experimentos.casos casos/control/control_v2_politicas.json --variante V2 --probabilidad-falla 0.5 --semilla-fallas 41 --politica uniforme` | En la ronda 1 caen los 3 nodos: no se gasta nada y los 4 asignados pasan a la ronda 2. Asignado por ronda 4, 8, 4; gasta los 12. f = 41, U = 47,030 |
| V2 · gasto concentrado | la misma línea con `--politica concentrado` | Bases 6, 4, 2: la ronda 2 recibe 4 + 6 = 10. Misma selección (f = 41) y U = 43,425: como u es cóncava, repartir parejo entre rondas rinde más |
| V3 · competencia | `python -m experimentos.casos casos/control/control_v3_competencia.json` | Voraz (2, 0) con utilidad 7; óptimo (0, 2) con utilidad 9 |
| V3 · heurística | la misma línea con `--heuristica-v3` | (0, 2) con utilidad 9 = óptimo: gana "todo a B" sobre el voraz (7) |

Los mismos controles están en la interfaz: **Cargar caso**, grupo `control`. En la ronda 2 del control de V2 el voraz elige {N02, N01} (19,8) y el óptimo es {N01, N03} (21,2): es la falla del voraz por ganancia con costos que resuelve la V1.

---

## 7. Experimentos

| Comando | Qué mide | Tiempo |
|---|---|---|
| `python -m experimentos.parte1` | Reparto: tiempo contra `c₁N + c₂B log N` y conteo de comparaciones | ~3 min |
| `python -m experimentos.parte2` | Selección: cota `1 − 1/e`, tiempos y voraz frente a fuerza bruta | ~35 s |
| `python -m experimentos.influencia` | Voraz de influencia contra `c·N²·k` y su cota | ~1 min |
| `python -m experimentos.variantes` | V1: tiempos y calidad de A y B en 600 instancias | ~15 s |
| `python -m experimentos.rondas` | V2: tiempos al variar N y T, calidad al variar p | ~1 min |
| `python -m experimentos.vecinos` | V3: tiempos al variar N y el grado, calidad al variar α | ~1 min 20 s |
| `python -m experimentos.exploracion_v3` | V3: tablas exploratorias | ~1 min |
| `python -m experimentos.politicas` | V2: calidad y tiempos de las políticas de gasto uniforme y concentrada | ~1 min |
| `python -m experimentos.competencia` | V3: calidad y tiempos de la heurística de competencia | ~30 s |

Las instancias salen de [ada/generadores.py](ada/generadores.py) con semilla fija, así que los conteos y las utilidades se reproducen exactamente; solo cambian los tiempos, que dependen del equipo. Los CSV se guardan en UTF-8 con BOM para que Excel los abra bien.

---

## 8. Formato de los casos

Un caso de la profesora tiene tres partes:

```json
{
  "parametros": {
    "numero_nodos": 15,
    "numero_rondas": 3,
    "cupo_participantes_por_ronda_k": 5,
    "presupuesto_ruido_por_ronda_B": 30,
    "presupuesto_costos_participacion_por_ronda": 24
  },
  "grafo": [{ "u": "N01", "v": "N02", "peso_influencia": 0.25 }],
  "nodos": [{ "id": "N01", "coeficiente_utilidad": 8.5,
              "presupuesto_total_nodo": 18, "costo_participacion": 3 }]
}
```

Los casos de variantes (`variante_1/2/3.json`) agregan `parametros.variante`, la lista `cubre` de cada nodo, utilidades en tabla y, según el caso, las fallas fijadas por ronda o los subcasos de vecinos. El programa reconoce cada formato solo. La especificación completa está en el [manual técnico](docs/manual_tecnico.md), §8.

---

## 9. Pruebas

```bash
python -m pytest
```

Las 182 pruebas comprueban, entre otras cosas:

- que el voraz del reparto coincida con la programación dinámica en 300 instancias;
- la monotonía y la submodularidad de f, y la cota `1 − 1/e` del voraz;
- el conteo de evaluaciones E(N, k) y el ejemplo de la reducción;
- los contraejemplos y las garantías de A y B en V1;
- las fallas reproducibles y los saldos de presupuesto en V2;
- el exacto, la cota y el caso α = 0 en V3;
- las políticas de gasto de V2 (lo asignado suma B y el arrastre) y la heurística de competencia de V3;
- los casos de control de la segunda entrega;
- la validación de casos con errores.

---

## 10. Documentación

| Documento | Contenido |
|---|---|
| [docs/formulacion.md](docs/formulacion.md) | Modelo formal, demostraciones, reducciones de NP-dureza y T(n) de cada algoritmo |
| [docs/03_variantes.md](docs/03_variantes.md) | Teoría y evidencia de V1 (costos), V2 (fallas) y V3 (vecinos) |
| [docs/informe_final.md](docs/informe_final.md) | Informe técnico final: solución base y variantes, reducciones, T(n), cotas, validación experimental y casos de la profesora |
| [docs/manual_tecnico.md](docs/manual_tecnico.md) | Arquitectura, UML, formatos de entrada y salida, pruebas y limitaciones |
| [docs/entrega-1/](docs/entrega-1/) | PDF de la primera entrega |
| [docs/entrega-final/](docs/entrega-final/) | PDF de la entrega final: informe técnico y manual de usuario |

El informe técnico final y el manual de usuario (con capturas de cada pantalla) se entregan aparte, en PDF y Word. Cada entrega se marca con una etiqueta de git para identificar la versión exacta del código.
