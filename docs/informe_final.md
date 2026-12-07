# Informe técnico final — Proyecto Red (Grupo 2)

Análisis y Diseño de Algoritmos · Universidad de Caldas · Entrega final

Presentado por: Cristian Garcia Nastar, Juan Fernando Garcia Restrepo y Valentina Galvis Nieto · Presentado a: Luz Enith Guerrero

Las figuras se generan con `python -m experimentos.figuras_informe`, `python -m experimentos.figuras_variantes` y los scripts de experimentos del Anexo A.

## 1. Introducción

El proyecto parte de una red de N nodos que entrenan un modelo de forma colaborativa a lo largo de T rondas, sin compartir sus datos crudos. Cada nodo protege su actualización agregándole ruido calibrado: más ruido da más privacidad, pero la actualización le sirve menos al modelo. Por eso cada nodo tiene un presupuesto total de "ruido tolerable" para todo el proyecto, y en cada ronda hay que tomar dos decisiones: qué nodos participan y cuánto de su presupuesto gasta cada uno.

Separamos esas dos decisiones en dos problemas de optimización. La **Parte 1** reparte el presupuesto de ruido de una ronda entre los nodos que ya fueron elegidos. La **Parte 2** elige quiénes participan. Los dos tienen rendimientos decrecientes, pero su dificultad es muy distinta: la Parte 1 se resuelve de forma exacta con un algoritmo voraz, mientras que la Parte 2 es NP-difícil y la atacamos con un algoritmo aproximado con garantía demostrable. El enunciado pide además tres variantes obligatorias: **V1**, costos de participación con un presupuesto P; **V2**, rondas en las que algunos nodos fallan; y **V3**, un efecto del presupuesto de cada nodo sobre sus vecinos en el grafo.

Este informe reúne el trabajo de todo el semestre. La primera entrega formalizó la Parte 1 y la Parte 2, probó la NP-dureza de la selección y validó la solución base; aquí se mantiene ese material (secciones 2 a 9) y se agregan las tres variantes, cada una con su formalización, sus algoritmos, su función de eficiencia y su garantía (secciones 10 a 12). La validación experimental de todos los algoritmos está en la sección 13, y la sección 14 aplica la base y las variantes al caso de prueba de 15 nodos, a los tres casos de variantes que entregó la profesora y a los casos de control de la guía de la segunda entrega. Para esa segunda entrega se agregaron dos piezas: las políticas de gasto del presupuesto total en la V2 (sección 11.7) y una heurística para el subcaso de competencia de la V3 (sección 12.10).

La organización es la siguiente. La sección 2 fija la notación y la sección 3 describe el modelo del sistema y los supuestos. Las secciones 4 y 5 formulan la Parte 1 y la Parte 2, y la sección 6 las une en el problema de T rondas. La sección 7 estudia la complejidad computacional y contiene las reducciones. La sección 8 presenta los algoritmos de la Parte 2, con la deducción paso a paso del exacto y la garantía del aproximado, y la sección 9 el algoritmo completo. Las secciones 10, 11 y 12 desarrollan las variantes V1, V2 y V3. La sección 13 valida experimentalmente las funciones de eficiencia y las cotas, la sección 14 presenta los resultados de los casos de prueba, la sección 15 explica cómo se verificó la implementación, la sección 16 reúne las limitaciones y la sección 17 concluye. El Anexo A dice cómo reproducir cada resultado.

## 2. Notación

| Símbolo | Significado |
|---|---|
| V = {1, …, N} | Conjunto de nodos de la red; N = │V│ |
| E | Conjunto de aristas del grafo de influencia |
| wᵤᵥ ∈ [0, 1] | Peso de influencia entre los nodos u y v (wᵥᵥ = 1) |
| aᵢ > 0 | Coeficiente de utilidad del nodo i |
| cᵢ ≥ 0 | Costo de participación del nodo i |
| Rᵢ ∈ ℤ≥0 | Presupuesto total de ruido del nodo i para todo el proyecto |
| T | Número de rondas |
| k | Cupo: máximo de participantes por ronda |
| B | Presupuesto de ruido de cada ronda, en unidades enteras |
| P | Límite de la suma de costos de participación en cada ronda |
| Sₜ ⊆ V | Participantes de la ronda t |
| xᵢ,ₜ ∈ ℤ≥0 | Unidades de ruido que recibe el nodo i en la ronda t |
| rᵢ⁽ᵗ⁾ | Presupuesto que le queda al nodo i al empezar la ronda t |
| uᵢ(x) | Utilidad de darle x unidades de ruido al nodo i |
| gᵢ(t) | Ganancia marginal de la unidad número t del nodo i |
| f(S) | Utilidad conjunta de un grupo S de participantes |
| qᵥ(S) | Probabilidad de que el nodo v no quede influido por S |
| Δᵢ(S) | Ganancia marginal de agregar el nodo i al grupo S |
| n | Número de participantes de una ronda (n = │S│ ≤ k) |
| kₘₐₓ(P) | Máximo número de nodos que caben en el presupuesto P (V1) |
| p | Probabilidad de que un nodo falle en una ronda (V2) |
| Aₜ | Nodos disponibles en la ronda t (V2) |
| α ≥ 0 | Fuerza del efecto de los vecinos (V3) |
| yᵢ | Entrada efectiva del nodo i: su presupuesto más el efecto de sus vecinos (V3) |
| k′, d | Participantes de la ronda y grado máximo entre ellos (V3) |

Usamos logaritmo natural (ln) en las utilidades y logaritmo en base 2 (log₂) en los costos de los algoritmos. O(·) es la notación asintótica usual.

## 3. Modelo del sistema

### 3.1 La red como grafo ponderado

Modelamos la red como un grafo no dirigido G = (V, E) con pesos. Cada arista {u, v} ∈ E tiene un peso de influencia wᵤᵥ ∈ [0, 1], que se interpreta como la probabilidad de que la participación de u beneficie a v (por ejemplo, porque sus datos son parecidos). Si dos nodos no están unidos, wᵤᵥ = 0, y por convención wᵥᵥ = 1: un nodo que participa se beneficia por completo. Toda esta información cabe en una matriz simétrica W de tamaño N × N.

En el caso de prueba de 15 nodos el grafo es completo: hay una arista entre cada par de nodos, en total 15·14/2 = 105, con pesos entre 0,2 y 0,8.

### 3.2 Datos de cada nodo

Cada nodo i tiene tres datos: su coeficiente de utilidad aᵢ, que mide cuánto vale su contribución; su costo de participación cᵢ; y su presupuesto total de ruido Rᵢ, que no puede pasar sumando todas las rondas. En el caso de prueba los coeficientes van de 7,6 a 12,4, los costos de 2 a 7 y todos los nodos tienen Rᵢ = 18.

### 3.3 Rondas y saldos de presupuesto

El proceso dura T rondas. Al empezar, cada nodo tiene todo su presupuesto. En la ronda t se eligen los participantes Sₜ y se les reparte el presupuesto de la ronda, y lo que cada uno recibe se descuenta de su saldo:

$$
r_i^{(1)} = R_i, \qquad r_i^{(t+1)} = r_i^{(t)} - x_{i,t}
$$

Así, la condición de no pasar el presupuesto total equivale a pedir que ningún saldo se vuelva negativo:

$$
\sum_{t=1}^{T} x_{i,t} \le R_i \quad \Longleftrightarrow \quad r_i^{(T+1)} \ge 0
$$

La Figura 1 muestra el flujo completo como un diagrama de actividades UML. En cada ronda se calculan los candidatos (los nodos con saldo positivo), se resuelve la Parte 2, se resuelve la Parte 1, se verifican las restricciones y se actualizan los saldos.

![Figura 1](figuras/fig01_flujo_ronda.png)

*Figura 1. Diagrama de actividades (UML) de la solución base para un caso de T rondas.*

### 3.4 Supuestos

Los casos de prueba traen los datos, pero no dicen con qué fórmulas se combinan. Tomamos los siguientes supuestos y explicamos por qué cada uno es razonable. Todos están concentrados en un solo archivo del código, `ada/config.py`, así que se pueden cambiar sin tocar los algoritmos; la base y las tres variantes leen de ahí los mismos supuestos.

1. **Utilidad del reparto logarítmica.** Darle x unidades de ruido al nodo i en una ronda vale uᵢ(x) = aᵢ·ln(1 + x). El enunciado pide una utilidad creciente y cóncava, y el logaritmo es la forma más usada para modelar rendimientos decrecientes: duplicar el presupuesto no duplica el beneficio. Además, aᵢ escala la curva, que es justo el papel de un "coeficiente de utilidad".
2. **Utilidad conjunta por influencia.** El valor de un grupo S es el valor esperado de los nodos que quedan influidos por algún participante (sección 5.3). El enunciado pide una utilidad submodular y el único dato que relaciona nodos es el grafo de influencia; esta fórmula usa ese grafo y es submodular, como demostramos en el Lema 4.
3. **Grafo no dirigido.** Cada arista aparece una sola vez en el caso, así que tomamos wᵤᵥ = wᵥᵤ.
4. **Dos restricciones de selección a la vez.** En cada ronda se exige │Sₜ│ ≤ k y Σ cᵢ ≤ P. El caso trae los dos límites y no indica que uno reemplace al otro.
5. **Tope de presupuesto por nodo.** Ningún nodo pasa su Rᵢ, y solo participan nodos con saldo positivo.
6. **Sin fallas de nodos.** El caso no trae información sobre fallas entre rondas. Ese escenario es la variante V2 (sección 11).

## 4. Parte 1: reparto óptimo del presupuesto

### 4.1 Tamaño de la entrada

El tamaño de la entrada son dos números: **n**, la cantidad de participantes de la ronda (n = │S│ ≤ k), y **B**, el presupuesto de la ronda en unidades enteras.

El enunciado toma como tamaño solo la cantidad de nodos. Agregamos B porque el algoritmo entrega el presupuesto unidad por unidad: su tiempo crece con el valor de B y no solo con n. Hay que distinguir el valor de B de su longitud. Escribir B en binario ocupa β bits, con

$$
\beta = \lceil \log_2 (B + 1) \rceil
$$

así que un tiempo proporcional a B es proporcional a 2ᵝ, exponencial en la longitud de B. Un algoritmo así se llama **pseudo-polinomial**: es polinomial en el valor de los números de la entrada, pero no en su longitud. Volvemos a esto en las secciones 4.9 y 7.2.

### 4.2 Entrada

- El grupo S de participantes de la ronda, con n = │S│.
- El presupuesto de la ronda, un entero B ≥ 0.
- Para cada i ∈ S, su coeficiente aᵢ > 0 y su saldo rᵢ = rᵢ⁽ᵗ⁾ ≥ 0.
- Evaluar uᵢ en un punto cuesta tiempo constante, O(1).

### 4.3 Salida

Un vector de enteros x = (xᵢ), con i ∈ S, donde xᵢ es la cantidad de unidades de ruido que recibe el nodo i en la ronda.

### 4.4 Objetivo y restricciones: programa entero

La Parte 1 es el siguiente programa entero no lineal:

$$
\max_{x} \; U(x) = \sum_{i \in S} a_i \ln(1 + x_i)
$$

$$
\text{s.a.} \quad \sum_{i \in S} x_i \le B, \qquad 0 \le x_i \le r_i, \qquad x_i \in \mathbb{Z}, \quad i \in S
$$

| Restricción | Significado |
|---|---|
| Σᵢ xᵢ ≤ B | No se gasta más presupuesto del que tiene la ronda |
| 0 ≤ xᵢ ≤ rᵢ | Nadie recibe una cantidad negativa ni pasa su saldo |
| xᵢ ∈ ℤ | El presupuesto se reparte en unidades enteras |

Es un problema de **asignación de recursos con objetivo separable y cóncavo**: el objetivo es una suma de funciones de una sola variable, cada una cóncava. Esa estructura es la que permite resolverlo de forma exacta con un algoritmo voraz.

### 4.5 Propiedades de la utilidad

**Definición 1 (concavidad discreta).** Una función u: ℤ≥0 → ℝ es cóncava si su ganancia marginal g(t) = u(t) − u(t − 1) no crece: g(t + 1) ≤ g(t) para todo t ≥ 1. Es creciente si g(t) ≥ 0 para todo t.

**Lema 1.** uᵢ(x) = aᵢ·ln(1 + x) es estrictamente creciente y cóncava sobre los enteros no negativos.

**Demostración.** Su ganancia marginal es

$$
g_i(t) = u_i(t) - u_i(t-1) = a_i \ln\left(\frac{t+1}{t}\right), \qquad t \ge 1
$$

que es positiva porque (t + 1)/t > 1 y aᵢ > 0. Para la concavidad comparamos dos ganancias seguidas:

$$
g_i(t+1) - g_i(t) = a_i \ln\left(\frac{t+2}{t+1}\right) - a_i \ln\left(\frac{t+1}{t}\right) = a_i \ln\left(\frac{t(t+2)}{(t+1)^2}\right)
$$

Como t(t + 2) = (t + 1)² − 1 < (t + 1)², el argumento del logaritmo es menor que 1, el logaritmo es negativo y g(t + 1) < g(t). ∎

**Lema 2 (el tope conserva la concavidad).** Sea ûᵢ(x) = uᵢ(min(x, rᵢ)). Entonces ûᵢ es creciente y cóncava, y el problema con restricción xᵢ ≤ rᵢ tiene el mismo óptimo que el problema sin esa restricción usando ûᵢ.

$$
\hat{u}_i(x) = u_i(\min(x, r_i))
$$

**Demostración.** La ganancia marginal de ûᵢ es gᵢ(t) para t ≤ rᵢ y 0 para t > rᵢ. Hasta rᵢ es la secuencia decreciente del Lema 1; después vale 0, que es menor o igual que cualquier gᵢ(t) > 0. La secuencia completa no crece, así que ûᵢ es cóncava, y no es negativa, así que es creciente. Además, en cualquier solución sin la restricción, si xᵢ > rᵢ se puede bajar a rᵢ sin cambiar ûᵢ y liberando presupuesto, así que siempre hay un óptimo que la cumple. ∎

La Figura 2 muestra las dos propiedades con tres nodos de ejemplo: a la izquierda las utilidades (la del nodo con tope se vuelve plana en rᵢ = 3) y a la derecha sus ganancias marginales, que nunca crecen.

![Figura 2](figuras/fig03_utilidad_concava.png)

*Figura 2. Utilidades con tope (izquierda) y sus ganancias marginales (derecha) para a = (6, 3, 2) y r = (3, 6, 6).*

### 4.6 Interpretación continua: el nivel de agua

Para entender por qué funciona el voraz conviene mirar primero la versión continua, con xᵢ ∈ ℝ. Las condiciones de optimalidad de Karush-Kuhn-Tucker dicen que en el óptimo existe un número λ ≥ 0, el multiplicador de la restricción de presupuesto, tal que cada nodo recibe presupuesto hasta que su utilidad marginal baja a λ. Con la utilidad logarítmica esto da una fórmula cerrada:

$$
\frac{a_i}{1 + x_i} = \lambda \quad \Longrightarrow \quad x_i(\lambda) = \min\left(r_i, \max\left(0, \frac{a_i}{\lambda} - 1\right)\right)
$$

y λ es el valor que hace que el presupuesto se gaste completo, Σ xᵢ(λ) = B. La imagen es la de un recipiente que se llena con agua: λ es el nivel y cada nodo recibe hasta que su ganancia marginal llega a ese nivel. En la versión entera pasa lo mismo: todas las unidades entregadas tienen ganancia mayor o igual que λ y todas las que no se entregaron tienen ganancia menor o igual. El voraz construye exactamente ese reparto, unidad por unidad, empezando por las de mayor ganancia.

### 4.7 Algoritmo voraz con montículo

El voraz entrega una unidad a la vez al nodo cuya siguiente unidad vale más. Para encontrar ese nodo rápido usa un montículo de máximos H que guarda, para cada nodo, la ganancia de su siguiente unidad.

```text
VORAZ-REPARTO(S, a, r, B)
1   para cada i en S:  x[i] ← 0
2   H ← montículo de máximos con los pares (gᵢ(1), i), i en S        ▷ heapify
3   repetir B veces:
4       (g, i) ← raíz de H
5       si g = 0:  terminar                       ▷ todos agotaron su saldo
6       x[i] ← x[i] + 1
7       reemplazar la raíz de H por (gᵢ(x[i] + 1), i)              ▷ heapreplace
8   devolver x
```

Las ganancias gᵢ son las de ûᵢ, así que cuando un nodo llega a su saldo su siguiente ganancia es 0 y el voraz no le vuelve a dar nada mientras haya otra unidad con ganancia positiva.

### 4.8 Correctitud

**Lema 3 (invariante).** Al empezar cada iteración del ciclo, el par que H guarda para el nodo i es (gᵢ(xᵢ + 1), i), y la raíz de H es la mayor ganancia disponible entre todos los nodos.

**Demostración.** Al principio xᵢ = 0 y H contiene gᵢ(1) para todos. Cuando se entrega una unidad a i, xᵢ aumenta en 1 y el paso 7 reemplaza su par por gᵢ(xᵢ + 1); los demás pares no cambian. Como gᵢ no crece (Lema 2), la siguiente unidad de cada nodo es la mejor que le queda, y la raíz del montículo es el máximo de esas mejores unidades. ∎

**Teorema 1 (optimalidad).** El voraz devuelve un reparto óptimo del programa de la sección 4.4.

**Demostración (argumento de intercambio).** Sea G el reparto del voraz. Si el voraz paró antes de gastar B (paso 5), todas las unidades que quedan tienen ganancia 0, así que gastarlas no cambia la utilidad; podemos suponer sin perder generalidad que G y cualquier óptimo gastan lo mismo. Sea O el reparto óptimo más parecido a G, en el sentido de la distancia d(O, G) = Σᵢ │Oᵢ − Gᵢ│. Supongamos que O ≠ G. Como ambos gastan lo mismo, hay un nodo i con Oᵢ > Gᵢ y otro j con Oⱼ < Gⱼ.

Construimos O′ quitándole a i su última unidad y dándosela a j. El cambio en la utilidad es

$$
\Delta = g_j(O_j + 1) - g_i(O_i)
$$

Mostramos que Δ ≥ 0 con tres desigualdades:

1. gⱼ(Oⱼ + 1) ≥ gⱼ(Gⱼ), por concavidad, porque Oⱼ + 1 ≤ Gⱼ.
2. Cuando el voraz le dio a j su unidad número Gⱼ, el nodo i tenía y ≤ Gᵢ unidades y su unidad disponible valía gᵢ(y + 1). Por el Lema 3 el voraz eligió la raíz del montículo, así que gⱼ(Gⱼ) ≥ gᵢ(y + 1).
3. gᵢ(y + 1) ≥ gᵢ(Gᵢ + 1) ≥ gᵢ(Oᵢ), por concavidad, porque y + 1 ≤ Gᵢ + 1 ≤ Oᵢ.

Encadenando, Δ ≥ 0, así que O′ también es óptimo. Pero d(O′, G) = d(O, G) − 2, lo que contradice que O fuera el óptimo más parecido a G. Por lo tanto O = G. ∎

**La concavidad es necesaria.** Con u₁(x) = x, u₂(1) = 0, u₂(2) = 10 y B = 2, la utilidad u₂ no es cóncava. El voraz le da las dos unidades al nodo 1 (su primera unidad vale 1 contra 0) y obtiene 2, mientras que el óptimo es darle las dos al nodo 2 y obtener 10. En la demostración, la concavidad se usa en los pasos 1 y 3.

### 4.9 Función de eficiencia

Contamos las operaciones línea por línea. Leer o escribir un número, compararlo y evaluar uᵢ cuestan O(1).

| Línea | Operaciones | Veces | Costo |
|---|---|---|---|
| 1 | Asignar xᵢ = 0 | n | O(n) |
| 2 | Evaluar gᵢ(1) y construir el montículo (heapify) | 1 | O(n) |
| 4 | Leer la raíz | B | O(1) cada vez |
| 5 | Comparar con 0 | B | O(1) cada vez |
| 6 | Sumar una unidad | B | O(1) cada vez |
| 7 | Evaluar una ganancia y hundir la nueva raíz | B | O(log n) cada vez |

**Costo de construir el montículo.** El heapify hunde cada nodo interno desde su altura h, con a lo sumo 2 comparaciones por nivel. En un montículo de n elementos hay a lo sumo ⌈n/2ʰ⁺¹⌉ nodos a altura h, así que el total de comparaciones es

$$
C_{heapify}(n) \le \sum_{h=0}^{\lfloor \log_2 n \rfloor} \frac{n}{2^{h+1}} \cdot 2h = n \sum_{h \ge 1} \frac{h}{2^h} = 2n
$$

**Costo de reemplazar la raíz.** La nueva raíz baja por un camino de altura a lo sumo ⌊log₂ n⌋ con 2 comparaciones por nivel: a lo sumo 2⌊log₂ n⌋ comparaciones.

Sumando las líneas, con constantes c₁, c₂ y c₃ que dependen de la máquina:

$$
T(n, B) = c_1 n + B\,(c_2 + c_3 \log_2 n) = O(n + B \log n)
$$

El espacio adicional es O(n), el montículo y el vector x. Como n ≤ k, en una ronda T = O(k + B log k). En términos de la longitud β de B el tiempo es O(n + 2ᵝ·log n): pseudo-polinomial, como anticipamos.

**Relación con el enunciado.** El enunciado da T(N, B) = O(B log N), que es el costo del ciclo. Nuestra deducción agrega el término O(n) de construir el montículo, que solo importa cuando hay muchos más nodos que unidades de presupuesto (n > B log n). En los casos del proyecto B ≥ n, así que los dos resultados coinciden.

### 4.10 Ejemplo paso a paso

Tres nodos con a = (6, 3, 2), saldos r = (3, 6, 6) y B = 6. Las ganancias de cada unidad salen de la ecuación del Lema 1; el nodo 1 tiene tope 3, así que su cuarta unidad vale 0.

| Unidad | Nodo elegido | Ganancia | Mejores alternativas en ese momento |
|---|---|---|---|
| 1 | 1 | 4,159 | nodo 2: 2,079 · nodo 3: 1,386 |
| 2 | 1 | 2,433 | nodo 2: 2,079 · nodo 3: 1,386 |
| 3 | 2 | 2,079 | nodo 1: 1,726 · nodo 3: 1,386 |
| 4 | 1 | 1,726 | nodo 3: 1,386 · nodo 2: 1,216 |
| 5 | 3 | 1,386 | nodo 2: 1,216 · nodo 1: 0 (tope) |
| 6 | 2 | 1,216 | nodo 2: 0,863 · nodo 3: 0,811 |

