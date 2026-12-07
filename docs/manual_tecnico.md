# Manual técnico — Proyecto Red (Grupo 2)

Análisis y Diseño de Algoritmos · Universidad de Caldas · Entrega final

Las figuras se generan con `python -m experimentos.figuras_informe` y `python -m experimentos.figuras_manual`.

## 1. Propósito y alcance

Este manual explica cómo está construida la solución del Proyecto Red (parte base y variantes V1, V2 y V3) y cómo se usa. Está pensado para que alguien que no escribió el código pueda instalarlo, ejecutarlo con cualquier caso de prueba, entender qué hace cada parte, interpretar los resultados y modificarlo sin romperlo.

Cubre la instalación, la arquitectura, el modelo de clases, el flujo de ejecución, la implementación de cada algoritmo (con su correspondencia con el documento de formulación), la referencia de las funciones públicas, los formatos de entrada y salida, la ejecución paso a paso, la interfaz visual, las pruebas y los casos propios, la reproducibilidad, cómo extender el código, sus limitaciones y la solución de problemas frecuentes.

La justificación matemática (demostraciones, reducciones y funciones de eficiencia) está en el documento de formulación del problema. Aquí se cita cuando hace falta, pero no se repite. El código está en el repositorio github.com/jgarciarf2/Proyecto-ADA-2026-II, y la versión que corresponde a esta entrega es la que tiene la etiqueta entrega-final.

## 2. Requisitos e instalación

### 2.1 Requisitos

| Componente | Versión | Para qué se usa |
|---|---|---|
| Python | 3.10 o más reciente (probado con 3.14) | Todo el proyecto |
| numpy | cualquiera reciente | Ajuste por mínimos cuadrados en los experimentos |
| matplotlib | cualquiera reciente | Gráficas de los experimentos y figuras de los documentos |
| pytest | cualquiera reciente | Pruebas automáticas |
| streamlit, plotly, pandas | solo para la interfaz visual | Interfaz en el navegador (archivo requirements-app.txt) |

Los algoritmos solo usan la biblioteca estándar de Python (heapq, itertools, math, random, dataclasses). numpy y matplotlib se usan para medir y graficar. Los módulos de ada/ funcionan sin ellas, pero python -m experimentos.casos y la interfaz necesitan matplotlib.

### 2.2 Instalación

Desde la carpeta raíz del proyecto:

```text
python -m venv .venv
.venv\Scripts\activate                 (Windows)
source .venv/bin/activate              (Linux o macOS)
pip install -r requirements.txt
pip install -r requirements-app.txt     (solo si se va a usar la interfaz)
```

El entorno virtual .venv queda dentro del proyecto y está ignorado por git, así que no se sube al repositorio.

### 2.3 Comprobar la instalación

```text
python -m pytest
```

Debe terminar con todas las pruebas aprobadas. Si alguna falla, la instalación o el código no están en buen estado (ver la sección 16).

## 3. Arquitectura

### 3.1 Capas y reglas

El código está separado en tres capas con responsabilidades distintas:

- **ada/ (núcleo):** solo calcula. No imprime, no dibuja y no lee ni escribe archivos. Recibe datos en memoria y devuelve resultados en memoria. Así se puede probar de forma aislada y reutilizar desde la línea de comandos, las pruebas y la interfaz.
- **experimentos/ (línea de comandos):** lee archivos, llama al núcleo, mide tiempos, guarda resultados y dibuja gráficas.
- **app/ (interfaz):** solo presenta. Reutiliza las mismas funciones de experimentos/ para resolver y guardar casos, así que la interfaz y la línea de comandos producen exactamente los mismos resultados.

Las pruebas (tests/) verifican el núcleo, y los datos (casos/) y la salida (resultados/) son carpetas aparte. La Figura 1 muestra las dependencias entre las partes.

![Figura 1](figuras/manual_componentes.png)

*Figura 1. Diagrama de componentes (UML): carpetas del proyecto y dependencias entre ellas.*

### 3.2 Estructura de carpetas

| Ruta | Contenido |
|---|---|
| ada/parte1/voraz.py | Voraz de reparto con montículo (voraz_heap) y contador de comparaciones |
| ada/parte1/dp.py | Programación dinámica exacta para el reparto (verificador) |
| ada/parte2/voraz.py | Voraz de selección genérico (voraz_general) y su versión de cobertura |
| ada/parte2/influencia.py | Utilidad de influencia, su estado incremental y su voraz |
| ada/parte2/cobertura.py | Utilidad de cobertura ponderada (casos sintéticos) |
| ada/parte2/fuerza_bruta.py | Óptimo exacto de la selección para casos pequeños |
| ada/parte2/reduccion.py | La reducción desde Cobertura Máxima, en código |
| ada/variantes/costos.py | Variante V1: algoritmos A y B con costos de participación y k_max |
| ada/variantes/rondas.py | Variante V2: generación reproducible de fallas y ejecución por rondas |
| ada/variantes/vecinos.py | Variante V3: reparto con efecto de vecinos (voraz perezoso, exacto, cota continua) |
| ada/variantes/vecinos_tabla.py | V3 del caso de la profesora: tablas aditivas, voraz y exacto de competencia |
| ada/casos_red.py | Lector, validador y generador del formato de la profesora |
| ada/solucion_red.py | Solución base por rondas; el reparto se puede cambiar con el parámetro repartidor (V3) |
| ada/casos_variantes.py | Lector y validador de los casos de variantes de la profesora (variante_1 y variante_2) |
| ada/solucion_variantes.py | Resuelve esos casos con los algoritmos de V1 y V2, con f de cobertura y utilidades en tabla |
| ada/casos_v3.py | Separa el archivo variante_3 en sus subcasos (aditivo y competencia) y los lee |
| ada/solucion_v3.py | Resuelve un subcaso de V3 de la profesora con resolver_caso_red y un repartidor propio |
| ada/config.py | Supuestos: utilidades y restricciones que se aplican |
| ada/verificacion.py | Verificación de restricciones |
| ada/utilidades.py | Funciones de utilidad cóncavas |
| ada/casos.py, ada/ronda.py | Formato provisional de casos sintéticos y su solución de una ronda |
| ada/modelo.py, ada/generadores.py | Clases de datos e instancias sintéticas con semilla fija |
| experimentos/casos.py | Ejecuta casos desde la consola |
| experimentos/evidencia.py | Escribe resultado.json, los CSV y el resumen |
| experimentos/consola.py | Lo que se imprime de cada caso (resumen y rondas); lo usan la consola, los logs y la interfaz |
| experimentos/registro.py | Logs: copia la salida al log general de la ejecución y al log.txt de cada caso |
| experimentos/ejemplos.py | Genera los casos de ejemplo y propios |
| experimentos/tabla_v1.py | Junta la evidencia de un caso con el voraz por ganancia, A y B en una tabla |
| experimentos/parte1.py, parte2.py, influencia.py, variantes.py, vecinos.py | Miden tiempos contra la teoría y verifican las cotas |
| experimentos/exploracion_v3.py | Tablas exploratorias de V3 en docs/03_variantes.md, con las funciones de vecinos.py |
| experimentos/figuras_informe.py, figuras_manual.py, figuras_variantes.py | Figuras de los documentos |
| experimentos/comun.py | Medición con mediana, escritura de CSV y gráfica medido contra teórico |
| app/ | Interfaz en Streamlit |
| tests/ | Pruebas automáticas de las partes base y las variantes implementadas |
| casos/profesora/, casos/propios/, casos/ejemplos/ | Casos de prueba |
| resultados/ | Evidencia, tiempos y gráficas generadas |
| docs/ | Documentación en Markdown y figuras |

### 3.3 Decisiones de diseño

1. **Una sola versión de cada algoritmo.** El voraz de selección es una sola función, voraz_general, que recibe la utilidad como dos funciones: ganancia(i) y agregar(i). La utilidad de cobertura y la de influencia solo cambian esas dos funciones, así que cualquier corrección del algoritmo aplica a todas las utilidades a la vez.
2. **Lo opcional va por parámetros.** Contar operaciones (contador=, contar=) y registrar la traza (traza=) son parámetros opcionales del mismo algoritmo, no copias del código. Sin esos parámetros el algoritmo hace exactamente lo mismo.
3. **Los algoritmos reciben los datos sueltos**, igual que el pseudocódigo del documento: voraz_heap(utilidades, B), voraz_influencia(a, W, k, …). Las clases de datos sirven para leer y transportar casos, no para los algoritmos.
4. **Cálculo separado de los archivos.** Como el núcleo no escribe archivos, la evidencia sale de una sola función (guardar_evidencia), y el mismo resultado se puede mostrar en la interfaz sin volver a calcularlo.
5. **Semillas fijas.** Todos los datos sintéticos salen de generadores con semilla, así que cualquier resultado se puede repetir exactamente.
6. **Supuestos en un solo lugar.** Las fórmulas que la profesora no definió (la utilidad del reparto y la conjunta) se eligen en ada/config.py, junto con las restricciones que se aplican. Cambiarlas no requiere tocar los algoritmos.

## 4. Modelo de clases

La Figura 2 muestra las clases del núcleo. Los algoritmos son funciones; las clases representan datos (casos e instancias), funciones de utilidad y el estado interno que algunos algoritmos necesitan.

![Figura 2](figuras/manual_clases.png)

*Figura 2. Diagrama de clases (UML) del paquete ada.*

| Clase | Archivo | Responsabilidad |
|---|---|---|
| Utilidad | ada/utilidades.py | Clase base: da u(x+1) − u(x); las demás heredan e implementan __call__ |
| UtilidadLog | ada/utilidades.py | a·ln(1+x), la utilidad que usamos para los casos de la profesora |
| UtilidadConTope | ada/utilidades.py | Composición: envuelve otra utilidad y la deja constante después de un tope (el saldo del nodo) |
| UtilidadRaiz, UtilidadSaturacion, UtilidadTabla | ada/utilidades.py | Otras familias cóncavas, usadas en casos sintéticos |
| CasoRed | ada/casos_red.py | Un caso de la profesora ya validado: ids, a, W, costos, presupuestos, T, k, B, P |
| CasoCobertura | ada/casos_variantes.py | Un caso de variante de la profesora: lo que cubre cada nodo, costos, tablas de utilidad, caídos por ronda. Tiene los mismos atributos que CasoRed para reutilizar la solución por rondas |
| EstadoCobertura | ada/parte2/cobertura.py | Guarda los elementos ya cubiertos para calcular la ganancia de cobertura en O(d) |
| Caso, CasoInvalido | ada/casos.py | Un caso del formato provisional, y la excepción que dice qué campo está mal |
| EstadoInfluencia | ada/parte2/influencia.py | Guarda qᵥ para calcular la ganancia de influencia en O(N) |
| ContadorComparaciones | ada/parte1/voraz.py | Cuenta las comparaciones del montículo para validar T(n) |
| Instancia… (Reparto, Cobertura, Influencia, Costos) | ada/modelo.py | Instancias sintéticas |

