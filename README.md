# Proyecto ADA 2026-2: Reparto de presupuesto y selección de participantes

**Grupo 2 · Red** · Universidad de Caldas · Integrantes: Cristian Garcia Nastar, Juan Fernando Garcia Restrepo y Valentina Galvis Nieto.

Proyecto semestral de Análisis y Diseño de Algoritmos. Una red de N nodos entrena un modelo en T rondas. En cada ronda hay que decidir **qué nodos participan** (Parte 2) y **cuánto presupuesto de ruido se le da a cada uno** (Parte 1).

| Parte | Problema | Técnica | Dificultad |
|---|---|---|---|
| 1. Reparto del presupuesto | Repartir B unidades entre N nodos con utilidades cóncavas | Voraz con montículo, óptimo por intercambio | Polinomial: `O(N + B log N)` |
| 2. Selección de participantes | Elegir k de N nodos que maximicen una utilidad submodular | Voraz submodular, cota `(1 − 1/e)` | NP-difícil (reducción desde Cobertura Máxima) |
| Variantes (todas obligatorias) | Costos de participación · T rondas con fallas · nodos vecinos | V1, V2 y V3 implementadas con experimentos (`docs/03_variantes.md`) | V1: garantías por régimen; V2: cota local 1/k con costos; V3: voraz por unidades con cota (1 − 1/e) |

---

## 1. Qué se nos evalúa

| Componente | Peso |
|---|---|
| Formalización (n, entrada, salida, objetivo) | 10 % |
| Prueba de NP-dureza por reducción | 10 % |
| T(n) del algoritmo exacto, deducida paso a paso | 10 % |
| Algoritmo aproximado: diseño, T(n) y cota | 15 % |
| Validación experimental (tiempo medido vs. teoría, mínimo 5 tamaños de n) | 10 % |
| **Sustentación** (grupal sin notas + individual) | **45 %** |

En la sustentación grupal cada uno debe poder explicar **sin notas** la reducción de NP-dureza y la deducción de T(n) del exacto.

---

## 2. Estado frente al cronograma

| Semanas | Hito | Estado |
|---|---|---|
| 1-2 | Equipo, variante y formalización escrita (sin código) | ✅ Formulación base, V2 y V3: `docs/formulacion.md`, `docs/03_variantes.md` |
| 3-4 | Prueba de NP-dureza (revisa la profesora) | ✅ Hecha: `docs/formulacion.md` §7 (desde Cobertura Máxima y desde Conjunto Dominante) |
| 5-6 | Algoritmo exacto y su T(n) | ✅ Parte 1 (voraz + verificador DP); ✅ Parte 2 (fuerza bruta) |
| 7-8 | Aproximado, su T(n) y su cota | ✅ Voraz submodular con `(1 − 1/e)` |
| 9-10 | Experimentos | ✅ Partes 1 y 2, V1, V2 y V3 |
| 11 | Entrega final y sustentación | ⬜ |