El reparto final es x = (3, 2, 1) con U = 6 ln 4 + 3 ln 3 + 2 ln 2 ≈ 13,000, igual al óptimo que da la programación dinámica exacta. La Figura 3 lo muestra como nivel de agua: las seis unidades entregadas valen al menos 1,216 y la mejor que quedó sin entregar vale 0,863, así que cualquier λ entre esos dos valores separa unas de otras.

![Figura 3](figuras/fig04_nivel_agua.png)

*Figura 3. El reparto del ejemplo como nivel de agua: azul = unidades entregadas, gris = no entregadas, rayado = unidades después del tope.*

## 5. Parte 2: selección de participantes

### 5.1 Tamaño de la entrada

El tamaño de la entrada es **N**, la cantidad de nodos candidatos, junto con **k**, el cupo de la ronda (k < N). El número de grupos posibles de a lo sumo k nodos es Σⱼ≤ₖ C(N, j), que crece con los dos valores. La utilidad conjunta se calcula a partir de W, una matriz de N × N, así que la longitud de la entrada es Θ(N²) números más los costos y los coeficientes. Llamamos τ al costo de evaluar una ganancia marginal; con la utilidad de influencia τ = O(N).

### 5.2 Entrada y salida

- **Entrada:** los candidatos V⁽ᵗ⁾ = {i : rᵢ⁽ᵗ⁾ > 0}, la matriz de influencia W, los coeficientes aᵥ, los costos cᵢ, el cupo k y el límite de costos P.
- **Salida:** un grupo S ⊆ V⁽ᵗ⁾ de participantes.

### 5.3 La utilidad de influencia

**Definición 2.** Para un grupo S de participantes y un nodo v, sea

$$
q_v(S) = \prod_{u \in S} (1 - w_{uv})
$$

la probabilidad de que v no quede influido por ningún participante. La utilidad conjunta es

$$
f(S) = \sum_{v \in V} a_v \left(1 - q_v(S)\right) = \sum_{v \in V} a_v \left(1 - \prod_{u \in S} (1 - w_{uv})\right)
$$

**Interpretación probabilística.** Supongamos que cada participante u influye a cada nodo v de forma independiente con probabilidad wᵤᵥ. Entonces v queda influido por S con probabilidad 1 − qᵥ(S), y por linealidad de la esperanza f(S) es el valor esperado de los nodos influidos:

$$
f(S) = \mathbb{E}\left[\sum_{v \in V} a_v I_v(S)\right], \qquad I_v(S) = 1 \text{ si } v \text{ queda influido por } S, \; 0 \text{ si no}
$$

Como wᵥᵥ = 1, un participante siempre se influye a sí mismo: qᵥ(S) = 0 para v ∈ S, y cada participante aporta su aᵥ completo.

### 5.4 Objetivo y restricciones

La Parte 2 es el problema de optimización combinatoria

$$
\max_{S \subseteq V^{(t)}} \; f(S) \qquad \text{s.a.} \qquad |S| \le k, \qquad \sum_{i \in S} c_i \le P
$$

Con variables binarias yᵤ ∈ {0, 1} (yᵤ = 1 si u participa) se escribe como un programa no lineal en enteros:

$$
\max_{y \in \{0,1\}^N} \; \sum_{v} a_v \left(1 - \prod_{u} (1 - w_{uv}\, y_u)\right) \qquad \text{s.a.} \qquad \sum_u y_u \le k, \quad \sum_u c_u y_u \le P
$$

| Restricción | Significado |
|---|---|
| S ⊆ V⁽ᵗ⁾ | Solo participan nodos con saldo positivo |
| │S│ ≤ k | No se pasa del cupo de la ronda |
| Σᵢ∈S cᵢ ≤ P | No se pasa del límite de costos de participación |

### 5.5 La utilidad es monótona y submodular

**Definición 3.** Una función de conjuntos f es **monótona** si A ⊆ A′ implica f(A) ≤ f(A′), y es **submodular** si tiene rendimientos decrecientes: para A ⊆ A′ e i ∉ A′,

$$
f(A \cup \{i\}) - f(A) \ge f(A' \cup \{i\}) - f(A')
$$

**Lema 4.** La utilidad de influencia cumple f(∅) = 0, es monótona y es submodular.

**Demostración.** Si S = ∅, el producto vacío vale 1 para todo v y f(∅) = 0. Para las otras dos propiedades calculamos la ganancia de agregar i ∉ S:

$$
\Delta_i(S) = f(S \cup \{i\}) - f(S) = \sum_{v \in V} a_v \left[ q_v(S) - q_v(S)(1 - w_{iv}) \right] = \sum_{v \in V} a_v \, q_v(S) \, w_{iv}
$$

Cada término es producto de números no negativos, así que Δᵢ(S) ≥ 0: agregar un nodo nunca baja f, y f es monótona. Para la submodularidad, si A ⊆ A′ entonces qᵥ(A′) = qᵥ(A)·Πᵤ∈A′∖A (1 − wᵤᵥ) ≤ qᵥ(A), porque cada factor está en [0, 1]. Como aᵥ ≥ 0 y wᵢᵥ ≥ 0, cada término de Δᵢ(A′) es menor o igual que el término correspondiente de Δᵢ(A):

$$
\Delta_i(A') = \sum_{v} a_v \, q_v(A') \, w_{iv} \le \sum_{v} a_v \, q_v(A) \, w_{iv} = \Delta_i(A)
$$

que es la definición de submodularidad. ∎

En palabras: un nodo nuevo aporta menos cuanto más influida está ya la red, porque muchos de los nodos que él influiría ya los influía otro participante.

### 5.6 Cálculo eficiente de la ganancia marginal

La fórmula de Δᵢ(S) de la demostración da un cálculo en O(N) si se guardan los valores qᵥ(S). Al agregar un nodo j al grupo, cada qᵥ se actualiza con una sola multiplicación:

$$
q_v(S \cup \{j\}) = q_v(S)\,(1 - w_{jv})
$$

Así, evaluar la ganancia de un candidato cuesta τ = O(N) y actualizar el estado después de cada elección también cuesta O(N), en lugar de recalcular f desde cero en O(N·│S│).

### 5.7 Versión de decisión

Para hablar de NP-dureza usamos versiones de decisión. Como el enunciado plantea la Parte 2 para una utilidad submodular cualquiera, y nosotros usamos una en particular, definimos dos:

**SELECCIÓN-SUB.** Dados un conjunto V, una función f monótona y submodular que se puede evaluar en tiempo polinomial (dada por una descripción explícita, por ejemplo una lista de conjuntos), costos c, un cupo k, un límite P y un umbral t, ¿existe S ⊆ V con │S│ ≤ k, Σᵢ∈S cᵢ ≤ P y f(S) ≥ t?

**SELECCIÓN-INF.** El caso particular de SELECCIÓN-SUB en el que f es la utilidad de influencia: dados V, W, a, c, k, P y t, ¿existe S ⊆ V con │S│ ≤ k, Σᵢ∈S cᵢ ≤ P y f(S) ≥ t?

Si SELECCIÓN-INF es difícil, SELECCIÓN-SUB también lo es, porque la contiene. Aun así damos las dos reducciones: la primera es la que pide el enunciado y la segunda muestra que la dificultad no desaparece al fijar nuestra utilidad.

### 5.8 Ejemplo con cinco nodos

Cinco nodos A, B, C, D, E con a = (5, 3, 3, 5, 1), cinco aristas (A–D: 0,2; B–C: 0,6; B–E: 0,2; C–D: 0,2; D–E: 0,4), k = 2 y sin costos. En el primer paso el voraz evalúa la utilidad de cada nodo solo:

| Nodo | A | B | C | D | E |
|---|---|---|---|---|---|
| Δ(∅) = f({i}) | 6,0 | 5,0 | 5,8 | 7,0 | 3,6 |
| Δ({D}) | 4,0 | 4,56 | 4,2 | — | 1,2 |

Elige D (7,0). Después de elegir D los saldos de no influencia son q = (0,8; 1; 0,8; 0; 0,6), y las nuevas ganancias son las de la segunda fila: elige B (4,56) y termina con f({D, B}) = 11,56. Sin embargo, el mejor par es {A, C} con f = 11,60. El voraz no es óptimo aquí, pero queda a una razón de 11,56/11,60 ≈ 0,997, muy por encima de la garantía de 0,632 que demostramos en la sección 8.3. La Figura 4 muestra los dos grupos y la probabilidad con que cada nodo queda influido.

![Figura 4](figuras/fig02_grafo_ejemplo.png)

*Figura 4. Ejemplo de cinco nodos: grupo elegido por el voraz (izquierda) y grupo óptimo (derecha).*

## 6. El problema completo de T rondas

La salida de un caso completo es la secuencia de decisiones (S₁, x₁), (S₂, x₂), …, una por cada una de las T rondas. Además de las restricciones de cada ronda, la restricción de presupuesto total (sección 3.3) une las rondas entre sí: lo que un nodo gasta en una ronda ya no lo tiene en las siguientes.

El objetivo de cada ronda tiene dos niveles: primero elegir el grupo que maximiza la utilidad conjunta f(Sₜ) y, con ese grupo fijo, repartir el presupuesto para maximizar U(xₜ). La solución base resuelve las rondas una por una en ese orden y actualiza los saldos al final de cada una. Es una estrategia **miope**: no reserva presupuesto pensando en las rondas siguientes. Tiene dos ventajas: cada subproblema conserva sus garantías (el reparto es óptimo para el grupo elegido y la selección tiene la garantía de la sección 8), y el tiempo total es simplemente T veces el de una ronda. La variante V2 (sección 11) agrega a este mismo esquema la falla de nodos entre rondas.

## 7. Complejidad computacional

### 7.1 Definiciones

Un **problema de decisión** es uno cuya respuesta es sí o no. La clase **P** contiene los problemas de decisión que se resuelven en tiempo polinomial en la longitud de la entrada. La clase **NP** contiene los problemas cuyas respuestas sí tienen un certificado que se verifica en tiempo polinomial. Un problema A se **reduce polinomialmente** a un problema B (A ≤ₚ B) si existe una función f, calculable en tiempo polinomial, tal que x es una instancia positiva de A si y solo si f(x) es una instancia positiva de B. Un problema es **NP-difícil** si todo problema de NP se reduce a él, y **NP-completo** si además está en NP.

La herramienta práctica es la siguiente: si A es NP-difícil y A ≤ₚ B, entonces B es NP-difícil, porque un algoritmo polinomial para B daría uno para A (transformar y resolver). La reducción tiene que ir **desde** el problema conocido **hacia** el nuestro; al revés no demuestra nada.

### 7.2 La Parte 1 está en P

El voraz de la sección 4.7 es pseudo-polinomial. Aun así, el problema de asignación de recursos separable y cóncavo se puede resolver en tiempo polinomial en la longitud de la entrada: se busca el nivel λ de la sección 4.6 por bisección y se ajustan las unidades enteras alrededor de ese nivel (Hochbaum, 1994). Para los tamaños del proyecto (B = 30 por ronda) el voraz es más simple y más rápido en la práctica, y es el que pide el enunciado.

### 7.3 Los dos problemas están en NP

Un certificado es el grupo S. Para verificarlo basta revisar que │S│ ≤ k, que Σᵢ∈S cᵢ ≤ P y que f(S) ≥ t. Las dos primeras cuestan O(k), y la tercera es polinomial por definición en SELECCIÓN-SUB. En SELECCIÓN-INF, calcular f(S) con la Definición 2 cuesta O(N·k) operaciones aritméticas; si los pesos son números racionales de L bits, cada producto tiene a lo sumo k·L bits, así que todo el cálculo es polinomial en la longitud de la entrada.

### 7.4 Primera reducción: desde Cobertura Máxima

Esta es la reducción que pide el enunciado. Muestra que SELECCIÓN-SUB es NP-difícil.

**COBERTURA-MÁXIMA.** Dados un universo U, una colección de subconjuntos S₁, …, Sₘ ⊆ U y dos enteros k y t, ¿existen k subconjuntos cuya unión tenga al menos t elementos? Es NP-completo: Cobertura de Conjuntos, uno de los 21 problemas de Karp (1972), es el caso t = │U│.

**Construcción.** Por cada subconjunto Sᵢ creamos un nodo i con costo cᵢ = 0; tomamos P = 0, el mismo cupo k y el mismo umbral t; y como utilidad conjunta la cantidad de elementos cubiertos:

$$
f(A) = \left| \bigcup_{i \in A} S_i \right|
$$

Esta f es monótona y submodular: un subconjunto nuevo aporta los elementos que todavía no están cubiertos, y esos son menos cuanto más grande es el grupo. Además se evalúa en tiempo polinomial a partir de la lista de subconjuntos, así que la instancia construida es una instancia válida de SELECCIÓN-SUB. La construcción recorre U y cada Sᵢ una vez: O(│U│ + Σᵢ │Sᵢ│). La Figura 5 muestra la construcción con un ejemplo: U = {1, …, 6}, S₁ = {1, 2, 3}, S₂ = {4, 5, 6} y S₃ = {1, 2, 4, 5}. Con k = 2 y t = 6 la respuesta es sí, porque S₁ ∪ S₂ = U, y en el caso construido los nodos 1 y 2 dan f = 6 ≥ t.

![Figura 5](figuras/fig05_reduccion_cobertura.png)

*Figura 5. Reducción desde Cobertura Máxima: cada subconjunto se vuelve un nodo y la utilidad cuenta los elementos cubiertos.*

**Equivalencia.** (⇒) Si hay k subconjuntos cuya unión tiene al menos t elementos, esos k nodos forman un grupo con │A│ = k, costo 0 ≤ P y f(A) ≥ t. (⇐) Si un grupo A con │A│ ≤ k da f(A) ≥ t, lo completamos con subconjuntos cualesquiera hasta tener k; la unión no se achica y seguimos cubriendo al menos t elementos. ∎

Por lo tanto COBERTURA-MÁXIMA ≤ₚ SELECCIÓN-SUB.

### 7.5 Segunda reducción: desde Conjunto Dominante

Esta reducción muestra que SELECCIÓN-INF, con la utilidad de influencia que usamos para los casos de prueba, también es NP-difícil.

**CONJUNTO-DOMINANTE.** Dados un grafo G = (V, E) y un entero k, ¿existe D ⊆ V con │D│ ≤ k tal que todo vértice está en D o tiene un vecino en D? Es NP-completo (Garey y Johnson, 1979).

**Construcción.** Usamos los mismos nodos y el mismo cupo k; aᵥ = 1 para todo v; wᵤᵥ = 1 si {u, v} ∈ E y wᵤᵥ = 0 si no; cᵢ = 0 con P = 0; y el umbral t = │V│. Si k ≥ │V│ la respuesta es trivialmente sí y devolvemos cualquier instancia positiva. Construir W cuesta O(│V│²). La Figura 6 muestra la construcción sobre un grafo de seis vértices.

**Lema 5.** Con pesos 0 o 1, f(S) es la cantidad de vértices dominados por S.

**Demostración.** El producto qᵥ(S) = Πᵤ∈S (1 − wᵤᵥ) vale 0 si algún factor es 0, es decir, si v ∈ S (porque wᵥᵥ = 1) o si v tiene un vecino en S; y vale 1 si no. Llamando N[S] a los vértices dominados por S:

$$
q_v(S) = 0 \iff v \in N[S] \qquad \Longrightarrow \qquad f(S) = \sum_{v \in V} \left(1 - q_v(S)\right) = |N[S]|
$$

∎

![Figura 6](figuras/fig06_reduccion_dominante.png)

*Figura 6. Reducción desde Conjunto Dominante: con pesos 1 en las aristas, f(S) cuenta los vértices dominados.*

**Equivalencia.** (⇒) Si G tiene un conjunto dominante D con │D│ ≤ k, por el Lema 5 f(D) = │V│ = t. (⇐) Si un grupo S con │S│ ≤ k da f(S) ≥ │V│, como f(S) = │N[S]│ ≤ │V│, S domina todos los vértices y es un conjunto dominante de tamaño a lo sumo k. ∎

Por lo tanto CONJUNTO-DOMINANTE ≤ₚ SELECCIÓN-INF.

### 7.6 Conclusión de complejidad

**Teorema 2.** SELECCIÓN-SUB y SELECCIÓN-INF son NP-completos.

**Demostración.** Los dos están en NP por la sección 7.3. SELECCIÓN-SUB es NP-difícil por la reducción de la sección 7.4 y SELECCIÓN-INF por la de la sección 7.5. ∎

Hay tres consecuencias. Primero, salvo que P = NP no existe un algoritmo exacto polinomial para la Parte 2, así que en casos grandes hay que aproximar. Segundo, la versión de optimización es al menos igual de difícil, porque conociendo el óptimo S* basta comparar f(S*) con t. Tercero, Feige (1998) demostró que, salvo que P = NP, ningún algoritmo polinomial aproxima Cobertura Máxima con razón mejor que 1 − 1/e; como Cobertura Máxima es un caso particular, la garantía del voraz de la sección 8.3 es la mejor posible para la clase general.

## 8. Algoritmos para la Parte 2

### 8.1 Algoritmo exacto: fuerza bruta

Como la Parte 2 es NP-difícil (Teorema 2), el algoritmo exacto revisa todos los grupos posibles. Con el límite de costos el óptimo puede usar menos de k nodos, así que se revisan todos los tamaños de 1 a k.

```text
FUERZA-BRUTA(V, a, W, c, k, P)
1   mejor ← ∅ ;  valor ← 0
2   para j ← 1 hasta k:
3       para cada A ⊆ V con |A| = j:                 ▷ en orden lexicográfico
4           si Σᵢ∈A cᵢ ≤ P:
5               v ← f(A)                             ▷ Definición 2
6               si v > valor:  mejor ← A ;  valor ← v
7   devolver mejor
```

**Deducción de T(N, k) paso a paso.** Contamos las operaciones de cada línea. Leer un dato, sumar, multiplicar y comparar cuestan O(1).

| Línea | Operación | Veces | Costo de cada vez |
|---|---|---|---|
| 1 | Iniciar | 1 | O(1) |
| 2 | Recorrer los tamaños | k | O(1) |
| 3 | Generar el siguiente grupo de tamaño j | C(N, j) por cada j | O(j): se escribe una tupla de j índices |
| 4 | Sumar los costos del grupo | C(N, j) por cada j | O(j) |
| 5 | Evaluar f(A): para cada v ∈ V, multiplicar los j factores (1 − wᵤᵥ) | a lo sumo C(N, j) por cada j | O(N·j) |
| 6 | Comparar y, a veces, copiar el grupo | a lo sumo C(N, j) por cada j | O(j) |

Para un tamaño j fijo, cada grupo cuesta a lo sumo c₁·j + c₂·N·j, con c₁ y c₂ constantes de la máquina. Sumando sobre los tamaños:

$$
T_{FB}(N, k) \;=\; \sum_{j=1}^{k} \binom{N}{j}\,\bigl(c_1\, j + c_2\, N j\bigr) \;\le\; (c_1 + c_2)\, N k \sum_{j=0}^{k} \binom{N}{j} \;=\; O\!\left(N k \sum_{j=0}^{k} \binom{N}{j}\right)
$$

La desigualdad usa j ≤ k y N ≥ 1. El espacio adicional es O(k): el grupo actual y el mejor.

**Cuánto crece.** El número de grupos está acotado por arriba y por abajo:

$$
\binom{N}{k} \;\le\; \sum_{j=0}^{k} \binom{N}{j} \;\le\; \left(\frac{eN}{k}\right)^{k}, \qquad \binom{N}{k} \ge \left(\frac{N}{k}\right)^{k}
$$

- **Con k fijo**, el número de grupos es Θ(Nᵏ) y T_FB = O(Nᵏ⁺¹·k): polinomial, pero de grado que sube con el cupo.
- **Con k = N/2**, la suma de los coeficientes hasta la mitad es al menos la mitad del total, Σⱼ≤N/2 C(N, j) ≥ 2ᴺ⁻¹, y el tiempo es Ω(2ᴺ⁻¹): **exponencial** en N.

En el caso de 15 nodos con k = 5 son 1 + 15 + 105 + 455 + 1 365 + 3 003 = 4 944 grupos (contando el vacío), pocos para un computador. Por eso la fuerza bruta es el juez con el que se comprueba al voraz en casos pequeños, y no un algoritmo para casos grandes. La sección 13.4 valida experimentalmente esta función.

### 8.2 Algoritmo aproximado: voraz

```text
VORAZ-SELECCIÓN(V, a, W, c, k, P)
1   S ← ∅ ;  gastado ← 0 ;  q[v] ← 1 para todo v
2   repetir k veces:
3       mejor ← nada ;  Δmejor ← −1
4       para cada i en V \ S con gastado + cᵢ ≤ P:
5           Δ ← Σᵥ aᵥ · q[v] · w[i][v]                 ▷ O(N)
6           si Δ > Δmejor:  mejor ← i ;  Δmejor ← Δ
7       si mejor = nada:  terminar                      ▷ ningún candidato cabe
8       S ← S ∪ {mejor} ;  gastado ← gastado + c_mejor
9       para cada v:  q[v] ← q[v] · (1 − w[mejor][v])     ▷ O(N)
10  devolver S
```

**Conteo de operaciones.** En el paso t (contando desde 0) quedan a lo sumo N − t candidatos, así que el número de evaluaciones de la línea 5 es

$$
E(N, k) \le \sum_{t=0}^{k-1} (N - t) = kN - \frac{k(k-1)}{2} \le Nk
$$

Cada evaluación cuesta O(N) y la actualización de la línea 9 cuesta O(N) por paso:

$$
T_{V}(N, k) = E(N, k) \cdot O(N) + k \cdot O(N) = O(N^2 k)
$$

Sin límite de costos la cota de E(N, k) es exacta; el programa la verifica contando las evaluaciones (sección 13.3). El espacio adicional es O(N), el vector q.

**Relación con el enunciado.** El enunciado da T(N, k) = O(N·k), que cuenta evaluaciones de la ganancia suponiendo que cada una cuesta O(1). Eso es exactamente nuestro E(N, k) ≤ N·k. La diferencia está en τ: con la utilidad de influencia una evaluación recorre los N nodos de la red, así que τ = O(N) y el tiempo es O(N·k·τ) = O(N²·k). Con un grafo disperso se podrían recorrer solo los vecinos de i y τ bajaría al grado del nodo.

### 8.3 Garantía de aproximación (1 − 1/e)

**Teorema 3 (Nemhauser, Wolsey y Fisher, 1978).** Si f es monótona, submodular y f(∅) = 0, y la única restricción es │S│ ≤ k, el voraz devuelve un grupo Sₖ con

$$
f(S_k) \ge \left(1 - \left(1 - \frac{1}{k}\right)^{k}\right) f(O) \ge \left(1 - \frac{1}{e}\right) f(O) \approx 0.632\, f(O)
$$