## 5. Flujo de ejecución

### 5.1 De un archivo de caso a la evidencia

La Figura 3 muestra la secuencia de llamadas al ejecutar python -m experimentos.casos casos/profesora:

1. experimentos.casos lee el archivo JSON y pregunta con es_formato_red si es del formato de la profesora.
2. leer_caso_red valida todos los campos y construye un CasoRed. Si algo está mal, lanza CasoInvalido con un mensaje claro y el caso no se ejecuta.
3. resolver_caso_red repite, para cada ronda: calcular los candidatos (nodos con saldo), elegir los participantes con voraz_influencia, repartir el presupuesto con voraz_heap, verificar todas las restricciones, calcular el óptimo de referencia si el caso es pequeño y actualizar los saldos.
4. El resultado vuelve como un diccionario. guardar_evidencia lo escribe como resultado.json y como archivos CSV, y actualizar_resumen agrega la fila del caso a resumen.csv.

![Figura 3](figuras/manual_secuencia.png)

*Figura 3. Diagrama de secuencia (UML) de la ejecución de un caso de la profesora.*

### 5.2 Dentro de una ronda

La Figura 4 es el diagrama de actividades de la solución completa. La selección (Parte 2) siempre se resuelve antes del reparto (Parte 1), porque el reparto solo tiene sentido entre los nodos elegidos.

![Figura 4](figuras/fig01_flujo_ronda.png)

*Figura 4. Diagrama de actividades (UML) de una ejecución de T rondas.*

## 6. Implementación de los algoritmos

### 6.1 Voraz de reparto (Parte 1)

Archivo ada/parte1/voraz.py, función voraz_heap(utilidades, B, contador=None, traza=None). Recibe la lista de utilidades de los participantes (ya con su tope) y el presupuesto B, y devuelve (x, U): las unidades de cada participante y la utilidad total. Es la implementación directa del algoritmo VORAZ-REPARTO del documento; los comentarios señalan la línea del pseudocódigo:

```text
heap = [par((-u.marginal(0), i)) for i, u in enumerate(utilidades)]   # línea 2: ganancias iniciales
heapq.heapify(heap)                                                  # montículo en O(n)
for unidad in range(1, B + 1 if heap else 1):                        # línea 3: B iteraciones
    neg_g, i = heap[0]                                               # línea 4: mayor ganancia
    if -neg_g <= 0:                                                  # línea 5: nadie gana más
        break
    x[i] += 1                                                        # línea 6
    heapq.heapreplace(heap, par((-utilidades[i].marginal(x[i]), i)))  # línea 7: O(log n)
```

Detalles de la implementación:

- heapq es un montículo de mínimos, así que se guarda la ganancia con signo negativo para tener la mayor arriba.
- Los empates se resuelven por el índice del nodo, porque los pares (ganancia, i) se comparan en ese orden. Eso hace que el resultado sea determinista.
- Si no hay participantes (lista vacía), el ciclo no se ejecuta y el resultado es x = [] y U = 0.
- Con contador=ContadorComparaciones() los pares son tuplas que cuentan cada comparación; después de la ejecución, contador.heapify y contador.pasos tienen las comparaciones de cada fase.
- Con traza=[] se agrega un registro por unidad entregada: {unidad, nodo, ganancia_marginal}.

Costo: O(n + B log n), como se deduce en la sección 4.9 del documento de formulación.

### 6.2 Voraz de selección (Parte 2)

Archivo ada/parte2/voraz.py, función voraz_general(N, k, ganancia, agregar, candidatos=None, costos=None, presupuesto=None, contar=False, traza=None). Es el algoritmo VORAZ-SELECCIÓN del documento, escrito sin depender de la utilidad. Este es el núcleo del ciclo (fragmento simplificado: el código real además cuenta evaluaciones y registra la traza):

```text
restantes = set(candidatos)
for paso in range(min(k, len(restantes))):
    mejor, mejor_g = None, -1.0
    for i in restantes:
        if costos is not None and gastado + costos[i] > presupuesto:
            continue                                   # no cabe en P
        g = ganancia(i)                                # Δᵢ(S), costo τ
        if g > mejor_g or (g == mejor_g and i < mejor):
            mejor, mejor_g = i, g
    if mejor is None: break                            # ningún candidato cabe
    elegidos.append(mejor); restantes.remove(mejor); agregar(mejor)
    valor += mejor_g                                   # f(S) acumulada
    gastado += costos[mejor] if costos is not None else 0
```

El contrato de las dos funciones que recibe es simple: ganancia(i) devuelve f(S ∪ {i}) − f(S) para el grupo actual, y agregar(i) actualiza el estado interno de la utilidad cuando i entra al grupo. Con contar=True devuelve además el número de evaluaciones de la ganancia, que la teoría predice exactamente (kN − k(k−1)/2 sin costos). Con traza=[] agrega un registro por paso: {paso, nodo, ganancia_marginal, utilidad_acumulada, candidatos_evaluados} y, si hay costos, costo_acumulado.

### 6.3 Utilidad de influencia

Archivo ada/parte2/influencia.py. matriz_influencia(N, aristas) arma la matriz simétrica W con wᵥᵥ = 1. f_influencia(S, a, W) calcula la utilidad desde cero en O(N·│S│) y se usa para verificar. La clase EstadoInfluencia es la que usa el voraz: guarda qᵥ, la probabilidad de que v todavía no esté influido, y aplica las dos fórmulas de la sección 5.6 del documento:

$$
\Delta_i(S) = \sum_{v} a_v \, q_v \, w_{iv}, \qquad q_v \leftarrow q_v \,(1 - w_{jv}) \;\text{ al agregar } j
$$

Cada una cuesta O(N). voraz_influencia(a, W, k, …) crea el estado y llama a voraz_general con estado.ganancia y estado.agregar. Costo total: O(N²·k).

### 6.4 Fuerza bruta y límite de tamaño

Archivo ada/parte2/fuerza_bruta.py. fuerza_bruta_general(valor, k, candidatos, costos=None, presupuesto=None) prueba todos los grupos de 1 a k candidatos que cumplen el límite de costos y devuelve el de mayor utilidad. subconjuntos_a_probar(n, k) cuenta cuántos grupos revisaría: Σⱼ≤ₖ C(n, j). La solución solo calcula el óptimo de referencia cuando ese número es a lo sumo 200 000 (constante LIMITE_FUERZA_BRUTA de ada/solucion_red.py). Por ejemplo, con n = 15 y k = 5 son 4 944 grupos y sí se calcula; con n = 40 y k = 6 son 4 598 479 y no se calcula.

### 6.5 Programación dinámica (verificador)

Archivo ada/parte1/dp.py, función exacto_dp(utilidades, B). Calcula el reparto óptimo con la recurrencia mejorᵢ[b] = máx₀≤ₜ≤ᵦ (mejorᵢ₋₁[b − t] + uᵢ(t)), en O(n·B²). No supone concavidad, por eso sirve de juez imparcial para comprobar que el voraz es óptimo. Solo se usa en pruebas y en casos pequeños.

### 6.6 Verificación de restricciones

Archivo ada/verificacion.py. Cada función devuelve una lista de registros {restriccion, cumple, detalle} que van directo a la evidencia:

| Función | Revisa |
|---|---|
| verificar_seleccion(S, N, k) | │S│ ≤ k, que no haya nodos repetidos y que todos los nodos existan |
| verificar_reparto(x, B) | Σ xᵢ ≤ B y que cada xᵢ sea un entero mayor o igual que 0 |
| verificar_valor(nombre, reportado, recalculado) | Que el valor que devolvió el algoritmo coincida con el recalculado desde la solución (tolerancia 10⁻⁹) |
| todas_cumplen(verificaciones) | Si todos los registros se cumplen |

resolver_caso_red agrega dos más por ronda (Σ cᵢ ≤ P y xᵢ ≤ saldo del nodo) y una global (ningún nodo pasa su presupuesto total). En total son 9 por ronda más 1.

### 6.7 Solución por rondas

Archivo ada/solucion_red.py, función resolver_caso_red(caso, con_optimo=True, seleccion="ganancia", supuestos=None, repartidor=None). El parámetro seleccion elige el algoritmo de la Parte 2: "ganancia" es el voraz de la solución base, y "A" y "B" son los algoritmos de la variante V1 (sección 6.8). El parámetro repartidor cambia el reparto de cada ronda; por defecto es _reparto_base, que construye para cada participante la utilidad UtilidadConTope(uᵢ, rᵢ) y aplica voraz_heap, y la variante V3 le pasa el suyo (sección 6.10). Para cada ronda calcula los saldos rᵢ = Rᵢ − usadoᵢ, toma como candidatos los nodos con rᵢ > 0 y mide por separado el tiempo de la selección y el del reparto con time.perf_counter. La utilidad uᵢ y las restricciones salen de ada/config.py. Devuelve un diccionario con una entrada por ronda, los totales, el presupuesto usado por nodo, las verificaciones, los tiempos y la lista de supuestos. Costo: O(T·(N²·k + B log k)).

### 6.8 Variante V1: algoritmos A y B

Archivo ada/variantes/costos.py. Implementa los dos algoritmos con garantía de la variante de costos de participación. Su teoría (formalización, T(n), cotas y demostraciones) está en docs/03_variantes.md.

- **k_max(costos, P, candidatos=None):** cuántos nodos caben como máximo en P. Ordena los costos y toma los más baratos mientras quepan, en O(n log n). Si k ≥ k_max(P) el cupo no restringe y valen las cotas de los Teoremas V1.1 y V1.2; si no, solo las del Teorema V1.4.
- **algoritmo_a(a, W, k, costos, P, candidatos=None, contar=False):** el voraz por razón (voraz_influencia con razon=True), comparado al final con el mejor nodo individual. Cuesta O(N²·k). Garantiza ½(1 − 1/e) sin cupo restrictivo y 1/k con él.
- **algoritmo_b(…):** misma firma. Prueba los grupos factibles de 1 y 2 nodos y completa cada grupo factible de 3 nodos con el voraz por razón. Cuesta O(N⁵·k). Garantiza 1 − 1/e sin cupo restrictivo y 1/⌈k/3⌉ con él, y es exacto si k ≤ 3.

