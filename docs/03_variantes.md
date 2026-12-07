# Variantes del proyecto — Proyecto Red (Grupo 2)

Análisis y Diseño de Algoritmos · Universidad de Caldas · Entrega final

El enunciado (§4.4) pide tres variantes obligatorias. Este documento usa la misma notación del documento de formulación ([formulacion.md](formulacion.md)) y cita sus secciones por número: la utilidad de influencia f (Definición 2), la ganancia marginal Δᵢ(S) y su cálculo en O(N) (secciones 5.5 y 5.6), el Lema 4 (f es monótona, submodular y f(∅) = 0) y el Teorema 3 (cota 1 − 1/e del voraz con solo cupo k).

- **V1: costos de participación** (implementada; issue #11).
- **V2: rondas con fallas** (formalizada e implementada; evidencia experimental en esta sección y en `resultados/variantes/v2/`).
- **V3: nodos vecinos** (formalizada y analizada en esta sección, issue #14; implementada con pruebas y experimentos, issue #15; evidencia en `resultados/variantes/v3/`).

Las figuras se generan con `python -m experimentos.figuras_variantes`.

---

## V1. Costos de participación

### V1.1 Planteamiento

En la Parte 2 cada nodo ocupa un lugar del cupo k, y todos los lugares valen lo mismo. En la variante V1 participar tiene un **costo** cᵢ distinto para cada nodo, y la ronda dispone de un **presupuesto de participación** P. El enunciado lo dice así: "versión con presupuesto de participación, no solo cupo k fijo", y agrega que la cota (1 − 1/e) "cambia de forma y debe redemostrarse o citarse en su versión correcta para cobertura con presupuesto (budgeted maximum coverage)".

Los casos de la profesora traen las dos restricciones a la vez: en el caso de 15 nodos, k = 5 y P = 24. Por eso planteamos la variante con **las dos restricciones** y separamos la teoría en dos regímenes, según cuál de ellas manda:

- cuando el cupo k no alcanza a restringir, el problema es exactamente la cobertura con presupuesto, y para ese caso citamos y aplicamos las cotas correctas;
- cuando el cupo k sí restringe, demostramos garantías más débiles y mostramos con un ejemplo que no puede haber una garantía constante para estos algoritmos.

La primera entrega ya respetaba el límite de costos, pero con el voraz por ganancia, que no tiene garantía (sección 8.4). Esta variante agrega dos algoritmos que sí la tienen.

### V1.2 Formalización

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

### V1.3 NP-dureza

**Pertenencia a NP.** La versión de decisión ("¿existe S con Σᵢ∈S cᵢ ≤ P, │S│ ≤ k y f(S) ≥ t?") es la SELECCIÓN-INF de la sección 5.7, que está en NP por la sección 7.3.

**NP-dureza.** Damos dos argumentos. El primero dice que el presupuesto no hace el problema más fácil; el segundo, que con costos el problema es difícil incluso sin grafo.

1. **Por restricción a la Parte 2.** Si todos los costos valen 1 y P = k, la restricción de costos coincide con la de cupo, y la V1 es exactamente el problema de la Parte 2, que es NP-difícil por las reducciones de las secciones 7.4 y 7.5. Lo mismo vale para el régimen de solo presupuesto: si se quiere el problema de la Parte 2 con cupo h, basta tomar cᵢ = 1, P = h y un cupo de la variante k = N que no restringe.
2. **Por restricción a la mochila 0/1.** Si el grafo no tiene aristas, W es la identidad, y por la Definición 2 la utilidad queda f(S) = Σᵥ∈S aᵥ. Con k = N, la V1 es la **mochila 0/1**: elegir objetos de valor aᵥ y peso cᵥ sin pasar la capacidad P. La mochila es NP-completa (Karp, 1972; Garey y Johnson, 1979).

El segundo argumento muestra algo que la Parte 2 no tenía: con costos, el problema es difícil aunque los nodos no se influyan entre sí. Sin aristas sí existe una programación dinámica pseudo-polinomial O(N·P), pero deja de servir apenas hay influencia, porque f deja de ser aditiva.

Además, como la V1 contiene a la Cobertura Máxima, ningún algoritmo polinomial puede garantizar más de (1 − 1/e) del óptimo salvo que P = NP (Feige, 1998). El algoritmo B de la sección V1.6 alcanza justamente esa cota.

### V1.4 Por qué fallan los voraces simples

Hay dos formas naturales de adaptar el voraz de la sección 8.2. Cada una falla en un caso donde la otra acierta.

**Voraz por ganancia** (el de la primera entrega): en cada paso toma el nodo de mayor Δᵢ(S) entre los que caben. En la **instancia 1** hay un nodo X con costo 10 y f({X}) = 10, y cinco nodos Y₁, …, Y₅ con costo 2 y utilidad 9 cada uno, sin aristas, con P = 10 y k = 5. El voraz elige X (10 > 9) y ya no cabe nada más: obtiene 10, contra un óptimo de 45 (los cinco Yⱼ). La sección 8.4 demuestra que con k fijo esta razón no baja de 1/k, pero tiende a 0 cuando k crece.

**Voraz por razón**: en cada paso toma el nodo de mayor Δᵢ(S)/cᵢ entre los que caben. Corrige la instancia 1, porque los Yⱼ tienen razón 4,5 y X tiene razón 1, así que obtiene el óptimo, 45. Pero falla en la **instancia 2**: un nodo A con costo 1 y f({A}) = 2, y un nodo B con costo P y f({B}) = P, sin aristas, con k = 2. La razón de A es 2 y la de B es 1, así que el voraz toma A y después B ya no cabe (1 + P > P). Obtiene 2, contra un óptimo de P. La razón 2/P **tiende a 0** cuando P crece, aun con k = 2 fijo.

![Figura V1.1](figuras/v1_contraejemplos.png)

*Figura V1.1. Los dos contraejemplos con P = 10. Cada voraz simple falla donde el otro acierta, y el algoritmo A, que se queda con el mejor entre el voraz por razón y el mejor nodo solo, obtiene el óptimo en los dos. Los valores se calcularon con la utilidad de influencia de ada/.*

La instancia 2 muestra qué le falta al voraz por razón: un nodo caro que, por sí solo, vale mucho. La solución más simple es comparar al final con el mejor nodo individual. Eso es el algoritmo A.

### V1.5 Algoritmo A: voraz por razón con el mejor nodo individual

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

**Hipótesis en nuestro problema.** Por el Lema 4, la utilidad de influencia es monótona, submodular y cumple f(∅) = 0. La restricción de costos es la única activa cuando k ≥ kₘₐₓ(P) (sección V1.2). Los nodos con cᵢ > P se descartaron. Falta el caso cᵢ = 0, que la cita no cubre y resolvemos aparte más abajo.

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

### V1.6 Algoritmo B: enumeración parcial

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

Las hipótesis se verifican igual que en el Teorema V1.1, con el mismo tratamiento de los nodos de costo cero. Por el resultado de Feige citado en V1.3, esta cota es la mejor posible en tiempo polinomial salvo que P = NP.

**Idea de la demostración.** Si el óptimo tiene tres nodos o menos, la línea 3 o la línea 6 lo encuentran directamente. Si tiene más, sean o₁, o₂, o₃ sus tres nodos de mayor ganancia marginal, tomados en orden voraz dentro de O. Uno de los arranques de la línea 6 es justamente G = {o₁, o₂, o₃}. Desde ahí se repite el argumento del Teorema V1.1 con la función f_G(S) = f(S ∪ G) − f(G). La diferencia está en el nodo que no cabe: como los nodos de G eran los de mayor ganancia, cualquier otro nodo de O aporta a lo sumo f(G)/3. Esa pérdida ya no se paga con la mitad del total, y la cuenta cierra en (1 − 1/e). La demostración completa está en Sviridenko (2004).

### V1.7 Cuando el cupo k también restringe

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

Por eso, en el régimen mixto, la calidad real de los algoritmos se evalúa con experimentos (sección V1.10).

### V1.8 Algoritmo exacto de referencia

La fuerza bruta de la sección 8.1 ya contempla las dos restricciones: revisa todos los grupos de tamaño 1 a k y descarta los que pasan de P. Su tiempo es

$$
T_{FB}(N, k) = O\left( N k \sum_{j=0}^{k} \binom{N}{j} \right)
$$

y es el juez contra el que se miden los algoritmos A y B. En el régimen de solo presupuesto, el tamaño máximo que vale la pena revisar es kₘₐₓ(P) y no k.

### V1.9 Resumen

| Algoritmo | Tiempo | Garantía si k ≥ kₘₐₓ(P) | Garantía si k < kₘₐₓ(P) |
|---|---|---|---|
| Voraz por ganancia (primera entrega) | O(N²·k) | ninguna constante (sección 8.4) | 1/k |
| Voraz por razón, solo | O(N²·k) | ninguna (instancia 2: 2/P → 0) | ninguna |
| **A**: voraz por razón + mejor nodo | O(N²·k) | ½(1 − 1/e) ≈ 0,316 (Teorema V1.1) | 1/k (Teorema V1.4) |
| **B**: enumeración parcial | O(N⁵·k) | 1 − 1/e ≈ 0,632 (Teorema V1.2), la mejor posible | 1/⌈k/3⌉ (Teorema V1.4); exacto si k ≤ 3 |
| Fuerza bruta | O(N·k·Σⱼ≤ₖ C(N, j)) | exacto | exacto |

Todos los números de los ejemplos de esta sección se comprobaron con la fuerza bruta (pruebas en `tests/test_variantes.py`). La validación experimental está en la sección siguiente.

### V1.10 Validación experimental

El código está en `ada/variantes/costos.py` y los experimentos se reproducen con `python -m experimentos.variantes` (menos de un minuto). Las gráficas y los CSV quedan en `resultados/variantes/`.

**Tiempo del algoritmo A.** Con k = 10 y grafo completo, para N = 50, 100, 200, 300, 400 y 600, el tiempo crece de 1,7 ms a 0,3 s. El cociente entre el tiempo medido y c·N²·k queda entre 0,90 y 1,21: el crecimiento es el que predice T_A = O(N²·k). La leve subida en N = 600 es el mismo efecto de la memoria caché que se observa en el voraz de la solución base (sección 10.2 del documento de formulación).

![Tiempo del algoritmo A](../resultados/variantes/tiempo_A.png)

*Figura V1.2. Algoritmo A: tiempo medido contra c·N²·k (izquierda) y cociente medido/predicho (derecha).*

**Tiempo del algoritmo B.** Con k = 5, para N = 10, 14, 18, 22, 26 y 30, el tiempo crece de 3 ms a 0,6 s, y el cociente contra c·C(N, 3)·N²·k queda entre 0,91 y 1,29, cada vez más cerca de una constante a medida que N crece. Al multiplicar N por 3 (de 10 a 30), el tiempo se multiplica por más de 200: es el crecimiento polinomial de grado alto que anticipa T_B = O(N⁵·k), y la razón por la que B solo se usa con N pequeño.

![Tiempo del algoritmo B](../resultados/variantes/tiempo_B.png)

*Figura V1.3. Algoritmo B: tiempo medido contra c·C(N, 3)·N²·k (izquierda) y cociente medido/predicho (derecha).*

**Calidad.** Comparamos el voraz por ganancia de la primera entrega, el algoritmo A y el algoritmo B contra el óptimo por fuerza bruta en 600 instancias de 7 a 11 nodos con densidades entre 0,3 y 0,9: 300 donde el cupo no restringe y 300 donde sí (k entre 2 y 7).

| Régimen | Algoritmo | Peor razón | Razón media | Óptimo exacto |
|---|---|---|---|---|
| El cupo no restringe | Voraz por ganancia | 0,698 | 0,963 | 64 de 300 |
| | Algoritmo A | 0,857 | 0,991 | 141 de 300 |
| | Algoritmo B | 0,990 | 1,000 | 296 de 300 |
| El cupo restringe | Voraz por ganancia | 0,746 | 0,984 | 156 de 300 |
| | Algoritmo A | 0,655 | 0,916 | 36 de 300 |
| | Algoritmo B | 0,932 | 0,999 | 285 de 300 |

![Calidad contra el óptimo](../resultados/variantes/calidad.png)

*Figura V1.4. Utilidad de cada algoritmo dividida por la óptima. Izquierda: el cupo no restringe, con las cotas de A y B. Derecha: el cupo restringe.*

Tres conclusiones:

1. **Ninguna instancia viola su cota.** Cuando el cupo no restringe, A nunca baja de 0,316 y B nunca de 0,632; de hecho quedan muy por encima. Cuando restringe, el producto (razón de A)·k nunca baja de 1,34 (la cota pide 1), y B nunca baja de 1/⌈k/3⌉.
2. **Cuando manda el presupuesto, la teoría se nota.** El voraz por ganancia, que no tiene garantía, es el peor de los tres (0,698), A lo mejora (0,857) y B es casi exacto: encuentra el óptimo en 296 de 300 instancias.
3. **Cuando el cupo restringe, A pierde frente al voraz por ganancia** (0,655 contra 0,746, y óptimo en solo 36 instancias). Es lo que anticipa la sección V1.7: si el cupo es la restricción escasa, elegir por ganancia por unidad de costo desperdicia lugares en nodos baratos de poco valor, como en el ejemplo donde A llega a 1/k. B sigue siendo el mejor, porque enumerar los grupos de tres le permite recuperarse.

**Recomendación de uso.** Calcular kₘₐₓ(P) antes de elegir. Si k ≥ kₘₐₓ(P), usar B cuando N es pequeño (N ≤ 50 en la implementación) y A cuando N es grande. Si k < kₘₐₓ(P), usar B si N lo permite; si no, conviene comparar A con el voraz por ganancia y quedarse con el mejor de los dos, porque ninguno domina al otro. En el caso de 15 nodos de la profesora, que está en este segundo régimen, el voraz por ganancia obtiene el óptimo (436,74 en las tres rondas), y A y B quedan a menos del 0,3 % (435,32 y 435,75).

### V1.11 Evidencia por caso

El caso de la profesora y los casos propios se resolvieron con los tres algoritmos de selección. La evidencia de cada uno está en `resultados/casos/<caso>/` (voraz por ganancia), `<caso>__A/` y `<caso>__B/`, con los mismos archivos que la solución base. Se regenera así:

```
python -m experimentos.casos casos/profesora casos/propios --seleccion A
python -m experimentos.casos casos/profesora casos/propios --seleccion B
python -m experimentos.tabla_v1
```

El último comando junta las tres versiones de cada caso en `resultados/variantes/v1_casos.csv`.

**Qué agrega la evidencia de A y B.** En cada ronda, `resultado.json` guarda el bloque `garantia_v1`, con k, kₘₐₓ(P) (calculado sobre los candidatos de esa ronda, es decir, los nodos con saldo), el régimen y la cota de la tabla V1.9. `verificacion.csv` agrega una fila por ronda, `garantía V1 (f(S) ≥ cota · OPT)`:

- Si el caso es pequeño y hay óptimo, la fila comprueba la cota y muestra la razón f(S)/OPT.
- Si no hay óptimo, la fila indica que la cota la asegura el teorema pero no se pudo comprobar.

La traza de selección lista los nodos en el orden en que entraron al grupo, con su ganancia marginal, la utilidad acumulada y el costo acumulado. En B entran primero los tres nodos del mejor grupo inicial y después los que agrega el voraz por razón. En A, si gana el mejor nodo solo, la traza tiene un único paso. La columna `candidatos_evaluados` queda vacía, porque A compara dos soluciones completas y B prueba muchos arranques, así que no hay un único conjunto de candidatos por paso.

En la tabla, cada razón es f(S) sumada sobre las rondas, dividida por la suma de los óptimos de cada ronda. La peor ronda es la que se compara con la cota entre paréntesis:

| Caso | N | k | Régimen | Razón: ganancia | Razón: A | Razón: B | Peor ronda de A (cota) | Peor ronda de B (cota) | Selección de B |
|---|---|---|---|---|---|---|---|---|---|
| Profesora (15 nodos) | 15 | 5 | mixto | 1,000 | 0,997 | 0,998 | 0,997 (0,200) | 0,998 (0,500) | 75 ms |
| propio_01_basico | 10 | 3 | mixto | 0,947 | 0,911 | 1,000 | 0,911 (0,333) | 1,000 (exacto) | 1,8 ms |
| propio_02_como_profesora | 15 | 5 | mixto | 0,998 | 0,994 | 0,998 | 0,990 (0,200) | 0,996 (0,500) | 94 ms |
| propio_05_costos_restrictivos | 12 | 5 | solo presupuesto | 0,836 | 0,921 | 1,000 | 0,841 (0,316) | 1,000 (0,632) | 0,1 ms |
| propio_06_tope_agotado | 8 | 3 | mixto (rondas 1-2) y solo presupuesto (3-4) | 1,000 | 0,986 | 1,000 | 0,958 (0,333) | 1,000 (exacto) | 0,4 ms |
| propio_07_sin_aristas | 10 | 4 | mixto | 1,000 | 0,948 | 1,000 | 0,948 (0,250) | 1,000 (0,500) | 3,6 ms |
| propio_08_presupuesto_cero | 8 | 3 | solo presupuesto | 0,889 | 0,929 | 1,000 | 0,929 (0,316) | 1,000 (exacto) | 0,4 ms |
| propio_10_presupuestos_distintos | 10 | 4 | mixto (con A, una ronda es solo presupuesto) | 0,991 | 0,970 | 1,000 | 0,940 (0,250) | 1,000 (0,500) | 2,4 ms |

Tres casos no tienen razón en la tabla:

- **propio_03_mediano (N = 40, k = 6) y propio_04_grande (N = 150, k = 10)** son demasiado grandes para la fuerza bruta.
  - En el primero, f(S) suma 963,87 con el voraz por ganancia, 924,60 con A y 963,87 con B, y la selección de B tarda 4,1 s.
  - En el segundo, el voraz obtiene 5 322,01 y A 5 042,21. B no se ejecuta, porque C(150, 3) = 551 300 grupos pasa el límite de 20 000.
- **propio_09_nadie_cabe:** ningún nodo cabe en P, y los tres algoritmos devuelven el grupo vacío, que es el óptimo.

Lo que muestra la evidencia:

1. **Ninguna ronda viola su cota**, y la fila de verificación lo comprueba en cada ronda con óptimo. Las razones quedan muy por encima de la cota: la peor de A es 0,841, frente a una cota de 0,316.
2. **Es lo mismo que en los experimentos de la sección V1.10.**
   - Donde manda el presupuesto (propio_05 y propio_08), el voraz por ganancia es el peor (0,836 y 0,889), A lo mejora (0,921 y 0,929) y B obtiene el óptimo.
   - En el régimen mixto, A queda por debajo del voraz por ganancia en todos los casos con óptimo.
   - B tiene la mejor razón (sola o empatada) en todos los casos menos en el de la profesora, donde queda 0,2 % por debajo del voraz por ganancia.
3. **El precio de B es el tiempo.** En el caso de la profesora, la selección de B tarda 75 ms en las tres rondas, contra 0,4 ms de A. Con N = 40 tarda 4 s, y con N = 150 no se ejecuta.

**Cuidado al comparar totales.** El óptimo de cada ronda se calcula con los candidatos que dejó ese mismo algoritmo, y esos candidatos dependen de cuánto presupuesto gastó en las rondas anteriores. Por eso la suma de óptimos (columna `optimo_rondas` del CSV) es distinta para cada algoritmo, y no mide el óptimo conjunto de las T rondas.

En propio_06, B es óptimo en todas las rondas y suma 174,63, mientras que A suma 182,09. La diferencia está en la primera ronda:

- A elige {N01, N06, N07}, que vale 61,66, por debajo del óptimo de esa ronda (64,35).
- Al hacerlo, conserva con saldo a N02, N03 y N04 para la ronda 2 (64,35) y a N05 y N08 para la ronda 3 (56,08).
- B, en cambio, gasta esos nodos al principio y en la ronda 3 solo le quedan N01 y N07 (47,04).

Es la política miope de la solución base y de la V2: cada ronda se optimiza por separado, y ser óptimo en cada ronda no garantiza el mejor total.

### V1.12 Caso de la profesora para V1

El caso `casos/profesora/variante_1.json` plantea la V1 como cobertura con presupuesto (*budgeted maximum coverage*): 10 nodos, cada uno con un costo y una lista de elementos que cubre, y un presupuesto W = 12. Se pide el grupo S con Σ_{i∈S} cᵢ ≤ W que cubra más elementos distintos, sin cupo k, sin rondas y sin reparto. Es la formalización de la sección V1.2 con f = cobertura (monótona y submodular, Lema 1) y k = N, así que el régimen es solo presupuesto (k = 10 ≥ kₘₐₓ(12) = 5) y valen las cotas ½(1 − 1/e) para A y 1 − 1/e para B.

| Selección | Grupo | Costo | Elementos cubiertos |
|---|---|---|---|
| Voraz por ganancia | N05, N01, N08, N02 | 12 | 12 |
| Algoritmo A | N01, N08, N05, N02 | 12 | 12 |
| Algoritmo B | N01, N02, N05, N08 | 12 | 12 |
| Óptimo (los 2¹⁰ grupos) | N01, N02, N05, N08 (único) | 12 | 12 |

Los tres llegan al único óptimo, que cubre los 12 elementos del caso. La evidencia está en `resultados/casos/variante_1/`, `variante_1__A/` y `variante_1__B/`.

### Referencias de la variante V1

- Feige, U. (1998). A threshold of ln n for approximating set cover. *Journal of the ACM*, 45(4), 634–652.
- Garey, M. R. y Johnson, D. S. (1979). *Computers and Intractability: A Guide to the Theory of NP-Completeness*. W. H. Freeman.
- Karp, R. M. (1972). Reducibility among combinatorial problems. En R. E. Miller y J. W. Thatcher (Eds.), *Complexity of Computer Computations* (pp. 85–103). Plenum Press.
- Khuller, S., Moss, A. y Naor, J. (1999). The budgeted maximum coverage problem. *Information Processing Letters*, 70(1), 39–45.
- Krause, A. y Guestrin, C. (2005). *A note on the budgeted maximization of submodular functions* (CMU-CALD-05-103). Carnegie Mellon University.
- Kulik, A., Shachnai, H. y Tamir, T. (2009). Maximizing submodular set functions subject to multiple linear constraints. En *Proceedings of the 20th ACM-SIAM Symposium on Discrete Algorithms (SODA)*, 545–554.
- Sviridenko, M. (2004). A note on maximizing a submodular set function subject to a knapsack constraint. *Operations Research Letters*, 32(1), 41–43.
- Tang, J., Tang, X., Lim, A., Han, K., Li, C. y Yuan, J. (2021). Revisiting modified greedy algorithm for monotone submodular maximization with a knapsack constraint. *Proceedings of the ACM on Measurement and Analysis of Computing Systems*, 5(1), 1–22.

---

## V2. Rondas con fallas

### V2.1 Modelo y supuestos

La variante repite la selección y el reparto durante T rondas. Al comienzo de cada ronda algunos nodos pueden estar temporalmente fuera de servicio. Para que el modelo sea reproducible y verificable, fijamos estos supuestos:

- Cada nodo falla en cada ronda con la misma probabilidad p ∈ [0, 1]. Los eventos de falla son independientes entre nodos y entre rondas.
- Las fallas se generan y se conocen **antes** de elegir participantes en esa ronda. Un nodo caído no puede participar en esa ronda, pero se recupera al comienzo de la siguiente; no hay fallas permanentes.
- La realización de fallas es exógena: las decisiones del algoritmo no cambian las probabilidades ni los resultados de falla. Se usa una semilla fija para repetir una ejecución.
- El presupuesto de ruido Rᵢ pertenece al nodo y se acumula durante todas las rondas. Solo se descuenta la asignación xᵢᵗ cuando el nodo participa y recibe ruido; una falla no consume presupuesto.
- En cada ronda se mantienen las restricciones del caso base: a lo sumo k participantes, costo de participación total a lo sumo P, presupuesto de ruido repartido a lo sumo B y asignación de cada nodo no mayor que su saldo Rᵢ restante.

Estos son supuestos del modelo de esta variante, no propiedades dadas por el formato original del caso. Si se cambia, por ejemplo, a fallas permanentes o probabilidades distintas por nodo, deben cambiar también el generador, la entrada y los experimentos.

### V2.2 Formalización

**Tamaño de entrada.** N es el número de nodos; T es el número de rondas; k es el cupo por ronda. La matriz W de influencia tiene N² entradas en la representación usada por el código. B, P y los presupuestos Rᵢ son valores de entrada; el reparto con montículo depende además del valor entero B.

**Entrada.** El grafo de influencia W, las utilidades aᵢ, los costos cᵢ, los saldos iniciales Rᵢ, los parámetros T, k, B, P, la probabilidad de falla p y una semilla s.

**Proceso aleatorio.** Para cada ronda t y nodo i se obtiene una variable Xᵢᵗ ∈ {0,1}, donde Xᵢᵗ = 1 significa que i está disponible y Pr[Xᵢᵗ = 1] = 1 − p. Las variables son mutuamente independientes. La disponibilidad es Aₜ = {i : Xᵢᵗ = 1}. Con el saldo rᵢᵗ = Rᵢ − Σₛ<t xᵢˢ, los candidatos de la ronda son Cₜ = Aₜ ∩ {i : rᵢᵗ > 0}.

**Salida.** Para cada ronda t, un conjunto Sₜ ⊆ Cₜ y una asignación entera xᵗ = (xᵢᵗ)ᵢ∈Sₜ. También se reportan las fallas observadas, trazas, utilidades, tiempos y verificaciones por ronda.

**Objetivo.** Maximizar la utilidad conjunta total esperada, E[Σₜ₌₁ᵀ f(Sₜ)], bajo la política de decisiones descrita abajo. La expectativa es sobre las fallas. f es la utilidad de influencia definida en la formulación base. La utilidad de reparto Σᵢ∈Sₜ uᵢ(xᵢᵗ) se reporta como métrica adicional, igual que en la solución base; no se suma al objetivo de selección.

**Restricciones por ronda y globales.** Para cada t: |Sₜ| ≤ k, Σᵢ∈Sₜ cᵢ ≤ P, Σᵢ∈Sₜ xᵢᵗ ≤ B, xᵢᵗ ∈ ℤ≥0, xᵢᵗ ≤ rᵢᵗ, y Sₜ ⊆ Aₜ. Globalmente, Σₜ:i∈Sₜ xᵢᵗ ≤ Rᵢ para cada nodo i.

### V2.3 Política y algoritmo

La política es miope y causal: solo usa la historia observada hasta la ronda actual y la disponibilidad de esta ronda; no conoce fallas futuras ni reserva presupuesto para ellas. En cada ronda:

1. Generar Aₜ con el generador Bernoulli y la semilla configurada; registrar los nodos caídos y disponibles.
2. Formar Cₜ descartando nodos caídos y nodos sin saldo de ruido.
3. Ejecutar el voraz de selección por ganancia marginal sobre Cₜ, respetando k y P. Cada evaluación usa la utilidad de influencia f.
4. Para los seleccionados, ejecutar el voraz óptimo con montículo del reparto sobre las utilidades cóncavas con tope en el saldo rᵢᵗ.
5. Verificar las restricciones de la ronda y actualizar rᵢᵗ₊₁ = rᵢᵗ − xᵢᵗ. Los nodos caídos no gastan ruido y pueden volver a participar en rondas posteriores.

Si todos fallan o no queda ningún candidato factible, Sₜ = ∅ y xᵗ = 0; se registra una ronda vacía sin consumir presupuesto.

### V2.4 Complejidad

En una ronda, el generador de fallas y el filtrado de candidatos cuestan O(N). Hay a lo sumo k pasos del voraz; cada paso examina a lo sumo N candidatos y una ganancia de influencia cuesta O(N), por lo que la selección cuesta O(N²k). El reparto con montículo entre a lo sumo k participantes cuesta O(k + B log(k + 1)). La verificación y actualización cuestan O(Nk + N), que no domina la selección. Por tanto:

$$
T_{V2}(N,T,k,B) = O\!\left(T(N^2k + B\log(k+1))\right).
$$

La matriz W ocupa O(N²) memoria. La traza almacena O(TN + Tk + TB) registros si se guardan todos los eventos de disponibilidad, selección y reparto unidad por unidad; sin conservar la traza completa, el espacio de trabajo adicional es O(N).

### V2.5 Garantías y límites

Condicionado a la historia y a la disponibilidad de la ronda t, el voraz por ganancia elige como primer nodo el de mayor utilidad individual entre los que caben en el saldo de costos y ruido. Si Oₜ es una solución óptima factible para **ese estado de una ronda**, cada o ∈ Oₜ cabe individualmente, y por submodularidad y monotonía f(Oₜ) ≤ Σₒ∈Oₜ f({o}) ≤ k·maxₒ∈Oₜ f({o}). El voraz conserva ese mejor primer nodo, así que f(Sₜ) ≥ f(Oₜ)/k (caso trivial si f(Oₜ)=0). Al tomar esperanza, la misma desigualdad vale respecto de la suma de los óptimos por estado realizado.

Esta garantía es de **una ronda, con el estado ya observado**. Si en una ronda el presupuesto de costos no restringe, se conserva la cota estándar (1 − 1/e) del voraz bajo cupo. Cuando el presupuesto de costos también puede restringir, no se transfiere esa cota y usamos la cota 1/k demostrada arriba. Tampoco afirmamos una cota frente al óptimo de una política dinámica que planifique conjuntamente todas las rondas; la política miope no optimiza ese problema estocástico global. La falla puede dejar una ronda vacía, pero no invalida la factibilidad ni la garantía condicionada de las rondas con disponibilidad observada.

La condición precisa para conservar la cota (1 − 1/e) es que, en la ronda observada, **todo** grupo de hasta k candidatos cumpla el presupuesto de costos; equivalentemente, la suma de los k costos más altos entre los candidatos (o de todos si hay menos de k) no supera P. Si esta condición no se cumple, la restricción de costos sí puede excluir grupos del proceso y aquí solo afirmamos la cota 1/k. En particular, basta con p=0 para que haya rondas sin fallas, pero p=0 por sí solo no elimina la restricción de costos.

**NP-dureza.** La V2 es NP-difícil porque contiene como caso particular la selección de la Parte 2: fijando p=0 y T=1 se obtiene exactamente una ronda sin fallas, que es la Parte 2. Como esa selección es NP-difícil por las reducciones de las secciones 7.4 y 7.5 de `formulacion.md`, V2 también lo es.

### V2.6 Reproducibilidad y evidencia

El parámetro p y la semilla forman parte de `resultado.json`. Por ronda se guardan nodos caídos, disponibles, candidatos con saldo, orden elegido, ganancia marginal, reparto, verificaciones y tiempo con `time.perf_counter`. La selección puede combinarse con la V1 (`--seleccion A` o `B`). `experimentos.casos` genera además `disponibilidad.csv`, con estado, saldo, selección y falla por nodo y ronda. Las pruebas cubren p = 0 (equivalencia con la solución base), p = 1 (todas las rondas vacías), y la ausencia de nodos caídos en la selección y el respeto de presupuestos.

Los experimentos de tiempo usan la mediana de cinco ejecuciones, sin óptimo por fuerza bruta. Se varía N en seis tamaños con T = 4, y T en seis tamaños con N = 60; k = min(6, N), B = 20 y p = 0.2. La curva teórica se escala por la mediana de t/T(N²k + B log₂(k+1)). Cada barrido tiene al menos cinco tamaños, según el criterio de la entrega.

| N, T=4 | Tiempo mediano (ms) |
|---:|---:|
| 20 | 0,43 |
| 30 | 0,76 |
| 40 | 1,24 |
| 50 | 1,78 |
| 60 | 2,49 |
| 80 | 3,43 |

| T, N=60 | Tiempo mediano (ms) |
|---:|---:|
| 1 | 0,66 |
| 2 | 1,20 |
| 4 | 2,49 |
| 8 | 5,02 |
| 12 | 7,31 |
| 16 | 9,89 |

La utilidad se estima sobre 30 semillas pareadas, con el mismo caso (N = 15, T = 5) para cada p. La desviación es poblacional. Al variar p, las mismas semillas permiten comparar escenarios.

| p | Utilidad conjunta media | Desviación estándar |
|---:|---:|---:|
| 0,0 | 654,763 | 0,000 |
| 0,2 | 637,813 | 9,063 |
| 0,4 | 604,744 | 19,350 |
| 0,6 | 505,308 | 38,986 |
| 0,8 | 327,735 | 58,566 |
| 1,0 | 0,000 | 0,000 |

Los datos y gráficas se regeneran con `python -m experimentos.rondas` y quedan en `resultados/variantes/v2/` (`variaN.csv/.png`, `variaT.csv/.png`, `calidad_falla.csv/.png`).

### V2.7 Caso de la profesora para V2

El caso `casos/profesora/variante_2.json` trae los nodos caídos de cada ronda fijados en la entrada, en vez de generarlos con una probabilidad. Es la misma formalización de la sección V2.2 con Aₜ conocido de antemano, f = cobertura de los elementos de cada nodo, |S| ≤ k = 4, sin costos de participación, B = 15 por ronda, un presupuesto total por nodo (1 para N01–N04 y 3 para los demás) y la utilidad de cada nodo dada en tabla. Las tablas son crecientes y cóncavas, así que el reparto voraz de cada ronda sigue siendo óptimo (Teorema 1), y sin costos el voraz de selección conserva (1 − 1/e) frente al óptimo de cada ronda.

| Ronda | Caídos | Selección | f(S) | Óptimo de la ronda | Reparto | U(x) |
|---|---|---|---|---|---|---|
| 1 | N09, N10 | N01, N02, N03, N04 | 30 | 30 | 1 unidad a cada uno (su tope) | 30 |
| 2 | N01–N04, N10 | N05, N06, N07, N08 | 14 | 14 | 3 a cada uno | 232 |
| 3 | N01–N04 | N10, N09 | 7 | 7 | 3 a cada uno | 127 |

En total se cubren los 51 elementos del caso y U = 389. En la ronda 3 solo hay dos candidatos: N05–N08 gastaron todo su presupuesto en la ronda 2. En las rondas 1 y 3 sobra presupuesto de ruido porque los topes de los elegidos no permiten gastarlo. La evidencia está en `resultados/casos/variante_2/`.

### V2.8 Políticas de gasto del presupuesto total

La guía pide comparar dos formas de gastar un presupuesto **total** B en T rondas con fallas de probabilidad q. Con `politica=None` (lo de las secciones anteriores) B es el presupuesto de *cada* ronda. Con una política, B es el total y cada ronda t recibe

$$
\text{asignado}_t = \text{base}_t + \text{arrastre}_{t-1}, \qquad \text{arrastre}_t = \text{asignado}_t - \text{gastado}_t,
$$

con arrastre₀ = 0. El reparto de la ronda usa `asignado_t` en lugar de B; los topes por nodo y la selección no cambian.

| Política | base_t | Resto de la división entera |
|---|---|---|
| Uniforme | ⌊B/T⌋ | a la última ronda |
| Concentrado al inicio | ⌊B·(T − t + 1) / (T(T+1)/2)⌋ (pesos T, T−1, …, 1) | a la ronda 1 |

En las dos Σ base_t = B (se verifica en cada ejecución), así que lo gastado nunca pasa de B. Una ronda puede gastar menos de lo asignado porque faltan candidatos (fallas, saldos agotados) o porque los topes de los elegidos no dejan gastar más; eso pasa a la ronda siguiente. Lo que sobra en la última ronda ya no se puede usar.

**Complejidad.** Sea τ el costo de evaluar *una* ganancia marginal de la utilidad conjunta; con influencia sobre el grafo τ = O(N), porque se recorren los N nodos. Por ronda: generar fallas y filtrar candidatos O(N); selección, a lo sumo k pasos × N candidatos × τ = O(N·k·τ); reparto con montículo, O(k + bₜ log k) con bₜ las unidades que realmente se entregan; verificar y actualizar saldos O(N + k). Cada unidad se entrega una sola vez en toda la ejecución, así que Σ bₜ ≤ B y

$$
T(n) = O\big(T(Nk\tau + N) + B\log k\big) \subseteq O\big(T(Nk\tau + N + B\log N)\big).
$$

La segunda forma es la cota gruesa (cada ronda "paga" todo B). Con τ = O(N) queda O(T(N²k + B log k)), el mismo orden que sin política: el arrastre cuesta O(1) por ronda. La deducción está también en el docstring de `ada/variantes/rondas.py`.

**Ejecución.** `python -m experimentos.casos <caso> --variante V2 --politica uniforme|concentrado --probabilidad-falla q --semilla-fallas s`. La evidencia va a `resultados/casos/<nombre>__V2_<politica>_q<q>_s<semilla>/` y trae `presupuesto_rondas.csv` (base, arrastre recibido, asignado, gastado y arrastrado por ronda), además de los archivos de V2. La consola imprime esas mismas cifras por ronda.

**Experimento** (`python -m experimentos.politicas`, resultados en `resultados/variantes/v2/politicas_*`). Caso sintético de N = 15, T = 5, k = 6, B = 60 en total y presupuesto total por nodo 12, con 40 semillas iguales para las dos políticas:

| q | U uniforme | U concentrado | Sin gastar (unif. / conc.) |
|---|---|---|---|
| 0,0 | 339,5 | 322,1 | 0 / 0 |
| 0,2 | 330,5 | 313,9 | 0 / 0 |
| 0,4 | 325,8 | 309,6 | 0 / 0 |
| 0,6 | 300,1 | 286,3 | 0 / 0 |
| 0,8 | 221,2 | 214,7 | 2,0 / 0,6 |
| 0,9 | 144,0 | 143,5 | 7,6 / 4,6 |

La utilidad conjunta f es casi idéntica (la selección no depende de la política); la diferencia está en U. Con q bajo el gasto uniforme rinde alrededor de 5 % más: la utilidad de cada ronda es cóncava en lo que se reparte en *esa* ronda, y repartir parejo entre rondas aprovecha mejor esa concavidad que gastar mucho al inicio. Con q alto el concentrado deja menos presupuesto sin gastar, porque gasta más cuando todavía hay nodos disponibles, y la ventaja del uniforme casi desaparece. Es un resultado de estas instancias y esta utilidad (aᵢ·ln(1+x)); no se afirma para otras utilidades.

**Tiempo.** Con N entre 20 y 80 (T = 4) y T entre 1 y 16 (N = 60), 5 repeticiones por punto, el cociente tiempo/T(n) queda estable al variar T (2,8·10⁻⁸ s por unidad, entre 2,8 y 3,0·10⁻⁸). Al variar N baja de 4,6·10⁻⁸ a 2,5·10⁻⁸ y se aplana desde N = 60: con N pequeño pesan más los costos fijos de cada ronda (que T(n) no modela), así que el crecimiento medido es algo menor que cuadrático al principio y converge al orden teórico.

---

## V3. Efecto de los nodos vecinos

### V3.1 Planteamiento y elección del modelo

En la Parte 1 cada nodo aprovecha solo su propio presupuesto de ruido: la utilidad de un reparto es Σᵢ uᵢ(xᵢ). En la variante V3 los nodos forman un grafo y el presupuesto que recibe un nodo también le sirve un poco a sus vecinos. El enunciado no fija la forma de ese efecto, así que la decidimos aquí. Comparamos tres modelos posibles:

| Modelo | Utilidad del reparto | ¿Separable? | Consecuencia |
|---|---|---|---|
| (a) Efecto sobre la entrada | Σᵢ uᵢ(xᵢ + α·Σⱼ wᵢⱼ xⱼ) | No | El problema cambia de verdad: hay que reanalizar el voraz |
| (b) Efecto sobre la utilidad | Σᵢ [uᵢ(xᵢ) + α·Σⱼ wᵢⱼ uⱼ(xⱼ)] | Sí | Se reordena como Σⱼ (1 + α·Σᵢ wᵢⱼ)·uⱼ(xⱼ): es la Parte 1 con otros coeficientes, y no agrega nada |
| (c) Interferencia (α < 0) | igual que (a), con α negativo | No | La entrada puede quedar negativa, ln(1 + y) deja de estar definido y se pierde la monotonía (sección V3.11) |

**Elegimos el modelo (a)**, que es el que sugiere el issue y el único de los tres que es a la vez un problema nuevo y bien definido. Lo fijamos con estos supuestos:

- **Quiénes son vecinos.** Usamos el mismo grafo de influencia de la Parte 2: j es vecino de i si wᵢⱼ > 0, y wᵢⱼ mide la fuerza del efecto. Así no hace falta ningún dato nuevo en el formato de la profesora. Con pesos 0/1 el modelo es el de vecindad simple.
- **Solo entre participantes.** Como en la Parte 1, solo reciben ruido y solo cuentan en la utilidad los nodos de S. Un nodo que no participa en la ronda no entrena, así que no aporta utilidad aunque tenga vecinos con presupuesto.
- **El efecto no gasta presupuesto.** La restricción xᵢ ≤ rᵢ y el saldo acumulado de cada nodo se aplican a lo que el nodo recibe directamente, xᵢ, no a lo que le llega de sus vecinos.
- **Rango de α.** La teoría vale para todo α ≥ 0. Los experimentos usan α ∈ [0, 1], que corresponde a "mueve un poco la utilidad de sus vecinos": el efecto de un vecino nunca pesa más que el presupuesto propio.
- **La selección no cambia.** La Parte 2 (qué nodos participan) sigue usando la utilidad de influencia f. La V3 solo cambia el reparto de la Parte 1 dentro de cada ronda.

Si la profesora define otro efecto, hay que rehacer las secciones V3.3 a V3.7 con ese modelo; lo demás se mantiene.

### V3.2 Formalización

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

Con α = 0 se tiene y = x, y el programa es exactamente el de la sección 4.4 de la formulación. La V3 es una generalización de la Parte 1.

**Problema de T rondas.** Igual que en la solución base: en cada ronda se elige S con el voraz de influencia, se resuelve el programa anterior con los saldos rᵢ de esa ronda y se descuenta xᵢ del saldo de cada nodo. La utilidad de reparto que se reporta es Σₜ U_α(xᵗ).

### V3.3 ¿Sigue siendo separable y cóncava?

**Lema V3.1 (concavidad sin separabilidad).** Sobre los reales, U_α es cóncava en x para todo α ≥ 0. Si α > 0 y algún wᵢⱼ > 0 entre participantes, U_α no es separable.

**Demostración.** Cada término aᵢ ln(1 + yᵢ) es una función cóncava compuesta con la función lineal x ↦ (Mx)ᵢ, y esa composición es cóncava; la suma de cóncavas es cóncava. Para la separabilidad basta mirar la derivada cruzada:

$$
\frac{\partial^2 U_\alpha}{\partial x_j\, \partial x_l} = -\sum_i \frac{a_i\, M_{ij}\, M_{il}}{(1 + y_i)^2}
$$

Si wⱼₗ > 0, el término i = j vale −aⱼ·αwⱼₗ/(1 + yⱼ)² < 0, y ningún término es positivo, así que la derivada cruzada no es cero. Una función separable tiene todas sus derivadas cruzadas iguales a cero. ∎

La concavidad se conserva, pero la separabilidad no, y la demostración de la Parte 1 depende de las dos. En el Teorema 1 de la formulación (argumento de intercambio), los pasos 1 y 3 usan que la ganancia de la siguiente unidad de j, gⱼ(xⱼ + 1), depende solo de xⱼ. En la V3 la ganancia de j depende de todo x: cuando un vecino recibe una unidad, la ganancia de j cambia aunque xⱼ no cambie. Por la misma razón falla el Lema 3, porque los demás pares del montículo dejan de estar al día después de cada unidad. El voraz de la Parte 1 puede dejar de ser óptimo, y la sección V3.4 muestra que efectivamente deja de serlo.

Lo que sí se conserva es una propiedad que hace el papel de la submodularidad del Lema 4, ahora sobre vectores enteros. Escribimos eⱼ para el vector con un 1 en la posición j y

$$
\Delta_j(x) = U_\alpha(x + e_j) - U_\alpha(x) = \sum_i a_i \Bigl[\ln\bigl(1 + y_i + M_{ij}\bigr) - \ln\bigl(1 + y_i\bigr)\Bigr]
$$

para la ganancia de darle una unidad más a j. Solo los términos de j y de sus vecinos son distintos de cero, así que Δⱼ se calcula en O(1 + d).

**Lema V3.2 (monotonía y rendimientos decrecientes).** Para α ≥ 0:

1. U_α(0) = 0 y Δⱼ(x) > 0 para todo x y todo j: la utilidad crece con cada unidad.
2. Si x ≤ x′ componente a componente, entonces Δⱼ(x′) ≤ Δⱼ(x) para todo j.

**Demostración.** (1) Con x = 0 todas las entradas yᵢ valen 0 y ln 1 = 0. Como Mⱼⱼ = 1 > 0, el término i = j de Δⱼ es positivo, y los demás son ≥ 0 porque Mᵢⱼ ≥ 0 y ln crece. (2) Como M ≥ 0, x ≤ x′ implica y ≤ y′. Para m ≥ 0 la diferencia ln(1 + y + m) − ln(1 + y) = ln(1 + m/(1 + y)) baja cuando y sube. Cada término de Δⱼ(x′) es entonces menor o igual que el correspondiente de Δⱼ(x). ∎

Una función con estas dos propiedades se llama **monótona y DR-submodular** sobre la red de enteros (*diminishing returns*; Soma y Yoshida, 2018). Es la misma idea que la submodularidad de la Parte 2: una unidad vale menos cuanto más presupuesto hay ya repartido. La sección V3.7 usa esta propiedad para dar una garantía al voraz.

### V3.4 Contraejemplo: el voraz por unidades deja de ser óptimo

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

### V3.5 Alternativas consideradas

| Alternativa | Idea | Tiempo por ronda | Garantía | Uso |
|---|---|---|---|---|
| Voraz de la Parte 1 "ciego" | Repartir ignorando a los vecinos (como si α = 0) y evaluar con U_α | O(k′ + B log k′) | Ninguna para α > 0 | Línea base para medir cuánto se pierde |
| **Voraz V3 perezoso** | Unidad por unidad, con la ganancia real Δⱼ, y montículo con reevaluación perezosa | O(k′d + B·k′·(d + log k′)) en el peor caso; O(k′ + B log k′) con α = 0 | **(1 − 1/e)** (Teorema V3.1) | **Algoritmo principal** |
| Voraz V3 ingenuo | Igual, pero recalcula las k′ ganancias en cada unidad | O(B·k′·(1 + d)) | (1 − 1/e) | Mismo resultado; es más simple pero no aprovecha que con pocos vecinos casi nada cambia |
| Voraz + búsqueda local | Después del voraz, transferir unidades de un nodo a otro mientras mejore | O(k′²(1 + d)) por pasada si cada transferencia se evalúa de forma incremental (solo cambian y en los vecinos de los dos nodos); número de pasadas no acotado a priori | La del voraz, nada más | Mejora opcional (sección V3.10) |
| Programación dinámica de la Parte 1 | mejor_i[b] = máx_t mejor_{i−1}[b − t] + uᵢ(t) | — | — | **No aplica**: la recurrencia necesita que uᵢ dependa solo de t |
| Enumeración exacta | Probar todos los repartos con Σ xᵢ = mín(B, Σ rᵢ) | O(C(B + k′ − 1, k′ − 1)·k′·(1 + d)) | Exacto | Óptimo de referencia en instancias pequeñas (sección V3.9) |
| Relajación continua | Resolver con x real, que es un programa cóncavo (Lema V3.1), por ejemplo con Frank-Wolfe (Jaggi, 2013) | Iterativo; cada iteración cuesta O(k′(1 + d)) por el gradiente más O(k′ log k′) por el paso lineal, que ordena los gradientes | Da una cota superior del óptimo, por la brecha dual (ver abajo) | Medir la brecha en instancias grandes, donde enumerar es imposible |

Sobre la relajación continua: la cota superior no es el valor U_α(x) del punto que va encontrando Frank-Wolfe, que siempre queda por debajo del óptimo continuo. Sale de su **brecha dual**, brecha(x) = máx_s ∇U_α(x)·(s − x) sobre los repartos reales factibles s. Por concavidad (Lema V3.1), U_α(x) + brecha(x) ≥ óptimo continuo ≥ óptimo entero, porque todo reparto entero también es un reparto real factible (Jaggi, 2013). Así, el cociente entre lo que logra el voraz y esa cota es una cota inferior de la calidad real.

Sobre la programación dinámica: si el grafo entre participantes fuera un camino, sí se podría hacer una recurrencia que guarde también las unidades de los dos nodos anteriores, en O(k′·B⁴). Pero el grafo del caso de la profesora es completo (las 105 aristas de 15 nodos), así que no sirve en nuestro caso.

**Decisión.** Usamos el **voraz V3 perezoso** como algoritmo principal: es el único que reúne garantía demostrada, un tiempo del mismo orden que el resto de la ronda y la solución base como caso particular. Con α = 0 hace exactamente lo mismo que el voraz de la Parte 1, en el mismo tiempo. La enumeración exacta queda como verificador en las pruebas, igual que dp.py en la Parte 1. La búsqueda local queda como mejora opcional, porque no agrega garantía y el ejemplo de la sección V3.4 muestra que puede quedarse en un óptimo local.

### V3.6 Algoritmo: voraz con reevaluación perezosa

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

**Relación con la Parte 1.** Con α = 0 la línea 13 no hace nada, y la ganancia de un nodo solo cambia cuando ese mismo nodo recibe una unidad. Los valores de H están siempre al día, la condición de la línea 8 se cumple al primer intento y el algoritmo coincide paso a paso con el voraz con montículo de la sección 4.7 de la formulación.

### V3.7 Garantía de aproximación

**Teorema V3.1.** Para α ≥ 0, el reparto x^G de VORAZ-VECINOS cumple

$$
U_\alpha(x^G) \;\ge\; \Bigl(1 - \bigl(1 - \tfrac{1}{B}\bigr)^{B}\Bigr)\, U_\alpha(x^*) \;\ge\; \Bigl(1 - \tfrac{1}{e}\Bigr)\, U_\alpha(x^*) \approx 0{,}632\; U_\alpha(x^*)
$$

donde x* es un reparto óptimo. Es la versión para la red de enteros del Teorema 3 de la formulación (Soma y Yoshida, 2018).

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

### V3.8 Función de eficiencia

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
- **Sin vecinos** (α = 0 o grafo sin aristas): d = 0 y Rₜ = 1, así que T = O(k′ + B log k′), igual que la Parte 1 (sección 4.9 de la formulación).
- **Espacio adicional:** O(k′) para x, y y el montículo. La matriz W ya está en la entrada.
- **Pseudo-polinomial**, igual que la Parte 1: el tiempo crece con el valor de B, no con su número de bits.

Para el problema de T rondas, sumando la selección de la solución base:

$$
T_{\text{total}} = O\Bigl(T \cdot \bigl(N^2 k + k d + B\,k\,(d + \log k)\bigr)\Bigr)
$$

### V3.9 Algoritmo exacto de referencia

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

En resumen, la enumeración es práctica solo cuando k′ o B son pequeños. En el caso de la profesora (k′ = 5, B = 30) son C(34, 4) = 46 376 repartos, y `exacto_vecinos`, que actualiza y al bajar en la recursión, tarda entre 0,2 y 0,6 s por ronda según α y la carga de la máquina (la mediana de 5 ejecuciones quedó entre 0,20 y 0,45 s). La primera versión del prototipo, que evaluaba cada reparto desde cero, tardaba entre 0,2 y 1,4 s. Sirve como juez en las pruebas y en el caso de la profesora, pero no como algoritmo de producción.

No sabemos si el reparto de la V3 es NP-difícil, y no lo afirmamos. Para lo que pide la variante no hace falta: el voraz tiene garantía demostrada y la enumeración da el óptimo donde hay que compararlo.

### V3.10 Evidencia exploratoria

Antes de implementar, comparamos las alternativas con un prototipo, `experimentos/exploracion_v3.py`. Con `python -m experimentos.exploracion_v3` (alrededor de 1 min) reproduce:

- el ejemplo de la sección V3.4: los cinco repartos de la tabla, el voraz, el óptimo y el óptimo local de la búsqueda local;
- la búsqueda de contraejemplos con 2 nodos (al final de esta sección);
- las dos tablas de esta sección.

**Estos números son exploratorios**: se obtuvieron antes de implementar, para elegir el algoritmo, con una versión directa de los algoritmos, sin el voraz perezoso. Ahora `experimentos/exploracion_v3.py` usa las funciones de `ada/variantes/vecinos.py`, así que hay una sola versión de cada algoritmo, y con ellas reproduce exactamente las mismas tablas y el mismo ejemplo. La validación experimental de la implementación está en la sección V3.13.

**Instancias aleatorias.** 600 instancias por valor de α: 200 para cada k′ ∈ {3, 4, 5}. Coeficientes aᵢ ∈ [5, 13] como en el generador de casos de la profesora, pesos wᵢⱼ ∈ {0,05; 0,10; …; 0,85}, densidad del grafo 0,3, 0,6 o 1, B ∈ [4, 14] y saldos rᵢ ∈ [2, 10]. La razón es U_α del algoritmo dividida por el óptimo de la enumeración exacta.

| α | Voraz ciego: razón media | Voraz ciego: peor razón | Voraz V3: instancias óptimas | Voraz V3: peor razón | Voraz V3 + búsqueda local: instancias óptimas | Voraz V3 + búsqueda local: peor razón |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 1,0000 | 1,0000 | 100 % | 1,0000 | 100 % | 1,0000 |
| 0,1 | 0,9996 | 0,9907 | 99,8 % | 0,9993 | 100 % | 1,0000 |
| 0,25 | 0,9978 | 0,9675 | 96,2 % | 0,9840 | 99,8 % | 0,9976 |
| 0,5 | 0,9913 | 0,9232 | 94,2 % | 0,9865 | 99,0 % | 0,9873 |
| 1 | 0,9740 | 0,8160 | 93,8 % | 0,9766 | 98,3 % | 0,9949 |

Lo que muestra la tabla:

- Con α = 0 los tres coinciden con el óptimo, como predice el Teorema 1.
- **Ignorar a los vecinos sale caro cuando α crece**: con α = 1 el voraz ciego pierde hasta un 18 % de la utilidad.
- **El voraz V3 deja de ser óptimo en hasta el 6 % de las instancias**, como anticipa la sección V3.4, pero nunca baja de 0,976, muy por encima de la cota garantizada de 0,632.
- La búsqueda local acerca el porcentaje de instancias óptimas al 98-100 %, pero no siempre llega al óptimo.

En una búsqueda dirigida, con 3 000 instancias diseñadas para que el voraz quede mal (coeficientes muy distintos, pesos 1/4, 1/2 o 1 y α hasta 4), la peor razón fue 0,931.

**Con 2 nodos no encontramos contraejemplos.** En la grilla de 1 200 instancias con a₁, a₂ ∈ {1, …, 10}, w ∈ {0,5; 1}, α ∈ {0,5; 1} y B ∈ {2, 3, 4}, y en 20 000 instancias al azar (a hasta 20, w ∈ (0, 1], α hasta 10, B y saldos hasta 25), el voraz siempre obtuvo el óptimo. No lo hemos demostrado, así que no lo afirmamos como propiedad; por eso el contraejemplo de la sección V3.4 usa 3 nodos, el tamaño más pequeño en el que encontramos uno.

**Caso de la profesora.** Tomamos la ronda 1 del caso de 15 nodos con su selección real, S = {N11, N14, N09, N15, N13}, con a = (7,6; 10,1; 9,9; 9,5; 8,3), saldos rᵢ = 18 y B = 30, y la evaluamos con U_α:

| α | Voraz ciego: reparto | Voraz ciego: U_α | Voraz V3: reparto | Voraz V3: U_α | Óptimo exacto |
|---:|---|---:|---|---:|---:|
| 0 | (5, 7, 7, 6, 5) | 88,564 | (5, 7, 7, 6, 5) | 88,564 | 88,564 |
| 0,1 | (5, 7, 7, 6, 5) | 94,223 | (5, 7, 7, 6, 5) | 94,223 | 94,223 |
| 0,25 | (5, 7, 7, 6, 5) | 101,525 | (4, 8, 7, 6, 5) | 101,573 | 101,573 |
| 0,5 | (5, 7, 7, 6, 5) | 111,507 | (2, 12, 8, 5, 3) | 111,866 | 111,866 |
| 1 | (5, 7, 7, 6, 5) | 126,531 | (0, 18, 9, 3, 0) | 128,814 | 128,814 |

En este caso el voraz V3 encuentra el óptimo para todos los α. Al crecer α, el reparto se concentra en N14 y N09, que tienen los dos coeficientes más altos (10,1 y 9,9) y la mayor suma de pesos hacia los demás participantes (1,9 y 1,8): el presupuesto que reciben también les sirve a sus vecinos. Con α = 1, N11 y N13 participan (cuentan en f(S)) pero no reciben ruido. Tienen los coeficientes más bajos y ya reciben bastante efecto de sus vecinos: N11 tiene w = 0,8 con N09 y 0,55 con N14, y N13 tiene 0,55 con N14.

### V3.11 Limitaciones y decisiones abiertas

- **Interferencia (α < 0).** La quedamos fuera del modelo. Con α < 0 la entrada yᵢ puede ser negativa, y ln(1 + yᵢ) no está definido si yᵢ ≤ −1. Además, la derivada cruzada del Lema V3.1 puede ser positiva, así que se pierden la monotonía y los rendimientos decrecientes del Lema V3.2, y con ellos el Teorema V3.1. Si la profesora pide efecto negativo, hace falta otra utilidad (por ejemplo, recortar yᵢ en 0) y otro análisis.
- **El efecto cambia lo que conviene en las rondas siguientes.** Con α = 1, en la ronda 1 del caso de la profesora N14 recibe sus 18 unidades y agota todo su saldo, así que ya no puede participar en las rondas 2 y 3. La política es miope, como la de la solución base y la V2: optimiza cada ronda sin reservar saldo para las siguientes. No damos garantía para el problema conjunto de las T rondas.
- **La selección no ve el efecto.** S se elige con f, sin mirar U_α. Elegir S y x a la vez es otro problema, que la variante no pide.
- **Supuestos del modelo.** Los pesos del efecto son los mismos de influencia (wᵢⱼ), el efecto actúa solo entre participantes y no gasta saldo. Son decisiones nuestras y están en la sección V3.1; hay que preguntarle a la profesora si los acepta (pregunta 5 del README).
- **Caso de la profesora para V3.** `casos/profesora/variante_3.json` trae otro modelo: utilidades en tabla, un grafo sin pesos y dos subcasos, uno "aditivo" con una tabla h y un parámetro γ, y otro de "competencia" con γ. No trae la fórmula que usa h y γ, y la competencia es un efecto negativo que este modelo deja fuera. Se resuelve con dos supuestos propios, en la sección V3.15.

### V3.12 Implementación

La variante está en `ada/variantes/vecinos.py` (issue #15). La evidencia por caso, con `python -m experimentos.casos … --variante V3 --alpha α`, está en la sección V3.14 (issue #33).

| Función | Qué hace | Costo |
|---|---|---|
| `voraz_vecinos(a, vecinos, alpha, r, B, traza=None, contar=False, g=log1p)` | VORAZ-VECINOS de la sección V3.6, con reevaluación perezosa | O(k′d + Σₜ Rₜ·(d + log k′)) |
| `exacto_vecinos(a, vecinos, alpha, r, B, g=log1p)` | Enumeración de la sección V3.9; mantiene y al bajar en la recursión, así que cada reparto completo cuesta O(k′) | O(C(B + k′ − 1, k′ − 1)·k′) |
| `cota_superior_continua(a, vecinos, alpha, r, B)` | Cota superior por Frank-Wolfe sobre la relajación continua (sección V3.5), solo con g(y) = ln(1 + y) | O(k′(1 + d) + k′ log k′) por iteración |
| `mejorar_transferencias(x, a, vecinos, alpha, r, g=log1p)` | Búsqueda local opcional por transferencias de una unidad | O(k′²·k′(1 + d)) por pasada |
| `utilidad_vecinos`, `entradas_efectivas` | U_α(x) e y = Mx recalculados desde cero, para verificar | O(k′(1 + d)) |
| `resolver_caso_red_v3(caso, alpha, …, supuestos=None)` | Caso de la profesora con T rondas: la selección base y el reparto con vecinos | O(T·(N²k + kd + Bk(d + log k))) |

Los vecinos se pasan como listas de adyacencia, vecinos[j] = [(i, wᵢⱼ), …], que es la representación que supone la sección V3.8. En los casos de la profesora la matriz W es densa, y `vecinos_desde_matriz(W, S)` arma esas listas en O(k′²), lo que no cambia el orden de la ronda porque la selección ya cuesta O(N²k).

Para no copiar el ciclo de las rondas, `resolver_caso_red` de `ada/solucion_red.py` recibe un parámetro opcional `repartidor`. Por defecto es el reparto de la Parte 1 (`_reparto_base`), y la V3 le pasa el suyo. Con α = 0 el reparto de la V3 coincide unidad por unidad con el de la solución base, y lo comprueba una prueba. Con este cambio, la base, V1 y V2 dan exactamente el mismo resultado que antes en todos los casos de la profesora y los propios.

**Supuestos (`ada/config.py`).** La V3 respeta los mismos supuestos que la solución base:

- `utilidad_reparto`: el modelo es U(x) = Σ aᵢ·g(yᵢ), donde g es la utilidad configurada con aᵢ = 1. Por defecto g(y) = ln(1 + y), que es el modelo de esta sección; con `UtilidadRaiz`, g(y) = √y. Los Lemas V3.1 y V3.2 solo usan que g sea creciente y cóncava para y ≥ 0, así que el Teorema V3.1 se mantiene. La cota continua no se usa en las rondas y queda solo para ln(1 + y), porque con √y el gradiente no está acotado en y = 0.
- `exigir_tope`: el repartidor recibe el saldo de cada nodo ya calculado por la ronda base, así que sin tope el saldo no limita, igual que en la base.
- `conjunta`, `exigir_cupo` y `exigir_costos` actúan en la selección, que es la de la base.

Cada ronda de la V3 agrega al resultado:

- `optimo_reparto`: el óptimo por enumeración, si hay a lo sumo 200 000 repartos (unos 0,2 s cada 50 000).
- `reparto_sin_vecinos`: el reparto de la Parte 1, que no ve a los vecinos, evaluado con U_α. Sirve para ver cuánto se gana al tenerlos en cuenta.
- En cada fila del reparto, la `entrada_efectiva` yᵢ.
- En cada unidad de la traza, las `reevaluaciones` y el aumento de y en cada vecino (`efecto_vecinos`).

**Pruebas** (`tests/test_vecinos.py`, 23 pruebas):

- con α = 0, o con un grafo sin aristas, el reparto es idéntico al de `voraz_heap`;
- se cumplen Σ xᵢ ≤ B y 0 ≤ xᵢ ≤ rᵢ, y se usan todas las unidades posibles;
- el exacto coincide con un juez que prueba todos los repartos;
- el voraz nunca baja de 1 − (1 − 1/m)^m del óptimo, con m = mín(B, Σ rᵢ) (Teorema V3.1);
- la reevaluación perezosa elige en cada unidad un nodo de ganancia máxima, como el voraz que recalcula todo;
- se reproducen el contraejemplo de la sección V3.4 y el óptimo local de la búsqueda local;
- se cumple numéricamente el Lema V3.2 (rendimientos decrecientes);
- la cota continua nunca queda por debajo del óptimo entero;
- el generador es reproducible y da el grado pedido;
- con α = 0, el caso de la profesora reproduce la solución base;
- casos con vecinos: todas las verificaciones se cumplen, el resultado se serializa a JSON y se rechaza α < 0;
- con otros supuestos: con uᵢ = aᵢ·√x la V3 usa √y, coincide con la base cuando α = 0 y cumple la cota; sin el tope por nodo coincide con la base sin tope;
- evidencia por caso (sección V3.14): la fila de la garantía en cada ronda, con óptimo y sin él; `ejecutar_caso` con α = 0 da la base; los nodos sin vecinos tienen yᵢ = xᵢ; sin aristas el reparto es el de la base con cualquier α; los CSV de V3 tienen sus columnas; y se rechazan el formato provisional y una variante desconocida.

**Interfaz.** El Modo demo tiene la casilla "V3: efecto de vecinos" y un control para α. Muestra el resumen por ronda con el óptimo del reparto y el valor sin ver vecinos, y en la pestaña Reparto una gráfica con las unidades propias y el aporte de los vecinos. En una ronda de V3 no se dibuja el nivel de agua, porque U_α no es separable. La página Experimentos tiene la pestaña "Variante V3: vecinos".

### V3.13 Validación experimental

Todo se regenera con `python -m experimentos.vecinos` (alrededor de 1 min 20 s) y queda en `resultados/variantes/v3/`.

**Tiempo.** Instancias de `instancia_vecinos` (generadores.py) con grado promedio exacto, α = 0,5, B = 4N, para que cada nodo reciba varias unidades, y saldos que no restringen. Es la mediana de 7 ejecuciones después de una de calentamiento. N es el número de participantes k′.

El peor caso de la sección V3.8 supone Rₜ = k′ reevaluaciones por unidad, pero en la práctica son muchas menos, así que el peor caso no predice el tiempo medido. Por eso contamos lo que el algoritmo hace de verdad, con su contador opcional:

- E: las evaluaciones de la ganancia;
- G: la suma de (1 + grado) sobre esas evaluaciones, que es lo que cuesta la línea 7.

Como en la Parte 1, el O(·) esconde dos constantes distintas, una por término de la ganancia y otra por nivel del montículo. Las ajustamos por mínimos cuadrados con los 12 puntos juntos:

$$
t \approx c_1\, G + c_2\, E \log_2 N, \qquad c_1 = 3{,}04 \times 10^{-7}\ \text{s},\quad c_2 = 2{,}63 \times 10^{-7}\ \text{s},\quad R^2 = 0{,}9945
$$

| N (d = 8) | Tiempo (ms) | Evaluaciones E | Reevaluaciones por unidad | Medido / predicho |
|---:|---:|---:|---:|---:|
| 100 | 12,2 | 3 709 | 8,0 | 0,66 |
| 200 | 28,1 | 7 404 | 8,0 | 0,72 |
| 400 | 63,3 | 15 437 | 8,4 | 0,73 |
| 800 | 120,6 | 31 167 | 8,5 | 0,66 |
| 1 600 | 345,9 | 61 683 | 8,4 | 0,91 |
| 3 200 | 855,6 | 122 595 | 8,3 | 1,09 |

| d (N = 800) | Tiempo (ms) | Evaluaciones E | Reevaluaciones por unidad | Medido / predicho |
|---:|---:|---:|---:|---:|
| 2 | 22,9 | 14 674 | 3,3 | 0,42 |
| 4 | 52,4 | 20 569 | 5,2 | 0,58 |
| 8 | 205,6 | 31 167 | 8,5 | 1,12 |
| 16 | 487,3 | 50 174 | 14,4 | 1,12 |
| 32 | 958,4 | 79 007 | 23,4 | 0,85 |
| 64 | 3 026,7 | 121 170 | 36,6 | 1,02 |

Lo que muestran las tablas:

- **Las reevaluaciones no dependen de N y crecen con d**: unas 8 por unidad con d = 8, desde N = 100 hasta N = 3 200, contra un peor caso de k′ = 3 200 (Figura `reevaluaciones.png`). Crecen con d porque una unidad le cambia la ganancia a los nodos a distancia 2 del que la recibe, que son a lo sumo d² + d.
- Con d fijo, el tiempo crece casi linealmente en N: 70 veces más tiempo para 32 veces más nodos. Esto coincide con un costo de E·(d + log N) con E ∝ N.
- **El cociente queda entre 0,42 y 1,12**, con R² = 0,9945. La dispersión es parecida a la de los experimentos de V2 y se debe sobre todo al ruido de la máquina: la misma instancia (N = 800, d = 8) aparece en los dos barridos y midió 121 ms en uno y 206 ms en el otro. Al repetirla, la mediana de 7 ejecuciones varió entre 97 y 167 ms.

**Calidad contra el óptimo exacto.** 300 instancias pequeñas por cada α (k′ de 2 a 5, B de 4 a 14, saldos de 2 a 10, grado al azar), las mismas para todos los α.

| α | Sin ver vecinos: media | Sin ver vecinos: peor | Voraz V3: óptimas | Voraz V3: peor | Voraz V3 + búsqueda local: óptimas | Voraz V3 + búsqueda local: peor |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 1,0000 | 1,0000 | 300 | 1,0000 | 300 | 1,0000 |
| 0,1 | 0,9997 | 0,9889 | 300 | 1,0000 | 300 | 1,0000 |
| 0,25 | 0,9979 | 0,9620 | 295 | 0,9981 | 300 | 1,0000 |
| 0,5 | 0,9914 | 0,8965 | 283 | 0,9922 | 298 | 0,9987 |
| 0,75 | 0,9821 | 0,8616 | 279 | 0,9925 | 300 | 1,0000 |
| 1 | 0,9747 | 0,8282 | 284 | 0,9900 | 298 | 0,9994 |

**Calidad en instancias grandes.** Con N de 25 a 400 (d = 8, B = 4N, saldos rᵢ = 10) no se puede enumerar, así que comparamos contra la cota superior continua de Frank-Wolfe, que es mayor o igual que el óptimo entero. Por eso la razón es una cota inferior de la calidad real. En 5 instancias por cada combinación, la peor razón fue 0,99938 con α = 0,25, 0,99956 con α = 0,5 y 0,99985 con α = 1.

Conclusiones:

1. La implementación confirma el análisis exploratorio de la sección V3.10, ahora con el algoritmo oficial y otras instancias.
2. **El voraz V3 nunca baja de 0,990 del óptimo**, muy por encima de la cota garantizada de 0,632, y en instancias grandes queda a menos del 0,07 % de la cota continua.
3. **No ver a los vecinos cuesta hasta un 17 %** de la utilidad con α = 1.
4. La búsqueda local acerca al óptimo casi todas las instancias, pero el voraz solo ya deja una brecha menor al 1 %, así que la búsqueda local queda como opcional.

### V3.14 Evidencia por caso

Se genera con `python -m experimentos.casos <carpeta> --variante V3 --alpha α` y queda en `resultados/casos/<nombre>__V3_a<α>/`; por ejemplo, `__V3_a0p5` para α = 0,5. Además de los archivos de la solución base, cada carpeta trae:

| Archivo | Qué muestra |
|---|---|
| `traza_reparto.csv` | Cada unidad: a qué nodo se dio, su ganancia real Δⱼ, la utilidad acumulada, cuántas veces se reevaluó el montículo (`reevaluaciones`) y cuánto subió la entrada efectiva de cada vecino (`efecto_vecinos`, por ejemplo "N11 +0.275, N09 +0.275") |
| `reparto.csv` | Las unidades xᵢ, la entrada efectiva yᵢ y la utilidad aᵢ·g(yᵢ) de cada participante |
| `reparto_v3.csv` | Por ronda: α, m = mín(B, Σ rᵢ), U del voraz, U óptima por enumeración (si hay a lo sumo 200 000 repartos), su razón, la cota del Teorema V3.1, U del reparto que no ve a los vecinos, la ganancia por verlos, los tres repartos y el tiempo del reparto en ms |
| `verificacion.csv` | Las 9 restricciones de la base por ronda, con U(x) recalculada desde cero con el efecto de los vecinos (`utilidad_vecinos`), y una fila más: la garantía U(x) ≥ (1 − (1 − 1/m)^m)·OPT. Si no se calculó el óptimo, la fila lo dice y no la cuenta como comprobada |

**Cómo se mide el tiempo.** Con `time.perf_counter`, por separado para la selección y para el reparto (solo `voraz_vecinos`). El óptimo por enumeración, el reparto sin ver vecinos, las verificaciones y la escritura de archivos quedan fuera. En `resultado.json` el tiempo está en segundos (`tiempo_s`); en `resumen.csv` y `reparto_v3.csv`, en milisegundos. Son de una sola ejecución, así que varían de una corrida a otra; para medir el crecimiento están los experimentos de la sección V3.13.

**Caso de 15 nodos de la profesora** (T = 3, k = 5, B = 30), con el óptimo calculado en las 3 rondas:

| α | U voraz (3 rondas) | U óptimo | Peor razón por ronda | U sin ver vecinos | Reparto (ms) | Total (ms) |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 262,739 | 262,739 | 1,0000 | 262,739 | 0,68 | 1,46 |
| 0,5 | 340,376 | 340,376 | 1,0000 | 339,422 | 1,27 | 1,96 |
| 1 | 392,697 | 392,697 | 1,0000 | 387,433 | 2,01 | 3,33 |

Con α = 0 la selección, el reparto y la traza son idénticos a los de `resultados/casos/entrada_G2_red_15_nodos/`. Con α > 0 el voraz llega al óptimo en todas las rondas y ver a los vecinos agrega entre 0,15 y 2,3 unidades de utilidad por ronda. La selección también cambia en la ronda 3 con α = 0,5 y en las rondas 2 y 3 con α = 1: el reparto de V3 concentra unidades en otros nodos (con α = 1, N14 agota sus 18 unidades en la ronda 1), así que cambian los saldos con que empieza la ronda siguiente.

**Casos propios con α = 0,5**: los 11 de `casos/propios/` y uno nuevo, `propio_v3_nodos_aislados`. Todos cumplen todas las restricciones.

| Caso | Rondas con óptimo | Peor razón | U voraz | U sin ver vecinos | Reparto (ms) |
|---|---:|---:|---:|---:|---:|
| propio_01_basico | 2 de 2 | 1,0000 | 105,143 | 103,777 | 0,25 |
| propio_02_como_profesora | 3 de 3 | 1,0000 | 335,888 | 334,028 | 1,20 |
| propio_03_mediano | 1 de 3 | 1,0000 | 414,502 | 407,825 | 1,88 |
| propio_04_grande | 0 de 5 | — | 1 224,751 | 1 221,341 | 2,64 |
| propio_05_costos_restrictivos | 2 de 2 | 1,0000 | 44,639 | 44,639 | 0,08 |
| propio_06_tope_agotado | 4 de 4 | 1,0000 | 153,661 | 153,661 | 0,18 |
| propio_07_sin_aristas | 2 de 2 | 1,0000 | 81,573 | 81,573 | 0,10 |
| propio_08_presupuesto_cero | 2 de 2 | 1,0000 | 0 | 0 | 0,02 |
| propio_09_nadie_cabe | 2 de 2 | 1,0000 | 0 | 0 | 0,01 |
| propio_10_presupuestos_distintos | 3 de 3 | 0,9999 | 245,222 | 245,038 | 0,48 |
| propio_v2_ronda_todos_caidos | 4 de 4 | 1,0000 | 188,015 | 188,015 | 0,20 |
| propio_v3_nodos_aislados | 2 de 2 | 0,9990 | 176,468 | 174,581 | 3,23 |

En propio_03 y propio_04 hay rondas sin óptimo porque superan los 200 000 repartos; ahí la fila de la garantía queda sin comprobar y vale por el Teorema V3.1. En tres casos ver a los vecinos no cambia el reparto: en propio_05 cada ronda tiene un solo participante; en propio_06 el presupuesto alcanza para darle a cada participante todo su saldo, así que el reparto es forzado; y en propio_v2 los vecinos sí suben la entrada efectiva, pero el voraz V3 elige el mismo reparto que el que no los ve.

**Situaciones límite:**

- **α = 0** (caso de la profesora y `propio_v3_nodos_aislados`): coincide con la solución base unidad por unidad.
- **Grafo sin aristas** (`propio_07_sin_aristas` con α = 0,5 y α = 1): el reparto es el de la base para cualquier α, porque nadie tiene vecinos.
- **Nodos sin vecinos** (`propio_v3_nodos_aislados`): 8 nodos, todos participan (k = 8 y P alcanza), y N02, N05 y N07 no tienen aristas. Su entrada efectiva es igual a sus unidades (yᵢ = xᵢ), mientras que la de los otros sube con el efecto: N03 no recibe unidades y aun así tiene y = 1,55. Además, es uno de los dos casos de esta evidencia en que el voraz no llega al óptimo (el otro es propio_10, con 0,9999): da (N06, N08) = (4, 3) contra (3, 4) del óptimo, 88,234 contra 88,320 por ronda (razón 0,9990, muy por encima de la cota de 0,648).

### V3.15 Caso V3 de la profesora: subcasos aditivo y competencia

`casos/profesora/variante_3.json` trae otro modelo que el de las secciones anteriores: un grafo sin pesos, utilidades en tabla uᵢ(0), uᵢ(1), … con tope de 3 unidades por nodo, y dos subcasos con un parámetro γ = 1. El subcaso aditivo trae además una tabla h = (0, 3, 5, 6). El caso no dice cómo entran h y γ en la utilidad, así que la implementación (`ada/variantes/vecinos_tabla.py`, `ada/solucion_v3.py`) usa dos **supuestos**, sacados del enunciado: "poner una cantidad b del presupuesto va a afectar directamente a los nodos vecinos, haciendo que sus funciones de utilidad se muevan un poco". Hay que confirmarlos con la profesora (pregunta 5 del README). En los dos subcasos participan todos los nodos y solo se decide el reparto de B.

**Aditivo (B = 8).** El ruido de un nodo j le suma γ·h(xⱼ) a la utilidad de cada vecino:

$$
U(x) = \sum_i u_i(x_i) + \gamma \sum_i \sum_{j \in N(i)} h(x_j)
$$

En la doble suma, cada h(xⱼ) aparece una vez por cada vecino de j, así que

$$
U(x) = \sum_j v_j(x_j), \qquad v_j(x) = u_j(x) + \gamma\, \text{grado}(j)\, h(x).
$$

Cada vⱼ es suma de funciones crecientes y cóncavas (γ ≥ 0), así que U **sigue siendo separable y cóncava** y el voraz con montículo de la Parte 1 sobre las tablas vⱼ es óptimo, por el mismo argumento de intercambio. Esto contrasta con el modelo de la sección V3.2, donde el efecto entra dentro de la utilidad del vecino y rompe la separabilidad. Costo: O(N + |E| + B log N).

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

Las pruebas están en `tests/test_v3_profesora.py`:
- la reescritura del aditivo da la misma U que la doble suma en 50 repartos al azar;
- el voraz es igual a la programación dinámica en 100 instancias aditivas al azar;
- el óptimo de competencia coincide con una enumeración propia;
- el voraz de competencia se detiene cuando ninguna unidad aporta.

### V3.16 Heurística para el subcaso de competencia

**El control de la segunda entrega.** Dos nodos vecinos A y B, γ = 1, B = 2, u_A = (0, 6, 7) y u_B = (0, 5, 9). El voraz da la primera unidad a A, porque 6 > 5. La segunda unidad puede ir:
- a A, con ganancia 7 − 6 = 1;
- a B, que anula a los dos: y_A = 1 − 1 = 0 e y_B = 1 − 1 = 0, una ganancia de −6.

El voraz se la da a A y termina en **(2, 0) con U = 7**. El óptimo es **(0, 2) con U = 9**. Mover una sola unidad tampoco sirve: desde (2, 0) se pasa a (1, 1), que vale 0.

**Por qué falla el voraz.** En competencia, U no es cóncava en cada coordenada ni submodular:
- **Una ganancia puede subir:** la segunda unidad de B vale 9 − 5 = 4 si nadie más recibe, pero la primera solo valía 5 frente a los 6 de A.
- **El voraz mira una sola unidad:** no ve que dos unidades juntas en B valen más que en A.
- **No hay intercambio posible:** cualquier paso intermedio entre (2, 0) y (0, 2) pasa por un reparto peor, (1, 1), porque los vecinos se anulan.

Por eso no se puede usar el argumento de intercambio de la Parte 1, ni el de la cota 1 − 1/e de §V3.7, que necesita ganancias decrecientes.

**Heurística** (`heuristica_competencia` en `ada/variantes/vecinos_tabla.py`). Devuelve la mejor de N + 1 soluciones:
1. el reparto del voraz por unidades;
2. para cada nodo i, el reparto "todo a i": min(B, rᵢ) unidades a i y nada a los demás.

Es la misma idea del algoritmo A de V1 (§V1.5): el voraz falla cuando conviene concentrar, y concentrar es justo lo que prueba la segunda opción. Por construcción, **nunca da menos que el voraz**. En el control da máx(7, 9) = **9**, igual al óptimo. En `variante_3` competencia da **18**, también el óptimo, con las 2 unidades a N09, mientras que el voraz da 16.

**Función de eficiencia.** Con N nodos, B unidades, |E| aristas y d el grado máximo:

| Paso | Costo |
|---|---|
| Voraz por unidades: en cada unidad, N ganancias de O(1 + d) | O(B·N·(1 + d)) |
| N repartos concentrados, cada uno evaluado desde cero | O(N·(N + \|E\|)) |
| Traza del concentrado, si gana: B evaluaciones | O(B·(N + \|E\|)) |
| **Total** | **T(N, d, B) = O(B·N·(1 + d) + N·(N + \|E\|))** |

El término nuevo, N·(N + |E|), es del mismo orden que una sola unidad del voraz multiplicada por N. Con B ≥ N, la heurística cuesta lo mismo que el voraz, salvo constantes.

**Sin garantía de aproximación.** La heurística puede quedar arbitrariamente lejos del óptimo. Contraejemplo, una estrella:
- un centro con u = (0, 3) y k hojas con u = (0, 2), con B = k y una unidad como máximo por nodo;
- el **voraz** le da la unidad al centro (3 > 2) y se detiene, porque cualquier hoja ganaría 2 pero anularía al centro (−3);
- el **concentrado** da como máximo 3;
- el **óptimo** le da una unidad a cada hoja, que no son vecinas entre sí, y obtiene 2k (el centro queda anulado, pero no recibió nada).

La razón es 3/(2k), que tiende a 0 cuando k crece. La prueba `test_heuristica_sin_garantia_en_una_estrella` lo comprueba con k = 2, 4 y 8.

**Calidad en la práctica** (`python -m experimentos.competencia`, archivo `resultados/variantes/v3/competencia_calidad.csv`): 500 instancias pequeñas por γ, con N de 2 a 6, B de 1 a 6, tablas cóncavas y un grafo al azar, comparadas con el óptimo por enumeración.

| γ | Voraz: media | Voraz: peor | Voraz: óptimas | Heurística: media | Heurística: peor | Heurística: óptimas |
|---|---:|---:|---:|---:|---:|---:|
| 0,5 | 0,949 | 0,385 | 365/500 | 0,961 | 0,509 | 382/500 |
| 1 | 0,958 | 0,385 | 388/500 | 0,970 | 0,509 | 413/500 |
| 2 | 0,958 | 0,385 | 388/500 | 0,970 | 0,509 | 413/500 |

Lectura de la tabla:
- **Siempre mejora o empata:** la heurística sube la media en cerca de un punto, llega al óptimo en 17 a 25 instancias más y sube el peor caso de 0,385 a 0,509.
- **Sigue sin garantía:** en el peor caso de la muestra (6 nodos muy conectados, γ = 0,5, B = 6), queda en la mitad del óptimo.
- **γ = 1 y γ = 2 dan lo mismo:** con unidades enteras, desde γ = 1 una sola unidad de un vecino ya anula la primera unidad propia, así que en estas instancias los dos valores producen los mismos óptimos y las mismas decisiones.

**Tiempo.** El mismo script mide la heurística en dos barridos: N de 100 a 400 con B = 100, y B de 40 a 200 con N = 200. Cuenta lo que hizo realmente:
- G₁ = (u + 1)·(N + 2|E|), con u las unidades que alcanzó a dar el voraz;
- G₂ = N·(N + 2|E|).

Con eso ajusta t ≈ c₁·G₁ + c₂·G₂ por mínimos cuadrados relativos. Los resultados quedan en `competencia_variaN` y `competencia_variaB` (CSV y PNG).

**Uso.** La heurística es opcional; por defecto se mantiene el voraz y la evidencia actual no cambia.

```bash
python -m experimentos.casos casos/profesora/variante_3.json --heuristica-v3
```

Solo cambia el subcaso de competencia. La evidencia queda en `resultados/casos/variante_3__competencia__heuristica/`, y su `reparto_v3.csv` incluye además el valor del voraz solo (`U_voraz_solo`) y qué opción ganó (`gana_heuristica`).

Las pruebas están en `tests/test_v3_profesora.py`:
- el control de la guía da 7 con el voraz, 9 con la heurística y 9 con el óptimo;
- el caso de la profesora da 18 con la heurística, y el voraz solo sigue reportando 16;
- el subcaso aditivo no cambia;
- en 200 instancias al azar, la heurística queda entre el voraz y el óptimo, y su traza suma U;
- la estrella sin garantía.

### Referencias de la variante V3

- Jaggi, M. (2013). Revisiting Frank-Wolfe: Projection-free sparse convex optimization. *Proceedings of the 30th International Conference on Machine Learning (ICML)*, 427–435.
- Minoux, M. (1978). Accelerated greedy algorithms for maximizing submodular set functions. En *Optimization Techniques* (Lecture Notes in Control and Information Sciences, vol. 7), 234–243. Springer.
- Nemhauser, G. L., Wolsey, L. A. y Fisher, M. L. (1978). An analysis of approximations for maximizing submodular set functions — I. *Mathematical Programming*, 14(1), 265–294.
- Soma, T. y Yoshida, Y. (2018). Maximizing monotone submodular functions over the integer lattice. *Mathematical Programming*, 172(1–2), 539–563.