**Estado del repositorio:** la solución base y las tres variantes están implementadas, con evidencia por caso en `resultados/casos/`. V2 incluye experimentos de tiempo al variar N y T, y calidad al variar p, en `resultados/variantes/v2/`. V3 (efecto de vecinos) está formalizada en `docs/03_variantes.md` (modelo, contraejemplo al voraz de la Parte 1, cota (1 − 1/e) y T(n)) e implementada en `ada/variantes/vecinos.py`, con experimentos en `resultados/variantes/v3/` y evidencia por caso en `resultados/casos/*__V3_a<α>/` (#33). Los tres casos de variantes de la profesora (`casos/profesora/variante_*.json`) también se resuelven; en V3, las fórmulas de h y γ son supuestos sin confirmar (pregunta 5 de §5). El informe técnico final que integra todo está en `docs/informe_final.md` (issue #18).

---

## 3. Arquitectura

El código está separado en tres capas: **lógica** (`ada/`), **medición** (`experimentos/`) y **correctitud** (`tests/`). Cada archivo tiene una sola responsabilidad y menos de ~150 líneas, para que se pueda explicar en la sustentación.

```
Proyecto-ADA-2026-II/
├── README.md                     ← este archivo: mapa del proyecto
├── requirements.txt              ← numpy, matplotlib, pytest
├── pytest.ini                    ← configuración de las pruebas
│
├── ada/                          ← TODA la lógica (no dibuja ni escribe archivos)
│   ├── modelo.py                 ← dataclasses: InstanciaReparto, InstanciaCobertura, InstanciaInfluencia
│   ├── utilidades.py             ← utilidades cóncavas: UtilidadLog, UtilidadRaiz, UtilidadSaturacion, UtilidadTabla, UtilidadConTope
│   ├── generadores.py            ← todas las instancias sintéticas (semilla fija)
│   ├── parte1/
│   │   ├── voraz.py              ← voraz con heap O(N + B log N) + ContadorComparaciones
│   │   └── dp.py                 ← verificador exacto O(N·B²)
│   ├── parte2/
│   │   ├── cobertura.py          ← f(S) y ganancia marginal
│   │   ├── voraz.py              ← voraz submodular O(N·k·d), cota (1 − 1/e)
│   │   ├── fuerza_bruta.py       ← óptimo exacto O(C(N,k)·k·d)
│   │   ├── reduccion.py          ← reducción desde Cobertura Máxima
│   │   └── influencia.py         ← utilidad de influencia sobre el grafo (formato de la profesora)
│   ├── casos.py                  ← formato JSON provisional: leer y validar, óptimo de referencia, resultado serializable
│   ├── config.py                 ← supuestos que se pueden cambiar: utilidades y restricciones
│   ├── casos_red.py              ← lector del formato de la profesora (parametros, grafo, nodos)
│   ├── solucion_red.py           ← solución base por rondas; selección/reparto reutilizados por V2
│   ├── casos_variantes.py        ← lector de los casos de variantes de la profesora (V1 y V2 con cobertura)
│   ├── solucion_variantes.py     ← resuelve esos casos con los algoritmos de V1 y V2 (f de cobertura, tablas)
│   ├── casos_v3.py               ← separa y lee los subcasos aditivo y competencia de variante_3
│   ├── solucion_v3.py            ← resuelve esos subcasos (reparto con el efecto de los vecinos)
│   ├── ronda.py                  ← solución base: selecciona k nodos y reparte B entre ellos, con trazas
│   ├── verificacion.py           ← revisa |S| ≤ k, Σxᵢ ≤ B, xᵢ entero ≥ 0 y los valores recalculados
│   └── variantes/
│       ├── costos.py             ← V1: A (razón + mejor nodo, O(N²k)) y B (enumeración, O(N⁵k))
│       ├── rondas.py             ← V2: fallas temporales reproducibles y resolución de T rondas
│       ├── vecinos.py            ← V3: reparto con efecto de vecinos (voraz perezoso con cota 1 − 1/e, exacto y cota continua)
│       └── vecinos_tabla.py      ← V3 del caso de la profesora: aditivo (separable) y competencia (voraz y exacto)
│
├── experimentos/                 ← miden, guardan CSV y grafican contra la teoría
│   ├── comun.py                  ← medir (mediana), guardar CSV, gráfica medido/teoría/cociente
│   ├── casos.py                  ← ejecuta casos .json desde la consola
│   ├── evidencia.py              ← escribe resultado.json, trazas, verificación y resumen
│   ├── ejemplos.py               ← genera casos/ejemplos/ y casos/propios/
│   ├── tabla_v1.py               ← V1: tabla por caso con el voraz por ganancia, A y B (régimen, cota, razón, tiempo)
│   ├── parte1.py
│   ├── parte2.py
│   ├── influencia.py             ← voraz de influencia: tiempo contra c·N²·k y cota (1 − 1/e) en 300 instancias
│   ├── variantes.py              ← V1: tiempos de A y B contra la teoría y calidad contra el óptimo en 600 instancias
│   ├── rondas.py                 ← V2: tiempos al variar N y T; calidad al variar p
│   ├── vecinos.py                ← V3: tiempos al variar N y el grado; calidad al variar α (exacto y cota continua)
│   ├── exploracion_v3.py         ← V3: tablas exploratorias de docs/03_variantes.md §V3.10, con las funciones de vecinos.py
│   ├── figuras_informe.py        ← figuras del documento de formulación
│   ├── figuras_manual.py         ← diagramas UML del manual técnico
│   └── figuras_variantes.py      ← figuras de docs/03_variantes.md (contraejemplos de V1)
│
├── app/                          ← interfaz en Streamlit (solo muestra; no tiene lógica)
│   ├── principal.py              ← punto de entrada y navegación
│   ├── paginas.py                ← Cargar caso (con selector de algoritmo) · Evidencias
│   ├── demo.py                   ← Modo demo con comparación base/V1, simulación V2 y reparto V3
│   ├── pagina_experimentos.py    ← gráficas de experimentos (Partes 1/2, V1, V2 y V3)
│   ├── vista_resultado.py        ← métricas, pestañas y verificación de un caso
│   ├── vista_red.py              ← vista de los casos de la profesora (rondas, influencia, presupuesto por nodo)
│   ├── vista_cobertura.py        ← lo que cambia en esa vista con los casos de variantes (qué cubre cada nodo, vecinos en V3)
│   ├── graficas.py               ← selección paso a paso, mapa de cobertura, nivel de agua del reparto
│   └── estilos.py                ← colores, íconos SVG y CSS
│
├── casos/profesora/              ← casos entregados por la profesora (el de 15 nodos y variante_1/2/3)
├── casos/propios/                ← casos propios en el formato de la profesora (situaciones límite, V2 y V3)
├── casos/ejemplos/               ← casos de ejemplo en el formato JSON provisional
│
├── tests/                        ← correctitud en menos de 1 s
│   ├── test_parte1.py            ← voraz == DP (300 casos), presupuesto, conteo, contraejemplo sin concavidad
│   ├── test_parte2.py            ← monotonía/submodularidad, cota (1 − 1/e), E(N,k), ejemplo de la reducción
│   ├── test_ronda.py             ← trazas, verificación de restricciones y solución base
│   ├── test_casos.py             ← formato de casos (válidos e inválidos) y ejecución de un caso
│   ├── test_red.py               ← influencia submodular, voraz con costos, caso de la profesora
│   ├── test_variantes.py         ← V1: contraejemplos y cotas de A/B
│   ├── test_rondas.py            ← V2: fallas reproducibles, nodos no disponibles y saldos de ruido
│   ├── test_config.py            ← cambios de supuestos, nombres de campos y V1 + V2
│   ├── test_csv.py               ← los CSV se escriben en UTF-8 con BOM
│   ├── test_variantes_profesora.py ← casos variante_1 y variante_2: óptimo, garantía, fallas fijadas, validación
│   ├── test_v3_profesora.py      ← variante_3: aditivo óptimo (= DP), competencia contra el exacto, validación
│   └── test_vecinos.py           ← V3: igual a la Parte 1 con α = 0, exacto, cota (1 − 1/e), contraejemplo, supuestos
│
├── sustentacion/                 ← material interno: guía de cambios rápidos y guía de estudio
├── resultados/{parte1,parte2,influencia,variantes,casos}/   ← CSV, gráficas y evidencia de cada caso
├── docs/                         ← documentación técnica en Markdown
│   ├── 01_formalizacion_y_parte1.md, 02_parte2.md  ← notas teóricas iniciales de las Partes 1 y 2
│   ├── formulacion.md            ← formulación completa de la primera entrega (modelo, demostraciones, reducciones, T(n))
│   ├── manual_tecnico.md         ← manual técnico: arquitectura, UML, formatos, ejecución, pruebas, limitaciones
│   ├── 03_variantes.md           ← teoría y evidencia de V1 (costos), V2 (fallas) y V3 (vecinos)
│   ├── informe_final.md          ← informe técnico final: base y variantes, reducciones, T(n), cotas y validación
│   ├── figuras/                  ← diagramas del documento (python -m experimentos.figuras_informe)
│   └── entrega-1/                ← PDF entregados: informe (formulación) y manual técnico
└── entregables/                  ← informe, manual y evidencias en PDF/Word (NO se sube al repo)
```

**Solución base de una ronda** (`ada/ronda.py`): `resolver_ronda(conjuntos, pesos, k, utilidades, B)` elige S con el voraz submodular, reparte B entre los nodos de S con el voraz de heap y verifica las restricciones. Devuelve la selección, el reparto, las trazas de los dos voraces (nodo elegido y ganancia marginal en cada paso), un resumen del reparto por nodo y el tiempo de cada parte. Costo: `T = O(N·k·d + B log k)`.

**Reglas para mantenerlo ordenado:**
- `ada/` solo calcula: no imprime, no grafica, no escribe archivos. `experimentos/` mide y grafica.
- Los algoritmos reciben los datos sueltos, como en el pseudocódigo del documento (`voraz_heap(utilidades, B)`). Las dataclasses de `modelo.py` sirven para generar y pasar instancias completas.
- Hay **una sola versión** de cada algoritmo. Para contar operaciones o registrar la traza se le pasa un parámetro opcional (`contador=`, `traza=[]`) en vez de copiar el algoritmo. Sin esos parámetros, el algoritmo hace exactamente lo mismo.
- Las instancias salen siempre de `generadores.py` con semilla fija, para poder reproducir los resultados.
- Una utilidad nueva es una clase que hereda de `Utilidad` e implementa `__call__`.
- Toda función nueva de `ada/` lleva su prueba en `tests/` y su costo en el docstring.
- Commits pequeños y en español, uno por cosa.

### Cómo agregar una variante (ejemplo V1)
1. `ada/variantes/costos.py`: el algoritmo, con su T(n) en el docstring.
2. Si necesita datos nuevos, una dataclass en `modelo.py` y su generador en `generadores.py`.
3. `tests/test_variantes.py`: comparar contra fuerza bruta en instancias pequeñas.
4. `experimentos/variantes.py`: tiempos con al menos 5 tamaños de n, usando `experimentos/comun.py`.
5. `docs/03_variantes.md`: formalización, cota y resultados.
6. `sustentacion/guia_estudio.md`: demostraciones clave, complejidades, preguntas de práctica y mapa del código.
7. `sustentacion/guia_cambios.md`: cómo ejecutar casos en vivo y qué línea tocar para cada cambio pedido.

---

## 4. Lo que falta y propuesta de reparto

| # | Tarea | Para cuándo | Responsable |
|---|---|---|---|
| 1 | ~~Documento de la primera entrega~~ ✅ `docs/formulacion.md` + manual técnico | Primera entrega | |
| 2 | Variante 1 (costos): formalizar, implementar y citar la cota de Khuller, Moss y Naor (1999) | | |
| 3 | Variante 2 (T rondas con fallas): formalizar el modelo de fallas y el presupuesto acumulado | ✅ Formalización, implementación y experimentos en `docs/03_variantes.md`, `ada/variantes/rondas.py` y `resultados/variantes/v2/` |
| 4 | Variante 3 (vecinos): formalizar el efecto de los vecinos y ver si se conserva la concavidad | ✅ Formalización en `docs/03_variantes.md` (#14); implementación, pruebas y experimentos en `ada/variantes/vecinos.py` y `resultados/variantes/v3/` (#15); evidencia por caso en `resultados/casos/*__V3_*` (#33) |
| 5 | ~~Reorganizar carpetas según la §3~~ ✅ hecho | — | |
| 6 | Experimentos de las variantes (mínimo 5 tamaños de n) | Semanas 9-10 | |
| 7 | Informe técnico final | Semana 11 | Todos · borrador en `docs/informe_final.md` (#18), falta pasarlo al formato de entrega |
| 8 | Ensayar la sustentación: reducción y T(n) sin notas | Semana 11 | Todos |

### Ideas iniciales para las variantes
- **V1 Costos:** cada nodo tiene un costo `c_i` y se exige `Σ c_i ≤ P` en lugar de `|S| ≤ k`. El voraz por razón ganancia/costo, solo, puede ser muy malo. Hay dos versiones conocidas: tomar el mejor entre ese voraz y el mejor nodo individual da `(1 − 1/e)/2`, y enumerar parcialmente todos los conjuntos de 3 nodos y completar con el voraz da `(1 − 1/e)`.
- **V2 Rondas:** repetir la selección T veces. Antes de cada ronda una fracción de nodos falla y no está disponible, y el presupuesto de ruido de cada nodo se descuenta ronda a ronda.
- **V3 Vecinos:** grafo `G = (V, E)`. Por ejemplo, `u_i(x_i + α · Σ_{j ∈ vecinos(i)} x_j)`. Si el efecto ya no es separable, el voraz de la Parte 1 puede dejar de ser óptimo, y eso hay que demostrarlo o mostrarlo con un contraejemplo.

---

## 5. Preguntas para la profesora

1. El cronograma habla de "elección de la variante" en las semanas 1-2, pero el §4.4 dice que las variantes son "todas obligatorias". ¿Hacemos las tres? ¿En la primera entrega se formalizan todas?
2. En la Parte 1 el enunciado toma n = N, pero el tiempo depende del **valor** de B (es pseudo-polinomial). ¿Acepta que el tamaño de entrada sea (N, B)?
3. Como algoritmo exacto de la Parte 2, ¿basta la fuerza bruta `O(C(N,k) · k · d)`?
4. Los casos traen un grafo con pesos de influencia pero no la fórmula de f ni de uᵢ. ¿Son correctas las que supusimos (ver §6, "Casos de la profesora")?
5. V3: el caso `variante_3.json` trae un subcaso "aditivo" (con una tabla h y γ) y otro de "competencia" (con γ), pero no la fórmula. Supusimos que en el aditivo el ruido de j le suma γ·h(xⱼ) a la utilidad de cada vecino, y que en competencia le quita entrada: yᵢ = máx(0, xᵢ − γ·Σ xⱼ). ¿Son esas las fórmulas? ¿Participan todos los nodos? (ver `docs/03_variantes.md` §V3.15)
6. V2: ¿el presupuesto de ruido es por nodo y se acumula en las T rondas? ¿Las fallas son aleatorias, y se conocen antes o después de seleccionar?
7. ¿Hay plantilla para el informe final? (La guía de la primera entrega ya respondió el formato: informe, repositorio y manual técnico.)

---

## 6. Cómo ejecutar

Requisitos: Python 3.10+. Todo se corre **desde la raíz del proyecto**.

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows  (Linux/Mac: source .venv/bin/activate)
pip install -r requirements.txt

python -m pytest                  # ejecutar las pruebas de correctitud
python -m experimentos.parte1     # ~3 min: tiempos, ajuste c1·N + c2·B·log N, conteo de comparaciones, efecto de la caché
python -m experimentos.parte2     # ~35 s: cota (1−1/e), tiempos del voraz, voraz vs. fuerza bruta y su T(n)
python -m experimentos.influencia # ~1 min: voraz de influencia contra c·N²·k y cota con y sin costos
python -m experimentos.variantes  # ~15 s: V1, tiempos de A y B y calidad contra el óptimo
python -m experimentos.rondas     # V2: tiempos al variar N/T y utilidad al variar p
python -m experimentos.vecinos    # ~1 min 20 s: V3, tiempos al variar N y el grado, y calidad al variar α
python -m experimentos.exploracion_v3  # ~1 min: V3, tablas exploratorias de docs/03_variantes.md §V3.4 y §V3.10
```

Los CSV y las gráficas quedan en `resultados/parte1/`, `resultados/parte2/`, `resultados/influencia/` y `resultados/variantes/`.

Para resolver los casos con los algoritmos de la variante V1: `python -m experimentos.casos casos/profesora/ --seleccion A` (o `B`). Esa evidencia va a `resultados/casos/<nombre>__A/` y no pisa la de la solución base. Su `verificacion.csv` trae una fila más por ronda con el régimen (k frente a kₘₐₓ(P)) y la cota que aplica. `python -m experimentos.tabla_v1` junta las tres versiones de cada caso en `resultados/variantes/v1_casos.csv` (`docs/03_variantes.md`, sección V1.11).

Para resolver casos con V2 y guardar fallas/disponibilidad: `python -m experimentos.casos casos/profesora/ --variante V2 --probabilidad-falla 0.2 --semilla-fallas 7`. La evidencia queda en `resultados/casos/<nombre>__V2_p0p2_s7/` e incluye `disponibilidad.csv`; el nombre conserva p y la semilla para no sobrescribir otros escenarios.

La evidencia de V2 incluye el caso de la profesora con p = 0 y p = 0.2, los 10 casos propios con p = 0.2, un caso propio con p = 0.8 y otro con una ronda intermedia donde todos los nodos caen. Los CSV guardan el orden y la ganancia marginal de selección, el estado por nodo y ronda, y cada unidad de reparto con su ganancia y acumulados. Los tiempos en `resultado.json` están en segundos; el resumen los presenta en milisegundos.

Para resolver casos con V3 (efecto de vecinos): `python -m experimentos.casos casos/profesora/entrada_G2_red_15_nodos.json --variante V3 --alpha 0.5`. La evidencia queda en `resultados/casos/<nombre>__V3_a0p5/`. La traza del reparto muestra, unidad por unidad, cuánto subió la entrada efectiva de cada vecino; `reparto_v3.csv` compara por ronda el voraz con el óptimo y con el reparto que no ve a los vecinos, y `verificacion.csv` agrega la garantía del Teorema V3.1. La evidencia de V3 incluye el caso de la profesora con α = 0, 0.5 y 1, los casos propios con α = 0.5, el caso sin aristas con α = 1 y `propio_v3_nodos_aislados` con α = 0 y 0.5 (`docs/03_variantes.md`, sección V3.14). El caso `variante_3.json` de la profesora trae su propio modelo de vecinos y se resuelve sin `--alpha` (ver abajo).

### Ejecutar casos (evidencia de la entrega)

```bash
python -m experimentos.casos                    # los casos de casos/ejemplos/
python -m experimentos.casos casos/profesora/   # los casos de la profesora
python -m experimentos.casos casos/propios/     # los casos propios (situaciones límite)
python -m experimentos.casos casos/propios/ --variante V2 --probabilidad-falla 0.2 --semilla-fallas 7
python -m experimentos.casos casos/propios/ --variante V3 --alpha 0.5
python -m experimentos.casos casos/profesora/variante_1.json --seleccion B   # V1 de la profesora con el algoritmo B
python -m experimentos.casos casos/profesora/variante_3.json                 # V3: sus dos subcasos
```

**Casos de variantes de la profesora** (`casos/profesora/variante_*.json`). Traen `parametros.variante` y su propio modelo: f(S) es el número de elementos distintos que cubren los nodos (lista `cubre`, la cobertura de la Parte 2).
- `variante_1` (costos): una selección con Σ cᵢ ≤ W, sin cupo k y sin reparto. Se resuelve con el voraz o con `--seleccion A`/`B`; los tres llegan al óptimo, 12 elementos con costo 12.
- `variante_2` (fallas): T = 3 rondas con los nodos caídos fijados en el caso, k = 4, B = 15 y utilidades en tabla. Cada ronda elige el mejor grupo posible y reparte de forma óptima: f = 51 y U = 389 en total. A y B no aplican porque no hay costos.
- `variante_3` (vecinos): el archivo trae dos subcasos, que se resuelven por separado (`variante_3__aditivo` y `variante_3__competencia`). Las fórmulas de h y γ son supuestos nuestros (pregunta 5 de §5). En el aditivo, la utilidad sigue separable y el voraz es óptimo: 118, frente a 116 si no se ven los vecinos. En competencia, el voraz obtiene 16 y el óptimo 18, y el reparto que no ve a los vecinos obtiene 0. Teoría en `docs/03_variantes.md` §V3.15.

Se leen con [ada/casos_variantes.py](ada/casos_variantes.py) y se resuelven con [ada/solucion_variantes.py](ada/solucion_variantes.py), con los mismos algoritmos y verificaciones del resto. V3 usa además [ada/casos_v3.py](ada/casos_v3.py), [ada/solucion_v3.py](ada/solucion_v3.py) y [ada/variantes/vecinos_tabla.py](ada/variantes/vecinos_tabla.py).

**Casos de la profesora.** Traen N, T rondas, k, B y un presupuesto de participación P por ronda; un grafo con pesos de influencia; y por nodo un coeficiente de utilidad, un costo y un presupuesto total. Mientras la profesora no confirme las fórmulas, usamos estos **supuestos**: uᵢ(x) = aᵢ·ln(1 + x); f(S) = Σᵥ aᵥ·(1 − Πᵤ∈S (1 − wᵤᵥ)) con wᵥᵥ = 1 (influencia probabilística, monótona y submodular); grafo no dirigido; en cada ronda se exige |S| ≤ k y Σ cᵢ ≤ P a la vez, y ningún nodo pasa su presupuesto total. Están en [ada/config.py](ada/config.py). Cómo cambiarlos en vivo: [sustentacion/guia_cambios.md](sustentacion/guia_cambios.md).

Por cada caso se crea `resultados/casos/<nombre>/` con `resultado.json` (entrada, selección, reparto, tiempos, trazas y verificación), `traza_seleccion.csv`, `traza_reparto.csv` y `reparto.csv`. En los casos de la profesora también se crea `verificacion.csv`. Además se genera `resultados/casos/resumen.csv` con una fila por caso. El programa reconoce tres formatos: el de la profesora ([ada/casos_red.py](ada/casos_red.py)), el de sus casos de variantes ([ada/casos_variantes.py](ada/casos_variantes.py)) y el provisional que usamos antes de recibirlos ([ada/casos.py](ada/casos.py), solo para `casos/ejemplos/`). Los tres están descritos en `docs/manual_tecnico.md` §8.

### Interfaz visual

```bash
pip install -r requirements-app.txt
streamlit run app/principal.py
```

Tiene cuatro secciones. **Cargar caso** resuelve un JSON subido o guardado con el algoritmo de selección que se elija (voraz por ganancia, o A y B de la V1). **Evidencias** muestra los casos guardados en `resultados/casos/`. **Modo demo** genera casos con el modelo de la profesora (N, T, k, P, B, densidad y semilla), compara los algoritmos base/V1 contra el óptimo, permite simular V2 con probabilidad de falla y semilla reproducible, y resolver el reparto con efecto de vecinos (V3) para un α elegido. **Experimentos** reúne las gráficas de tiempo contra la teoría y calidad de V1, V2 y V3. La evidencia oficial de casos es la que generan los scripts de `experimentos/`.