Los dos descartan primero los nodos con cᵢ > P y devuelven (S, valor), o (S, valor, evaluaciones) con contar=True. El voraz por razón no es una copia del voraz: es voraz_general con el parámetro razon=True, que solo cambia el criterio de cada paso (Δᵢ/cᵢ en lugar de Δᵢ, con razón infinita si cᵢ = 0):

```text
p = (g / costos[i] if costos[i] > 0 else float("inf")) if razon else g   # criterio del paso
if p > mejor_p or (p == mejor_p and i < mejor):
    mejor, mejor_g, mejor_p = i, g, p
```

Para arrancar desde un grupo G de tres nodos, B le pasa a voraz_influencia un EstadoInfluencia con G ya agregado, un cupo k − 3 y el presupuesto que queda, y suma f(G) a lo que el voraz agrega. En la solución por rondas, la traza de A y B lista los nodos en su orden de entrada con su ganancia marginal, sin candidatos evaluados (en B entran primero los tres del grupo inicial y después los del voraz por razón). Cada ronda resuelta con A o B guarda también el bloque garantia_v1: k, kₘₐₓ(P) sobre los candidatos, el régimen y la cota, que calcula garantia() de costos.py. Además agrega una fila a verificacion.csv que comprueba f(S) ≥ cota·OPT cuando hay óptimo. B solo se acepta con C(N, 3) ≤ 20 000, es decir, N ≤ 50; si no, se lanza ValueError.

En el caso de 15 nodos de la profesora el cupo restringe (k_max(24) = 7 > k = 5). Ahí el voraz por ganancia obtiene el óptimo, 436,74, y los algoritmos A y B quedan apenas por debajo, con 435,32 y 435,75. Con el cupo restrictivo A y B no tienen ventaja garantizada; su ventaja aparece cuando manda el presupuesto.

### 6.9 Variante V2: rondas con fallas

Archivo `ada/variantes/rondas.py`. `generar_fallas(N, T, probabilidad, semilla)` produce un flujo reproducible de estados de disponibilidad. `resolver_caso_red_v2(caso, probabilidad_falla, semilla_fallas=0, con_optimo=True, seleccion="ganancia", supuestos=None, politica=None)` procesa cada estado antes de elegir: excluye los nodos caídos y los nodos sin saldo de ruido, llama a la selección pedida (el voraz por ganancia, o A o B de la V1) y al reparto con montículo que usa la solución base, verifica que ningún nodo caído haya sido elegido y descuenta el reparto del presupuesto acumulado.

Las fallas son Bernoulli independientes por nodo y ronda, con una probabilidad común p. Se conocen al comienzo de la ronda, duran una ronda y no consumen presupuesto; el nodo vuelve a ser candidato en una ronda posterior si conserva saldo. Los supuestos completos y el análisis de garantía están en `docs/03_variantes.md`, sección V2.

El resultado incluye `probabilidad_falla`, `semilla_fallas`, nodos disponibles/caídos, traza de selección y reparto, verificaciones y tiempo por ronda. El algoritmo conserva una cota 1/k frente al óptimo factible del estado ya observado cuando el presupuesto de participación puede restringir; no afirma una cota para el plan óptimo global de todas las rondas.

**Políticas de gasto (segunda entrega).** Con `politica=None`, B es el presupuesto de cada ronda, como antes. Con `politica="uniforme"` o `"concentrado"`, B pasa a ser el presupuesto total de las T rondas. `presupuesto_base(B, T, politica)` reparte B entre las rondas: uniforme da ⌊B/T⌋ a cada una (el resto va a la última) y concentrado da a la ronda t una parte proporcional a T − t + 1 (el resto va a la ronda 1). En las dos, la suma es exactamente B. Lo que una ronda no gasta pasa a la siguiente (asignado_t = base_t + arrastre_{t−1}), y cada ronda se resuelve con `replace(caso, B=asignado_t)`, sin copiar el algoritmo. Con política se agregan tres verificaciones globales: que la suma de las bases sea B, que ninguna ronda gaste más de lo asignado y que el total gastado no pase de B. El resultado trae `politica` y la lista `presupuesto_rondas` (base, arrastre, asignado y gastado por ronda). Las políticas no cambian el orden del algoritmo: el arrastre cuesta O(1) por ronda y queda `O(T(N·k·τ + N) + B log k)`, con τ el costo de una ganancia marginal. Por la concavidad de las utilidades (desigualdad de Jensen), la política uniforme da en general más U que la concentrada (docs/03_variantes.md §V2.8 y docs/informe_final.md §11.7).

Si el caso trae las fallas fijadas, se pasan con el parámetro `fallas` (el conjunto de nodos caídos de cada ronda) y no se usan p ni la semilla. Así se resuelve el caso `variante_2` de la profesora (sección 6.12).

Costo con matriz de influencia densa: `O(T · (N²·k + B·log(k + 1)))`. El tiempo medido usa `time.perf_counter` e incluye generar fallas, seleccionar y repartir. Excluye el óptimo exacto opcional, las verificaciones y la escritura de archivos; el resultado lo expresa en segundos y el resumen de casos lo convierte a milisegundos.

### 6.10 Variante V3: efecto de los vecinos

Archivo `ada/variantes/vecinos.py`. La teoría (modelo, contraejemplo, Teorema V3.1 y T(n)) está en `docs/03_variantes.md`, sección V3. La V3 cambia solo el **reparto** de cada ronda; la selección es la de la solución base. Dentro del grupo S, cada participante aprovecha una entrada efectiva

$$
y_i = x_i + \alpha \sum_{j \in S,\, j \ne i} w_{ij}\, x_j, \qquad U_\alpha(x) = \sum_{i \in S} a_i \ln(1 + y_i)
$$

con los mismos pesos de influencia wᵢⱼ del grafo. El efecto de los vecinos no gasta el presupuesto de ningún nodo: el tope rᵢ se aplica a xᵢ. Con α = 0 la V3 es la Parte 1.

- **voraz_vecinos(a, vecinos, alpha, r, B, traza=None, contar=False):** entrega una unidad a la vez al nodo de mayor ganancia real Δⱼ, con un montículo y reevaluación perezosa. Por el Lema V3.2, los valores guardados son cotas superiores de las ganancias actuales, así que basta reevaluar el máximo y aceptarlo si sigue siendo mayor o igual que el siguiente:

```text
while heap:
    _, j = heapq.heappop(heap)
    g = _ganancia(j, y, a, vecinos, alpha)        # valor actual, O(1 + grado de j)
    if not heap or g >= -heap[0][0]:             # los demás valores son cotas superiores
        elegido = j
        break
    heapq.heappush(heap, (-g, j))
```

  Cuesta O(k′d + Σₜ Rₜ·(d + log k′)), con k′ participantes, d el grado máximo dentro de S y Rₜ las reevaluaciones de la unidad t. Garantiza (1 − 1/e) del óptimo (Teorema V3.1). Con contar=True devuelve también {evaluaciones, terminos}, que usan los experimentos.
- **exacto_vecinos(a, vecinos, alpha, r, B):** el óptimo por enumeración de los repartos con Σ xᵢ = mín(B, Σ rᵢ), en O(C(B + k′ − 1, k′ − 1)·k′). Se usa como verificador, igual que exacto_dp en la Parte 1.
- **cota_superior_continua(…):** cota superior del óptimo por Frank-Wolfe sobre la relajación continua, para medir la calidad donde enumerar es imposible.
- **mejorar_transferencias(…):** búsqueda local opcional, que mueve una unidad de un nodo a otro mientras mejore. No agrega garantía.
- **resolver_caso_red_v3(caso, alpha, con_optimo=True, seleccion="ganancia", max_repartos=200 000):** resuelve un caso de la profesora con T rondas. Reutiliza `resolver_caso_red` con su parámetro `repartidor`, así que la selección, los saldos por ronda y las verificaciones son los mismos de la solución base. Cuesta O(T·(N²k + kd + Bk(d + log k))).

Los vecinos se pasan como listas de adyacencia, vecinos[j] = [(i, wᵢⱼ), …]; vecinos_desde_matriz(W, S) las arma desde la matriz densa del caso en O(k′²). Con α = 0, el reparto de la V3 coincide unidad por unidad con el de la solución base, y lo comprueba una prueba.

En el caso de 15 nodos de la profesora, con α = 0,5 el voraz V3 obtiene el óptimo del reparto en las tres rondas: 111,866, 111,439 y 117,070. El reparto de la Parte 1, que no ve a los vecinos, obtendría 111,507, 111,290 y 116,625. El caso completo se resuelve en 0,43 s, incluido el óptimo por enumeración.

### 6.11 Correspondencia con los documentos

| Documento | Código | Prueba que lo comprueba |
|---|---|---|
| Algoritmo VORAZ-REPARTO y Teorema 1 | voraz_heap | test_voraz_igual_al_optimo_dp (300 casos contra la DP) |
| Lema 2 (el tope conserva la concavidad) | UtilidadConTope | test_ronda_cumple_restricciones_y_reparte_optimo |
| T(n, B) y costo del heapify | ContadorComparaciones | test_contador_no_cambia_el_resultado_y_respeta_cotas |
| Utilidad de influencia y Lema 4 | f_influencia, EstadoInfluencia | test_influencia_es_monotona_y_submodular |
| Algoritmo VORAZ-SELECCIÓN y E(N, k) | voraz_general, voraz_influencia | test_generador_de_influencia_y_conteo_de_evaluaciones |
| Teorema 3 (cota 1 − 1/e) | voraz_influencia | test_voraz_sin_costos_respeta_la_cota |
| Reducción desde Cobertura Máxima | reducir_desde_cobertura_maxima | test_ejemplo_de_la_reduccion |
| Algoritmo RESOLVER-CASO | resolver_caso_red | test_caso_de_la_profesora_cumple_todo, test_casos_limite |
| V1: contraejemplos y Teoremas V1.1, V1.2 y V1.4 (docs/03_variantes.md) | algoritmo_a, algoritmo_b | las 15 pruebas de tests/test_variantes.py |
| V2: algoritmo y garantía por estado observado (docs/03_variantes.md) | resolver_caso_red_v2, generar_fallas | tests/test_rondas.py |
| V3: contraejemplo (V3.4), Lema V3.2 y Teorema V3.1 | voraz_vecinos, exacto_vecinos | test_contraejemplo_de_la_seccion_v3_4, test_rendimientos_decrecientes_lema_v3_2, test_exacto_coincide_con_enumerar_todo_y_el_voraz_cumple_la_cota |
| V3: reevaluación perezosa (V3.6) | voraz_vecinos | test_reevaluacion_perezosa_igual_al_voraz_que_recalcula_todo |