donde O es un grupo óptimo. Por el Lema 4, la utilidad de influencia cumple las hipótesis.

**Demostración.** Sea Sₜ el grupo del voraz tras t pasos y δₜ = f(O) − f(Sₜ). Por monotonía f(O) ≤ f(Sₜ ∪ O). Si agregamos los elementos de O a Sₜ uno por uno, por submodularidad cada uno aporta a lo sumo su ganancia respecto a Sₜ. Y cada una de esas ganancias es a lo sumo la que eligió el voraz, porque el voraz toma la mayor:

$$
f(O) \le f(S_t \cup O) \le f(S_t) + \sum_{o \in O} \Delta_o(S_t) \le f(S_t) + k \left(f(S_{t+1}) - f(S_t)\right)
$$

Restando f(Sₜ) a ambos lados queda δₜ ≤ k(δₜ − δₜ₊₁), es decir, en cada paso lo que falta se reduce al menos en un factor (1 − 1/k). Empezando en δ₀ = f(O) y usando 1 − x ≤ e⁻ˣ:

$$
\delta_{t+1} \le \left(1 - \frac{1}{k}\right) \delta_t \quad \Longrightarrow \quad \delta_k \le \left(1 - \frac{1}{k}\right)^{k} f(O) \le e^{-1} f(O)
$$

y por lo tanto f(Sₖ) = f(O) − δₖ ≥ (1 − 1/e)·f(O). ∎

### 8.4 Qué cambia con el límite de costos

Con la restricción Σ cᵢ ≤ P la garantía del Teorema 3 ya no aplica, porque el paso "cada ganancia de O es a lo sumo la elegida" falla: el voraz puede elegir un nodo caro que agota el presupuesto. Un ejemplo con k = 5 y P = 10: un nodo X con costo 10 y f({X}) = 10, y cinco nodos Y₁, …, Y₅ con costo 2 y utilidad 9 cada uno, sin traslape. El voraz elige X primero (10 > 9) y ya no le cabe nada: obtiene 10. El óptimo elige los cinco Yⱼ y obtiene 45 (razón 10/45 ≈ 0,22). Con k fijo la razón no baja de 1/k: el voraz toma primero el mejor nodo individual que cabe en P, y por submodularidad f(O) ≤ Σₒ∈O f({o}) ≤ k·máxᵢ f({i}). Pero esa cota empeora con el cupo: con m nodos Yⱼ, k = m, P = 2m y X de costo 2m, la razón es 10/(9m), que tiende a 0. Con costos no hay garantía constante.

Este problema es la cobertura con presupuesto (budgeted maximum coverage). Khuller, Moss y Naor (1999) mostraron que tomar el mejor entre el voraz por razón ganancia/costo y el mejor nodo individual garantiza (1 − 1/e)/2, y que enumerar los grupos de hasta 3 nodos y completarlos con el voraz por razón garantiza (1 − 1/e). Esas dos versiones son los algoritmos A y B de la variante V1 (sección 10). En el caso de prueba el voraz simple encontró el óptimo en las tres rondas (sección 14), pero eso no está garantizado en general.

## 9. Algoritmo completo

```text
RESOLVER-CASO(caso)
1   validar el caso ;  r[i] ← Rᵢ para todo i
2   para t ← 1 hasta T:
3       Vₜ ← { i : r[i] > 0 }
4       Sₜ ← VORAZ-SELECCIÓN(Vₜ, a, W, c, k, P)              ▷ O(N² k)
5       xₜ ← VORAZ-REPARTO(Sₜ, a, r, B)                      ▷ O(k + B log k)
6       verificar restricciones y recalcular f(Sₜ), U(xₜ)    ▷ O(N k)
7       para cada i en Sₜ:  r[i] ← r[i] − xₜ[i]
8   devolver (S₁, x₁), …, (S_T, x_T) con trazas y tiempos
```

Sumando los costos de cada línea:

$$
T_{ronda} = O(N^2 k) + O(k + B \log k) + O(N k) = O(N^2 k + B \log k)
$$

$$
T_{caso} = T \cdot T_{ronda} = O\left(T \left(N^2 k + B \log k\right)\right)
$$

Leer y validar el caso cuesta O(N² + │E│), que no cambia el orden. Si además se calcula el óptimo de referencia por fuerza bruta en cada ronda, se suma T veces el costo de la fuerza bruta de la sección 8.1.

La verificación de la línea 6 revisa nueve condiciones por ronda: │Sₜ│ ≤ k, que no haya nodos repetidos, que todos sean candidatos válidos, que Σ cᵢ ≤ P, que Σ xᵢ ≤ B, que cada xᵢ sea entero no negativo, que xᵢ ≤ rᵢ, y que f(Sₜ) y U(xₜ) recalculados coincidan con los que devolvieron los algoritmos. Al final se revisa una más: que ningún nodo pase su presupuesto total.

Las tres variantes se conectan a este mismo ciclo sin copiarlo. La V1 cambia el algoritmo de la línea 4 (sección 10), la V2 filtra en la línea 3 los nodos caídos en la ronda (sección 11) y la V3 cambia el reparto de la línea 5 (sección 12). Por eso las verificaciones de la línea 6 y la actualización de saldos de la línea 7 son las mismas en todos los casos.

## 10. Variante V1: costos de participación

### 10.1 Planteamiento

En la Parte 2 cada nodo ocupa un lugar del cupo k, y todos los lugares valen lo mismo. En la variante V1 participar tiene un **costo** cᵢ distinto para cada nodo, y la ronda dispone de un **presupuesto de participación** P. El enunciado lo dice así: "versión con presupuesto de participación, no solo cupo k fijo", y agrega que la cota (1 − 1/e) "cambia de forma y debe redemostrarse o citarse en su versión correcta para cobertura con presupuesto (budgeted maximum coverage)".

Los casos de la profesora traen las dos restricciones a la vez: en el caso de 15 nodos, k = 5 y P = 24. Por eso planteamos la variante con **las dos restricciones** y separamos la teoría en dos regímenes, según cuál de ellas manda:

- cuando el cupo k no alcanza a restringir, el problema es exactamente la cobertura con presupuesto, y para ese caso citamos y aplicamos las cotas correctas;
- cuando el cupo k sí restringe, demostramos garantías más débiles y mostramos con un ejemplo que no puede haber una garantía constante para estos algoritmos.

La primera entrega ya respetaba el límite de costos, pero con el voraz por ganancia, que no tiene garantía (sección 8.4). Esta variante agrega dos algoritmos que sí la tienen.

### 10.2 Formalización

**Tamaño de la entrada.** N, el número de candidatos, y k, el cupo. Los costos cᵢ y el presupuesto P son números de la entrada, no parte de su tamaño: los algoritmos de esta sección hacen un número de operaciones que no depende de sus valores, solo de N y k.

**Entrada.** Los candidatos V (en una ronda, V⁽ᵗ⁾ = {i : rᵢ⁽ᵗ⁾ > 0}), la matriz de influencia W, los coeficientes aᵥ > 0, los costos cᵢ ≥ 0, el cupo k ≥ 1 y el presupuesto P ≥ 0.

**Salida.** Un grupo S ⊆ V de participantes.

**Objetivo y restricciones.**

$$
\max_{S \subseteq V} \; f(S) \qquad \text{s.a.} \qquad \sum_{i \in S} c_i \le P, \qquad |S| \le k
$$

Es el mismo programa de la sección 5.4; lo que cambia es que ahora el límite de costos es la restricción principal y buscamos algoritmos con garantía para él.

**Preprocesamiento.** Un nodo con cᵢ > P no cabe en ningún grupo factible, así que se descarta al leer la ronda. En lo que sigue suponemos cᵢ ≤ P para todo i.

**Cuántos nodos caben en P.** Definimos

$$
k_{\max}(P) = \max\left\{ |S| \; : \; S \subseteq V, \; \sum_{i \in S} c_i \le P \right\}
$$

Se calcula ordenando los costos de menor a mayor y tomando nodos mientras la suma no pase de P, en O(N log N). Es correcto porque, para cualquier tamaño j, los j nodos más baratos forman el grupo de j nodos de menor costo: si algún grupo de j nodos cabe en P, ese también cabe.

**Los dos regímenes.**

- Si k ≥ kₘₐₓ(P), ningún grupo que cumpla el presupuesto tiene más de k nodos, y la restricción |S| ≤ k sobra. El problema es **maximizar una función monótona y submodular con una restricción de mochila**, la generalización de la cobertura con presupuesto.
- Si k < kₘₐₓ(P), las dos restricciones pueden estar activas a la vez.

**El caso de la profesora.** Sus quince costos ordenados son 2, 3, 3, 3, 4, 4, 4, 5, 5, 5, 6, 6, 6, 7, 7. Los siete más baratos suman 23 ≤ 24 y los ocho más baratos suman 28 > 24, así que kₘₐₓ(24) = 7 > k = 5: el cupo sí restringe. Ese caso cae en el segundo régimen.

### 10.3 NP-dureza

**Pertenencia a NP.** La versión de decisión ("¿existe S con Σᵢ∈S cᵢ ≤ P, │S│ ≤ k y f(S) ≥ t?") es la SELECCIÓN-INF de la sección 5.7, que está en NP por la sección 7.3.

**NP-dureza.** Damos dos argumentos. El primero dice que el presupuesto no hace el problema más fácil; el segundo, que con costos el problema es difícil incluso sin grafo.

1. **Por restricción a la Parte 2.** Si todos los costos valen 1 y P = k, la restricción de costos coincide con la de cupo, y la V1 es exactamente el problema de la Parte 2, que es NP-difícil por las reducciones de las secciones 7.4 y 7.5. Lo mismo vale para el régimen de solo presupuesto: si se quiere el problema de la Parte 2 con cupo h, basta tomar cᵢ = 1, P = h y un cupo de la variante k = N que no restringe.
2. **Por restricción a la mochila 0/1.** Si el grafo no tiene aristas, W es la identidad, y por la Definición 2 la utilidad queda f(S) = Σᵥ∈S aᵥ. Con k = N, la V1 es la **mochila 0/1**: elegir objetos de valor aᵥ y peso cᵥ sin pasar la capacidad P. La mochila es NP-completa (Karp, 1972; Garey y Johnson, 1979).

El segundo argumento muestra algo que la Parte 2 no tenía: con costos, el problema es difícil aunque los nodos no se influyan entre sí. Sin aristas sí existe una programación dinámica pseudo-polinomial O(N·P), pero deja de servir apenas hay influencia, porque f deja de ser aditiva.

Además, como la V1 contiene a la Cobertura Máxima, ningún algoritmo polinomial puede garantizar más de (1 − 1/e) del óptimo salvo que P = NP (Feige, 1998). El algoritmo B de la sección 10.6 alcanza justamente esa cota.

### 10.4 Por qué fallan los voraces simples

Hay dos formas naturales de adaptar el voraz de la sección 8.2. Cada una falla en un caso donde la otra acierta.

**Voraz por ganancia** (el de la primera entrega): en cada paso toma el nodo de mayor Δᵢ(S) entre los que caben. En la **instancia 1** hay un nodo X con costo 10 y f({X}) = 10, y cinco nodos Y₁, …, Y₅ con costo 2 y utilidad 9 cada uno, sin aristas, con P = 10 y k = 5. El voraz elige X (10 > 9) y ya no cabe nada más: obtiene 10, contra un óptimo de 45 (los cinco Yⱼ). La sección 8.4 demuestra que con k fijo esta razón no baja de 1/k, pero tiende a 0 cuando k crece.

**Voraz por razón**: en cada paso toma el nodo de mayor Δᵢ(S)/cᵢ entre los que caben. Corrige la instancia 1, porque los Yⱼ tienen razón 4,5 y X tiene razón 1, así que obtiene el óptimo, 45. Pero falla en la **instancia 2**: un nodo A con costo 1 y f({A}) = 2, y un nodo B con costo P y f({B}) = P, sin aristas, con k = 2. La razón de A es 2 y la de B es 1, así que el voraz toma A y después B ya no cabe (1 + P > P). Obtiene 2, contra un óptimo de P. La razón 2/P **tiende a 0** cuando P crece, aun con k = 2 fijo.

![Figura 7](figuras/v1_contraejemplos.png)

*Figura 7. Los dos contraejemplos con P = 10. Cada voraz simple falla donde el otro acierta, y el algoritmo A, que se queda con el mejor entre el voraz por razón y el mejor nodo solo, obtiene el óptimo en los dos. Los valores se calcularon con la utilidad de influencia de ada/.*

La instancia 2 muestra qué le falta al voraz por razón: un nodo caro que, por sí solo, vale mucho. La solución más simple es comparar al final con el mejor nodo individual. Eso es el algoritmo A.

### 10.5 Algoritmo A: voraz por razón con el mejor nodo individual

```text
VORAZ-RAZÓN(V, a, W, c, k, P, G)                ▷ G: grupo inicial (vacío en el algoritmo A)
1   S ← G ;  gastado ← Σᵢ∈G cᵢ
2   q[v] ← Πᵤ∈G (1 − w[u][v]) para todo v
3   mientras |S| < k:
4       mejor ← nada ;  ρmejor ← −1
5       para cada i en V \ S con gastado + cᵢ ≤ P:
6           Δ ← Σᵥ aᵥ · q[v] · w[i][v]                     ▷ O(N), sección 5.6
7           ρ ← Δ / cᵢ   (∞ si cᵢ = 0)
8           si ρ > ρmejor:  mejor ← i ;  ρmejor ← ρ
9       si mejor = nada:  terminar                         ▷ no cabe ningún candidato
10      S ← S ∪ {mejor} ;  gastado ← gastado + c_mejor
11      para cada v:  q[v] ← q[v] · (1 − w[mejor][v])        ▷ O(N)
12  devolver S

ALGORITMO-A(V, a, W, c, k, P)
1   descartar los nodos con cᵢ > P
2   S_r ← VORAZ-RAZÓN(V, a, W, c, k, P, ∅)
3   s ← argmaxᵢ∈V f({i})                                   ▷ f({i}) = Σᵥ aᵥ·w[i][v]
4   si f(S_r) ≥ f({s}):  devolver S_r
5   si no:  devolver {s}
```

En la línea 5 de VORAZ-RAZÓN el voraz no se detiene en el primer nodo que no cabe: lo salta y sigue buscando entre los que sí caben. Los empates se rompen por el índice menor, igual que en la solución base.

**Factibilidad.** El voraz solo agrega un nodo i cuando gastado + cᵢ ≤ P (línea 5) y │S│ < k (línea 3), así que Sᵣ cumple las dos restricciones al terminar. El grupo {s} también, porque se descartaron los nodos con cᵢ > P y k ≥ 1.

**Función de eficiencia.** Sea m = min(k, kₘₐₓ(P)) ≤ N, el número máximo de pasos del voraz. En el paso t se revisan a lo sumo N − t candidatos y cada uno cuesta O(N) en la línea 6, con la ganancia incremental de la sección 5.6; la línea 7 es O(1) y la actualización de la línea 11 cuesta O(N) por paso:

$$
T_{\text{razón}}(N, k) \le \sum_{t=0}^{m-1} \left[ (N - t)\cdot O(N) + O(N) \right] = O(N^2 m) = O(N^2 k)
$$

La línea 3 de ALGORITMO-A evalúa N utilidades individuales de O(N) cada una, O(N²), y el descarte de la línea 1 es O(N). En total

$$
T_A(N, k) = O(N^2 k) + O(N^2) = O(N^2 k)
$$

el mismo orden que el voraz de la solución base (sección 8.2). Comparar con el mejor nodo solo no cambia el orden del tiempo.

**Garantía.**

**Teorema V1.1 (Khuller, Moss y Naor, 1999, para cobertura; Krause y Guestrin, 2005, para f submodular).** Si f es monótona, submodular y f(∅) = 0, y la única restricción es Σᵢ∈S cᵢ ≤ P con cᵢ > 0, el algoritmo A devuelve un grupo S con

$$
f(S) \ge \frac{1}{2}\left(1 - \frac{1}{e}\right) f(O) \approx 0.316\, f(O)
$$

donde O es un grupo óptimo.

**Hipótesis en nuestro problema.** Por el Lema 4, la utilidad de influencia es monótona, submodular y cumple f(∅) = 0. La restricción de costos es la única activa cuando k ≥ kₘₐₓ(P) (sección 10.2). Los nodos con cᵢ > P se descartaron. Falta el caso cᵢ = 0, que la cita no cubre y resolvemos aparte más abajo.

Khuller, Moss y Naor demostraron el resultado para la cobertura ponderada, que es un caso particular. Nuestra f es de influencia, no de cobertura, así que la cita correcta para ella es la versión para funciones submodulares de Krause y Guestrin. Análisis posteriores dieron cotas mejores para este mismo algoritmo, por ejemplo 0,405 (Tang et al., 2021), pero aquí solo usamos la de 0,316, que es la que demostramos.

**Demostración.** Llamamos g₁, g₂, … a los nodos que el voraz por razón agrega, en ese orden, y Gⱼ = {g₁, …, gⱼ}. Sea l + 1 el primer paso en que el nodo de mayor razón entre todos los que quedan **no** cabe en el presupuesto. Lo llamamos gₗ₊₁. Hasta el paso l + 1 el voraz no ha saltado ningún nodo, así que en cada paso j ≤ l + 1 todos los nodos de O ∖ G_{j−1} eran candidatos y el voraz eligió el de mayor razón:

$$
\frac{\Delta_{g_j}(G_{j-1})}{c_{g_j}} \ge \frac{\Delta_o(G_{j-1})}{c_o} \qquad \text{para todo } o \in O \setminus G_{j-1}
$$

Por monotonía y submodularidad, como en la demostración del Teorema 3,

$$
f(O) \le f(G_{j-1} \cup O) \le f(G_{j-1}) + \sum_{o \in O \setminus G_{j-1}} \Delta_o(G_{j-1}) \le f(G_{j-1}) + \sum_{o \in O} c_o \cdot \frac{\Delta_{g_j}(G_{j-1})}{c_{g_j}}
$$

y como Σₒ∈O cₒ ≤ P, cada paso cumple

$$
\Delta_{g_j}(G_{j-1}) \ge \frac{c_{g_j}}{P}\left( f(O) - f(G_{j-1}) \right)
$$

Llamando δⱼ = f(O) − f(Gⱼ), esto dice que δⱼ ≤ (1 − c(gⱼ)/P)·δ_{j−1}. Aplicándolo l + 1 veces, con 1 − x ≤ e⁻ˣ:

$$
\delta_{l+1} \le \prod_{j=1}^{l+1}\left(1 - \frac{c_{g_j}}{P}\right) f(O) \le \exp\!\left(-\frac{1}{P}\sum_{j=1}^{l+1} c_{g_j}\right) f(O) < e^{-1} f(O)
$$

donde la última desigualdad usa que Σⱼ≤ₗ₊₁ c(gⱼ) > P, porque gₗ₊₁ no cabía. Entonces f(Gₗ₊₁) > (1 − 1/e)·f(O). El grupo Gₗ₊₁ no es factible, pero por submodularidad f(Gₗ₊₁) ≤ f(Gₗ) + f({gₗ₊₁}), así que uno de los dos sumandos vale al menos la mitad:

$$
\max\left\{ f(G_l), \; f(\{g_{l+1}\}) \right\} \ge \frac{1}{2}\left(1 - \frac{1}{e}\right) f(O)
$$

Para terminar, f(Sᵣ) ≥ f(Gₗ) por monotonía, porque Sᵣ contiene a Gₗ (después del paso l + 1 el voraz solo agrega nodos), y f({s}) ≥ f({gₗ₊₁}), porque gₗ₊₁ cabe solo en P y s es el mejor nodo individual. El algoritmo A devuelve el mayor de los dos. Si el voraz nunca encuentra un nodo que no quepa, recorre todos los candidatos y Sᵣ = V, que es óptimo por monotonía. ∎

**Nodos con costo cero.** El formato de los casos admite cᵢ = 0, y la demostración divide por cᵢ. Sea Z el conjunto de nodos de costo cero. En el régimen de solo presupuesto, por monotonía siempre conviene tomarlos todos, porque no gastan nada. El voraz los toma primero, porque su razón es ∞. Después trabaja con f′(S) = f(S ∪ Z) − f(Z), que sigue siendo monótona, submodular y con f′(∅) = 0, sobre nodos de costo positivo. Aplicando el Teorema V1.1 a f′:

$$
f(S \cup Z) = f(Z) + f'(S) \ge f(Z) + \alpha\, f'(O') \ge \alpha \left( f(Z) + f'(O') \right) = \alpha\, f(O)
$$

con α = ½(1 − 1/e) y O′ un óptimo para f′. La garantía se conserva.

### 10.6 Algoritmo B: enumeración parcial

El algoritmo A pierde la mitad del factor en el último paso de la demostración: el nodo que no cabía puede valer casi tanto como todo el grupo. El algoritmo B lo evita "adivinando" los nodos más valiosos del óptimo: prueba todos los grupos de hasta tres nodos y completa cada grupo de tres con el voraz por razón.

```text
ALGORITMO-B(V, a, W, c, k, P)
1   descartar los nodos con cᵢ > P
2   mejor ← ∅
3   para cada G ⊆ V con |G| ∈ {1, 2},  |G| ≤ k  y  Σᵢ∈G cᵢ ≤ P:
4       si f(G) > f(mejor):  mejor ← G
5   si k ≥ 3:
6       para cada G ⊆ V con |G| = 3  y  Σᵢ∈G cᵢ ≤ P:
7           S ← VORAZ-RAZÓN(V, a, W, c, k, P, G)
8           si f(S) > f(mejor):  mejor ← S
9   devolver mejor
```

**Factibilidad.** Los grupos de las líneas 3 y 6 se filtran por costo y por tamaño, y VORAZ-RAZÓN conserva las dos restricciones, como en el algoritmo A.

**Función de eficiencia.** La línea 3 revisa O(N²) grupos y evalúa cada uno en O(N) con la Definición 2: O(N³). La línea 6 revisa C(N, 3) = O(N³) grupos. Para cada uno, preparar el vector q cuesta O(N) (línea 2 de VORAZ-RAZÓN), y completarlo cuesta O(N²·k) como en el algoritmo A. Entonces

$$
T_B(N, k) = O(N^3) + O\!\left(\binom{N}{3}\right) \cdot O(N^2 k) = O(N^5 k)
$$

En el régimen de solo presupuesto el voraz puede dar hasta kₘₐₓ(P) ≤ N pasos, y el peor caso es O(N⁶). Es polinomial, pero crece rápido:

| N | Arranques C(N, 3) | Operaciones aproximadas (k = 10) |
|---|---|---|
| 15 | 455 | 10⁶ |
| 40 | 9 880 | 1,6·10⁸ |
| 150 | 551 300 | 1,2·10¹¹ |

Con N = 150 serían horas en Python. El algoritmo B es para N pequeño o mediano; el A es para instancias grandes.

**Garantía.**

**Teorema V1.2 (Khuller, Moss y Naor, 1999, para cobertura; Sviridenko, 2004, para f submodular).** Si f es monótona, submodular y f(∅) = 0, y la única restricción es Σᵢ∈S cᵢ ≤ P, el algoritmo B devuelve un grupo S con

$$
f(S) \ge \left(1 - \frac{1}{e}\right) f(O) \approx 0.632\, f(O)
$$

Las hipótesis se verifican igual que en el Teorema V1.1, con el mismo tratamiento de los nodos de costo cero. Por el resultado de Feige citado en la sección 10.3, esta cota es la mejor posible en tiempo polinomial salvo que P = NP.

**Idea de la demostración.** Si el óptimo tiene tres nodos o menos, la línea 3 o la línea 6 lo encuentran directamente. Si tiene más, sean o₁, o₂, o₃ sus tres nodos de mayor ganancia marginal, tomados en orden voraz dentro de O. Uno de los arranques de la línea 6 es justamente G = {o₁, o₂, o₃}. Desde ahí se repite el argumento del Teorema V1.1 con la función f_G(S) = f(S ∪ G) − f(G). La diferencia está en el nodo que no cabe: como los nodos de G eran los de mayor ganancia, cualquier otro nodo de O aporta a lo sumo f(G)/3. Esa pérdida ya no se paga con la mitad del total, y la cuenta cierra en (1 − 1/e). La demostración completa está en Sviridenko (2004).

### 10.7 Cuando el cupo k también restringe

Si k < kₘₐₓ(P), como en el caso de la profesora, los Teoremas V1.1 y V1.2 no aplican. La demostración de V1.1 falla en el paso clave: el voraz puede detenerse porque llenó el cupo y no porque se acabó el presupuesto, así que la suma Σ c(gⱼ) puede quedar lejos de P y el producto ya no llega a e⁻¹. Lo que se tiene son dos restricciones de mochila a la vez: │S│ ≤ k es una mochila en la que todos los nodos pesan 1. Para ese caso existen algoritmos con garantía (1 − 1/e − ε), pero usan programación lineal y redondeo (Kulik, Shachnai y Tamir, 2009), y quedan fuera del alcance del proyecto.

Lo que sí podemos demostrar en este régimen son garantías que dependen de k.

**Lema V1.3.** Si f es monótona, submodular y f(∅) = 0, es **subaditiva**: f(A ∪ B) ≤ f(A) + f(B).

**Demostración.** Sea B ∖ A = {b₁, …, bₘ} y Bⱼ = {b₁, …, bⱼ}, con B₀ = ∅. Escribimos la diferencia como una suma telescópica y aplicamos la submodularidad a cada término, usando que Bⱼ₋₁ ⊆ A ∪ Bⱼ₋₁:

$$
f(A \cup B) - f(A) = \sum_{j=1}^{m} \Delta_{b_j}(A \cup B_{j-1}) \le \sum_{j=1}^{m} \Delta_{b_j}(B_{j-1}) = f(B \setminus A) - f(\emptyset) \le f(B)
$$

donde el último paso usa f(∅) = 0 y la monotonía (B ∖ A ⊆ B). ∎

**Teorema V1.4.** Con las dos restricciones activas, y siendo O un grupo óptimo:

$$
f(S_A) \ge \frac{1}{k}\, f(O), \qquad f(S_B) \ge \frac{1}{\lceil k/3 \rceil}\, f(O)
$$

**Demostración.** O tiene a lo sumo k nodos y cada uno cabe solo en P. Por el Lema V1.3, f(O) ≤ Σₒ∈O f({o}) ≤ k·f({s}), donde s es el mejor nodo individual, y el algoritmo A devuelve al menos f({s}). Para el algoritmo B, partimos O en ⌈k/3⌉ grupos de a lo sumo tres nodos. Cada grupo es factible, porque es un subconjunto de O, y lo revisan las líneas 3 o 6 de ALGORITMO-B, así que f(S_B) es al menos el valor del mejor grupo. Otra vez por el Lema V1.3, f(O) ≤ ⌈k/3⌉·máx_grupo f(grupo). ∎

En el caso de la profesora (k = 5) esto da al menos 20 % del óptimo para A y al menos 50 % para B. Si k ≤ 3, el algoritmo B es exacto.

**La garantía de A no puede ser mejor que 1/k.** Tomamos k nodos baratos con cᵢ = 1 y f({i}) = 1, y k nodos caros con cᵢ = P/k y f({i}) = P/(2k), sin aristas, con P = 2k². Los baratos tienen razón 1 y los caros 1/2, así que el voraz por razón toma los k baratos, llena el cupo y obtiene k. El mejor nodo solo vale P/(2k) = k. El óptimo toma los k caros: cuestan exactamente P y valen P/2 = k². La razón del algoritmo A es k/k² = 1/k, que tiende a 0 cuando k crece. Lo comprobamos con la fuerza bruta para k = 3, 4 y 6, con razones de 0,333, 0,25 y 0,167. En ese mismo ejemplo el algoritmo B obtiene 9 de 9 con k = 3, 13 de 16 con k = 4 y 21 de 36 con k = 6, siempre por encima de su cota 1/⌈k/3⌉.

Por eso, en el régimen mixto, la calidad real de los algoritmos se evalúa con experimentos (sección 13.6).

### 10.8 Algoritmo exacto de referencia

La fuerza bruta de la sección 8.1 ya contempla las dos restricciones: revisa todos los grupos de tamaño 1 a k y descarta los que pasan de P. Su tiempo es

$$
T_{FB}(N, k) = O\left( N k \sum_{j=0}^{k} \binom{N}{j} \right)
$$

y es el juez contra el que se miden los algoritmos A y B. En el régimen de solo presupuesto, el tamaño máximo que vale la pena revisar es kₘₐₓ(P) y no k.

### 10.9 Resumen

| Algoritmo | Tiempo | Garantía si k ≥ kₘₐₓ(P) | Garantía si k < kₘₐₓ(P) |
|---|---|---|---|
| Voraz por ganancia (primera entrega) | O(N²·k) | ninguna constante (sección 8.4) | 1/k |
| Voraz por razón, solo | O(N²·k) | ninguna (instancia 2: 2/P → 0) | ninguna |
| **A**: voraz por razón + mejor nodo | O(N²·k) | ½(1 − 1/e) ≈ 0,316 (Teorema V1.1) | 1/k (Teorema V1.4) |
| **B**: enumeración parcial | O(N⁵·k) | 1 − 1/e ≈ 0,632 (Teorema V1.2), la mejor posible | 1/⌈k/3⌉ (Teorema V1.4); exacto si k ≤ 3 |
| Fuerza bruta | O(N·k·Σⱼ≤ₖ C(N, j)) | exacto | exacto |

Todos los números de los ejemplos de esta sección se comprobaron con la fuerza bruta (pruebas automáticas de la sección 15). La validación experimental está en la sección 13.6.

## 11. Variante V2: rondas con fallas

### 11.1 Modelo y supuestos

La variante repite la selección y el reparto durante T rondas. Al comienzo de cada ronda algunos nodos pueden estar temporalmente fuera de servicio. Para que el modelo sea reproducible y verificable, fijamos estos supuestos:

- Cada nodo falla en cada ronda con la misma probabilidad p ∈ [0, 1]. Los eventos de falla son independientes entre nodos y entre rondas.
- Las fallas se generan y se conocen **antes** de elegir participantes en esa ronda. Un nodo caído no puede participar en esa ronda, pero se recupera al comienzo de la siguiente; no hay fallas permanentes.
- La realización de fallas es exógena: las decisiones del algoritmo no cambian las probabilidades ni los resultados de falla. Se usa una semilla fija para repetir una ejecución.
- El presupuesto de ruido Rᵢ pertenece al nodo y se acumula durante todas las rondas. Solo se descuenta la asignación xᵢᵗ cuando el nodo participa y recibe ruido; una falla no consume presupuesto.
- En cada ronda se mantienen las restricciones del caso base: a lo sumo k participantes, costo de participación total a lo sumo P, presupuesto de ruido repartido a lo sumo B y asignación de cada nodo no mayor que su saldo Rᵢ restante.

Estos son supuestos del modelo de esta variante, no propiedades dadas por el formato original del caso. Si se cambia, por ejemplo, a fallas permanentes o probabilidades distintas por nodo, deben cambiar también el generador, la entrada y los experimentos.

### 11.2 Formalización

**Tamaño de entrada.** N es el número de nodos; T es el número de rondas; k es el cupo por ronda. La matriz W de influencia tiene N² entradas en la representación usada por el código. B, P y los presupuestos Rᵢ son valores de entrada; el reparto con montículo depende además del valor entero B.

**Entrada.** El grafo de influencia W, las utilidades aᵢ, los costos cᵢ, los saldos iniciales Rᵢ, los parámetros T, k, B, P, la probabilidad de falla p y una semilla s.

**Proceso aleatorio.** Para cada ronda t y nodo i se obtiene una variable Xᵢᵗ ∈ {0,1}, donde Xᵢᵗ = 1 significa que i está disponible y Pr[Xᵢᵗ = 1] = 1 − p. Las variables son mutuamente independientes. La disponibilidad es Aₜ = {i : Xᵢᵗ = 1}. Con el saldo rᵢᵗ = Rᵢ − Σₛ<t xᵢˢ, los candidatos de la ronda son Cₜ = Aₜ ∩ {i : rᵢᵗ > 0}.

**Salida.** Para cada ronda t, un conjunto Sₜ ⊆ Cₜ y una asignación entera xᵗ = (xᵢᵗ)ᵢ∈Sₜ. También se reportan las fallas observadas, trazas, utilidades, tiempos y verificaciones por ronda.

**Objetivo.** Maximizar la utilidad conjunta total esperada, E[Σₜ₌₁ᵀ f(Sₜ)], bajo la política de decisiones descrita abajo. La expectativa es sobre las fallas. f es la utilidad de influencia de la sección 5.3. La utilidad de reparto Σᵢ∈Sₜ uᵢ(xᵢᵗ) se reporta como métrica adicional, igual que en la solución base; no se suma al objetivo de selección.

**Restricciones por ronda y globales.** Para cada t: |Sₜ| ≤ k, Σᵢ∈Sₜ cᵢ ≤ P, Σᵢ∈Sₜ xᵢᵗ ≤ B, xᵢᵗ ∈ ℤ≥0, xᵢᵗ ≤ rᵢᵗ, y Sₜ ⊆ Aₜ. Globalmente, Σₜ:i∈Sₜ xᵢᵗ ≤ Rᵢ para cada nodo i.

### 11.3 Política y algoritmo

La política es miope y causal: solo usa la historia observada hasta la ronda actual y la disponibilidad de esta ronda; no conoce fallas futuras ni reserva presupuesto para ellas. En cada ronda:

1. Generar Aₜ con el generador Bernoulli y la semilla configurada; registrar los nodos caídos y disponibles.
2. Formar Cₜ descartando nodos caídos y nodos sin saldo de ruido.
3. Ejecutar el voraz de selección por ganancia marginal sobre Cₜ, respetando k y P. Cada evaluación usa la utilidad de influencia f.
4. Para los seleccionados, ejecutar el voraz óptimo con montículo del reparto sobre las utilidades cóncavas con tope en el saldo rᵢᵗ.
5. Verificar las restricciones de la ronda y actualizar rᵢᵗ₊₁ = rᵢᵗ − xᵢᵗ. Los nodos caídos no gastan ruido y pueden volver a participar en rondas posteriores.

Si todos fallan o no queda ningún candidato factible, Sₜ = ∅ y xᵗ = 0; se registra una ronda vacía sin consumir presupuesto.

### 11.4 Complejidad

En una ronda, el generador de fallas y el filtrado de candidatos cuestan O(N). Hay a lo sumo k pasos del voraz; cada paso examina a lo sumo N candidatos y una ganancia de influencia cuesta O(N), por lo que la selección cuesta O(N²k). El reparto con montículo entre a lo sumo k participantes cuesta O(k + B log(k + 1)). La verificación y actualización cuestan O(Nk + N), que no domina la selección. Por tanto:

$$
T_{V2}(N,T,k,B) = O\!\left(T(N^2k + B\log(k+1))\right).
$$

La matriz W ocupa O(N²) memoria. La traza almacena O(TN + Tk + TB) registros si se guardan todos los eventos de disponibilidad, selección y reparto unidad por unidad; sin conservar la traza completa, el espacio de trabajo adicional es O(N).

### 11.5 Garantías y límites

Condicionado a la historia y a la disponibilidad de la ronda t, el voraz por ganancia elige como primer nodo el de mayor utilidad individual entre los que caben en el saldo de costos y ruido. Si Oₜ es una solución óptima factible para **ese estado de una ronda**, cada o ∈ Oₜ cabe individualmente, y por submodularidad y monotonía f(Oₜ) ≤ Σₒ∈Oₜ f({o}) ≤ k·maxₒ∈Oₜ f({o}). El voraz conserva ese mejor primer nodo, así que f(Sₜ) ≥ f(Oₜ)/k (caso trivial si f(Oₜ)=0). Al tomar esperanza, la misma desigualdad vale respecto de la suma de los óptimos por estado realizado.

Esta garantía es de **una ronda, con el estado ya observado**. Si en una ronda el presupuesto de costos no restringe, se conserva la cota estándar (1 − 1/e) del voraz bajo cupo. Cuando el presupuesto de costos también puede restringir, no se transfiere esa cota y usamos la cota 1/k demostrada arriba. Tampoco afirmamos una cota frente al óptimo de una política dinámica que planifique conjuntamente todas las rondas; la política miope no optimiza ese problema estocástico global. La falla puede dejar una ronda vacía, pero no invalida la factibilidad ni la garantía condicionada de las rondas con disponibilidad observada.

La condición precisa para conservar la cota (1 − 1/e) es que, en la ronda observada, **todo** grupo de hasta k candidatos cumpla el presupuesto de costos; equivalentemente, la suma de los k costos más altos entre los candidatos (o de todos si hay menos de k) no supera P. Si esta condición no se cumple, la restricción de costos sí puede excluir grupos del proceso y aquí solo afirmamos la cota 1/k. En particular, basta con p=0 para que haya rondas sin fallas, pero p=0 por sí solo no elimina la restricción de costos.

**NP-dureza.** La V2 es NP-difícil porque contiene como caso particular la selección de la Parte 2: fijando p=0 y T=1 se obtiene exactamente una ronda sin fallas, que es la Parte 2. Como esa selección es NP-difícil por las reducciones de las secciones 7.4 y 7.5, V2 también lo es.

### 11.6 Algoritmo exacto de referencia

Para medir la calidad de cada ronda usamos la fuerza bruta de la sección 8.1 sobre los candidatos que quedaron en esa ronda, Cₜ, con el estado ya observado. Como |Cₜ| ≤ N, cada ronda cuesta a lo sumo T_FB(N, k), y el caso completo

$$
T_{V2,\,exacto}(N, T, k) = O\!\left(T \cdot N k \sum_{j=0}^{k} \binom{N}{j}\right)
$$

Este óptimo es el de cada ronda con su estado, no el de una política que planee las T rondas juntas, igual que la garantía de la sección 11.5.

### 11.7 Políticas de gasto del presupuesto total

La guía de la segunda entrega pide comparar dos formas de gastar un presupuesto **total** B a lo largo de las T rondas, con fallas de probabilidad q. Hasta aquí B era el presupuesto de *cada* ronda. Con una política, B es el total y la ronda t recibe

$$
\text{asignado}_t = \text{base}_t + \text{arrastre}_{t-1}, \qquad \text{arrastre}_t = \text{asignado}_t - \text{gastado}_t, \qquad \text{arrastre}_0 = 0.
$$

El reparto de la ronda usa asignadoₜ en lugar de B; la selección y los topes por nodo no cambian.

| Política | baseₜ | Resto de la división entera |
|---|---|---|
| Uniforme | ⌊B/T⌋ | a la última ronda |
| Concentrado al inicio | ⌊B·(T − t + 1) / (T(T + 1)/2)⌋, con pesos T, T − 1, …, 1 | a la ronda 1 |

En las dos, Σₜ baseₜ = B, y cada ejecución lo verifica junto con dos condiciones más: que lo gastado no pase de B y que cada ronda reciba exactamente lo que la anterior no gastó. Una ronda gasta menos de lo asignado cuando faltan candidatos (fallas o saldos agotados) o cuando los topes de los elegidos no dejan gastar más; eso pasa a la ronda siguiente. Lo que sobra en la última ronda se pierde.

**Por qué el uniforme rinde más cuando no hay fallas.** Si todas las rondas eligen el mismo grupo y los topes por nodo no se alcanzan, la utilidad del reparto de la ronda t es la misma función g de lo que se reparte en ella, y g es cóncava: el voraz de la Parte 1 entrega las unidades en orden de ganancia no creciente, así que el valor óptimo crece con rendimientos decrecientes en el presupuesto. Para una función cóncava, la desigualdad de Jensen da

$$
\sum_{t=1}^{T} g(b_t) \;\le\; T\, g\!\left(\frac{1}{T}\sum_{t=1}^{T} b_t\right),
$$

así que, con el mismo total, repartir parejo entre rondas nunca da menos que concentrar. Con fallas la ventaja se reduce: concentrar al inicio gasta más mientras todavía hay nodos disponibles y deja menos presupuesto sin usar. La sección 13.9 lo mide.

**Complejidad.** Sea τ el costo de evaluar una ganancia marginal de la utilidad conjunta; con la influencia sobre el grafo, τ = O(N). Por ronda: generar las fallas y filtrar candidatos cuesta O(N); la selección, a lo sumo k pasos con N candidatos, O(N·k·τ); el reparto con montículo, O(k + bₜ log k), donde bₜ son las unidades que de verdad se entregan; verificar y actualizar los saldos, O(N + k). Cada unidad se entrega una sola vez en toda la ejecución, así que Σₜ bₜ ≤ B y

$$
T(n) = O\big(T(Nk\tau + N) + B\log k\big) \subseteq O\big(T(Nk\tau + N + B\log N)\big).
$$

La segunda forma es la cota que pide la guía. Con τ = O(N) queda O(T(N²k + B log k)), el mismo orden que la V2 sin política: el arrastre cuesta O(1) por ronda. La política entra por un parámetro opcional (`politica=None` reproduce la V2 de las secciones anteriores), y su evidencia agrega `presupuesto_rondas.csv` con lo asignado, gastado y arrastrado en cada ronda.

## 12. Variante V3: efecto de los nodos vecinos

### 12.1 Planteamiento y elección del modelo

En la Parte 1 cada nodo aprovecha solo su propio presupuesto de ruido: la utilidad de un reparto es Σᵢ uᵢ(xᵢ). En la variante V3 los nodos forman un grafo y el presupuesto que recibe un nodo también le sirve un poco a sus vecinos. El enunciado no fija la forma de ese efecto, así que la decidimos aquí. Comparamos tres modelos posibles:

| Modelo | Utilidad del reparto | ¿Separable? | Consecuencia |
|---|---|---|---|
| (a) Efecto sobre la entrada | Σᵢ uᵢ(xᵢ + α·Σⱼ wᵢⱼ xⱼ) | No | El problema cambia de verdad: hay que reanalizar el voraz |
| (b) Efecto sobre la utilidad | Σᵢ [uᵢ(xᵢ) + α·Σⱼ wᵢⱼ uⱼ(xⱼ)] | Sí | Se reordena como Σⱼ (1 + α·Σᵢ wᵢⱼ)·uⱼ(xⱼ): es la Parte 1 con otros coeficientes, y no agrega nada |
| (c) Interferencia (α < 0) | igual que (a), con α negativo | No | La entrada puede quedar negativa, ln(1 + y) deja de estar definido y se pierde la monotonía (sección 16) |

**Elegimos el modelo (a)**, que es el que planteamos en la primera entrega y el único de los tres que es a la vez un problema nuevo y bien definido. Lo fijamos con estos supuestos:

- **Quiénes son vecinos.** Usamos el mismo grafo de influencia de la Parte 2: j es vecino de i si wᵢⱼ > 0, y wᵢⱼ mide la fuerza del efecto. Así no hace falta ningún dato nuevo en el formato de la profesora. Con pesos 0/1 el modelo es el de vecindad simple.
- **Solo entre participantes.** Como en la Parte 1, solo reciben ruido y solo cuentan en la utilidad los nodos de S. Un nodo que no participa en la ronda no entrena, así que no aporta utilidad aunque tenga vecinos con presupuesto.
- **El efecto no gasta presupuesto.** La restricción xᵢ ≤ rᵢ y el saldo acumulado de cada nodo se aplican a lo que el nodo recibe directamente, xᵢ, no a lo que le llega de sus vecinos.
- **Rango de α.** La teoría vale para todo α ≥ 0. Los experimentos usan α ∈ [0, 1], que corresponde a "mueve un poco la utilidad de sus vecinos": el efecto de un vecino nunca pesa más que el presupuesto propio.
- **La selección no cambia.** La Parte 2 (qué nodos participan) sigue usando la utilidad de influencia f. La V3 solo cambia el reparto de la Parte 1 dentro de cada ronda.

Si la profesora define otro efecto, hay que rehacer las secciones 12.3 a 12.7 con ese modelo; lo demás se mantiene.

### 12.2 Formalización

Trabajamos dentro de una ronda, con el grupo S ya elegido. Renombramos sus nodos como 1, …, k′ con k′ = |S| ≤ k.

**Tamaño de la entrada.** k′, el número de participantes; d, el grado máximo de un participante contando solo a sus vecinos dentro de S (d ≤ k′ − 1); y B, el presupuesto de ruido de la ronda. Como en la Parte 1, B es un valor numérico de la entrada y los tiempos dependerán de su valor: son pseudo-polinomiales.

**Entrada.** Los coeficientes aᵢ > 0, los pesos wᵢⱼ ∈ [0, 1] entre participantes (wᵢⱼ = wⱼᵢ), el parámetro α ≥ 0, los saldos rᵢ ∈ ℤ≥0 y el presupuesto B ∈ ℤ≥0.

**Entrada efectiva de cada nodo.** Para un reparto x = (x₁, …, x_k′),

$$
y_i(x) = x_i + \alpha \sum_{j \ne i} w_{ij}\, x_j \qquad\text{es decir}\qquad y = Mx, \quad M_{ii} = 1,\; M_{ij} = \alpha\, w_{ij} \;(i \ne j)
$$

Todas las entradas de M son no negativas.

**Salida.** Un reparto entero x.

**Objetivo y restricciones.**

$$
\max_{x \in \mathbb{Z}^{k'}} \; U_\alpha(x) = \sum_{i=1}^{k'} a_i \ln\bigl(1 + y_i(x)\bigr)
\qquad \text{s.a.} \qquad \sum_{i} x_i \le B, \qquad 0 \le x_i \le r_i
$$

Con α = 0 se tiene y = x, y el programa es exactamente el de la sección 4.4. La V3 es una generalización de la Parte 1.

**Problema de T rondas.** Igual que en la solución base: en cada ronda se elige S con el voraz de influencia, se resuelve el programa anterior con los saldos rᵢ de esa ronda y se descuenta xᵢ del saldo de cada nodo. La utilidad de reparto que se reporta es Σₜ U_α(xᵗ).

### 12.3 ¿Sigue siendo separable y cóncava?

**Lema V3.1 (concavidad sin separabilidad).** Sobre los reales, U_α es cóncava en x para todo α ≥ 0. Si α > 0 y algún wᵢⱼ > 0 entre participantes, U_α no es separable.

**Demostración.** Cada término aᵢ ln(1 + yᵢ) es una función cóncava compuesta con la función lineal x ↦ (Mx)ᵢ, y esa composición es cóncava; la suma de cóncavas es cóncava. Para la separabilidad basta mirar la derivada cruzada:

$$
\frac{\partial^2 U_\alpha}{\partial x_j\, \partial x_l} = -\sum_i \frac{a_i\, M_{ij}\, M_{il}}{(1 + y_i)^2}
$$

Si wⱼₗ > 0, el término i = j vale −aⱼ·αwⱼₗ/(1 + yⱼ)² < 0, y ningún término es positivo, así que la derivada cruzada no es cero. Una función separable tiene todas sus derivadas cruzadas iguales a cero. ∎

La concavidad se conserva, pero la separabilidad no, y la demostración de la Parte 1 depende de las dos. En el Teorema 1 (argumento de intercambio), los pasos 1 y 3 usan que la ganancia de la siguiente unidad de j, gⱼ(xⱼ + 1), depende solo de xⱼ. En la V3 la ganancia de j depende de todo x: cuando un vecino recibe una unidad, la ganancia de j cambia aunque xⱼ no cambie. Por la misma razón falla el Lema 3, porque los demás pares del montículo dejan de estar al día después de cada unidad. El voraz de la Parte 1 puede dejar de ser óptimo, y la sección 12.4 muestra que efectivamente deja de serlo.

Lo que sí se conserva es una propiedad que hace el papel de la submodularidad del Lema 4, ahora sobre vectores enteros. Escribimos eⱼ para el vector con un 1 en la posición j y

$$
\Delta_j(x) = U_\alpha(x + e_j) - U_\alpha(x) = \sum_i a_i \Bigl[\ln\bigl(1 + y_i + M_{ij}\bigr) - \ln\bigl(1 + y_i\bigr)\Bigr]
$$

para la ganancia de darle una unidad más a j. Solo los términos de j y de sus vecinos son distintos de cero, así que Δⱼ se calcula en O(1 + d).

**Lema V3.2 (monotonía y rendimientos decrecientes).** Para α ≥ 0:

1. U_α(0) = 0 y Δⱼ(x) > 0 para todo x y todo j: la utilidad crece con cada unidad.
2. Si x ≤ x′ componente a componente, entonces Δⱼ(x′) ≤ Δⱼ(x) para todo j.

**Demostración.** (1) Con x = 0 todas las entradas yᵢ valen 0 y ln 1 = 0. Como Mⱼⱼ = 1 > 0, el término i = j de Δⱼ es positivo, y los demás son ≥ 0 porque Mᵢⱼ ≥ 0 y ln crece. (2) Como M ≥ 0, x ≤ x′ implica y ≤ y′. Para m ≥ 0 la diferencia ln(1 + y + m) − ln(1 + y) = ln(1 + m/(1 + y)) baja cuando y sube. Cada término de Δⱼ(x′) es entonces menor o igual que el correspondiente de Δⱼ(x). ∎

Una función con estas dos propiedades se llama **monótona y DR-submodular** sobre la red de enteros (*diminishing returns*; Soma y Yoshida, 2018). Es la misma idea que la submodularidad de la Parte 2: una unidad vale menos cuanto más presupuesto hay ya repartido. La sección 12.7 usa esta propiedad para dar una garantía al voraz.

### 12.4 Contraejemplo: el voraz por unidades deja de ser óptimo

Tres participantes en un triángulo, con α = 1/2 y B = 2, y saldos que no restringen (rᵢ = 2):

| | Nodo 1 | Nodo 2 | Nodo 3 |
|---|---|---|---|
| aᵢ | 1 | 2 | 2 |
| Pesos | w₁₂ = 1 | w₁₃ = 1 | w₂₃ = 1/2 |

El nodo 1 vale poco por sí mismo, pero está conectado con fuerza a los otros dos. Los nodos 2 y 3 valen más, y entre ellos el efecto es débil. Con y = Mx y U = Σ aᵢ ln(1 + yᵢ):

| Reparto x | Entradas efectivas y | U_α(x) |
|---|---|---|
| (1, 0, 0) | (1; 0,5; 0,5) | ln 2 + 4 ln 1,5 = **2,3150** |
| (0, 1, 0) | (0,5; 1; 0,25) | ln 1,5 + 2 ln 2 + 2 ln 1,25 = 2,2380 |
| (2, 0, 0) | (2; 1; 1) | ln 3 + 4 ln 2 = **3,8712** |
| (1, 1, 0) | (1,5; 1,5; 0,75) | ln 2,5 + 2 ln 2,5 + 2 ln 1,75 = 3,8681 |
| (0, 1, 1) | (1; 1,25; 1,25) | ln 2 + 4 ln 2,25 = **3,9369** |

La primera unidad del voraz (aunque use las ganancias reales Δⱼ, con el efecto de vecinos) va al nodo 1, porque de ahí sale la mejor ganancia individual: 2,3150 contra 2,2380. Con la segunda unidad compara (2, 0, 0), que da 3,8712, contra (1, 1, 0) y (1, 0, 1), que dan 3,8681, y elige (2, 0, 0). Pero el óptimo es (0, 1, 1), con 3,9369: los nodos 2 y 3 juntos ya cubren al nodo 1 a través de sus aristas. El voraz obtiene el 98,3 % del óptimo y **no es óptimo**.

Dos observaciones salen de este mismo ejemplo:

- **El fallo viene de comprometerse temprano.** La unidad dada al nodo 1 era la mejor cuando el reparto estaba vacío, y el voraz nunca la devuelve. En la Parte 1 eso no importaba, porque la ganancia de los demás nodos no dependía de esa decisión.
- **La búsqueda local por transferencias tampoco lo arregla.** Desde (2, 0, 0), mover una unidad del nodo 1 a otro lleva a (1, 1, 0) o (1, 0, 1), que valen 3,8681, menos que 3,8712. El reparto del voraz es un óptimo local para transferencias de una unidad y no es el global. En la Parte 1 (funciones separables y cóncavas), entre los repartos con el mismo total de unidades, un reparto que ninguna transferencia de una unidad mejora es óptimo: es el argumento de intercambio del Teorema 1. La V3 pierde esa propiedad.

### 12.5 Alternativas consideradas

| Alternativa | Idea | Tiempo por ronda | Garantía | Uso |
|---|---|---|---|---|
| Voraz de la Parte 1 "ciego" | Repartir ignorando a los vecinos (como si α = 0) y evaluar con U_α | O(k′ + B log k′) | Ninguna para α > 0 | Línea base para medir cuánto se pierde |
| **Voraz V3 perezoso** | Unidad por unidad, con la ganancia real Δⱼ, y montículo con reevaluación perezosa | O(k′d + B·k′·(d + log k′)) en el peor caso; O(k′ + B log k′) con α = 0 | **(1 − 1/e)** (Teorema V3.1) | **Algoritmo principal** |
| Voraz V3 ingenuo | Igual, pero recalcula las k′ ganancias en cada unidad | O(B·k′·(1 + d)) | (1 − 1/e) | Mismo resultado; es más simple pero no aprovecha que con pocos vecinos casi nada cambia |
| Voraz + búsqueda local | Después del voraz, transferir unidades de un nodo a otro mientras mejore | O(k′²(1 + d)) por pasada si cada transferencia se evalúa de forma incremental (solo cambian y en los vecinos de los dos nodos); número de pasadas no acotado a priori | La del voraz, nada más | Mejora opcional (sección 13.8) |
| Programación dinámica de la Parte 1 | mejor_i[b] = máx_t mejor_{i−1}[b − t] + uᵢ(t) | — | — | **No aplica**: la recurrencia necesita que uᵢ dependa solo de t |
| Enumeración exacta | Probar todos los repartos con Σ xᵢ = mín(B, Σ rᵢ) | O(C(B + k′ − 1, k′ − 1)·k′·(1 + d)) | Exacto | Óptimo de referencia en instancias pequeñas (sección 12.9) |
| Relajación continua | Resolver con x real, que es un programa cóncavo (Lema V3.1), por ejemplo con Frank-Wolfe (Jaggi, 2013) | Iterativo; cada iteración cuesta O(k′(1 + d)) por el gradiente más O(k′ log k′) por el paso lineal, que ordena los gradientes | Da una cota superior del óptimo, por la brecha dual (ver abajo) | Medir la brecha en instancias grandes, donde enumerar es imposible |

Sobre la relajación continua: la cota superior no es el valor U_α(x) del punto que va encontrando Frank-Wolfe, que siempre queda por debajo del óptimo continuo. Sale de su **brecha dual**, brecha(x) = máx_s ∇U_α(x)·(s − x) sobre los repartos reales factibles s. Por concavidad (Lema V3.1), U_α(x) + brecha(x) ≥ óptimo continuo ≥ óptimo entero, porque todo reparto entero también es un reparto real factible (Jaggi, 2013). Así, el cociente entre lo que logra el voraz y esa cota es una cota inferior de la calidad real.

Sobre la programación dinámica: si el grafo entre participantes fuera un camino, sí se podría hacer una recurrencia que guarde también las unidades de los dos nodos anteriores, en O(k′·B⁴). Pero el grafo del caso de la profesora es completo (las 105 aristas de 15 nodos), así que no sirve en nuestro caso.

**Decisión.** Usamos el **voraz V3 perezoso** como algoritmo principal: es el único que reúne garantía demostrada, un tiempo del mismo orden que el resto de la ronda y la solución base como caso particular. Con α = 0 hace exactamente lo mismo que el voraz de la Parte 1, en el mismo tiempo. La enumeración exacta queda como verificador en las pruebas, igual que la programación dinámica en la Parte 1 (sección 15). La búsqueda local queda como mejora opcional, porque no agrega garantía y el ejemplo de la sección 12.4 muestra que puede quedarse en un óptimo local.

### 12.6 Algoritmo: voraz con reevaluación perezosa

```text
GANANCIA(j)                                          ▷ Δⱼ(x) con el y actual, O(1 + d)
1   g ← aⱼ · [ln(1 + yⱼ + 1) − ln(1 + yⱼ)]
2   para cada vecino i de j en S:
3       g ← g + aᵢ · [ln(1 + yᵢ + α·wᵢⱼ) − ln(1 + yᵢ)]
4   devolver g

VORAZ-VECINOS(S, a, W, α, r, B)
1   x[i] ← 0 ;  y[i] ← 0   para todo i ∈ S
2   H ← montículo de máximos con (GANANCIA(i), i) para los i ∈ S con rᵢ > 0   ▷ heapify
3   para unidad = 1, …, B:
4       elegido ← nada
5       mientras H no esté vacío:
6           (g, j) ← extraer el máximo de H
7           g′ ← GANANCIA(j)                         ▷ valor actual; g era una cota superior
8           si H está vacío o g′ ≥ (valor del máximo de H):
9               elegido ← j ;  salir del mientras
10          insertar (g′, j) en H
11      si elegido = nada:  terminar                 ▷ todos llegaron a su saldo
12      x[j] ← x[j] + 1 ;  y[j] ← y[j] + 1
13      para cada vecino i de j en S:  y[i] ← y[i] + α·wᵢⱼ
14      si x[j] < rⱼ:  insertar (GANANCIA(j), j) en H
15  devolver x, Σᵢ aᵢ ln(1 + yᵢ)
```

**Por qué es correcta la reevaluación perezosa (Minoux, 1978).** El valor g guardado para un nodo se calculó con un reparto anterior, que es menor o igual que el actual componente a componente. Por el Lema V3.2, ese valor es una cota superior de la ganancia actual del nodo. En la línea 8, g′ es la ganancia actual de j y todos los valores que quedan en H son cotas superiores de las ganancias actuales de sus nodos. Si g′ es mayor o igual que la mayor de esas cotas, j tiene la mayor ganancia actual, así que el algoritmo hace lo mismo que el voraz ingenuo, que recalcula todas. Los empates se rompen por el orden del montículo.

**Factibilidad.** Cada unidad se entrega a un nodo con xⱼ < rⱼ (línea 14: un nodo que llega a su saldo sale de H), y se entregan a lo sumo B unidades (línea 3). Todo xᵢ es entero y no negativo.

**Relación con la Parte 1.** Con α = 0 la línea 13 no hace nada, y la ganancia de un nodo solo cambia cuando ese mismo nodo recibe una unidad. Los valores de H están siempre al día, la condición de la línea 8 se cumple al primer intento y el algoritmo coincide paso a paso con el voraz con montículo de la sección 4.7.

### 12.7 Garantía de aproximación

**Teorema V3.1.** Para α ≥ 0, el reparto x^G de VORAZ-VECINOS cumple

$$
U_\alpha(x^G) \;\ge\; \Bigl(1 - \bigl(1 - \tfrac{1}{B}\bigr)^{B}\Bigr)\, U_\alpha(x^*) \;\ge\; \Bigl(1 - \tfrac{1}{e}\Bigr)\, U_\alpha(x^*) \approx 0{,}632\; U_\alpha(x^*)
$$

donde x* es un reparto óptimo. Es la versión para la red de enteros del Teorema 3 (Soma y Yoshida, 2018).

**Demostración.** Si Σᵢ rᵢ ≤ B, el voraz llena todos los saldos (por el Lema V3.2 toda unidad tiene ganancia positiva), así que x^G = r ≥ x* y, por monotonía, x^G es óptimo. Supongamos entonces Σᵢ rᵢ > B, de modo que el voraz entrega las B unidades. Sea xᵗ el reparto después de t unidades y OPT = U_α(x*).

1. Sea z = máx(xᵗ, x*) componente a componente. Por monotonía, OPT ≤ U_α(z).
2. Para pasar de xᵗ a z se agregan, una por una, las unidades de (x* − xᵗ)⁺, que son a lo sumo Σᵢ xᵢ* ≤ B. Cada unidad va a un nodo j con xⱼᵗ < xⱼ* ≤ rⱼ, que todavía está disponible para el voraz. Los repartos intermedios son ≥ xᵗ, así que por el Lema V3.2 cada unidad aporta a lo sumo Δⱼ(xᵗ), y esto es a lo sumo la ganancia que eligió el voraz en el paso t + 1. Entonces

$$
\mathrm{OPT} - U_\alpha(x^t) \;\le\; U_\alpha(z) - U_\alpha(x^t) \;\le\; B \cdot \bigl[U_\alpha(x^{t+1}) - U_\alpha(x^t)\bigr]
$$

3. Despejando, OPT − U_α(xᵗ⁺¹) ≤ (1 − 1/B)·(OPT − U_α(xᵗ)). Aplicándolo B veces desde U_α(x⁰) = 0:

$$
\mathrm{OPT} - U_\alpha(x^B) \le \bigl(1 - \tfrac{1}{B}\bigr)^B \mathrm{OPT} \le e^{-1}\, \mathrm{OPT}
$$

usando 1 − z ≤ e^(−z). ∎

La estructura es la misma del Teorema 3: allí el voraz elige k nodos y cada nodo del óptimo aporta a lo sumo la ganancia elegida; aquí elige B unidades y cada unidad del óptimo aporta a lo sumo la ganancia elegida. Con α = 0 la garantía es más fuerte: el voraz es óptimo (Teorema 1).

### 12.8 Función de eficiencia

Sean k′ = |S| y d el grado máximo dentro de S. Leer, comparar y evaluar un logaritmo cuestan O(1).

| Líneas | Operación | Veces | Costo |
|---|---|---|---|
| 1 | Iniciar x e y | 1 | O(k′) |
| 2 | k′ llamadas a GANANCIA y heapify | 1 | O(k′(1 + d)) + O(k′) |
| 6-10 | Extraer, recalcular la ganancia y reinsertar | Rₜ veces en la unidad t | O(1 + d + log k′) cada vez |
| 12-13 | Actualizar x e y | B | O(1 + d) cada vez |
| 14 | Recalcular la ganancia de j e insertarla | B | O(1 + d + log k′) cada vez |

Rₜ es el número de veces que se ejecutan las líneas 6-7 en la unidad t. Un nodo que se reevalúa y se reinserta (línea 10) queda con su valor al día; si vuelve a salir en la misma unidad, la línea 7 lo evalúa otra vez y la línea 8 lo acepta, porque su valor es exacto y los demás son cotas superiores. Entonces cada nodo se reinserta a lo sumo una vez por unidad, H tiene a lo sumo k′ elementos y puede haber una extracción más, la del nodo que se acepta: 1 ≤ Rₜ ≤ k′ + 1. El +1 no cambia el orden. Sumando:

$$
T_{V3}(k', d, B) = O\bigl(k'(1 + d)\bigr) + \sum_{t=1}^{B} O\bigl(R_t\,(1 + d + \log k')\bigr) \;\le\; O\bigl(k' d + B\, (k' + 1) (1 + d + \log k')\bigr) = O\bigl(k' d + B\, k' (d + \log k')\bigr)
$$

- **Peor caso** (grafo completo entre participantes, d = k′ − 1): O(B·k′²). En el caso de la profesora (k′ = 5, B = 30) son del orden de 750 operaciones por ronda, el mismo orden que la selección, O(N²k) = 1 125.
- **Sin vecinos** (α = 0 o grafo sin aristas): d = 0 y Rₜ = 1, así que T = O(k′ + B log k′), igual que la Parte 1 (sección 4.9).
- **Espacio adicional:** O(k′) para x, y y el montículo. La matriz W ya está en la entrada.
- **Pseudo-polinomial**, igual que la Parte 1: el tiempo crece con el valor de B, no con su número de bits.

Para el problema de T rondas, sumando la selección de la solución base:

$$
T_{\text{total}} = O\Bigl(T \cdot \bigl(N^2 k + k d + B\,k\,(d + \log k)\bigr)\Bigr)
$$

### 12.9 Algoritmo exacto de referencia

Por el Lema V3.2, toda unidad tiene ganancia positiva, así que algún óptimo usa exactamente m = mín(B, Σᵢ rᵢ) unidades: si un reparto usa menos, siempre hay un nodo por debajo de su saldo al que se le puede dar una unidad más y la utilidad sube. Basta entonces con enumerar los repartos enteros con Σᵢ xᵢ = m y 0 ≤ xᵢ ≤ rᵢ, que son a lo sumo

$$
\binom{m + k' - 1}{k' - 1}
$$

(las formas de repartir m unidades iguales entre k′ nodos). Cada uno se evalúa en O(k′(1 + d)):

$$
T_{\text{exacto}}(k', d, B) = O\!\left(\binom{B + k' - 1}{k' - 1} \cdot k' (1 + d)\right)
$$

**Cuánto crece.** Sea R(m, k′) = C(m + k′ − 1, k′ − 1) = C(m + k′ − 1, m) la cota anterior. Depende de cuál de los dos parámetros crece:

- **k′ fijo, B crece.** R = Θ(m^(k′ − 1)): crece como un polinomio de grado k′ − 1 en el *valor* de B. Como el valor de B es exponencial en su número de bits, el algoritmo es pseudo-polinomial, igual que el voraz de la Parte 1, pero con un exponente que sube con k′.
- **B fijo, k′ crece.** R = C(m + k′ − 1, m) ≤ (m + k′)^m: es un polinomio de grado m ≤ B en k′, así que con B fijo la enumeración **no** es exponencial en k′. Por ejemplo, con B = 2 son 15, 55, 210, 820 y 3 240 repartos para k′ = 5, 10, 20, 40 y 80.
- **Los dos crecen juntos.** Con B = k′ (y saldos que no restringen):

$$
\binom{2k' - 1}{k' - 1} = \prod_{i=1}^{k'-1} \frac{k' + i}{i} \;\ge\; 2^{\,k' - 1}
$$

  porque cada factor (k′ + i)/i vale al menos 2 cuando i ≤ k′ − 1. Ahí el número de repartos es exponencial en k′.

En resumen, la enumeración es práctica solo cuando k′ o B son pequeños. En el caso de la profesora (k′ = 5, B = 30) son C(34, 4) = 46 376 repartos, y la implementación, que actualiza y al bajar en la recursión, tarda entre 0,2 y 0,6 s por ronda según α y la carga de la máquina. Sirve como juez en las pruebas y en el caso de la profesora, pero no como algoritmo de producción.

No sabemos si el reparto de la V3 es NP-difícil, y no lo afirmamos. Para lo que pide la variante no hace falta: el voraz tiene garantía demostrada y la enumeración da el óptimo donde hay que compararlo.

### 12.10 Heurística para el subcaso de competencia

El caso V3 de la profesora trae un segundo modelo, de competencia, en el que el ruido de los vecinos le quita entrada a un nodo: yᵢ = máx(0, xᵢ − γ·Σⱼ∈N(i) xⱼ) y U(x) = Σᵢ uᵢ(yᵢ) (se formaliza en la sección 14.7). La guía de la segunda entrega da un caso de control: dos nodos vecinos A y B, γ = 1, B = 2, u_A = (0, 6, 7) y u_B = (0, 5, 9). El voraz da la primera unidad a A, porque 6 > 5. La segunda puede ir a A, con ganancia 7 − 6 = 1, o a B, que anula a los dos (y_A = y_B = 0) y tiene ganancia −6. El voraz se la da a A y termina en **(2, 0) con U = 7**; el óptimo es **(0, 2) con U = 9**. Mover una sola unidad no basta: desde (2, 0) se pasa a (1, 1), que vale 0.

En competencia U no es cóncava en cada coordenada ni submodular: una ganancia puede subir (la segunda unidad de B vale 4, la primera 5 frente a los 6 de A), el voraz mira una unidad a la vez y no ve que dos unidades juntas en B valen más, y entre (2, 0) y (0, 2) todo camino pasa por un reparto peor. Por eso no sirven ni el argumento de intercambio de la Parte 1 ni la cota de la sección 12.7.

**Heurística.** Devuelve la mejor de N + 1 soluciones: el reparto del voraz por unidades y, para cada nodo i, el reparto "todo a i", con mín(B, rᵢ) unidades a i y nada a los demás. Es la misma idea del algoritmo A de la V1 (sección 10.5): el voraz falla cuando conviene concentrar, y concentrar es lo que prueba la segunda opción. Por construcción nunca da menos que el voraz. En el control da máx(7, 9) = 9, el óptimo; en el subcaso de competencia de la profesora da 18, también el óptimo, contra 16 del voraz.

**Función de eficiencia.** Con N nodos, B unidades, |E| aristas y d el grado máximo:

| Paso | Costo |
|---|---|
| Voraz por unidades: en cada unidad, N ganancias de costo O(1 + d) | O(B·N·(1 + d)) |
| N repartos concentrados, cada uno evaluado desde cero | O(N·(N + │E│)) |
| Traza del concentrado, si gana: B evaluaciones | O(B·(N + │E│)) |
| **Total** | **O(B·N·(1 + d) + N·(N + │E│))** |

Con B ≥ N el término nuevo es del mismo orden que el voraz, salvo constantes.

**Sin garantía de aproximación.** La heurística puede quedar arbitrariamente lejos del óptimo. En una estrella con un centro de utilidad (0, 3) y k hojas de utilidad (0, 2), con B = k y a lo sumo una unidad por nodo, el voraz le da la unidad al centro y se detiene (cualquier hoja anularía al centro), el mejor concentrado vale 3 y el óptimo le da una unidad a cada hoja, que no son vecinas entre sí, y vale 2k. La razón 3/(2k) tiende a 0. La sección 13.10 mide su calidad en la práctica.

## 13. Validación experimental

### 13.1 Metodología

La teoría predice cuánto debe crecer el tiempo de cada algoritmo. Aquí lo medimos para valores crecientes del tamaño de la entrada y comparamos el crecimiento medido contra la función T(n) deducida. Cada tiempo es la mediana de varias ejecuciones, para filtrar el ruido del sistema operativo. Además del tiempo contamos operaciones (comparaciones del montículo y evaluaciones de la ganancia), porque ese conteo no depende de la máquina y valida la deducción de forma limpia.

Cada barrido tiene al menos 5 tamaños y cubre un rango amplio de la variable, para que el crecimiento asintótico se distinga de las constantes:

| Barrido | Tamaños | Rango | Qué se compara |
|---|---|---|---|
| Parte 1, variando N (B = 200 000) | 6 | N de 1 000 a 1 024 000 (×1 024) | tiempo contra c₁·N + c₂·B·log₂ N |
| Parte 1, variando B (N = 10 000) | 6 | B de 50 000 a 1 600 000 (×32) | tiempo contra c₁·N + c₂·B·log₂ N |
| Parte 1, conteo (B = 20N) | 7 | N de 64 a 262 144 (×4 096) | comparaciones contra 2N y 2·B·log₂ N |
| Parte 2, variando N (k = 10) | 7 | N de 50 a 800 (×16) | tiempo contra c·N²·k y evaluaciones exactas |
| Parte 2, variando k (N = 400) | 5 | k de 5 a 80 (×16) | tiempo contra c·N²·k y evaluaciones exactas |
| Parte 2, fuerza bruta (k = N/2) | 8 | N de 8 a 22 | tiempo contra C(N, k)·(c₀ + c₁·k·d) |
| V1, algoritmo A (k = 10) | 6 | N de 50 a 600 (×12) | tiempo contra c·N²·k |
| V1, algoritmo B (k = 5) | 6 | N de 10 a 30 (×3) | tiempo contra c·C(N, 3)·N²·k |
| V2, variando N (T = 4) | 6 | N de 20 a 80 (×4) | tiempo contra T·(N²k + B log₂(k + 1)) |
| V2, variando T (N = 60) | 6 | T de 1 a 16 (×16) | tiempo contra T·(N²k + B log₂(k + 1)) |
| V3, variando k′ (d = 8) | 6 | k′ de 100 a 3 200 (×32) | tiempo contra c₁·G + c₂·E·log₂ k′ y evaluaciones contadas |
| V3, variando d (k′ = 800) | 6 | d de 2 a 64 (×32) | igual |

Además, cada algoritmo aproximado se compara contra su algoritmo exacto en instancias pequeñas, para comprobar su cota. Las mediciones de las Partes 1 y 2 se hicieron en un portátil con procesador Intel Core i5-12450H (caché L2 de 1,25 MB por núcleo y L3 de 12 MB compartida), con CPython 3.14. Las de las variantes se hicieron en otros computadores del equipo, así que sus tiempos absolutos no se comparan con los de las Partes 1 y 2. Los tiempos absolutos cambian de una máquina a otra; lo que se valida es la forma del crecimiento.

### 13.2 Parte 1: voraz con montículo

Se hicieron dos barridos de 6 tamaños cada uno: N de 1 000 a 1 024 000 con B = 200 000 fijo, y B de 50 000 a 1 600 000 con N = 10 000 fijo. Como T(N, B) = c₁·N + c₂·B·log₂ N tiene dos constantes, las estimamos por mínimos cuadrados con todas las mediciones: c₁ ≈ 1,38·10⁻⁶ s por nodo y c₂ ≈ 8,71·10⁻⁸ s por paso del montículo, con R² = 0,962.

![Figura 8](../resultados/parte1/variaB.png)

*Figura 8. Parte 1, tiempo al variar B con N = 10 000: medido contra c₁·N + c₂·B·log₂ N (izquierda) y cociente medido/predicho (derecha).*

Al variar B el crecimiento es lineal: el cociente t/(N + B·log₂ N) queda entre 8,0·10⁻⁸ y 9,0·10⁻⁸ en los seis puntos, y el cociente medido/predicho se mantiene cerca de 1 (Figura 8). Al variar N (Figura 9) el tiempo crece, pero más rápido de lo que predice N + B log N: el cociente t/(N + B·log₂ N) pasa de 7,4·10⁻⁸ en N = 1 000 a 3,3·10⁻⁷ en N = 1 024 000, 4,5 veces más.

![Figura 9](../resultados/parte1/variaN.png)

*Figura 9. Parte 1, tiempo al variar N con B = 200 000.*

Esa desviación puede tener dos causas: que el algoritmo haga más operaciones de las que dice la deducción, o que cada operación cueste más. Para separarlas contamos, en cada punto del barrido, las comparaciones que hace el montículo, en una ejecución aparte de la que se cronometra. El número de comparaciones dividido por N + B·log₂ N queda entre 1,06 y 1,16 en los seis tamaños: el algoritmo hace las operaciones que predice la deducción. Lo que cambia es el tiempo de cada comparación, que pasa de 64 ns a 287 ns (Figura 10).

![Figura 10](../resultados/parte1/cache.png)

*Figura 10. Parte 1, tiempo medido dividido por las comparaciones contadas, contra la memoria que ocupa la instancia. Las líneas punteadas marcan el tamaño de las cachés L2 y L3 del procesador.*

La explicación es la jerarquía de memoria. Durante el voraz cada nodo ocupa unos 220 bytes (su utilidad, su par en el montículo y su casilla de x, medidos con tracemalloc). Con N = 1 000 y N = 4 000 la instancia ocupa menos de 1 MB, cabe en la caché L2 y la comparación cuesta unos 65 ns. Con N = 16 000 ocupa 3,4 MB y ya solo cabe en la L3: 92 ns. Desde N = 64 000 ocupa más de 12 MB, no cabe en ninguna caché y cada acceso tiene que ir a la memoria principal: de 168 a 287 ns. Los saltos del costo coinciden con los tamaños de las cachés. El modelo de costo con el que se deduce T(n) supone que todo acceso a memoria cuesta lo mismo, así que la notación O no captura este efecto. Al variar B, en cambio, N = 10 000 queda fijo (2,1 MB) y el costo por comparación no cambia, entre 73 y 84 ns. Por eso ese barrido sigue la teoría y el de N no.

Por eso el conteo de comparaciones es la validación más limpia (Figura 11). Con B = 20N y N de 64 a 262 144, el heapify hace entre 1,53·N y 1,65·N comparaciones, por debajo de la cota 2N de la sección 4.9, y los B reemplazos de la raíz hacen entre 1,06 y 1,19 veces B·log₂ N, por debajo de la cota 2·B·log₂ N. Los dos cocientes se estabilizan al crecer N, que es lo que se espera si la deducción es correcta.

![Figura 11](../resultados/parte1/conteo.png)

*Figura 11. Parte 1, comparaciones del montículo divididas por N (heapify) y por B·log₂ N (reemplazos), contra la cota teórica 2.*

### 13.3 Parte 2: voraz de influencia

Se hicieron dos barridos sobre grafos completos generados con semilla fija, como el del caso de prueba: N de 50 a 800 con k = 10 (7 tamaños), y k de 5 a 80 con N = 400 (5 tamaños). En los 12 puntos el número de evaluaciones de la ganancia fue **exactamente** kN − k(k − 1)/2, el valor deducido en la sección 8.2.

![Figura 12](../resultados/influencia/variaN.png)

*Figura 12. Parte 2, tiempo del voraz de influencia al variar N con k = 10, contra c·N²·k.*

Si T(N, k) = c·N²·k, el cociente t/(N²·k) debe ser constante. Al variar k quedó entre 6,00·10⁻⁸ y 7,18·10⁻⁸ s: el crecimiento es lineal en k (Figura 13). Al variar N quedó entre 5,50·10⁻⁸ y 5,66·10⁻⁸ s hasta N = 300, y luego subió hasta 7,48·10⁻⁸ s en N = 800: el tiempo crece como N² (Figura 12), con el mismo efecto de memoria de la Parte 1. La matriz W tiene N² entradas, unos 21 bytes por entrada medidos con tracemalloc: con N = 300 ocupa 1,9 MB y con N = 800 ocupa 12,4 MB, el tamaño de la caché L3.

![Figura 13](../resultados/influencia/variak.png)

*Figura 13. Parte 2, tiempo del voraz de influencia al variar k con N = 400.*

### 13.4 Parte 2: fuerza bruta contra su T(n)

Este barrido usa la utilidad de cobertura de la reducción de la sección 7.4, con conjuntos de tamaño d, en la que evaluar f cuesta O(k·d) en lugar de O(N·k); la enumeración de grupos es la misma de la sección 8.1. Con k = N/2 y N de 8 a 22 (8 tamaños), la fuerza bruta pasa de 0,1 ms a 2,7 s y en escala logarítmica es una recta: crece de forma exponencial, mientras que el voraz se mantiene por debajo de 0,2 ms (Figura 14).

Si se divide el tiempo por C(N, k)·k·d, el cociente no queda constante: baja de 7,4·10⁻⁸ en N = 8 a 5,8·10⁻⁸ en N = 22. No contradice la deducción. El O(·) esconde dos constantes, como en la tabla de la sección 8.1: cada grupo cuesta un tiempo fijo c₀ (generar la tupla, llamar a f) más c₁ por cada uno de los k·d elementos que se unen, es decir, t = C(N, k)·(c₀ + c₁·k·d), que sigue siendo O(C(N, k)·k·d). En este barrido k·d solo va de 24 a 66, así que el término fijo pesa. Ajustando por mínimos cuadrados se obtiene c₀ ≈ 0,75 µs por grupo y c₁ ≈ 48 ns por elemento, con R² = 0,977, y el cociente medido/predicho queda entre 0,94 y 1,10 en los 8 tamaños. En los tamaños pequeños se toma la mediana de 21 ejecuciones, para que los tiempos de menos de un milisegundo no metan ruido.

![Figura 14](../resultados/parte2/voraz_vs_fb_teoria.png)

*Figura 14. Fuerza bruta con k = N/2: tiempo medido contra C(N, k)·(c₀ + c₁·k·d) y comparación con el voraz.*

### 13.5 La cota (1 − 1/e) en nuestros datos

El enunciado pide verificar en datos propios que la utilidad del voraz respeta la cota. Generamos 300 instancias con la utilidad de influencia (entre 8 y 12 nodos, k entre 2 y 4, densidad del grafo entre 0,3 y 0,9) y comparamos el voraz contra el óptimo por fuerza bruta en dos escenarios:

| Escenario | Razón mínima | Razón media | Voraz = óptimo | Por debajo de 1 − 1/e |
|---|---|---|---|---|
| Solo cupo k (el Teorema 3 aplica) | 0,878 | 0,990 | 162 de 300 | 0 |
| Cupo k y costos ≤ P (sin garantía) | 0,404 | 0,938 | 141 de 300 | 5 |

![Figura 15](../resultados/influencia/cota.png)

*Figura 15. Razón entre la utilidad del voraz y la óptima en 300 instancias propias; en rojo, las que quedan por debajo de 1 − 1/e.*

Sin costos ninguna instancia baja de 0,632, como garantiza el Teorema 3, y en la mayoría el voraz queda muy por encima. Con costos aparecen cinco instancias por debajo de la cota, la peor con 0,404 (Figura 15). Es la confirmación experimental de la sección 8.4: el voraz simple pierde su garantía cuando hay un límite de costos, y ese escenario necesita los algoritmos de cobertura con presupuesto de la variante V1 (secciones 10 y 13.6).

### 13.6 Variante V1: algoritmos A y B

**Tiempo del algoritmo A.** Con k = 10 y grafo completo, para N = 50, 100, 200, 300, 400 y 600, el tiempo crece de 1,7 ms a 0,3 s. El cociente entre el tiempo medido y c·N²·k queda entre 0,90 y 1,21: el crecimiento es el que predice T_A = O(N²·k). La leve subida en N = 600 es el mismo efecto de la memoria caché que se observa en el voraz de la solución base (sección 13.3).

![Figura 16](../resultados/variantes/tiempo_A.png)

*Figura 16. Algoritmo A: tiempo medido contra c·N²·k (izquierda) y cociente medido/predicho (derecha).*

**Tiempo del algoritmo B.** Con k = 5, para N = 10, 14, 18, 22, 26 y 30, el tiempo crece de 3 ms a 0,6 s, y el cociente contra c·C(N, 3)·N²·k queda entre 0,91 y 1,29, cada vez más cerca de una constante a medida que N crece. Al multiplicar N por 3 (de 10 a 30), el tiempo se multiplica por más de 200: es el crecimiento polinomial de grado alto que anticipa T_B = O(N⁵·k), y la razón por la que B solo se usa con N pequeño.

![Figura 17](../resultados/variantes/tiempo_B.png)

*Figura 17. Algoritmo B: tiempo medido contra c·C(N, 3)·N²·k (izquierda) y cociente medido/predicho (derecha).*

**Calidad.** Comparamos el voraz por ganancia de la primera entrega, el algoritmo A y el algoritmo B contra el óptimo por fuerza bruta en 600 instancias de 7 a 11 nodos con densidades entre 0,3 y 0,9: 300 donde el cupo no restringe y 300 donde sí (k entre 2 y 7).

| Régimen | Algoritmo | Peor razón | Razón media | Óptimo exacto |
|---|---|---|---|---|
| El cupo no restringe | Voraz por ganancia | 0,698 | 0,963 | 64 de 300 |
| | Algoritmo A | 0,857 | 0,991 | 141 de 300 |
| | Algoritmo B | 0,990 | 1,000 | 296 de 300 |
| El cupo restringe | Voraz por ganancia | 0,746 | 0,984 | 156 de 300 |
| | Algoritmo A | 0,655 | 0,916 | 36 de 300 |
| | Algoritmo B | 0,932 | 0,999 | 285 de 300 |

![Figura 18](../resultados/variantes/calidad.png)

*Figura 18. Utilidad de cada algoritmo dividida por la óptima. Izquierda: el cupo no restringe, con las cotas de A y B. Derecha: el cupo restringe.*

Tres conclusiones:

1. **Ninguna instancia viola su cota.** Cuando el cupo no restringe, A nunca baja de 0,316 y B nunca de 0,632; de hecho quedan muy por encima. Cuando restringe, el producto (razón de A)·k nunca baja de 1,34 (la cota pide 1), y B nunca baja de 1/⌈k/3⌉.
2. **Cuando manda el presupuesto, la teoría se nota.** El voraz por ganancia, que no tiene garantía, es el peor de los tres (0,698), A lo mejora (0,857) y B es casi exacto: encuentra el óptimo en 296 de 300 instancias.
3. **Cuando el cupo restringe, A pierde frente al voraz por ganancia** (0,655 contra 0,746, y óptimo en solo 36 instancias). Es lo que anticipa la sección 10.7: si el cupo es la restricción escasa, elegir por ganancia por unidad de costo desperdicia lugares en nodos baratos de poco valor, como en el ejemplo donde A llega a 1/k. B sigue siendo el mejor, porque enumerar los grupos de tres le permite recuperarse.

**Recomendación de uso.** Calcular kₘₐₓ(P) antes de elegir. Si k ≥ kₘₐₓ(P), usar B cuando N es pequeño (N ≤ 50 en la implementación) y A cuando N es grande. Si k < kₘₐₓ(P), usar B si N lo permite; si no, conviene comparar A con el voraz por ganancia y quedarse con el mejor de los dos, porque ninguno domina al otro. En el caso de 15 nodos de la profesora, que está en este segundo régimen, el voraz por ganancia obtiene el óptimo (436,74 en las tres rondas), y A y B quedan a menos del 0,3 % (435,32 y 435,75).

### 13.7 Variante V2: rondas con fallas

Cada tiempo es la mediana de cinco ejecuciones, sin el óptimo por fuerza bruta, con k = mín(6, N), B = 20 y p = 0,2. Se varía N con T = 4 y T con N = 60.

| N (T = 4) | 20 | 30 | 40 | 50 | 60 | 80 |
|---|---:|---:|---:|---:|---:|---:|
| Tiempo (ms) | 0,43 | 0,76 | 1,24 | 1,78 | 2,49 | 3,43 |

| T (N = 60) | 1 | 2 | 4 | 8 | 12 | 16 |
|---|---:|---:|---:|---:|---:|---:|
| Tiempo (ms) | 0,66 | 1,20 | 2,49 | 5,02 | 7,31 | 9,89 |

**Crecimiento en T.** El cociente entre el tiempo y T·(N²k + B log₂(k + 1)) queda entre 2,77·10⁻⁸ y 3,03·10⁻⁸ s en los seis tamaños: el tiempo es lineal en el número de rondas, como predice la sección 11.4 (Figura 20).

**Crecimiento en N.** Con una sola constante, el cociente medido/predicho baja de 1,42 en N = 20 a 0,72 en N = 80 (Figura 19): en este rango el tiempo crece más despacio que N². Es el mismo fenómeno de la fuerza bruta (sección 13.4). Cada una de las kN evaluaciones de la ganancia tiene un costo fijo c₀ (la llamada y el ciclo en Python) además de c₁ por cada uno de sus N términos, así que t ≈ T·(c₀·kN + c₁·kN²), que sigue siendo O(T·N²k). Ajustando las dos constantes con los seis puntos se obtiene c₀ ≈ 0,81 µs por evaluación y c₁ ≈ 12,8 ns por término, con R² = 0,9885, y el cociente medido/predicho queda entre 0,84 y 1,09. Con N ≤ 80 los dos términos pesan parecido (c₁·N ≈ 1 µs con N = 80), por eso una sola constante no alcanza; el término cuadrático domina a partir de N de unos cientos.

![Figura 19](../resultados/variantes/v2/variaN.png)

*Figura 19. V2, tiempo al variar N con T = 4, contra c·T·(N²k + B log₂(k + 1)) con una sola constante.*

![Figura 20](../resultados/variantes/v2/variaT.png)

*Figura 20. V2, tiempo al variar T con N = 60.*

**Efecto de las fallas.** Sobre el mismo caso (N = 15, T = 5) y las mismas 30 semillas para cada p:

| p | 0 | 0,2 | 0,4 | 0,6 | 0,8 | 1 |
|---|---:|---:|---:|---:|---:|---:|
| Utilidad conjunta media | 654,76 | 637,81 | 604,74 | 505,31 | 327,74 | 0 |
| Desviación estándar | 0 | 9,06 | 19,35 | 38,99 | 58,57 | 0 |

Con p = 0 se recupera exactamente la solución base, y con p = 1 todas las rondas quedan vacías. La utilidad baja poco con fallas moderadas (2,6 % con p = 0,2), porque el voraz reemplaza a los nodos caídos por otros que influyen casi lo mismo, y cae rápido desde p = 0,6, cuando ya no quedan suficientes candidatos buenos (Figura 21).

![Figura 21](../resultados/variantes/v2/calidad_falla.png)

*Figura 21. V2, utilidad conjunta al variar la probabilidad de falla p (media y desviación sobre 30 semillas).*

### 13.8 Variante V3: efecto de los vecinos

**Tiempo.** Instancias con grado promedio exacto, α = 0,5, B = 4k′ (cada nodo recibe varias unidades) y saldos que no restringen. Cada tiempo es la mediana de 7 ejecuciones después de una de calentamiento.

El peor caso de la sección 12.8 supone Rₜ = k′ reevaluaciones por unidad, pero en la práctica son muchas menos, así que esa cota no predice el tiempo medido. Por eso contamos lo que el algoritmo hace de verdad: E, las evaluaciones de la ganancia, y G, la suma de (1 + grado) sobre esas evaluaciones, que es el costo de la línea 7. Como en la Parte 1, el O(·) esconde dos constantes, una por término de la ganancia y otra por nivel del montículo. Ajustándolas por mínimos cuadrados con los 12 puntos:

$$
t \approx c_1\, G + c_2\, E \log_2 k', \qquad c_1 = 3{,}04 \times 10^{-7}\ \text{s},\quad c_2 = 2{,}63 \times 10^{-7}\ \text{s},\quad R^2 = 0{,}9945
$$

| k′ (d = 8) | Tiempo (ms) | Evaluaciones E | Reevaluaciones por unidad | Medido / predicho |
|---:|---:|---:|---:|---:|
| 100 | 12,2 | 3 709 | 8,0 | 0,66 |
| 200 | 28,1 | 7 404 | 8,0 | 0,72 |
| 400 | 63,3 | 15 437 | 8,4 | 0,73 |
| 800 | 120,6 | 31 167 | 8,5 | 0,66 |
| 1 600 | 345,9 | 61 683 | 8,4 | 0,91 |
| 3 200 | 855,6 | 122 595 | 8,3 | 1,09 |

| d (k′ = 800) | Tiempo (ms) | Evaluaciones E | Reevaluaciones por unidad | Medido / predicho |
|---:|---:|---:|---:|---:|
| 2 | 22,9 | 14 674 | 3,3 | 0,42 |
| 4 | 52,4 | 20 569 | 5,2 | 0,58 |
| 8 | 205,6 | 31 167 | 8,5 | 1,12 |
| 16 | 487,3 | 50 174 | 14,4 | 1,12 |
| 32 | 958,4 | 79 007 | 23,4 | 0,85 |
| 64 | 3 026,7 | 121 170 | 36,6 | 1,02 |

- **Las reevaluaciones no dependen de k′ y crecen con d**: unas 8 por unidad con d = 8, desde k′ = 100 hasta k′ = 3 200, contra un peor caso de 3 200 (Figura 24). Crecen con d porque una unidad cambia la ganancia de los nodos a distancia 2 del que la recibe, que son a lo sumo d² + d.
- Con d fijo el tiempo crece casi linealmente en k′: 70 veces más tiempo para 32 veces más nodos, que coincide con un costo E·(d + log k′) con E proporcional a k′ (Figura 22).
- El cociente medido/predicho queda entre 0,42 y 1,12. La dispersión se debe sobre todo al ruido de la máquina: la misma instancia (k′ = 800, d = 8) aparece en los dos barridos y midió 121 ms en uno y 206 ms en el otro.

![Figura 22](../resultados/variantes/v3/variaN.png)

*Figura 22. V3, tiempo al variar el número de participantes k′ con d = 8.*

![Figura 23](../resultados/variantes/v3/variaD.png)

*Figura 23. V3, tiempo al variar el grado d con k′ = 800.*

![Figura 24](../resultados/variantes/v3/reevaluaciones.png)

*Figura 24. V3, reevaluaciones del montículo por unidad, contra el peor caso k′.*

**Calidad contra el óptimo exacto.** 300 instancias pequeñas por cada α (k′ de 2 a 5, B de 4 a 14, saldos de 2 a 10, grado al azar), las mismas para todos los α. "Sin ver vecinos" es el reparto de la Parte 1, que ignora el efecto, evaluado con U_α.

| α | Sin ver vecinos: media | Sin ver vecinos: peor | Voraz V3: óptimas | Voraz V3: peor | Voraz V3 + búsqueda local: óptimas | Voraz V3 + búsqueda local: peor |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 1,0000 | 1,0000 | 300 | 1,0000 | 300 | 1,0000 |
| 0,1 | 0,9997 | 0,9889 | 300 | 1,0000 | 300 | 1,0000 |
| 0,25 | 0,9979 | 0,9620 | 295 | 0,9981 | 300 | 1,0000 |
| 0,5 | 0,9914 | 0,8965 | 283 | 0,9922 | 298 | 0,9987 |
| 0,75 | 0,9821 | 0,8616 | 279 | 0,9925 | 300 | 1,0000 |
| 1 | 0,9747 | 0,8282 | 284 | 0,9900 | 298 | 0,9994 |

**Calidad en instancias grandes.** Con k′ de 25 a 400 (d = 8, B = 4k′, saldos de 10) no se puede enumerar, así que comparamos contra la cota superior continua de Frank-Wolfe (sección 12.5), que es mayor o igual que el óptimo entero: la razón es una cota inferior de la calidad real. En 5 instancias por cada combinación, la peor razón fue 0,99938 con α = 0,25, 0,99956 con α = 0,5 y 0,99985 con α = 1 (Figura 25).

![Figura 25](../resultados/variantes/v3/calidad.png)

*Figura 25. V3, calidad del voraz. Izquierda: contra el óptimo exacto en instancias pequeñas, con el reparto que no ve a los vecinos y la cota 1 − 1/e. Derecha: contra la cota continua en instancias grandes.*

Conclusiones de la V3:

1. **El voraz V3 nunca baja de 0,990 del óptimo**, muy por encima de la cota garantizada de 0,632, y en instancias grandes queda a menos del 0,07 % de la cota continua.
2. **No ver a los vecinos cuesta hasta un 17 %** de la utilidad con α = 1.
3. **El voraz deja de ser óptimo** en hasta 21 de 300 instancias (α = 0,75), como anticipa el contraejemplo de la sección 12.4. La búsqueda local recupera casi todas, pero el voraz solo ya deja una brecha menor al 1 %, así que queda como opcional.

### 13.9 Variante V2: políticas de gasto

**Calidad.** Caso sintético con N = 15, T = 5, k = 6, B = 60 en total y presupuesto total por nodo 12, con las mismas 40 semillas para las dos políticas (`python -m experimentos.politicas`):

| q | U uniforme | U concentrado | Sin gastar (uniforme / concentrado) |
|---|---:|---:|---:|
| 0 | 339,5 | 322,1 | 0 / 0 |
| 0,2 | 330,5 | 313,9 | 0 / 0 |
| 0,4 | 325,8 | 309,6 | 0 / 0 |
| 0,6 | 300,1 | 286,3 | 0 / 0 |
| 0,8 | 221,2 | 214,7 | 2,0 / 0,6 |
| 0,9 | 144,0 | 143,5 | 7,6 / 4,6 |

La utilidad conjunta f es casi la misma con las dos políticas, porque la selección no depende de cuánto ruido hay. La diferencia está en U: con q bajo el uniforme rinde cerca de un 5 % más, como predice la desigualdad de Jensen de la sección 11.7. Con q alto el concentrado deja menos presupuesto sin gastar y la ventaja del uniforme casi desaparece (Figura 26). Es un resultado de estas instancias y de la utilidad aᵢ·ln(1 + x); no se afirma para otras.

![Figura 26](../resultados/variantes/v2/politicas_calidad.png)

*Figura 26. V2 con políticas de gasto: utilidad del reparto al variar q, uniforme contra concentrado (40 semillas pareadas).*

**Tiempo.** Con 5 repeticiones por punto, el cociente entre el tiempo y T·(N²k + N + B log₂ N) se mantiene entre 2,8·10⁻⁸ y 3,0·10⁻⁸ s al variar T de 1 a 16 con N = 60: el tiempo es lineal en T (Figura 28). Al variar N de 20 a 80 con T = 4 el cociente baja de 4,6·10⁻⁸ a 2,5·10⁻⁸ y se aplana desde N = 60 (Figura 27): con N pequeño pesan los costos fijos de cada evaluación, igual que en la sección 13.7.

| N (T = 4) | 20 | 30 | 40 | 50 | 60 | 80 |
|---|---:|---:|---:|---:|---:|---:|
| Tiempo (ms) | 0,45 | 0,77 | 1,23 | 1,79 | 2,27 | 3,88 |

![Figura 27](../resultados/variantes/v2/politicas_variaN.png)

*Figura 27. V2 con políticas: tiempo al variar N con T = 4, contra su T(n).*

![Figura 28](../resultados/variantes/v2/politicas_variaT.png)

*Figura 28. V2 con políticas: tiempo al variar T con N = 60.*

### 13.10 Heurística de competencia (V3)

**Calidad.** 500 instancias pequeñas por cada γ, con N de 2 a 6, B de 1 a 6, tablas cóncavas y un grafo al azar, comparadas con el óptimo por enumeración (`python -m experimentos.competencia`):

| γ | Voraz: media | Voraz: peor | Voraz: óptimas | Heurística: media | Heurística: peor | Heurística: óptimas |
|---|---:|---:|---:|---:|---:|---:|
| 0,5 | 0,949 | 0,385 | 365 de 500 | 0,961 | 0,509 | 382 de 500 |
| 1 | 0,958 | 0,385 | 388 de 500 | 0,970 | 0,509 | 413 de 500 |
| 2 | 0,958 | 0,385 | 388 de 500 | 0,970 | 0,509 | 413 de 500 |

La heurística siempre mejora o empata: sube la media cerca de un punto, llega al óptimo en 17 a 25 instancias más y sube el peor caso de 0,385 a 0,509 (Figura 29). Sigue sin garantía: en el peor caso de la muestra (6 nodos muy conectados, γ = 0,5, B = 6) queda en la mitad del óptimo. γ = 1 y γ = 2 dan lo mismo porque, con unidades enteras, desde γ = 1 una sola unidad de un vecino ya anula la primera unidad propia.

![Figura 29](../resultados/variantes/v3/competencia_calidad.png)

*Figura 29. Heurística de competencia contra el voraz, como fracción del óptimo por enumeración.*

**Tiempo.** Se cuenta lo que el algoritmo hace: G₁ = (u + 1)·(N + 2│E│), con u las unidades que alcanzó a dar el voraz, y G₂ = N·(N + 2│E│), los repartos concentrados. Ajustando t ≈ c₁·G₁ + c₂·G₂ con los 10 puntos se obtiene c₁ = 1,10·10⁻⁶ s, c₂ = 1,74·10⁻⁷ s y R² = 0,951, y el cociente medido/predicho queda entre 0,80 y 1,29 (Figuras 30 y 31).

| N (B = 100, grado 4) | 100 | 150 | 200 | 300 | 400 |
|---|---:|---:|---:|---:|---:|
| Tiempo (ms) | 51 | 119 | 188 | 227 | 355 |

| B (N = 200, grado 4) | 40 | 80 | 120 | 160 | 200 |
|---|---:|---:|---:|---:|---:|
| Tiempo (ms) | 80 | 116 | 170 | 238 | 281 |

![Figura 30](../resultados/variantes/v3/competencia_variaN.png)

*Figura 30. Heurística de competencia: tiempo al variar N con B = 100.*

![Figura 31](../resultados/variantes/v3/competencia_variaB.png)

*Figura 31. Heurística de competencia: tiempo al variar B con N = 200.*

### 13.11 Resumen de la validación

| Algoritmo | T(n) deducida | Validación del tiempo | Calidad contra el exacto |
|---|---|---|---|
| Parte 1: voraz con montículo | O(n + B log n) | Lineal en B; en N, las comparaciones contadas quedan entre 1,06 y 1,16 veces N + B log₂ N | Óptimo en 300 de 300 (programación dinámica) |
| Parte 2: fuerza bruta | O(N·k·Σⱼ≤ₖ C(N, j)) | Exponencial con k = N/2; con dos constantes, medido/predicho entre 0,94 y 1,10 | Es el exacto |
| Parte 2: voraz | O(N²·k) | Evaluaciones exactamente kN − k(k − 1)/2; t/(N²k) constante hasta el límite de la caché | Sin costos, peor razón 0,878 (cota 0,632) |
| V1: algoritmo A | O(N²·k) | Medido/predicho entre 0,90 y 1,21 | Peor razón 0,857 con solo presupuesto (cota 0,316) |
| V1: algoritmo B | O(N⁵·k) | Medido/predicho entre 0,91 y 1,29 | Peor razón 0,990 con solo presupuesto (cota 0,632) |
| V2: rondas con fallas | O(T·(N²k + B log k)) | Lineal en T; en N, con dos constantes, medido/predicho entre 0,84 y 1,09 | Óptimo por ronda en el caso de la profesora (sección 14.6) |
| V3: voraz perezoso | O(k′d + B·k′·(d + log k′)) | Con dos constantes, R² = 0,9945 | Peor razón 0,990 (cota 0,632) |
| V2 con políticas de gasto | O(T(Nkτ + N + B log N)) | Lineal en T (cociente entre 2,8 y 3,0·10⁻⁸); en N se aplana desde N = 60 | Uniforme ≈ 5 % sobre concentrado con q bajo |
| V3 competencia: heurística | O(B·N·(1 + d) + N·(N + │E│)) | Con dos constantes, R² = 0,951 | Peor razón 0,509 (sin garantía); nunca menos que el voraz |

En todos los barridos hay al menos 5 tamaños, y en ninguna de las instancias comparadas con su algoritmo exacto un algoritmo quedó por debajo de su cota demostrada. Las únicas instancias en que un voraz bajó de 1 − 1/e son 5 de la Parte 2 con límite de costos (sección 13.5), donde esa cota no aplica.

## 14. Resultados de los casos de la profesora

### 14.1 Datos

El caso principal, `entrada_G2_red_15_nodos.json`, tiene N = 15 nodos, T = 3 rondas, k = 5, B = 30 y P = 24, un grafo completo con 105 aristas y Rᵢ = 18 para todos los nodos. Un dato curioso del grafo es que el peso de cada arista depende solo del nodo de mayor índice: por ejemplo, todas las aristas que llegan a N11 pesan 0,8 y todas las que llegan a N13 pesan 0,2.

### 14.2 Resumen por ronda

| Ronda | Participantes | Costo (≤ 24) | f(S) | Óptimo f(S) | U(x) | Tiempo (ms) |
|---|---|---|---|---|---|---|
| 1 | N11, N14, N09, N15, N13 | 23 | 145,58 | 145,58 | 88,56 | 0,19 |
| 2 | N11, N14, N09, N15, N13 | 23 | 145,58 | 145,58 | 88,56 | 0,14 |
| 3 | N11, N14, N09, N15, N13 | 23 | 145,58 | 145,58 | 85,61 | 0,17 |

En las tres rondas el voraz eligió los mismos cinco nodos, y ese grupo coincide con el óptimo de la fuerza bruta (4 944 grupos revisados por ronda). La utilidad conjunta total es 436,74 y la del reparto 262,74. Las 28 verificaciones se cumplen (9 por ronda y la del presupuesto total) y el caso completo se resuelve en menos de 1 ms.

### 14.3 Por qué se eligen esos nodos

La Figura 32 muestra, para cada participante, el peso de influencia sobre cada nodo, y en la última fila la probabilidad de que cada nodo quede influido por el grupo. Con estos cinco participantes todos los nodos quedan influidos con probabilidad de al menos 0,93, así que casi todo el valor posible de la red queda cubierto.

![Figura 32](figuras/fig09_caso15_influencia.png)

*Figura 32. Influencia de los participantes de la ronda 1 sobre cada nodo; la última fila es la probabilidad de quedar influido.*

### 14.4 Traza de la selección

| Paso | Nodo elegido | Ganancia Δ | f(S) acumulada | Candidatos evaluados | Costo acumulado |
|---|---|---|---|---|---|
| 1 | N11 | 103,49 | 103,49 | 15 | 4 |
| 2 | N14 | 24,28 | 127,77 | 14 | 7 |
| 3 | N09 | 9,93 | 137,70 | 13 | 10 |
| 4 | N15 | 5,53 | 143,23 | 12 | 16 |
| 5 | N13 | 2,35 | 145,58 | 11 | 23 |

Las ganancias bajan en cada paso, que es lo que predice el Lema 4. N11 entra primero porque todas las aristas que llegan a él pesan 0,8: su ganancia inicial es su propio a = 7,6 más la influencia sobre los otros catorce nodos. Los siguientes aportan cada vez menos porque la mayor parte de la red ya quedó influida. La Figura 33 muestra la misma traza.

![Figura 33](figuras/fig07_caso15_seleccion.png)

*Figura 33. Traza del voraz de selección en cada ronda: ganancia de cada paso, utilidad acumulada y óptimo.*

### 14.5 Reparto del presupuesto

| Nodo | Ronda 1 | Ronda 2 | Ronda 3 | Total (tope 18) |
|---|---|---|---|---|
| N11 | 5 | 5 | 8 | 18 |
| N14 | 7 | 7 | 4 | 18 |
| N09 | 7 | 7 | 4 | 18 |
| N15 | 6 | 6 | 6 | 18 |
| N13 | 5 | 5 | 8 | 18 |

En las dos primeras rondas el reparto es igual. En la tercera actúa el tope: a N14 y N09 solo les quedaban 4 unidades cada uno, así que el voraz les dio esas 4 (sus ganancias siguientes pasaron a valer 0, Lema 2) y entregó el resto a N11 y N13, que tenían las siguientes mejores ganancias. Por eso U(x) baja de 88,56 a 85,61 en la última ronda. Al final los cinco participantes gastaron exactamente su presupuesto total, como muestra la Figura 34.

![Figura 34](figuras/fig08_caso15_presupuesto.png)

*Figura 34. Presupuesto de ruido usado por cada nodo en las tres rondas, con el tope Rᵢ = 18.*

### 14.6 El mismo caso con las variantes

La tabla siguiente resume el caso de 15 nodos con cada algoritmo y variante. "f(S) / óptimo" divide la utilidad conjunta total por la suma de los óptimos de cada ronda, calculados por fuerza bruta con los candidatos de esa ronda. Los tiempos son de una ejecución, sin el óptimo ni las verificaciones.

| Algoritmo o variante | f(S) total | f(S) / óptimo | U(x) total | Verificaciones | Tiempo (ms) |
|---|---:|---:|---:|---:|---:|
| Base: voraz por ganancia | 436,74 | 1,000 | 262,74 | 28 de 28 | 0,49 |
| V1: algoritmo A | 435,32 | 0,997 | 259,85 | 31 de 31 | 0,59 |
| V1: algoritmo B | 435,75 | 0,998 | 249,38 | 31 de 31 | 56,74 |
| V2: p = 0 (semilla 7) | 436,74 | 1,000 | 262,74 | 31 de 31 | 0,59 |
| V2: p = 0,2 (semilla 7) | 431,77 | 1,000 | 282,79 | 31 de 31 | 0,56 |
| V2: p = 0,2, B = 30 en total, uniforme | 431,77 | 1,000 | 159,61 | 34 de 34 | 0,25 |
| V2: p = 0,2, B = 30 en total, concentrado | 431,77 | 1,000 | 156,28 | 34 de 34 | 0,25 |
| V3: α = 0 | 436,74 | 1,000 | 262,74 | 31 de 31 | 1,46 |
| V3: α = 0,5 | 435,74 | 0,998 | 340,38 | 31 de 31 | 1,96 |
| V3: α = 1 | 434,36 | 0,996 | 392,70 | 31 de 31 | 3,33 |

**V1.** El caso está en el régimen mixto (k = 5 < kₘₐₓ(24) = 7, sección 10.2), donde A y B solo garantizan 1/5 y 1/2 del óptimo. Aun así quedan a menos del 0,3 % del voraz por ganancia, que aquí es óptimo. A elige un grupo más barato (costo 18 contra 23) que influye casi lo mismo, porque prefiere ganancia por unidad de costo. B es más de 100 veces más lento, por los C(15, 3) = 455 arranques de cada ronda.

**V2.** Con p = 0 se obtiene exactamente la solución base. Con p = 0,2 y la semilla 7 caen 7 nodos en la ronda 1 (entre ellos N09, N11 y N15, que la base elegía), 4 en la ronda 2 y 2 en la ronda 3. El voraz elige en cada ronda el óptimo entre los disponibles: 142,18, 144,01 y 145,58. Como los nodos caídos no gastan presupuesto, en la ronda 3 todavía tienen saldo los cinco nodos de la base y se los elige. La utilidad del reparto sube a 282,79 por dos razones. Los grupos que el voraz elige con fallas tienen coeficientes más altos: en la ronda 1 entran N10, N06 y N08, con aᵢ entre 10,6 y 12,4, contra 7,6 a 10,1 en la base (la selección maximiza f, no U). Además, en la ronda 3 ningún participante está limitado por su saldo, mientras que en la base N14 y N09 llegan con solo 4 unidades.

**V2 con políticas.** Con una política, B = 30 pasa a ser el total de las tres rondas: 10 por ronda con el uniforme y 15, 10 y 5 con el concentrado. Las fallas y la selección son las mismas de la fila anterior, así que f no cambia; U baja porque hay un tercio del ruido. En este caso el arrastre es 0 en todas las rondas, porque cada ronda gasta todo lo que recibe, y el uniforme rinde más (159,61 contra 156,28), como predice la sección 11.7. Las tres verificaciones extra son las de la política: Σ baseₜ = B, gasto ≤ B y arrastre correcto.

**V3.** Con α = 0 la selección, el reparto y la traza son idénticos a los de la base. Con α > 0 el voraz V3 alcanza en las 3 rondas el reparto óptimo, comparado con la enumeración exacta (a lo sumo C(34, 4) = 46 376 repartos por ronda), y U(x) sube por el efecto de los vecinos. Ver a los vecinos aporta entre 0,15 y 0,45 unidades de utilidad por ronda con α = 0,5 y entre 1,5 y 2,3 con α = 1, comparado con repartir como en la Parte 1 y evaluar con el efecto. Con α = 1 el reparto se concentra en N14, que recibe sus 18 unidades en la ronda 1 porque tiene el coeficiente más alto y la mayor suma de pesos hacia los demás participantes; al quedarse sin saldo deja de ser candidato, y por eso la selección cambia en las rondas 2 y 3 y f(S) baja levemente.

En todas las ejecuciones se cumplen todas las restricciones. Con A y B, y en la V3, cada ronda agrega una fila que comprueba la garantía de su teorema contra el óptimo; en la V2, una que comprueba que ningún nodo caído fue elegido.

### 14.7 Los casos de variantes de la profesora

Además del caso de 15 nodos, la profesora entregó un caso por variante (`casos/profesora/variante_*.json`). Usan otro modelo: la utilidad conjunta es la cobertura, el número de elementos distintos que cubren los participantes (la función de la reducción de la sección 7.4), y las utilidades del reparto vienen en tabla. Se resuelven con los mismos algoritmos y las mismas verificaciones que el resto, y todos cumplen sus restricciones.

#### V1: `variante_1.json`

El caso `casos/profesora/variante_1.json` plantea la V1 como cobertura con presupuesto (*budgeted maximum coverage*): 10 nodos, cada uno con un costo y una lista de elementos que cubre, y un presupuesto W = 12. Se pide el grupo S con Σ_{i∈S} cᵢ ≤ W que cubra más elementos distintos, sin cupo k, sin rondas y sin reparto. Es la formalización de la sección 10.2 con f = cobertura (monótona y submodular, sección 7.4) y k = N, así que el régimen es solo presupuesto (k = 10 ≥ kₘₐₓ(12) = 5) y valen las cotas ½(1 − 1/e) para A y 1 − 1/e para B.

| Selección | Grupo | Costo | Elementos cubiertos |
|---|---|---|---|
| Voraz por ganancia | N05, N01, N08, N02 | 12 | 12 |
| Algoritmo A | N01, N08, N05, N02 | 12 | 12 |
| Algoritmo B | N01, N02, N05, N08 | 12 | 12 |
| Óptimo (los 2¹⁰ grupos) | N01, N02, N05, N08 (único) | 12 | 12 |

Los tres llegan al único óptimo, que cubre los 12 elementos del caso. La evidencia está en `resultados/casos/variante_1/`, `variante_1__A/` y `variante_1__B/`.

#### V2: `variante_2.json`

El caso `casos/profesora/variante_2.json` trae los nodos caídos de cada ronda fijados en la entrada, en vez de generarlos con una probabilidad. Es la misma formalización de la sección 11.2 con Aₜ conocido de antemano, f = cobertura de los elementos de cada nodo, |S| ≤ k = 4, sin costos de participación, B = 15 por ronda, un presupuesto total por nodo (1 para N01–N04 y 3 para los demás) y la utilidad de cada nodo dada en tabla. Las tablas son crecientes y cóncavas, así que el reparto voraz de cada ronda sigue siendo óptimo (Teorema 1), y sin costos el voraz de selección conserva (1 − 1/e) frente al óptimo de cada ronda.

| Ronda | Caídos | Selección | f(S) | Óptimo de la ronda | Reparto | U(x) |
|---|---|---|---|---|---|---|
| 1 | N09, N10 | N01, N02, N03, N04 | 30 | 30 | 1 unidad a cada uno (su tope) | 30 |
| 2 | N01–N04, N10 | N05, N06, N07, N08 | 14 | 14 | 3 a cada uno | 232 |
| 3 | N01–N04 | N10, N09 | 7 | 7 | 3 a cada uno | 127 |

En total se cubren los 51 elementos del caso y U = 389. En la ronda 3 solo hay dos candidatos: N05–N08 gastaron todo su presupuesto en la ronda 2. En las rondas 1 y 3 sobra presupuesto de ruido porque los topes de los elegidos no permiten gastarlo. La evidencia está en `resultados/casos/variante_2/`.

#### V3: `variante_3.json`, subcasos aditivo y competencia

`casos/profesora/variante_3.json` trae otro modelo que el de la sección 12: un grafo sin pesos, utilidades en tabla uᵢ(0), uᵢ(1), … con tope de 3 unidades por nodo, y dos subcasos con un parámetro γ = 1. El subcaso aditivo trae además una tabla h = (0, 3, 5, 6). El caso no dice cómo entran h y γ en la utilidad, así que usamos dos **supuestos**, sacados del enunciado: "poner una cantidad b del presupuesto va a afectar directamente a los nodos vecinos, haciendo que sus funciones de utilidad se muevan un poco". Hay que confirmarlos con la profesora (sección 16). En los dos subcasos participan todos los nodos y solo se decide el reparto de B.

**Aditivo (B = 8).** El ruido de un nodo j le suma γ·h(xⱼ) a la utilidad de cada vecino:

$$
U(x) = \sum_i u_i(x_i) + \gamma \sum_i \sum_{j \in N(i)} h(x_j)
$$

En la doble suma, cada h(xⱼ) aparece una vez por cada vecino de j, así que

$$
U(x) = \sum_j v_j(x_j), \qquad v_j(x) = u_j(x) + \gamma\, \text{grado}(j)\, h(x).
$$

Cada vⱼ es suma de funciones crecientes y cóncavas (γ ≥ 0), así que U **sigue siendo separable y cóncava** y el voraz con montículo de la Parte 1 sobre las tablas vⱼ es óptimo, por el mismo argumento de intercambio. Esto contrasta con el modelo de la sección 12.2, donde el efecto entra dentro de la utilidad del vecino y rompe la separabilidad. Costo: O(N + |E| + B log N).

**Competencia (B = 2).** El ruido de los vecinos le quita entrada al nodo:

$$
y_i = \max\Big(0,\; x_i - \gamma \sum_{j \in N(i)} x_j\Big), \qquad U(x) = \sum_i u_i(y_i)
$$

U deja de ser separable y tampoco es cóncava en cada coordenada: si un nodo está anulado por sus vecinos, su primera unidad no aporta y la siguiente sí. Por eso el voraz no tiene garantía. Se usa un voraz por unidades que recalcula la ganancia real de todos los nodos en cada paso, sin reevaluación perezosa, porque aquí una ganancia puede subir. Se detiene si ninguna unidad aporta, así que Σ xᵢ ≤ B. Costo: O(B·N·(1 + d)). Se compara con un óptimo por enumeración de todos los repartos con Σ xᵢ ≤ B, que cuesta O(C(B + N, N)·(N + |E|)).

**Resultados del caso** (`python -m experimentos.casos casos/profesora/variante_3.json`):

| Subcaso | Voraz | Óptimo | Reparto de la Parte 1 sin ver vecinos |
|---|---:|---:|---:|
| aditivo | 118 | 118 (programación dinámica) | 116 |
| competencia | 16 | 18 (enumeración) | 0 |

- **Aditivo:** el voraz llega al óptimo, como predice la reescritura. Si no se tienen en cuenta los vecinos, se pierden 2 unidades de utilidad. El voraz pasa ruido de N01 y N10 (grado 2 y 1) a N04 y N09, que tienen más vecinos a los que ayudar.
- **Competencia:** el caso está hecho para que el voraz falle. N09 y N10 son vecinos y son los únicos con utilidades altas: u₁₀ = (0, 12, 16, 17) y u₉ = (0, 11, 18, 20). El voraz da la primera unidad a N10, porque 12 > 11. Darle la segunda a N09 los anularía a los dos, así que el voraz se la da otra vez a N10 y obtiene 16. El óptimo da las dos unidades a N09 y obtiene 18, una razón de 0,889. El reparto de la Parte 1 da una unidad a cada uno, que se anulan entre sí, y obtiene 0.
- **Competencia con la heurística** (`--heuristica-v3`, sección 12.10): gana "todo a N09" y llega a 18, el óptimo. La evidencia queda en `resultados/casos/variante_3__competencia__heuristica/`, y su `reparto_v3.csv` incluye el valor del voraz solo (16) y qué opción ganó.

### 14.8 Casos de control de la segunda entrega

Los casos de control están en `casos/control/`. Cada uno se ejecuta con un comando, deja su evidencia en `resultados/casos/<control>/` y lo comprueba `tests/test_control.py`. Los de V1 y V3 son los de la guía; la guía no da números para la V2, así que ese control es propio y se puede verificar a mano.

| Control | Comando (`python -m experimentos.casos casos/control/…`) | Resultado |
|---|---|---|
| V1 · costos | `control_v1_razon_vs_mejor_nodo.json --seleccion A` | El voraz por razón solo toma {N01} y vale 1; el mejor nodo solo, {N02}, vale 9; el algoritmo A entrega 9, el óptimo |
| V2 · uniforme | `control_v2_politicas.json --variante V2 --probabilidad-falla 0.5 --semilla-fallas 41 --politica uniforme` | En la ronda 1 caen los 3 nodos y los 4 asignados pasan a la ronda 2: asignado 4, 8 y 4. f = 41, U = 47,030 |
| V2 · concentrado | la misma línea con `--politica concentrado` | Bases 6, 4 y 2: la ronda 2 recibe 4 + 6 = 10. f = 41, U = 43,425 |
| V3 · competencia | `control_v3_competencia.json` | Voraz (2, 0) con U = 7; óptimo (0, 2) con U = 9 |
| V3 · heurística | la misma línea con `--heuristica-v3` | (0, 2) con U = 9, el óptimo: gana "todo a B" |

El control de la V2 tiene 3 nodos (a = 10, 8 y 6; costos 3, 4 y 5), T = 3, k = 2, P = 10 y B = 12 en total. Con la semilla 41 los tres nodos caen en la ronda 1 y N02 cae en la ronda 3, así que las dos políticas eligen {N02, N01} en la ronda 2 (f = 19,8) y {N01, N03} en la ronda 3 (f = 21,2). Es el único control en que se ve el arrastre, y muestra la desigualdad de Jensen con números pequeños: uniforme 8·ln 4 + 10·ln 6 + 10·ln 4 + 6·ln 2 = 47,03, contra 43,43 del concentrado. También deja ver la falla del voraz por ganancia con costos de la V1: en la ronda 2 el óptimo es {N01, N03}, con 21,2.

## 15. Verificación de la implementación

Comprobamos la implementación en cuatro niveles. Todos los casos se generan con semilla fija, así que se pueden repetir con el mismo resultado.

1. **Contra métodos exactos.** En 300 instancias pequeñas el voraz de reparto coincide con una programación dinámica exacta de costo O(n·B²). El voraz de selección, los algoritmos A y B de la V1 y el voraz V3 se comparan contra la fuerza bruta o la enumeración de repartos, y ninguno baja de su cota (sección 13).
2. **Contra las propiedades teóricas.** Pruebas aleatorias confirman sin violaciones la monotonía y la submodularidad de la utilidad de influencia (1 500 pruebas) y de la de cobertura (2 000), y los rendimientos decrecientes de U_α (Lema V3.2). El número de evaluaciones del voraz coincide exactamente con kN − k(k − 1)/2, y la reevaluación perezosa de la V3 elige en cada unidad el mismo nodo que un voraz que recalcula todas las ganancias.
3. **Contra las restricciones del problema.** Cada ejecución verifica las nueve restricciones de cada ronda y el presupuesto total por nodo (sección 9), recalculando f y U desde la solución; con A y B, y en la V3, se agrega la garantía del teorema correspondiente. Hay pruebas que meten soluciones inválidas para confirmar que la verificación las detecta, y casos mal formados (pesos fuera de [0, 1], nodos inexistentes, coeficientes negativos) para confirmar que el lector los rechaza con un mensaje claro.
4. **Casos límite.** Con p = 0 la V2 coincide con la base y con p = 1 todas las rondas quedan vacías. Con α = 0, o sin aristas, la V3 coincide con la base unidad por unidad. Cambiar los supuestos de `ada/config.py` (utilidad √x, utilidad conjunta como suma, sin cupo, sin costos o sin tope) da resultados consistentes en la base y en las tres variantes.

**Casos propios.** Además del caso de la profesora usamos doce casos propios en su mismo formato: tamaños de 6 a 150 nodos, costos que dejan elegir menos de k nodos, nodos que agotan su presupuesto, un grafo sin aristas, presupuesto B = 0, rondas en las que ningún costo cabe en P, presupuestos totales distintos, una ronda de V2 en la que todos los nodos caen y un caso de V3 con nodos sin vecinos. Todos cumplen las restricciones con la base y con cada variante, igual que los tres casos de variantes de la profesora (sección 14.7) y los casos de control (sección 14.8). La evidencia de cada ejecución (resultado, tiempos, traza de la selección, traza del reparto y verificaciones) está en el repositorio: 86 carpetas, una por caso y variante.

**Pruebas automáticas.** Son 182 y corren en unos 5 segundos:

| Archivo | Pruebas | Qué cubre |
|---|---:|---|
| test_parte1.py | 4 | Voraz contra programación dinámica, presupuesto, conteo de comparaciones y el contraejemplo sin concavidad |
| test_parte2.py | 4 | Submodularidad de la cobertura, cota del voraz, número de evaluaciones y ejemplo de la reducción |
| test_ronda.py | 5 | Una ronda completa: trazas, reparto óptimo y detección de violaciones |
| test_red.py | 36 | Utilidad de influencia, voraz con y sin costos, caso de la profesora, casos inválidos y límite |
| test_casos.py | 9 | Lectura y validación de los formatos de entrada |
| test_variantes.py | 23 | V1: contraejemplos, Teoremas V1.1, V1.2 y V1.4, regímenes |
| test_rondas.py | 7 | V2: p = 0, p = 1, nodos caídos, presupuestos |
| test_vecinos.py | 23 | V3: igual a la Parte 1 con α = 0, exacto, Teorema V3.1, contraejemplo, Lema V3.2, cota continua, evidencia |
| test_config.py | 9 | Cambios de supuestos y de nombres de campos |
| test_csv.py | 2 | Codificación de los archivos de evidencia |
| test_variantes_profesora.py | 14 | Casos variante_1 y variante_2: óptimo de V1 con el voraz, A y B contra una enumeración, garantía, fallas fijadas y valores por ronda |
| test_v3_profesora.py | 17 | Caso variante_3: aditivo igual a la programación dinámica, reescritura separable, competencia contra el óptimo, heurística (control de la guía, 18 en el caso, estrella sin garantía) |
| test_politicas.py | 22 | V2 con políticas: Σ base = B, arrastre, reproducibilidad con la semilla, gasto total con q = 0 |
| test_control.py | 6 | Casos de control de la segunda entrega: V1, V2 con las dos políticas y V3 con y sin heurística |
| test_registro.py | 1 | Logs de la ejecución: un caso válido y un JSON mal escrito; el error queda registrado y el caso válido se resuelve |

## 16. Limitaciones y decisiones abiertas

- **Supuestos del modelo.** Los casos no traen las fórmulas de uᵢ ni de f, ni el modelo de fallas ni la forma del efecto de los vecinos. Los que tomamos (secciones 3.4, 11.1 y 12.1), y las fórmulas de h y γ del caso V3 de la profesora (sección 14.7), están justificados, pero no los confirmó la profesora. Están todos en `ada/config.py` y en los parámetros de cada variante, así que se pueden cambiar sin tocar los algoritmos.
- **Rondas miopes.** La base y las tres variantes resuelven cada ronda por separado, sin reservar presupuesto para las siguientes. Las garantías son por ronda; no damos ninguna para el problema conjunto de las T rondas. La sección 14.6 muestra un efecto de esto en la V3, y la V1 tiene un ejemplo en el que ser óptimo en cada ronda no da el mejor total.
- **V1 en el régimen mixto.** Cuando el cupo y el presupuesto restringen a la vez, A y B solo garantizan 1/k y 1/⌈k/3⌉, y demostramos que la de A no se puede mejorar. Hay algoritmos con garantía (1 − 1/e − ε) para varias restricciones lineales (Kulik, Shachnai y Tamir, 2009), pero usan programación lineal y quedan fuera del alcance. El algoritmo B solo se ejecuta con N ≤ 50 por su costo O(N⁵k).
- **V2.** Las fallas son independientes, con la misma probabilidad para todos, duran una ronda y se conocen antes de seleccionar. Otro modelo (fallas permanentes o probabilidades por nodo) cambiaría el generador y los experimentos, no el algoritmo. Las políticas de gasto reparten B entre rondas de forma fija; no se adaptan a las fallas observadas, y lo que sobra en la última ronda se pierde.
- **V3.** Solo modelamos α ≥ 0. Con α < 0 la entrada efectiva puede ser negativa, ln(1 + yᵢ) puede no estar definido, la derivada cruzada del Lema V3.1 puede ser positiva y se pierden la monotonía, los rendimientos decrecientes y la garantía. El efecto actúa solo entre participantes y la selección no lo tiene en cuenta. No sabemos si el reparto de la V3 es NP-difícil. En el subcaso de competencia de la profesora, donde los vecinos restan, la utilidad no es cóncava y el voraz no tiene garantía: obtiene 16 frente a un óptimo de 18. La heurística de la sección 12.10 llega a 18, pero tampoco tiene garantía (contraejemplo de la estrella).
- **Tiempos.** Los tiempos absolutos dependen de la máquina y varían de una corrida a otra; lo que se valida es la forma del crecimiento. Con instancias grandes, la jerarquía de memoria cambia el costo de cada operación (sección 13.2), un efecto que la notación O no modela; por eso además del tiempo contamos operaciones.

## 17. Conclusiones

| Problema | Tamaño de la entrada n | Algoritmo exacto y su T(n) | Algoritmo aproximado y su T(n) | Garantía |
|---|---|---|---|---|
| Parte 1: reparto | n participantes y el valor de B | Voraz con montículo, O(n + B log n), pseudo-polinomial | — (el voraz ya es exacto) | Óptimo (Teorema 1) |
| Parte 2: selección | N candidatos y el cupo k | Fuerza bruta, O(N·k·Σⱼ≤ₖ C(N, j)), exponencial con k = N/2 | Voraz, O(N²·k) | 1 − 1/e con solo cupo (Teorema 3); la mejor posible salvo P = NP |
| V1: costos | N y k (los costos y P son valores) | Fuerza bruta, la misma | A: O(N²·k) · B: O(N⁵·k) | Solo presupuesto: ½(1 − 1/e) y 1 − 1/e. Mixto: 1/k y 1/⌈k/3⌉ |
| V2: fallas | N, T y k | Fuerza bruta por ronda, O(T·N·k·Σⱼ≤ₖ C(N, j)) | Voraz por ronda, O(T·(N²k + B log k)) | 1/k por ronda con costos; 1 − 1/e si los costos no restringen |
| V3: vecinos | k′ participantes, grado d y el valor de B | Enumeración, O(C(B + k′ − 1, k′ − 1)·k′·(1 + d)) | Voraz perezoso, O(k′d + B·k′·(d + log k′)) | 1 − (1 − 1/B)^B ≥ 1 − 1/e (Teorema V3.1) |
| V2 con políticas de gasto | N, T, k y el valor de B | Fuerza bruta por ronda, la misma de la V2 | Voraz por ronda, O(T(Nkτ + N + B log N)) | La de la V2 en cada ronda; uniforme ≥ concentrado sin fallas (Jensen) |
| V3 competencia (caso de la profesora) | N nodos, grado d y el valor de B | Enumeración, O(C(B + N, N)·(N + │E│)) | Heurística, O(B·N·(1 + d) + N·(N + │E│)) | Ninguna (contraejemplo de la estrella) |

- **Formalización.** Cada problema tiene su tamaño de entrada, su entrada, su salida, su objetivo y sus restricciones (secciones 4, 5, 10, 11 y 12). En la Parte 1 y en la V3 el tiempo depende del valor de B, no solo de la cantidad de nodos, y por eso los algoritmos son pseudo-polinomiales.
- **NP-dureza.** La selección es NP-completa con una utilidad submodular general (reducción desde Cobertura Máxima) y con la utilidad de influencia (desde Conjunto Dominante). La V1 contiene además la mochila 0/1, así que con costos es difícil aun sin grafo, y la V2 contiene la Parte 2 con p = 0 y T = 1.
- **Algoritmos y garantías.** El voraz de reparto es óptimo porque la utilidad es separable y cóncava. Cuando la V3 rompe la separabilidad deja de serlo, como muestra un contraejemplo de tres nodos, pero conserva la garantía 1 − 1/e gracias a los rendimientos decrecientes. En la selección, la garantía 1 − 1/e del voraz se pierde con costos. En el régimen de solo presupuesto, el algoritmo B de la V1 la recupera y el A garantiza la mitad, con un costo mucho menor.
- **Validación.** Cada barrido tiene al menos 5 tamaños. Los tiempos medidos siguen las funciones deducidas; donde se apartan, la diferencia se explica por las dos constantes que esconde el O(·) (fuerza bruta, V2 y V3) o por la jerarquía de memoria (Parte 1 al variar N), y en esos casos los conteos de operaciones coinciden con la deducción. Ningún algoritmo quedó por debajo de su cota en las instancias comparadas con el exacto.
- **Casos de la profesora.** En el caso de 15 nodos las 3 rondas se resuelven en menos de 1 ms con la base, con la selección óptima en cada ronda, y la base y las tres variantes cumplen todas las restricciones. En sus casos de variantes, V1 y V2 llegan al óptimo (12 elementos cubiertos; 51 elementos y U = 389), el subcaso aditivo de V3 también (118) y el de competencia queda en 16 de 18 con el voraz y llega a 18 con la heurística, aunque el modelo no da garantía. Los cinco casos de control de la segunda entrega dan exactamente los números esperados.

## Referencias

- Cormen, T. H., Leiserson, C. E., Rivest, R. L. y Stein, C. (2009). *Introduction to Algorithms* (3.ª ed.). MIT Press.
- Feige, U. (1998). A threshold of ln n for approximating set cover. *Journal of the ACM*, 45(4), 634–652.
- Garey, M. R. y Johnson, D. S. (1979). *Computers and Intractability: A Guide to the Theory of NP-Completeness*. W. H. Freeman.
- Hochbaum, D. S. (1994). Lower and upper bounds for the allocation problem and other nonlinear optimization problems. *Mathematics of Operations Research*, 19(2), 390–409.
- Jaggi, M. (2013). Revisiting Frank-Wolfe: Projection-free sparse convex optimization. *Proceedings of the 30th International Conference on Machine Learning (ICML)*, 427–435.
- Karp, R. M. (1972). Reducibility among combinatorial problems. En R. E. Miller y J. W. Thatcher (Eds.), *Complexity of Computer Computations* (pp. 85–103). Plenum Press.
- Khuller, S., Moss, A. y Naor, J. (1999). The budgeted maximum coverage problem. *Information Processing Letters*, 70(1), 39–45.
- Krause, A. y Guestrin, C. (2005). *A note on the budgeted maximization of submodular functions* (CMU-CALD-05-103). Carnegie Mellon University.
- Kulik, A., Shachnai, H. y Tamir, T. (2009). Maximizing submodular set functions subject to multiple linear constraints. En *Proceedings of the 20th ACM-SIAM Symposium on Discrete Algorithms (SODA)*, 545–554.
- Minoux, M. (1978). Accelerated greedy algorithms for maximizing submodular set functions. En *Optimization Techniques* (Lecture Notes in Control and Information Sciences, vol. 7), 234–243. Springer.
- Nemhauser, G. L., Wolsey, L. A. y Fisher, M. L. (1978). An analysis of approximations for maximizing submodular set functions—I. *Mathematical Programming*, 14(1), 265–294.
- Soma, T. y Yoshida, Y. (2018). Maximizing monotone submodular functions over the integer lattice. *Mathematical Programming*, 172(1–2), 539–563.
- Sviridenko, M. (2004). A note on maximizing a submodular set function subject to a knapsack constraint. *Operations Research Letters*, 32(1), 41–43.
- Tang, J., Tang, X., Lim, A., Han, K., Li, C. y Yuan, J. (2021). Revisiting modified greedy algorithm for monotone submodular maximization with a knapsack constraint. *Proceedings of the ACM on Measurement and Analysis of Computing Systems*, 5(1), 1–22.

## Anexo A. Cómo reproducir los resultados

Todo se ejecuta desde la raíz del repositorio, con Python 3.10 o superior y las dependencias de `requirements.txt`. El manual técnico explica la instalación y la interfaz visual.

| Comando | Qué reproduce | Sección |
|---|---|---|
| `python -m pytest` | Las 182 pruebas automáticas | 15 |
| `python -m experimentos.parte1` | Tiempos, conteo y caché de la Parte 1 | 13.2 |
| `python -m experimentos.influencia` | Voraz de influencia y cota (1 − 1/e) | 13.3, 13.5 |
| `python -m experimentos.parte2` | Fuerza bruta contra el voraz y su T(n) | 13.4 |
| `python -m experimentos.variantes` | Algoritmos A y B de la V1 | 13.6 |
| `python -m experimentos.rondas` | V2: tiempos y efecto de las fallas | 13.7 |
| `python -m experimentos.vecinos` | V3: tiempos y calidad | 13.8 |
| `python -m experimentos.exploracion_v3` | V3: contraejemplo y tablas exploratorias | 12.4 |
| `python -m experimentos.politicas` | V2: políticas de gasto, calidad y tiempos | 13.9 |
| `python -m experimentos.competencia` | V3: heurística de competencia, calidad y tiempos | 13.10 |
| `python -m experimentos.casos casos/profesora/entrada_G2_red_15_nodos.json casos/propios` | Evidencia de la base (con `--seleccion A/B`, `--variante V2` o `--variante V3 --alpha α` para las variantes) | 14 |
| `python -m experimentos.casos casos/profesora/variante_1.json casos/profesora/variante_2.json casos/profesora/variante_3.json` | Los casos de variantes de la profesora (`variante_1.json` también con `--seleccion A` o `B`) | 14.7 |
| `python -m experimentos.casos casos/control/<control>.json` (con las opciones de la sección 14.8) | Los casos de control de la segunda entrega | 14.8 |