### 6.12 Casos de variantes de la profesora

La profesora envió tres casos de prueba, `casos/profesora/variante_1.json`, `variante_2.json` y `variante_3.json`, con un modelo distinto del caso de 15 nodos: f(S) es el número de elementos distintos que cubren los nodos de S (la cobertura de la Parte 2) y, en V2, la utilidad del reparto viene en tabla. `ada/casos_variantes.py` los lee en un `CasoCobertura`, que tiene los mismos atributos que `CasoRed`, y `ada/solucion_variantes.py` los resuelve con las mismas funciones de las variantes, sin copiar ningún algoritmo:

- **V1** (`costos_participacion`): `resolver_caso_red` con la utilidad conjunta `COBERTURA`, sin cupo (k = N) y P = W. Es una sola selección y no hay reparto (B = 0). La selección puede ser el voraz por ganancia o los algoritmos A y B, con la fila de garantía y el óptimo por fuerza bruta. En el caso, los tres obtienen el óptimo: 12 elementos con costo 12 = W.
- **V2** (`rondas_con_fallas`): `resolver_caso_red_v2` con las fallas fijadas del caso, f de cobertura, sin costos y el reparto con `UtilidadTabla` de cada nodo y tope en su saldo. Las tablas se validan crecientes y cóncavas, así que el voraz de la Parte 1 sigue siendo óptimo. En el caso, cada ronda elige el mejor grupo posible y reparte de forma óptima: f = 30, 14 y 7, U = 30, 232 y 127. A y B no se aceptan, porque el caso no tiene costos.
- **V3** (`grafo_aditivo` y `grafo_competencia`): el archivo trae los dos subcasos juntos; `ada/casos_v3.py` los separa (`subcasos`) y cada uno se resuelve aparte con `ada/solucion_v3.py`. Participan todos los nodos (f(S) = |S|) y solo se decide el reparto. Como el caso no trae la fórmula de h y γ, se usan dos supuestos (docs/03_variantes.md §V3.15). En el aditivo, U = Σⱼ [uⱼ(xⱼ) + γ·grado(j)·h(xⱼ)] es separable y cóncava, así que el voraz de la Parte 1 es óptimo: se compara con `exacto_dp` y da 118. En competencia, yᵢ = máx(0, xᵢ − γ·Σ xⱼ), y el voraz por unidades (16) se compara con el óptimo por enumeración (18). En los dos se guarda también el reparto de la Parte 1 que no ve a los vecinos (116 y 0).
- **Heurística de competencia (segunda entrega).** `heuristica_competencia(tablas, vecinos, gamma, r, B, traza=None)`, en `ada/variantes/vecinos_tabla.py`, devuelve el mejor entre el voraz por unidades y "todo el presupuesto a un solo nodo" (min(B, rᵢ) unidades a i), la misma idea del algoritmo A de V1. Se activa con `heuristica_v3=True` (en consola, `--heuristica-v3`) y solo cambia el subcaso de competencia: en el caso de la profesora pasa de 16 a 18, el óptimo. La evidencia guarda también el valor del voraz solo y qué solución ganó. Costo: `O(B·N·(1 + d) + N·(N + |E|))`. Nunca da menos que el voraz, pero no tiene garantía de aproximación: en una estrella la razón puede bajar a 3/(2k) (docs/03_variantes.md §V3.16).

Costo: `O(T · (N·k·d + B log k))` con d = máx |cubreᵢ|, más la fuerza bruta si se pide el óptimo.

## 7. Referencia de funciones públicas

### 7.1 ada/casos_red.py

| Función | Parámetros | Devuelve | Costo |
|---|---|---|---|
| es_formato_red(datos) | Diccionario leído del JSON | True si tiene "parametros" y "grafo" | O(1) |
| leer_caso_red(datos, nombre="caso") | Diccionario del caso | CasoRed, o lanza CasoInvalido | O(N² + │E│) |
| caso_red_sintetico(nombre, N, T, k, B, P, R=18, densidad=1.0, costos=(2, 7), semilla=0) | Parámetros del caso; R puede ser un número o una lista | Diccionario en el formato de la profesora | O(N²) |

### 7.2 ada/solucion_red.py

| Función | Parámetros | Devuelve | Costo |
|---|---|---|---|
| resolver_caso_red(caso, con_optimo=True, seleccion="ganancia", supuestos=None, repartidor=None) | CasoRed; si se calcula el óptimo; "ganancia", "A" o "B"; Supuestos (None usa ada/config.py); reparto alternativo (V3) | Diccionario con rondas, totales, verificaciones y tiempos (sección 9.2) | O(T·(N²·k + B log k)) |

### 7.3 ada/parte1 y ada/parte2

| Función | Parámetros | Devuelve | Costo |
|---|---|---|---|
| voraz_heap(utilidades, B, contador=None, traza=None) | Lista de Utilidad, presupuesto | (x, U) | O(n + B log n) |
| exacto_dp(utilidades, B) | Lista de Utilidad, presupuesto | (x, U) óptimos | O(n·B²) |
| voraz_general(N, k, ganancia, agregar, candidatos, costos, presupuesto, contar, traza, razon) | Funciones de la utilidad y restricciones | (elegidos, valor) y, con contar, las evaluaciones | O(n·k·τ) |
| voraz_influencia(a, W, k, candidatos, costos, presupuesto, contar, traza, razon, estado) | Coeficientes, matriz, cupo y restricciones; razon=True para el voraz por razón; estado para continuar desde un grupo | (elegidos, valor) | O(N²·k) |
| f_influencia(S, a, W) | Grupo, coeficientes, matriz | f(S) | O(N·│S│) |
| matriz_influencia(N, aristas) | Lista de (u, v, w) con índices | Matriz W simétrica con diagonal 1 | O(N² + │E│) |
| fuerza_bruta_general(valor, k, candidatos, costos, presupuesto) | Función f, cupo, restricciones | (mejor grupo, valor) | O(Σⱼ≤ₖ C(n, j)·τ_f) |
| subconjuntos_a_probar(n, k) | Tamaños | Σⱼ≤ₖ C(n, j) | O(k) |
| voraz_submodular(conjuntos, pesos, k, contar, traza) | Utilidad de cobertura | (elegidos, valor) | O(N·k·d) |
| reducir_desde_cobertura_maxima(universo, subconjuntos, k, t) | Instancia de Cobertura Máxima | (conjuntos, pesos, k, t) | O(│U│ + Σ│Sᵢ│) |

### 7.4 ada/variantes/costos.py

| Función | Parámetros | Devuelve | Costo |
|---|---|---|---|
| k_max(costos, P, candidatos=None) | Costos y presupuesto | Máximo número de nodos que caben en P | O(n log n) |
| algoritmo_a(a, W, k, costos, P, candidatos=None, contar=False) | Instancia de la V1 | (S, valor) y, con contar, las evaluaciones | O(N²·k) |
| algoritmo_b(a, W, k, costos, P, candidatos=None, contar=False) | Instancia de la V1 | (S, valor) y, con contar, las evaluaciones | O(N⁵·k) |
| instancia_costos(N, semilla=0, densidad=0.5, regimen="presupuesto"), en ada/generadores.py | Tamaño, semilla y régimen ("presupuesto" o "mixto") | InstanciaCostos con a, W, costos, k y P | O(N²) |

### 7.5 ada/variantes/vecinos.py

Las funciones que evalúan la utilidad reciben g, la forma de la utilidad (por defecto math.log1p, es decir, ln(1 + y)).

| Función | Parámetros | Devuelve | Costo |
|---|---|---|---|
| voraz_vecinos(a, vecinos, alpha, r, B, traza=None, contar=False, g=log1p) | Coeficientes, listas de adyacencia, α ≥ 0, saldos y presupuesto | (x, U) y, con contar, {evaluaciones, terminos} | O(k′d + Σₜ Rₜ(d + log k′)) |
| exacto_vecinos(a, vecinos, alpha, r, B, g=log1p) | Igual | (x, U) óptimos | O(C(B + k′ − 1, k′ − 1)·k′) |
| repartos_a_probar(r, B) | Saldos y presupuesto | Cuántos repartos enumera el exacto | O(k′) |
| cota_superior_continua(a, vecinos, alpha, r, B, iteraciones=400) | Igual, solo con ln(1 + y) | Cota superior del óptimo entero | O(k′(1 + d) + k′ log k′) por iteración |
| mejorar_transferencias(x, a, vecinos, alpha, r, g=log1p) | Un reparto y la instancia | (x, U, movimientos) | O(k′³(1 + d)) por pasada |
| utilidad_vecinos(x, a, vecinos, alpha, g=log1p), entradas_efectivas(x, vecinos, alpha) | Un reparto | U_α(x) o el vector y | O(k′(1 + d)) |
| vecinos_desde_matriz(W, S) | Matriz de influencia y grupo | Listas de adyacencia locales de S | O(k′²) |
| resolver_caso_red_v3(caso, alpha, con_optimo=True, seleccion="ganancia", max_repartos=200 000, supuestos=None) | CasoRed, α y Supuestos (None usa ada/config.py; g sale de utilidad_reparto) | Diccionario como el de la sección 9.2, con los campos de V3 | O(T·(N²k + kd + Bk(d + log k))) |
| instancia_vecinos(N, grado, B, alpha, semilla=0, r=None), en ada/generadores.py | Tamaño, grado promedio, presupuesto, α y saldo | InstanciaVecinos con grado promedio exacto | O(N + m) |

### 7.6 experimentos/casos.py, evidencia.py y ejemplos.py

| Función | Qué hace |
|---|---|
| ejecutar_caso(datos, con_optimo=True, seleccion="ganancia", variante="base", probabilidad_falla=0.0, semilla_fallas=0, alpha=0.5, heuristica_v3=False, politica=None) | Reconoce el formato, lee y valida el caso, lo resuelve con la base, V2 (con o sin política de gasto) o V3 (con o sin la heurística de competencia) y devuelve el resultado serializable. Rechaza `politica` fuera de V2 con un caso de red |
| nombre_evidencia(res, seleccion, variante, probabilidad_falla, semilla_fallas, alpha) | Nombre de la carpeta de evidencia: el del caso más un sufijo por cada opción que cambia el resultado. Lo usan la consola y la interfaz, así que las dos guardan en la misma carpeta |
| guardar_evidencia(datos, res, salida) | Escribe resultado.json y los CSV en la carpeta salida |
| fila_resumen(res) | Una fila con las columnas de resumen.csv (las mismas para los dos formatos) |
| actualizar_resumen(base) | Rehace resumen.csv con todos los casos guardados |
| generar_ejemplos(), generar_propios() | Crean los casos de casos/ejemplos y casos/propios |
| caso_con_nodos_aislados(nombre, aislados, **args) | caso_red_sintetico sin las aristas de los nodos dados (caso propio de V3) |
| mostrar_resumen(res) (experimentos/consola.py) | Imprime la línea del caso y, por ronda, la selección, el reparto y lo que no se cumpla |
| encabezado(comando, opciones), log_general(base, cabecera), capturar(), guardar_log_caso(...) (experimentos/registro.py) | Arman el encabezado del log (fecha, comando, opciones, commit), copian lo impreso al log general y escriben el log.txt de cada caso |

## 8. Formato de entrada

### 8.1 Estructura

Un caso es un archivo JSON con tres bloques: "parametros", "grafo" y "nodos". El nombre del caso es el nombre del archivo, salvo que el JSON traiga un campo "nombre". Este es un caso mínimo completo y válido, con tres nodos y una ronda:

```text
{
  "parametros": {
    "numero_nodos": 3,
    "numero_rondas": 1,
    "cupo_participantes_por_ronda_k": 2,
    "presupuesto_ruido_por_ronda_B": 6,
    "presupuesto_costos_participacion_por_ronda": 5
  },
  "grafo": [
    { "u": "A", "v": "B", "peso_influencia": 0.5 },
    { "u": "B", "v": "C", "peso_influencia": 0.3 }
  ],
  "nodos": [
    { "id": "A", "coeficiente_utilidad": 8.0, "presupuesto_total_nodo": 10, "costo_participacion": 2 },
    { "id": "B", "coeficiente_utilidad": 5.0, "presupuesto_total_nodo": 10, "costo_participacion": 4 },
    { "id": "C", "coeficiente_utilidad": 6.0, "presupuesto_total_nodo": 10, "costo_participacion": 3 }
  ]
}
```

### 8.2 Campos y validaciones

| Campo | Significado | Regla que se valida |
|---|---|---|
| parametros.numero_nodos | N | Entero ≥ 0 e igual a la cantidad de nodos listados |
| parametros.numero_rondas | T | Entero ≥ 1 |
| parametros.cupo_participantes_por_ronda_k | k | Entero ≥ 1 |
| parametros.presupuesto_ruido_por_ronda_B | B | Entero ≥ 0 |
| parametros.presupuesto_costos_participacion_por_ronda | P | Entero ≥ 0 |
| grafo[].u, grafo[].v | Extremos de la arista | Ids de nodos existentes y distintos entre sí |
| grafo[].peso_influencia | wᵤᵥ | Número entre 0 y 1 |
| nodos[].id | Identificador | Obligatorio y sin repetir; puede ser texto o número |
| nodos[].coeficiente_utilidad | aᵢ | Número > 0 |
| nodos[].presupuesto_total_nodo | Rᵢ | Entero ≥ 0 |
| nodos[].costo_participacion | cᵢ | Número ≥ 0 |

El grafo puede tener cualquier cantidad de aristas, desde ninguna hasta todas. Cada arista se lee como no dirigida, así que basta escribirla una vez. Los pares que no aparecen tienen peso 0.

### 8.3 Mensajes de error

Si el caso no cumple una regla, leer_caso_red lanza CasoInvalido y el programa muestra uno de estos mensajes. La interfaz los muestra en un recuadro de error y la terminal escribe "archivo: no se pudo resolver: mensaje" y sigue con el siguiente archivo. Los valores true y false no cuentan como números, aunque Python los trate como 1 y 0, y tampoco se aceptan NaN ni Infinity. Cualquier otro fallo se muestra en la interfaz como "Error inesperado", sin la traza de Python.

| Mensaje | Causa |
|---|---|
| el caso debe ser un objeto JSON {...} | El archivo es una lista, un número o un texto suelto |
| parametros debe ser un objeto {...} | parametros es una lista, null u otro valor |
| nombre debe ser un texto sin '/' ni '\\' | El nombre no es texto o trae una ruta |
| parametros.<campo> debe ser un entero >= 0 | Falta un parámetro, es negativo, decimal o booleano |
| k y numero_rondas deben ser >= 1 | Cupo o número de rondas en 0 |
| nodos (o grafo) debe ser una lista | El campo es null, un objeto o un texto |
| nodos[i] (o grafo[j]) debe ser un objeto {...} | Un nodo o una arista escritos como texto o número |
| numero_nodos = N pero hay M nodos | La cantidad declarada no coincide con la lista |
| todos los nodos necesitan un 'id' distinto (texto o entero) | Falta un id, hay ids repetidos o un id no es texto ni entero |
| nodo X: coeficiente_utilidad debe ser un número > 0 | Coeficiente negativo, cero, booleano o infinito |
| nodo X: costo_participacion debe ser un número >= 0 | Costo negativo, booleano o infinito |
| nodo X: presupuesto_total_nodo debe ser un entero >= 0 | Presupuesto negativo, decimal o booleano |
| arista U-V: nodo desconocido | La arista menciona un id que no está en la lista de nodos |
| arista U-V: no puede unir un nodo consigo mismo | u y v son el mismo nodo |
| arista U-V: peso_influencia debe ser un número entre 0 y 1 | Peso fuera de [0, 1] o booleano |

### 8.4 Casos de variantes de la profesora

Se reconocen por `parametros.variante` o, en V3, por las claves `aditivo` y `competencia`, que traen un subcaso cada una. El nombre del caso va en `caso`; los subcasos se llaman `<caso>__aditivo` y `<caso>__competencia`.

| Variante | Parámetros | Por nodo | Otros bloques |
|---|---|---|---|
| `costos_participacion` (V1) | numero_nodos, presupuesto_participacion_W, f (opcional: "cardinalidad de la unión de cubre") | id, costo_participacion, cubre | — |
| `rondas_con_fallas` (V2) | numero_nodos, numero_rondas, cupo_participantes_por_ronda_k, presupuesto_ruido_B | id, presupuesto_total_nodo, utilidad (tabla que empieza en 0, creciente y cóncava), cubre | fallas: {modo: "fijadas", por_ronda: [[ids caídos], …]}, una lista por ronda |
| `grafo_aditivo` / `grafo_competencia` (V3, dentro de `aditivo` y `competencia`) | numero_nodos, presupuesto_ruido_B, gamma (≥ 0) | id, presupuesto_total_nodo, utilidad (tabla) | grafo: [{u, v}, …] sin pesos; h (solo aditivo): tabla que empieza en 0, creciente y cóncava |

Mensajes de error propios de este formato: `'cubre' debe ser una lista de elementos`, `la utilidad debe ser creciente y cóncava`, `fallas.por_ronda tiene M rondas y numero_rondas = T`, `fallas de la ronda t: deben ser ids de nodos existentes`, `este caso de V2 no tiene costos: los algoritmos A y B son de la variante V1` y, para V3, `el archivo de V3 trae dos subcasos`, `'h' debe ser creciente y cóncava`, `arista …: u y v deben ser ids distintos de nodos existentes` y `parametros.gamma debe ser un número >= 0`.

### 8.5 Formato provisional

El programa también acepta un segundo formato, con nodos que cubren "tipos de datos" con pesos, que usamos para generar casos sintéticos antes de recibir los de la profesora. Se reconoce porque no tiene el bloque "parametros", y está documentado al inicio de ada/casos.py.

## 9. Formato de salida

### 9.1 Archivos

Por cada caso se crea la carpeta resultados/casos/<nombre del caso>/:

| Archivo | Contenido |
|---|---|
| resultado.json | El caso de entrada completo ("entrada") y el resultado ("resultado") |
| traza_seleccion.csv | Una fila por paso del voraz de selección, en todas las rondas |
| traza_reparto.csv | Una fila por unidad de ruido entregada, en todas las rondas |
| reparto.csv | Una fila por participante y ronda |
| verificacion.csv | Una fila por restricción revisada |
| disponibilidad.csv | Solo V2: caídos, disponibles y elegidos por nodo y ronda |
| reparto_v3.csv | Solo V3: por ronda, voraz contra óptimo y contra el reparto que no ve a los vecinos |
| presupuesto_rondas.csv | Solo V2 con política: base, arrastre, asignado y gastado de cada ronda |
| log.txt | Encabezado (fecha, comando, opciones y commit) y lo que se imprimió para ese caso |

Además, resultados/casos/resumen.csv tiene una fila por cada caso guardado en la carpeta, no solo por los de la última ejecución, y cada ejecución deja su log general en resultados/casos/logs/log_<fecha>_<hora>.txt, con toda la salida. Si un archivo está mal escrito o un caso no es válido, el error queda en el log y la ejecución sigue con los demás.

Para V2, la carpeta termina en `__V2_p<probabilidad>_s<semilla>`; por ejemplo, `__V2_p0p2_s7`. Así pueden conservarse evidencias de distintas fallas y semillas del mismo caso. La evidencia versionada incluye el caso de la profesora con p = 0 y p = 0.2, los 10 casos propios con p = 0.2, un caso propio con p = 0.8 y otro que produce una ronda intermedia con todos caídos.

Con política de gasto, la carpeta de V2 termina en `__V2_<política>_q<probabilidad>_s<semilla>`; por ejemplo, `__V2_uniforme_q0p2_s7`. La q recuerda que ahí B es el presupuesto total y no el de cada ronda.

Con la heurística de competencia, los subcasos de V3 de la profesora terminan en `__heuristica`; por ejemplo, `variante_3__competencia__heuristica/`.

Para V3, la carpeta termina en `__V3_a<α>`; por ejemplo, `__V3_a0p5`. La evidencia versionada incluye el caso de la profesora con α = 0, 0.5 y 1, los casos propios con α = 0.5, propio_07_sin_aristas con α = 1 y propio_v3_nodos_aislados con α = 0 (docs/03_variantes.md, sección V3.14).

### 9.2 Estructura de resultado.json

| Clave | Tipo | Contenido |
|---|---|---|
| formato, variante | Texto | "red" para el formato de la profesora; "V2" cuando se simulan fallas; "V3" con efecto de vecinos |
| alpha | Número | Fuerza del efecto de los vecinos (solo V3) |
| caso, N, T, k, B, P | Texto y enteros | Nombre y parámetros del caso |
| probabilidad_falla, semilla_fallas | Número y entero | Parámetros reproducibles de V2 |
| rondas | Lista | Una entrada por ronda (tabla siguiente) |
| utilidad_conjunta_total, utilidad_reparto_total | Número | Suma de f(Sₜ) y de U(xₜ) en las T rondas |
| presupuesto_usado | Lista | Por nodo: {nodo, usado, tope} |
| verificacion_global | Lista | La restricción de presupuesto total por nodo |
| cumple_todo | Booleano | True si se cumplen todas las restricciones de todas las rondas |
| tiempo_s | Objeto | {total} en segundos; V2 cronometra fallas, selección y reparto |
| supuestos | Lista de texto | Las fórmulas supuestas (sección 3.4 del documento de formulación) |

| Clave de cada ronda | Contenido |
|---|---|
| ronda, candidatos | Número de ronda y nodos que tenían saldo |
| disponibles, caidos | Nodos operativos y nodos temporalmente fallidos (solo V2) |
| seleccion, costo_participacion | Participantes elegidos y su costo total |
| utilidad_conjunta, optimo | f(Sₜ) y, si se calculó, {valor, seleccion, metodo} del óptimo |
| reparto, utilidad_reparto | Por participante {nodo, unidades, utilidad, ultima_ganancia, restante_antes} y U(xₜ); en V3, cada fila agrega entrada_efectiva yᵢ |
| garantia_v1 | Solo con A o B: {k, k_max, regimen, cota, cota_texto} de la ronda |
| optimo_reparto, reparto_sin_vecinos | Solo V3: el reparto óptimo por enumeración {valor, reparto, metodo} (o null si hay demasiados repartos) y el reparto de la Parte 1 evaluado con el efecto {valor, reparto} |
| garantia_v3 | Solo V3: {m, cota} del Teorema V3.1 en la ronda |
| verificaciones, cumple_todo | Las 9 restricciones de la ronda (10 con A o B, por la garantía de V1, y 10 en V3, por la del Teorema V3.1) y si todas se cumplen |
| tiempo_s | {seleccion, reparto, fallas, total} en segundos (V2 incluye fallas) |
| traza_seleccion, traza_reparto | Los pasos de los dos voraces; en V3, cada unidad agrega reevaluaciones y efecto_vecinos (aumento de y en cada vecino) |

### 9.3 Columnas de los CSV

| Archivo | Columnas |
|---|---|
| traza_seleccion.csv | ronda, paso, nodo, ganancia_marginal, utilidad_acumulada, candidatos_evaluados, costo_acumulado |
| traza_reparto.csv | ronda, unidad, nodo, ganancia_marginal, unidades_acumuladas, utilidad_acumulada |
| reparto.csv | ronda, nodo, unidades, utilidad, ultima_ganancia, restante_antes |
| verificacion.csv | restriccion, cumple, detalle |
| disponibilidad.csv (solo V2) | ronda, nodo, disponible, fallo, candidato_con_saldo, elegido |
| reparto_v3.csv (solo V3) | ronda, alpha, unidades_posibles, U_voraz, U_optimo, voraz_sobre_optimo, cota_teorema, U_sin_ver_vecinos, ganancia_por_ver_vecinos, reparto_voraz, reparto_optimo, reparto_sin_ver_vecinos, t_reparto_ms |
| resumen.csv | caso, variante, probabilidad_falla, alpha, rondas, N, k, B, f(S), optimo_f, U(x), tiempos y cumplimiento |

En V3, traza_reparto.csv agrega reevaluaciones y efecto_vecinos (cuánto subió la entrada efectiva de cada vecino con esa unidad), reparto.csv agrega entrada_efectiva, y verificacion.csv tiene una fila más por ronda con la garantía del Teorema V3.1.

Las columnas costo_acumulado y restante_antes solo aparecen en los casos con el formato de la profesora; los casos del formato provisional (casos/ejemplos/) no tienen costos ni presupuesto por nodo, y en ellos la columna ronda siempre vale 1. Si una ronda no tiene participantes (por ejemplo, porque ningún costo cabe en P), sus archivos quedan con el encabezado y sin filas para esa ronda. En resumen.csv, optimo_f queda vacío cuando el caso es demasiado grande para la fuerza bruta. En V2, tiempo_s excluye el óptimo exacto opcional, las verificaciones y la escritura de archivos; el resumen expresa ese tiempo en milisegundos. Todos los CSV se escriben en UTF-8 con BOM (guardar_csv de experimentos/comun.py): GitHub, VS Code y Excel muestran bien las tildes y los símbolos (≥, ⌈k/3⌉, kₘₐₓ). Para leerlos desde Python hay que abrirlos con encoding="utf-8-sig"; si no, el BOM queda pegado al nombre de la primera columna.

## 10. Ejecución paso a paso

### 10.1 Comandos

| Comando | Qué hace | Tiempo aproximado |
|---|---|---|
| python -m pytest | Corre las pruebas de correctitud | — |
| python -m experimentos.casos casos/profesora | Resuelve los casos de la profesora y guarda la evidencia | 1 s |
| python -m experimentos.casos casos/propios | Resuelve los casos propios | 1 s |
| python -m experimentos.casos ruta/al/caso.json [--sin-optimo] | Resuelve un caso puntual (sin el óptimo de referencia, si se pide) | 1 s |
| python -m experimentos.casos --generar-ejemplos | Vuelve a crear casos/ejemplos y casos/propios | 1 s |
| python -m experimentos.casos casos/profesora --seleccion A | Igual, con el algoritmo A (o B) de la V1 | 1 s |
| python -m experimentos.parte1 | Tiempos del reparto contra la teoría, conteo de comparaciones y costo por comparación según la memoria (cache.png) | 3 min |
| python -m experimentos.parte2 | Tiempos de la selección con utilidad de cobertura y fuerza bruta contra C(N,k)·k·d | 35 s |
| python -m experimentos.influencia | Tiempos del voraz de influencia y verificación de la cota | 1 min |
| python -m experimentos.variantes | V1: tiempos y calidad de A y B | 15 s |
| python -m experimentos.tabla_v1 | V1: tabla por caso con el voraz por ganancia, A y B (lee la evidencia ya guardada) | 1 s |
| python -m experimentos.rondas | V2: tiempos al variar N/T y calidad al variar p | — |
| python -m experimentos.vecinos | V3: tiempos al variar N y el grado, y calidad al variar α | 1 min 20 s |
| python -m experimentos.exploracion_v3 | V3: tablas exploratorias de docs/03_variantes.md §V3.4 y §V3.10, con las funciones de vecinos.py | 1 min |
| python -m experimentos.casos casos/profesora --variante V2 --probabilidad-falla 0.2 --semilla-fallas 7 | Evidencia V2 en `nombre__V2_p0p2_s7/`, sin sobrescribir otros escenarios | 1 s |
| python -m experimentos.casos casos/profesora --variante V2 --seleccion A --probabilidad-falla 0.2 | V1 y V2 combinadas, en `nombre__A__V2_p0p2_s0/` | 1 s |
| python -m experimentos.casos casos/profesora/entrada_G2_red_15_nodos.json --variante V3 --alpha 0.5 | Evidencia V3 en `nombre__V3_a0p5/`, con reparto_v3.csv | 1 s |
| python -m experimentos.casos casos/propios --variante V3 --alpha 0.5 | Los casos propios con V3 | 5 s |
| python -m experimentos.casos casos/profesora/variante_1.json --seleccion B | Caso V1 de la profesora con el algoritmo B, en `variante_1__B/` (variante_2 se corre sin --seleccion) | 1 s |
| python -m experimentos.casos casos/profesora/variante_3.json | Los dos subcasos de V3, en `variante_3__aditivo/` y `variante_3__competencia/` | 1 s |
| python -m experimentos.casos casos/profesora/variante_3.json --heuristica-v3 | Igual, con la heurística en el subcaso de competencia, en `…__heuristica/` | 1 s |
| python -m experimentos.casos casos/profesora/entrada_G2_red_15_nodos.json --variante V2 --probabilidad-falla 0.2 --semilla-fallas 7 --politica uniforme | V2 con B como presupuesto total y la política uniforme (o `concentrado`), en `nombre__V2_uniforme_q0p2_s7/` | 1 s |
| python -m experimentos.casos casos/control | Los casos de control de la segunda entrega (sección 12.4) | 1 s |
| python -m experimentos.politicas | V2: calidad y tiempos de las políticas de gasto, en resultados/variantes/v2/ | 1 min |
| python -m experimentos.competencia | V3: calidad y tiempos de la heurística de competencia, en resultados/variantes/v3/ | 30 s |
| python -m experimentos.figuras_informe (o figuras_variantes) | Figuras del documento de formulación (o de las variantes) | 10 s |
| python -m experimentos.figuras_manual | Diagramas UML de este manual | 5 s |
| streamlit run app/principal.py | Abre la interfaz visual en el navegador | — |

Todos los comandos se ejecutan desde la carpeta raíz del proyecto y con el entorno virtual activado.

### 10.2 Resolver los casos de la profesora

Los casos se guardan en casos/profesora/ y se ejecuta python -m experimentos.casos casos/profesora; los casos privados se corren igual, copiándolos a una carpeta y pasando esa carpeta al comando. Si un caso tiene un error de formato, se muestra el mensaje de CasoInvalido que indica el campo y se sigue con los demás. Para cada caso resuelto la consola muestra una línea con su tamaño, las utilidades totales, el tiempo y si cumple todas las restricciones, y debajo la selección y el reparto de cada ronda:

```text
  entrada_G2_red_15_nodos N=   15 k=  5 B=    30  f(S)=   436.739  U(x)=  262.739  t=    0.417 ms  cumple
Evidencia de 1 casos en ...\resultados\casos (resumen.csv con 15 casos guardados)
```

## 11. Interfaz visual

Se abre con streamlit run app/principal.py y queda disponible en http://localhost:8501. Tiene cuatro secciones en la barra lateral:

- **Cargar caso:** se sube un JSON o se elige uno guardado (primero los de la profesora y luego los de ejemplo), y se elige el algoritmo de selección: el voraz por ganancia de la solución base o los algoritmos A y B de la variante V1. En la lista también están los casos de control (casos/control/). Con un caso de red, el selector Variante permite resolverlo como base, V2 (probabilidad de falla, semilla y política de gasto: ninguna, uniforme o concentrada) o V3 (α). Con el caso variante_3 de la profesora aparece la casilla de la heurística de competencia. El caso se resuelve en el momento y se puede guardar como evidencia con el mismo resultado que da la línea de comandos.
- **Evidencias:** dos pestañas. En Casos, la tabla con todos los casos de resultados/casos; al seleccionar una fila se ve su detalle y, al final, su log.txt. En Logs de ejecución, los logs de resultados/casos/logs, el más reciente primero, para leerlos y descargarlos. Guardar un caso desde Cargar caso también escribe su log.txt.
- **Modo demo:** casos sintéticos con el modelo de la profesora y controles para N, T, k, P, B, densidad y semilla. Indica si el cupo restringe, compara los algoritmos base/V1 contra el óptimo, permite simular V2 con probabilidad de falla y semilla reproducible, y con la casilla "V3: efecto de vecinos" resuelve el caso con el reparto de la V3 para el α elegido. En la vista de V3 el resumen por ronda agrega el óptimo del reparto y el valor del reparto sin ver vecinos, y la pestaña Reparto muestra las unidades propias y el aporte de los vecinos en lugar del nivel de agua, porque U_α no es separable. El óptimo de V3 se calcula si hay a lo sumo 50 000 repartos por ronda.
- **Experimentos:** las gráficas de tiempo medido contra la teoría y de calidad, en seis pestañas: Parte 1, Parte 2 con cobertura, Parte 2 con influencia y variantes V1, V2 y V3.

Con una política de gasto, la vista de V2 agrega el presupuesto de cada ronda (base, arrastre, asignado y gastado), y con la heurística, la tabla del subcaso de competencia agrega la columna "Voraz solo". Para un caso de la profesora la vista muestra los supuestos, las métricas totales, el resumen por ronda y el presupuesto usado por cada nodo contra su tope. Para la ronda elegida muestra además la selección paso a paso, el mapa de influencia de los participantes, el reparto como nivel de agua, las trazas en tablas y la verificación de cada restricción. La Figura 5 muestra esa vista con el caso de 15 nodos y la Figura 6 la tabla de evidencias.

![Figura 5](figuras/manual_app_caso.png)

*Figura 5. Interfaz: vista del caso de 15 nodos de la profesora.*

![Figura 6](figuras/manual_app_evidencias.png)

*Figura 6. Interfaz: tabla de evidencias con todos los casos ejecutados.*

## 12. Pruebas y casos propios

### 12.1 Pruebas automáticas

Las pruebas se ejecutan con python -m pytest. Están agrupadas por archivo:

| Archivo | Pruebas | Qué comprueban |
|---|---|---|
| tests/test_parte1.py | 4 | Voraz igual a la DP en 300 casos, que el reparto gaste B, que el contador no cambie el resultado y respete las cotas 2n y 2·B·log₂ n, y que sin concavidad el voraz falla (contraejemplo) |
| tests/test_parte2.py | 4 | Monotonía y submodularidad de la cobertura (2 000 pruebas), cota (1 − 1/e) en 200 casos, fórmula exacta de evaluaciones y el ejemplo de la reducción |
| tests/test_ronda.py | 5 | Que las trazas coincidan con los resultados, que la traza no cambie el resultado, que la verificación detecte soluciones inválidas y que la ronda reparta de forma óptima |
| tests/test_casos.py | 9 | Lectura del formato provisional, rechazo de 6 tipos de caso inválido y ejecución completa de un caso |
| tests/test_red.py | 36 | Submodularidad de la influencia (1 500 pruebas), cota sin costos, presupuesto con costos, el caso de la profesora, rechazo de 27 casos inválidos (valores fuera de rango, estructuras mal formadas, booleanos e infinitos), el generador, los 10 casos propios, los casos límite y el reparto sin participantes |
| tests/test_variantes.py | 23 | V1: contraejemplos, ejemplo de 1/k, las cuatro cotas de A y B contra la fuerza bruta (300 instancias), k_max, costo 0, el caso de la profesora con A y B, la cota que aplica en cada régimen y la fila de garantía de cada ronda |
| tests/test_rondas.py | 7 | V2: reproducción de fallas, casos p = 0 y p = 1, ronda intermedia con todos caídos, selección solo de nodos disponibles y presupuestos dentro de sus topes |
| tests/test_config.py | 9 | Otra utilidad de reparto y conjunta, quitar restricciones, otros nombres de campos y V2 combinada con A y B |
| tests/test_csv.py | 2 | Que los CSV se escriban en UTF-8 con BOM, con tildes y símbolos, y con encabezado aunque no haya filas |
| tests/test_variantes_profesora.py | 14 | Casos variante_1 y variante_2: el estado de cobertura, el óptimo de V1 con el voraz, A y B contra una enumeración propia, la fila de garantía, las fallas fijadas y los valores de V2 por ronda, A y B rechazados en V2, 4 entradas inválidas, la separación de V3 en subcasos y que el V2 con probabilidad no cambia |
| tests/test_v3_profesora.py | 17 | variante_3: el aditivo da 118 = programación dinámica y 116 sin ver vecinos, la reescritura separable igual a la doble suma, voraz = DP en 100 instancias aditivas al azar, competencia 16 contra el óptimo 18 y 0 sin ver vecinos, el exacto contra una enumeración propia, el voraz se detiene si nada aporta, la interpolación de tablas, 3 entradas inválidas y la heurística de competencia (nunca peor que el voraz, 18 en el caso, contraejemplo de la estrella y la opción en consola) |
| tests/test_politicas.py | 22 | V2 con política: lo asignado suma exactamente B (varios B y T), la forma de cada política, política desconocida, el arrastre de lo no gastado, que con q = 0 y saldo de sobra se gaste todo, que la semilla reproduzca el resultado, que sin política nada cambie y que la política solo valga con V2 y un caso de red |
| tests/test_control.py | 6 | Los casos de control (sección 12.4): V1 (el mejor nodo rescata al voraz por razón, sin cambiar la selección base), V2 (la ronda 1 sin nadie arrastra todo y uniforme rinde más que concentrado) y V3 (voraz 7, óptimo 9 y la heurística llega a 9) |
| tests/test_registro.py | 1 | Log general y log.txt por caso con un caso válido y un JSON mal escrito: el error queda registrado, el caso válido se resuelve y la consola sigue mostrando lo mismo |
| tests/test_vecinos.py | 23 | V3: igual a la Parte 1 con α = 0 o sin aristas, restricciones, exacto contra un juez que prueba todo, cota del Teorema V3.1, reevaluación perezosa contra el voraz que recalcula todo, contraejemplo de la sección V3.4, Lema V3.2, cota continua, generador, el caso de la profesora, los supuestos de ada/config.py (√x y sin tope) y la evidencia por caso (garantía por ronda, nodos aislados, sin aristas, CSV de V3) |

### 12.2 Casos propios

El monitor indicó que cada grupo debe crear sus propios casos de prueba a partir del de la profesora. Hicimos diez, en el mismo formato, cada uno pensado para probar una situación distinta. Se generan con semilla fija (python -m experimentos.casos --generar-ejemplos) y están en casos/propios/:

| Caso | N | T | k | B | P | Qué prueba |
|---|---|---|---|---|---|---|
| propio_01_basico | 10 | 2 | 3 | 12 | 10 | Caso pequeño y disperso; el óptimo se calcula en todas las rondas |
| propio_02_como_profesora | 15 | 3 | 5 | 30 | 24 | Mismos parámetros que el de la profesora, con otros datos |
| propio_03_mediano | 40 | 3 | 6 | 40 | 20 | Tamaño intermedio; ya no se calcula el óptimo |
| propio_04_grande | 150 | 5 | 10 | 100 | 40 | Tamaño grande |
| propio_05_costos_restrictivos | 12 | 2 | 5 | 15 | 6 | El límite de costos deja elegir menos de k nodos |
| propio_06_tope_agotado | 8 | 4 | 3 | 20 | 30 | Los nodos agotan su presupuesto y cambian los participantes |
| propio_07_sin_aristas | 10 | 2 | 4 | 10 | 20 | Grafo vacío: la utilidad conjunta es la suma de coeficientes |
| propio_08_presupuesto_cero | 8 | 2 | 3 | 0 | 15 | B = 0: hay participantes, pero no se reparte nada |
| propio_09_nadie_cabe | 6 | 2 | 3 | 10 | 1 | Ningún costo cabe en P: rondas sin participantes |
| propio_10_presupuestos_distintos | 10 | 3 | 4 | 20 | 20 | Presupuestos de 0 a 18; el nodo con 0 nunca participa |
| propio_v3_nodos_aislados | 8 | 2 | 8 | 12 | 60 | V3: todos participan y N02, N05 y N07 no tienen vecinos (yᵢ = xᵢ) |

Todos cumplen las restricciones. La razón es la utilidad conjunta total dividida por el óptimo total, cuando se pudo calcular:

| Caso | f(S) total | f(S) / óptimo | U(x) total | Tiempo (ms) |
|---|---|---|---|---|
| entrada_G2_red_15_nodos (profesora) | 436,74 | 1,000 | 262,74 | 0,42 |
| propio_01_basico | 150,52 | 0,947 | 87,28 | 0,13 |
| propio_02_como_profesora | 461,45 | 0,998 | 290,10 | 0,40 |
| propio_03_mediano | 963,87 | — | 349,56 | 1,42 |
| propio_04_grande | 5 322,01 | — | 1 127,03 | 58,61 |
| propio_05_costos_restrictivos | 98,54 | 0,836 | 44,64 | 0,08 |
| propio_06_tope_agotado | 174,63 | 1,000 | 144,97 | 0,13 |
| propio_07_sin_aristas | 65,40 | 1,000 | 81,57 | 0,14 |
| propio_08_presupuesto_cero | 82,41 | 0,889 | 0,00 | 0,06 |
| propio_09_nadie_cabe | 0,00 | 1,000 | 0,00 | 0,01 |
| propio_10_presupuestos_distintos | 265,09 | 0,991 | 204,41 | 0,20 |
| propio_v3_nodos_aislados | 143,80 | 1,000 | 134,56 | 0,49 |

En propio_09 ambos valores son 0 y la razón se toma como 1. Repitiendo cada ronda sin el límite de costos se ven dos causas de las razones menores que 1. En propio_05 y propio_08 es el límite de costos: sin él, el voraz halla el óptimo; con él, en propio_05 gasta casi todo P en el nodo de mayor ganancia, y el óptimo prefiere dos nodos baratos (58,95 contra 49,59). En propio_01, propio_02 y propio_10 el voraz queda por debajo aun sin costos (en propio_01, 77,61 contra 81,02), como en el ejemplo de la sección 5.8 del documento: no siempre es óptimo, pero sin costos nunca baja de 1 − 1/e ≈ 0,632, y aquí supera 0,94.

### 12.3 Errores que encontraron los casos propios

Los casos límite cumplieron su objetivo: encontraron tres errores que el caso de la profesora no habría mostrado. Los tres están corregidos y cubiertos por pruebas.

1. **Reparto sin participantes.** Si en una ronda nadie podía participar, voraz_heap intentaba leer la raíz de un montículo vacío y fallaba. Ahora el ciclo no se ejecuta cuando no hay participantes (prueba test_reparto_sin_participantes_no_falla).
2. **Evidencia vacía.** Con una ronda sin participantes, escribir el CSV de la traza fallaba porque no había filas de donde sacar el encabezado. Ahora los CSV tienen columnas fijas y se escriben con encabezado aunque estén vacíos.
3. **División por cero en la interfaz.** Con óptimo 0, la tabla de evidencias dividía por cero al calcular f(S)/óptimo. Ahora muestra 1 si los dos valores son 0, y "—" si no hay óptimo.

### 12.4 Casos de control de la segunda entrega

La guía de la segunda entrega pide casos de control con resultado conocido. Están en casos/control/, se corren con python -m experimentos.casos casos/control/<archivo> y los comprueba tests/test_control.py:

| Caso | Opciones | Resultado esperado |
|---|---|---|
| control_v1_razon_vs_mejor_nodo | --seleccion A | El voraz por razón solo toma N01 (vale 1); el mejor nodo solo, N02, vale 9; A entrega 9, el óptimo |
| control_v2_politicas | --variante V2 --probabilidad-falla 0.5 --semilla-fallas 41 --politica uniforme | En la ronda 1 caen los tres nodos y todo pasa a la ronda 2 (asignado 4, 8 y 4); U = 47,03 |
| control_v2_politicas | igual, con --politica concentrado | Bases 6, 4 y 2 (la ronda 2 recibe 10); U = 43,43, menos que el uniforme |
| control_v3_competencia | sin opciones | Voraz (2, 0) con U = 7; el óptimo es (0, 2) con U = 9 |
| control_v3_competencia | --heuristica-v3 | (0, 2) con U = 9: gana "todo a un solo nodo" |

## 13. Reproducibilidad

- **Los resultados de los casos son deterministas.** El mismo caso da siempre la misma selección, el mismo reparto y las mismas trazas, porque los empates se rompen por el índice del nodo.
- **Los datos sintéticos usan semilla fija.** generadores.py y caso_red_sintetico crean siempre los mismos datos para la misma semilla. Cambiar el orden en que se consumen los números aleatorios cambiaría todos los resultados, así que no se debe hacer sin regenerar la evidencia.
- **Lo único que cambia entre ejecuciones son los tiempos**, porque dependen de la máquina y de su carga. Por eso los experimentos usan la mediana de varias repeticiones y validan además con conteos de operaciones, que no dependen de la máquina.
- **Para comprobar que un cambio no rompió nada**, además de las pruebas, se comparan columnas deterministas de los CSV antes y después: resultados/parte1/conteo.csv, resultados/parte2/cota.csv y las columnas de evaluaciones de los barridos. Los CSV se leen con encoding="utf-8-sig" (sección 9.3).

## 14. Cómo extender el código

### 14.1 Cambiar la utilidad del reparto

Si la profesora define otra fórmula, por ejemplo aᵢ·√x, basta cambiar utilidad_reparto en SUPUESTOS de ada/config.py. Si la fórmula no existe, se crea una clase que herede de Utilidad e implemente __call__; la ganancia marginal la da la clase base. La utilidad debe ser creciente y cóncava para que el voraz siga siendo óptimo.

### 14.2 Cambiar la utilidad conjunta

Se escribe un estado con dos métodos, ganancia(i) y agregar(j), y una función que lo pase a voraz_general, y se registra como UtilidadConjunta (ada/parte2/influencia.py) en SUPUESTOS de ada/config.py. Para que la garantía (1 − 1/e) siga valiendo, la utilidad debe ser monótona y submodular; conviene agregar una prueba aleatoria de esas dos propiedades como la de tests/test_red.py.

### 14.3 Agregar una variante

1. El algoritmo va en ada/variantes/<variante>.py, con su T(n) deducido en el docstring (ejemplo: ada/variantes/costos.py, de la V1).
2. Si necesita datos nuevos, el lector se amplía en ada/casos_red.py con su validación.
3. Las pruebas van en tests/, comparando contra la fuerza bruta en casos pequeños.
4. Los experimentos van en experimentos/, usando experimentos/comun.py para medir y graficar.
5. La documentación va en docs/ y en este manual.

## 15. Limitaciones

- **Supuestos de modelado.** Las fórmulas de la utilidad del reparto y de la utilidad conjunta son supuestos documentados, porque los casos no las definen.
- **Garantía con costos.** El voraz por ganancia garantiza el 63 % del óptimo solo con la restricción de cupo; con el límite de costos no hay garantía (la peor razón observada fue 0,404). Los algoritmos A y B de la V1 recuperan las cotas ½(1 − 1/e) y 1 − 1/e, pero solo cuando el cupo no restringe. Con el cupo restrictivo, como en los casos de la profesora, solo garantizan 1/k y 1/⌈k/3⌉.
- **Costo del algoritmo B.** Es O(N⁵·k): la solución por rondas solo lo acepta con N ≤ 50, y el modo demo, con N ≤ 32.
- **Rondas miopes.** Cada ronda se resuelve por separado, sin reservar presupuesto para las siguientes. Las políticas de gasto de V2 reparten B entre las rondas con una regla fija (uniforme o concentrada) y pasan lo no gastado a la siguiente, pero no deciden ese reparto mirando las fallas futuras.
- **Fallas simplificadas.** V2 supone fallas independientes, con la misma probabilidad, que duran una ronda y se conocen antes de seleccionar.
- **Caso V3 de la profesora.** Las fórmulas de h y γ de `variante_3.json` son supuestos nuestros, porque el caso no las trae. En competencia, ni el voraz ni la heurística (el mejor entre el voraz y todo a un nodo) tienen garantía, y el óptimo por enumeración solo se calcula con a lo sumo 200 000 repartos.
- **Efecto de vecinos (V3).** Solo se modela α ≥ 0 (los vecinos ayudan); con α < 0 la utilidad puede quedar sin definir y se pierde la garantía. El efecto actúa solo entre los participantes de la ronda y la selección no lo tiene en cuenta. El óptimo de referencia solo se calcula con a lo sumo 200 000 repartos por ronda (50 000 en el modo demo).
- **Óptimo de referencia limitado.** La fuerza bruta solo se calcula con a lo sumo 200 000 grupos por revisar.
- **Costo de la selección.** Cada evaluación de la ganancia recorre los N nodos, así que la selección cuesta O(N²·k). Con miles de nodos y un grafo completo sería lenta; con grafos dispersos se podría recorrer solo a los vecinos.
- **Tamaño de la traza.** La traza del reparto guarda una fila por unidad entregada. En el formato provisional, con B > 5 000, solo se guarda el resumen por nodo.

## 16. Solución de problemas

| Síntoma | Causa probable | Solución |
|---|---|---|
| ModuleNotFoundError: No module named 'numpy' (o matplotlib, streamlit) | El entorno virtual no está activado o faltan dependencias | Activar .venv e instalar requirements.txt (y requirements-app.txt para la interfaz) |
| ModuleNotFoundError: No module named 'ada' | El comando no se ejecutó desde la raíz del proyecto | Ir a la carpeta raíz y usar python -m … |
| El caso se detiene con un mensaje "nodo X: …" o "arista …" | El JSON no cumple el formato | Corregir el campo que indica el mensaje (sección 8.3) |
| Caracteres raros en la consola de Windows | La consola no usa UTF-8 | Ejecutar antes set PYTHONIOENCODING=utf-8 (o $env:PYTHONIOENCODING="utf-8" en PowerShell) |
| La interfaz no muestra un cambio hecho en el código | Streamlit no recarga los módulos importados | Detener y volver a ejecutar streamlit run app/principal.py |
| La tabla de evidencias no muestra un caso nuevo | El caso no se guardó | Ejecutar python -m experimentos.casos sobre su carpeta o usar "Guardar como evidencia" |
| Los tiempos no coinciden con los de este manual | Dependen de la máquina | Es normal; lo que debe coincidir es la forma del crecimiento y los conteos |

## Anexo: glosario

| Término | Significado |
|---|---|
| Caso | Archivo JSON con los datos de una ejecución: parámetros, grafo y nodos |
| Ronda | Una de las T repeticiones de seleccionar participantes y repartir el presupuesto |
| Saldo de un nodo | Presupuesto total que todavía no ha gastado |
| Ganancia marginal | Lo que aumenta la utilidad al agregar una unidad (Parte 1) o un nodo (Parte 2) |
| Traza | Registro de cada paso de un algoritmo, para auditar sus decisiones |
| Evidencia | Archivos de resultados de un caso: resultado.json y los CSV |
| Óptimo de referencia | Mejor selección posible calculada por fuerza bruta, para comparar con el voraz |
| Monótona y submodular | Propiedades de la utilidad conjunta que garantizan la cota (1 − 1/e) |
