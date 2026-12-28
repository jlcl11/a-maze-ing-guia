# Manual completo: el martillo, el explorador y el 42

Todo lo que hace ahora mismo `mazegen/generator.py`, explicado desde cero. Los números y dibujos salen de ejecutar el código.

**Cómo leerlo:** la parte 1 es la base de todo lo demás. Si te pierdes más adelante, casi siempre es porque falta algo de ahí. Haz los ejercicios antes de mirar las soluciones, que están al final. Cada parte tiene su programa a cámara lenta: busca los recuadros **▶ Ejecuta**. Antes de nada, una vez por terminal y desde la carpeta del proyecto: `source .venv/bin/activate`.

| Parte | De qué va | Fase |
|---|---|---|
| 1 | Cómo un número guarda cuatro paredes | Base |
| 2 | Las operaciones del martillo: `&`, `\|`, `~` | 4 |
| 3 | Los cinco métodos del martillo | 4 |
| 4 | El algoritmo del explorador: DFS con pila | 5 |
| 5 | El azar y la semilla | 5 |
| 6 | El 42 | 6 |
| 7 | Todo junto, de principio a fin | 4, 5 y 6 |
| 8 | Qué pasa si rompo algo | Todas |
| 9 | Preguntas de defensa | Todas |
| 10 | Ejercicios | Todas |
| 11 | Chuleta | Todas |
| 12 | Soluciones | Todas |

---

# PARTE 1. Un número que guarda cuatro paredes

> **▶ Ejecuta:** `python3 -m docu.ver_martillo`  
> Dentro de cada celda verás su número. De momento, mira solo cómo cambian al golpear con `0 0 E`.

## 1.1 Cuatro interruptores

Una celda tiene cuatro paredes, y cada una está puesta o quitada. Son cuatro interruptores:

```text
   oeste    sur    este   norte
   [ 1 ]   [ 1 ]   [ 1 ]   [ 1 ]        1 = pared puesta
     8       4       2       1          0 = pared quitada
```

Debajo está lo que vale cada uno. El número de la celda es la **suma de los encendidos**:

```text
1 1 1 1   =  8 + 4 + 2 + 1  =  15    cerrada del todo
1 1 0 1   =  8 + 4 + 0 + 1  =  13    falta la este
0 1 0 0   =  0 + 4 + 0 + 0  =   4    solo queda la sur
```

Esos unos y ceros son el número **en binario**. El ordenador ya guarda así todos los números, por eso es tan cómodo.

## 1.2 ¿Por qué 1, 2, 4 y 8?

Porque así **cada suma es distinta**. Si las paredes valieran 1, 2, 3 y 4, un 3 podría ser "la tercera pared" o "la primera y la segunda". Con 1, 2, 4 y 8 no hay dudas: un 3 solo puede ser 1 + 2.

## 1.3 De número a paredes

Resta empezando por el grande. Ejemplo con el **11**:

```text
¿cabe el 8? sí → hay oeste.   Quedan 3
¿cabe el 4? no → no hay sur.  Quedan 3
¿cabe el 2? sí → hay este.    Queda 1
¿cabe el 1? sí → hay norte.   Queda 0
```

11 = oeste + este + norte. Solo está abierta por el **sur**.

## 1.4 Los 16 casos

| Número | O S E N | Abierta por | | Número | O S E N | Abierta por |
|---|---|---|---|---|---|---|
| 0 | `0000` | las cuatro | | 8 | `1000` | N, E, S |
| 1 | `0001` | E, S, O | | 9 | `1001` | E, S |
| 2 | `0010` | N, S, O | | 10 | `1010` | N, S (pasillo vertical) |
| 3 | `0011` | S, O | | 11 | `1011` | S (callejón) |
| 4 | `0100` | N, E, O | | 12 | `1100` | N, E |
| 5 | `0101` | E, O (pasillo horizontal) | | 13 | `1101` | E (callejón) |
| 6 | `0110` | N, O | | 14 | `1110` | N (callejón) |
| 7 | `0111` | O (callejón) | | 15 | `1111` | ninguna |

En el código el oeste es `W`, de *west*.

**Truco:** 7, 11, 13 y 14 tienen tres paredes. Son los **callejones sin salida**. En la Fase 9 habrá que buscarlos.

## 1.5 La cuadrícula

El laberinto es una lista de filas, y cada fila es una lista de números:

```python
grid = [[13, 3, 11],      # fila y = 0
        [13, 4, 6]]       # fila y = 1
```

Para leer la celda `(2, 0)`: primero la fila (`y = 0`), luego la columna (`x = 2`):

```python
grid[0][2]    # -> 11
```

Por eso siempre es `grid[y][x]`, aunque la celda se llame `(x, y)`.

---

# PARTE 2. Las operaciones del martillo

> **▶ Ejecuta:** `python3 -m docu.ver_martillo`  
> Golpea `0 0 E` y mira los interruptores. Al llegar al 2.5, golpea `0 0 E` **otra vez**.

Hay tres signos. Cada uno trabaja **interruptor a interruptor**, sin mirar los demás.

## 2.1 `&` (Y): deja encendido solo lo que está en los dos

```text
    1 1 0 1     13
  & 0 0 1 0      2
  ---------
    0 0 0 0      0
```

Regla: 1 solo si **los dos** son 1.

**Para qué lo usamos: preguntar.** `celda & E` tapa todos los interruptores menos el este y te deja ver si está encendido:

```python
13 & 2    # -> 0
15 & 2    # -> 2
```

- Da 0: no hay pared este, **se puede pasar**.
- Da otra cosa: hay pared. Fíjate en que da `2`, no `1`: es lo que vale esa pared.

## 2.2 `|` (O): enciende lo que esté en cualquiera de los dos

```text
    1 1 0 1     13
  | 0 0 1 0      2
  ---------
    1 1 1 1     15
```

Regla: 1 si **al menos uno** es 1.

**Para qué: poner una pared.** Si ya estaba, no cambia nada:

```python
13 | 2    # -> 15
15 | 2    # -> 15
```

## 2.3 `~` (NO): da la vuelta a todos

```text
  ~ 0 0 1 0      2      "solo el este"
  ---------
    1 1 0 1             "todos menos el este"
```

Él solo no quita nada: **fabrica una plantilla** con un único agujero, justo en la pared que quieres quitar.

> Si escribes `print(~2)` sale `-3`. Es normal: Python da la vuelta también a los infinitos ceros de la izquierda y lo escribe como negativo. Al juntarlo con `&` esos no cuentan, porque la celda ahí tiene ceros.

## 2.4 `& ~`: quitar una pared

Juntamos los dos. La plantilla con el agujero se pone encima de la celda. Lo que cae en el agujero se apaga y lo demás se queda igual:

```text
    1 1 1 1     15     la celda
  & 1 1 0 1     ~2     la plantilla con agujero en el este
  ---------
    1 1 0 1     13     sin pared este
```

```python
15 & ~2    # -> 13
13 & ~2    # -> 13
14 & ~2    # -> 12
12 & ~8    # -> 4
```

La segunda línea es importante: quitar una pared que **ya no está** no hace nada.

## 2.5 ¿Y por qué no restar?

Con la pared puesta, restar funciona: `15 - 2 = 13`. El problema es hacerlo dos veces:

```python
13 - 2    # -> 11
```

```text
13 = 1 1 0 1     abierta por el este
11 = 1 0 1 1     ¡abierta por el sur y con la este puesta otra vez!
```

Ha roto **otra pared** y ha levantado la que ya estaba quitada. Sin ningún aviso. Con `& ~` no puede pasar.

En nuestro programa el explorador nunca golpea dos veces la misma pared, así que restar daría lo mismo hoy. Pero un martillo que solo funciona "si no te equivocas" es un mal martillo.

## 2.6 `&=` y `|=`: hacerlo y guardarlo

`15 & ~2` calcula 13, pero no cambia nada. Para guardarlo:

```python
celda = celda & ~2     # versión larga
celda &= ~2            # lo mismo en corto
```

Es igual que `x += 1` en vez de `x = x + 1`.

## 2.7 Resumen de las tres operaciones

| Quiero | Escribo | Ejemplo |
|---|---|---|
| Saber si hay pared | `celda & d` | `13 & 2` da 0: no hay |
| Quitar la pared | `celda &= ~d` | 15 pasa a 13 |
| Poner la pared | `celda \|= d` | 13 pasa a 15 |

---

# PARTE 3. Los cinco métodos del martillo

> **▶ Ejecuta:** `python3 -m docu.ver_martillo`  
> Golpea `1 1 W` (dos celdas cambian) y `0 0 W` (el borde no se toca).

## 3.1 Las dos chuletas que usan

Están en `mazegen/constants.py`:

```python
DELTA = {N: (0, -1), E: (1, 0), S: (0, 1), W: (-1, 0)}
OPPOSITE = {N: S, S: N, E: W, W: E}
```

`DELTA` dice **cuánto cambian `x` e `y`** al moverte:

```text
                 N (0, -1)
                    |
      W (-1, 0) --  *  -- E (1, 0)
                    |
                 S (0, 1)
```

El norte **resta** en `y` porque la fila 0 está arriba. Subir es ir hacia el 0.

`OPPOSITE` es el lado contrario: mi este es el oeste de la vecina.

## 3.2 `_neighbour`: ¿qué celda hay al lado?

```python
dx, dy = DELTA[d]
return (x + dx, y + dy)
```

Desde `(1, 1)` hacia el norte: `(1 + 0, 1 - 1)` = `(1, 0)`.

No comprueba si existe. Desde `(0, 0)` hacia el oeste devuelve `(-1, 0)` tan tranquilo. De eso se ocupa el siguiente.

## 3.3 `_in_bounds`: ¿existe esa celda?

```python
return 0 <= x < self._width and 0 <= y < self._height
```

Es `<` y no `<=` porque se cuenta desde 0: con 3 columnas, la última es la 2.

**¿Por qué es tan importante?** En Python, `lista[-1]` no da error: da **el último**. Sin esta comprobación, golpear la pared oeste de `(0, 0)` cambiaría la celda del **otro extremo** de la fila, sin avisar.

## 3.4 `_open_wall`: tirar la pared

```python
nx, ny = self._neighbour(x, y, d)       # 1. ¿quién hay al otro lado?
if not self._in_bounds(nx, ny):         # 2. ¿nadie? es el borde
    return                              #    me voy sin tocar nada
self._grid[y][x] &= ~d                  # 3. quito la pared en mi celda
self._grid[ny][nx] &= ~OPPOSITE[d]      # 4. y en la vecina
```

Con `_open_wall(1, 1, W)` cuando `(1, 1)` vale 12 y `(0, 1)` vale 15:

| Línea | Qué pasa |
|---|---|
| 1 | Desde `(1, 1)` al oeste: `nx, ny = 0, 1` |
| 2 | `(0, 1)` existe, sigo |
| 3 | `12 & ~8`: `1100` pasa a `0100` = **4** |
| 4 | `OPPOSITE[W]` es `E`. `15 & ~2`: `1111` pasa a `1101` = **13** |

**El paso 2 es el que protege el borde.** El enunciado pide que esté cerrado, y así es imposible abrirlo.

## 3.5 `_is_open` y `_close_wall`

```python
return self._grid[y][x] & d == 0        # _is_open: ¿se puede pasar?
```

`_close_wall` es `_open_wall` al revés: `|= d` en lugar de `&= ~d`. El explorador no usa ninguno de los dos. `_is_open` lo usan los tests y `_close_wall` está preparado para la Fase 9.

---

# PARTE 4. El explorador: DFS con pila

## 4.1 El problema

Hay que decidir qué paredes tirar para que:

1. se llegue a todas las celdas, y
2. haya un solo camino entre dos cualesquiera.

Tirarlas al azar no garantiza ninguna de las dos cosas.

## 4.2 El algoritmo en palabras

```text
apunto la entrada como pisada y pongo su tarjeta en el montón
mientras queden tarjetas:
    estoy en la celda de la tarjeta de arriba
    miro qué vecinas no he pisado
    si no hay ninguna:
        tiro la tarjeta de arriba            (retroceder)
    si hay alguna:
        elijo una al azar
        tiro la pared que nos separa         (martillo)
        la apunto como pisada
        pongo su tarjeta encima              (avanzar)
```

Se llama **DFS**, *depth-first search*, búsqueda en profundidad: va todo lo lejos que puede antes de retroceder. Usado para crear laberintos se le llama también *recursive backtracker*.

## 4.3 Las dos memorias

| | `visited` | `stack` |
|---|---|---|
| Qué guarda | Todo lo pisado | El camino de la entrada hasta aquí |
| ¿Se borran cosas? | Nunca | Sí, al retroceder |
| Tipo | `set` | `list` |
| Responde a | "¿Esta es nueva?" | "¿Por dónde vuelvo?" |

**¿Por qué `visited` es un `set`?** Preguntar `cell in visited` tarda lo mismo con 10 celdas que con 10.000. Con una lista, Python tendría que mirarlas una por una.

**¿Por qué `stack` es una `list`?** Poner y quitar al final es inmediato, que es justo lo que hace una pila.

## 4.4 El recorrido entero

> **▶ Ejecuta:** `python3 -m docu.ver_explorador 3 2 4`  
> Son justo las 11 vueltas de esta tabla. Ve leyendo una fila por cada Enter.

Laberinto 3x2, semilla 4. "Nuevas" son las direcciones que valen:

| Vuelta | Estoy en | Nuevas | Qué hace | Tarjetas después |
|---|---|---|---|---|
| 1 | (0,0) | E, S | avanza E | (0,0) (1,0) |
| 2 | (1,0) | E, S | avanza S | (0,0) (1,0) (1,1) |
| 3 | (1,1) | E, W | avanza E | (0,0) (1,0) (1,1) (2,1) |
| 4 | (2,1) | N | avanza N | (0,0) (1,0) (1,1) (2,1) (2,0) |
| 5 | (2,0) | ninguna | retrocede | (0,0) (1,0) (1,1) (2,1) |
| 6 | (2,1) | ninguna | retrocede | (0,0) (1,0) (1,1) |
| 7 | (1,1) | W | avanza W | (0,0) (1,0) (1,1) (0,1) |
| 8 | (0,1) | ninguna | retrocede | (0,0) (1,0) (1,1) |
| 9 | (1,1) | ninguna | retrocede | (0,0) (1,0) |
| 10 | (1,0) | ninguna | retrocede | (0,0) |
| 11 | (0,0) | ninguna | retrocede | vacío: **fin** |

```text
+--+--+--+
|     |  |          13   3  11
+--+  +  +
|        |          13   4   6
+--+--+--+
```

Cuenta: **5 avances** (celdas menos 1) y **6 retrocesos** (uno por celda). Total, 11.

## 4.5 Línea a línea

> **▶ Ejecuta:** `python3 -m docu.ver_codigo 3 2 4`  
> La flecha señala la línea que toca. Con `v` y Enter saltas a la vuelta siguiente.

```python
visited = set(self._pattern)
```
Empieza con las celdas del 42 apuntadas. En la parte 6 se ve por qué. `set(...)` hace una **copia**: así, al apuntar celdas nuevas, no se estropea `_pattern`.

```python
visited.add(self._entry)
stack = [self._entry]
```
La entrada está pisada y su tarjeta está puesta.

```python
while stack:
```
Una lista vacía cuenta como `False`. Es "mientras quede alguna tarjeta".

```python
    x, y = stack[-1]
```
`[-1]` es el último. **Mira** la tarjeta sin quitarla: si la quitase aquí, no podría volver a esta celda después.

```python
    options = []
    for d in DIRECTIONS:
        cell = self._neighbour(x, y, d)
        if self._in_bounds(*cell) and cell not in visited:
            options.append(d)
```
Prueba norte, este, sur y oeste, y apunta las que existen **y** son nuevas. El `*` reparte la tupla: `f(*(3, 4))` es `f(3, 4)`.

```python
    if not options:
        stack.pop()
        continue
```
Atascado: quita la tarjeta y empieza otra vuelta. `continue` se salta lo de abajo.

```python
    d = rng.choice(options)
    self._open_wall(x, y, d)
    cell = self._neighbour(x, y, d)
    visited.add(cell)
    stack.append(cell)
```
Elige, golpea, apunta y entra. `cell` se calcula otra vez porque después del `for` tenía la última vecina mirada (la del oeste), no la elegida.

## 4.6 Por qué siempre sale perfecto

**Se llega a todo.** Una tarjeta solo se quita cuando su celda no tiene vecinas nuevas. Al acabar se han quitado todas, así que ninguna celda pisada tiene al lado una sin pisar. Como todas las celdas libres están conectadas entre sí, no queda ninguna fuera.

**No hay círculos.** Para cerrar un círculo hay que tirar una pared entre dos celdas **ya pisadas**. La condición `cell not in visited` lo impide siempre.

**Se puede comprobar contando.** Con `n` celdas alcanzables hacen falta como mínimo `n - 1` pasos para unirlas. Si hay más, hay un círculo. Si hay menos, falta alguna. Nosotros tiramos una por celda nueva, todas menos la entrada: `n - 1` justo. Es lo que mira `test_perfect_maze`.

Esa forma, todo unido y sin círculos, se llama **árbol**.

## 4.7 Cuánto tarda

Cada celda entra en el montón una vez y sale una vez. Son `2 × celdas - 1` vueltas, y en cada una se miran 4 vecinas. Si hay el doble de celdas, tarda el doble. Se escribe **O(n)**, o O(ancho × alto).

Medido en este ordenador:

| Tamaño | Celdas | Tiempo |
|---|---|---|
| 50x50 | 2.500 | 11 ms |
| 100x100 | 10.000 | 43 ms |
| 200x200 | 40.000 | 179 ms |

Cuatro veces más celdas, cuatro veces más tiempo.

## 4.8 Con lista o con recursión

La versión **recursiva** es una función que se llama a sí misma:

```python
def explorar(x, y):
    visited.add((x, y))
    while hay_vecinas_nuevas:
        d = una_al_azar
        abrir(x, y, d)
        explorar(vecina)       # entro; al terminar, vuelvo aquí solo
```

No se ve ninguna pila, pero **la hay**: Python guarda las llamadas pendientes. El laberinto que sale es el mismo.

El problema es que Python solo permite unas 1000 llamadas pendientes. En un 100x100, nuestra pila llega a tener entre **3.200 y 4.500** tarjetas. La versión recursiva se para con `RecursionError`. Una lista no tiene ese límite.

## 4.9 Pila o cola

¿Y si en vez de seguir por la **última** tarjeta siguiéramos por la **primera**? Eso es una **cola**:

```text
PILA (la nuestra)               COLA
+--+--+--+--+--+--+--+--+       +--+--+--+--+--+--+--+--+
|        |              |       |                       |
+--+--+  +--+--+--+--+  +       +  +  +--+--+--+--+--+--+
|     |              |  |       |  |                    |
+  +--+--+--+--+--+  +  +       +  +  +--+--+--+--+--+--+
|  |     |        |  |  |       |  |                    |
+  +  +  +  +--+  +  +  +       +  +  +  +  +  +--+--+--+
|  |  |  |  |  |  |     |       |  |  |  |  |           |
+  +  +  +  +  +  +--+  +       +  +  +  +  +  +--+--+--+
|     |     |  |     |  |       |  |  |  |  |           |
+  +--+--+--+  +  +--+  +       +  +  +  +  +  +  +--+--+
|              |        |       |  |  |  |  |  |        |
+--+--+--+--+--+--+--+--+       +--+--+--+--+--+--+--+--+
5 callejones                    11 callejones
```

Los dos son perfectos, pero el de la cola es un peine aburrido. La pila hace pasillos largos y retorcidos. La cola sí nos servirá en la Fase 7, para **resolver** el laberinto.

## 4.10 Otros algoritmos

| Algoritmo | Idea | Por qué no lo usamos |
|---|---|---|
| **DFS** (el nuestro) | Un explorador que retrocede | Es el elegido |
| **Prim** | Una mancha que crece por un borde al azar | Muchos callejones cortos |
| **Kruskal** | Tira paredes al azar si unen zonas separadas | Hay que llevar la cuenta de las zonas |

Los tres hacen laberintos perfectos. DFS es fácil de explicar y sus pasillos quedan bien.

---

# PARTE 5. El azar y la semilla

Un ordenador no sabe tirar dados de verdad. Hace una cuenta que **parece** azar y que parte de un número, la **semilla**. Mismo número, misma serie:

```python
import random
dado = random.Random(4)
[dado.choice("NESW") for _ in range(6)]    # -> ['E', 'S', 'N', 'W', 'W', 'E']
```

Repite con 4 y sale igual. Con 5 sale `S S N W E N`.

## 5.1 Dónde se usa

```python
self._seed = seed if seed is not None else random.randrange(2 ** 32)   # __init__
self._carve_perfect(random.Random(self._seed))                         # generate
```

- Si no nos dan semilla, se inventa una y **se guarda**. Así `maze.seed` te la dice y puedes repetir el laberinto.
- Pone `is not None` y no solo `if seed` porque el **0** es una semilla válida, y en Python cuenta como falso.
- El dado se crea dentro de `generate()`, así que empieza de cero en cada llamada: llamar dos veces da el mismo laberinto.

## 5.2 ¿Por qué `random.Random(4)` y no `random.seed(4)`?

`random.seed` cambia el dado **de todo el programa**. Si otra parte tira ese mismo dado, nuestro laberinto cambia. Con `random.Random` tenemos un dado propio.

## 5.3 Por qué importa el orden de `DIRECTIONS`

> **▶ Ejecuta:** `python3 -m docu.camara_lenta 3 2 4`  
> Repítelo con 4 y sale igual. Cambia el 4 por otra semilla y compara.

El dado elige una **posición** de la lista. Si `options` es `[E, S]`, la primera es el este. Con otro orden sería `[S, E]` y la misma tirada llevaría al sur.

---

# PARTE 6. El 42

> **▶ Ejecuta:** `python3 -m docu.ver_42 9 7`  
> El centro, la esquina y la plantilla fila a fila. Prueba luego `ver_42 8 7`, donde no cabe.

## 6.1 La idea

Todas las celdas empiezan cerradas, y las del 42 tienen que acabar cerradas. Así que **no hay que hacer nada con ellas**, solo evitar que el explorador entre.

Se consigue mintiéndole: se apuntan como pisadas antes de empezar.

## 6.2 La plantilla

```text
      i = 0123456
  j = 0   #.#.###
  j = 1   #.#...#
  j = 2   ###.###
  j = 3   ..#.#..
  j = 4   ..#.###
```

Mide 7x5 y tiene 20 `#`: 5 + 3 + 6 + 2 + 4.

## 6.3 Colocarlo en el centro

```python
left = self._width // 2 - PATTERN_W // 2
top = self._height // 2 - PATTERN_H // 2
```

"Voy al centro y retrocedo media plantilla". Media plantilla es `7 // 2 = 3` de ancho y `5 // 2 = 2` de alto.

| Laberinto | Centro | Empieza en | Acaba en |
|---|---|---|---|
| 9x7 | (4, 3) | (1, 1) | (7, 5) |
| 10x8 | (5, 4) | (2, 2) | (8, 6) |
| 15x11 | (7, 5) | (4, 3) | (10, 7) |
| 20x15 | (10, 7) | (7, 5) | (13, 9) |

**El centro siempre queda libre**, porque cae en la columna 3 de la plantilla, la vacía.

## 6.4 De la plantilla al laberinto

```python
self._pattern = {(left + i, top + j)
                 for j, row in enumerate(PATTERN_42)
                 for i, char in enumerate(row) if char == "#"}
```

Se lee de abajo arriba: "para cada fila, para cada letra, si es `#`, apunta su celda". Es lo mismo que:

```python
for j, row in enumerate(PATTERN_42):
    for i, char in enumerate(row):
        if char == "#":
            self._pattern.add((left + i, top + j))
```

En un 20x15, el `#` de `i = 2, j = 4` es la celda `(7 + 2, 5 + 4)` = `(9, 9)`.

## 6.5 El tamaño mínimo

Se pide una celda libre a cada lado: `7 + 2 = 9` de ancho y `5 + 2 = 7` de alto. Con ese margen el explorador puede rodearlo y entrar en los huecos. Sin él, los huecos de la plantilla que dan al borde se quedarían **encerrados** y no se llegaría a ellos.

Si no cabe, `pattern_placed` es `False` y el laberinto se hace sin 42. El paquete no imprime nada: avisar es trabajo de la aplicación.

## 6.6 Lo que falta

Si la entrada está **dentro** del 42, el explorador empieza ahí y abre esa celda, así que el dibujo se rompe. Si es la salida, no se puede llegar. Se arregla en la Fase 8, la de validación.

---

# PARTE 7. Todo junto

> **▶ Ejecuta:** `python3 -m docu.ver_explorador 9 7 42 --auto 0.2`  
> Las tres fases a la vez, como una animación. Después, el resultado con el analizador: `python3 -m tests.preview 20 15 42 True`.

```python
maze = MazeGenerator(20, 15, (0, 0), (19, 14), seed=42)
maze.generate()
```

```text
MazeGenerator(...)
  |-- guarda tamaño, entrada, salida y semilla
  '-- _compute_pattern()          FASE 6: apunta las 20 celdas del 42

generate()
  |-- crea la cuadrícula, todo a 15
  '-- _carve_perfect(dado)        FASE 5
        |-- visited = las del 42 + la entrada
        '-- en cada vuelta:
              |-- _neighbour, _in_bounds    ¿qué hay al lado?
              |-- dado.choice               ¿hacia dónde?
              '-- _open_wall                FASE 4: 15 → 13, 15 → 7...
```

Las cuentas de este 20x15: 300 celdas, menos 20 del 42, quedan **280**. Se tiran **279** paredes. El bucle da `2 × 280 - 1` = **559** vueltas.

---

# PARTE 8. Qué pasa si rompo algo

Entender qué falla es la mejor forma de saber para qué sirve cada línea.

| Si cambio... | Pasa esto |
|---|---|
| Quito la línea de la vecina en `_open_wall` | Desde un lado se puede pasar y desde el otro no. Falla `test_open_wall_changes_both_cells` |
| Quito el `_in_bounds` de `_open_wall` | Se puede abrir el borde, y con `-1` se cambia la celda del otro extremo. Falla `test_open_wall_keeps_borders` |
| Quito `cell not in visited` | No para nunca: siempre hay adonde ir y el montón solo crece |
| `stack.pop()` por `break` | Se rinde en el primer atasco y quedan celdas cerradas |
| `rng.choice(options)` por `options[0]` | Sale siempre el mismo, da igual la semilla |
| `set(self._pattern)` por `set()` | El explorador entra en el 42 y el dibujo desaparece |

Así queda con `options[0]`. Es perfecto, pero no tiene ninguna gracia:

```text
+--+--+--+--+--+--+--+--+
|                       |
+--+--+--+--+--+--+--+  +
|  |     |     |     |  |
+  +  +  +  +  +  +  +  +
|  |  |  |  |  |  |  |  |
+  +  +  +  +  +  +  +  +
|  |  |  |  |  |  |  |  |
+  +  +  +  +  +  +  +  +
|  |  |  |  |  |  |  |  |
+  +  +  +  +  +  +  +  +
|     |     |     |     |
+--+--+--+--+--+--+--+--+
```

**Un error que no se ve.** Si solo cambia una de las dos celdas, el dibujo puede parecer correcto, porque `render_ascii` mira la pared **oeste** de cada celda y no la este. Por eso no basta con mirar: están `assert_coherent` y el analizador.

---

# PARTE 9. Preguntas de defensa

Tapa la respuesta e intenta decirla en voz alta.

**¿Qué algoritmo usas?**
DFS iterativo, el *recursive backtracker*, con una lista como pila. Avanza a una vecina sin visitar al azar y retrocede cuando no queda ninguna.

**¿Por qué ese?**
Siempre da un laberinto perfecto, hace pasillos largos y es fácil de explicar.

**¿Por qué no recursivo?**
Python limita las llamadas a unas 1000 y en un 100x100 la pila pasa de 3.000.

**¿Cómo sabes que es perfecto?**
Solo abro hacia celdas nuevas, así que no hay círculos, y no paro hasta visitarlas todas. El test comprueba que hay `celdas - 1` pasos y que se llega a todo.

**¿Por qué guardas las paredes en bits?**
Una celda es un solo número, se consulta con una operación y coincide con el formato del fichero de salida: un dígito hexadecimal por celda.

**¿Qué hace `&= ~d`?**
Apaga el bit de esa pared y deja los demás igual. Si ya estaba apagado, no cambia nada.

**¿Por qué cambias dos celdas?**
La pared es compartida. El enunciado exige que las dos digan lo mismo.

**¿Cómo haces que sea reproducible?**
Con `random.Random(seed)`, un generador propio que se crea en cada `generate()`.

**¿Cómo queda cerrado el 42?**
Marco sus celdas como visitadas antes de empezar. El algoritmo no entra y se quedan a 15.

**¿Qué complejidad tiene?**
O(ancho × alto): cada celda entra y sale de la pila una vez.

**¿Qué pasa si el 42 no cabe?**
Por debajo de 9x7 se omite y `pattern_placed` es `False`. La aplicación muestra el aviso.

---

# PARTE 10. Ejercicios

**Con lápiz**

1. ¿Qué paredes tiene una celda que vale 6?
2. Calcula `7 & ~4`. ¿Qué pared has quitado?
3. Calcula `5 & 8`. ¿Se puede pasar al oeste?
4. Todo a 15 en un 3x2. ¿Qué celdas cambian con `_open_wall(1, 0, S)`, y cuánto valen?
5. En un 4x3 sin 42, ¿cuántas paredes se tiran y cuántas vueltas da el bucle?
6. En un 30x20, ¿cuál es el centro y dónde empieza el 42?

**En el ordenador** (`source .venv/bin/activate` y luego `python3`)

7. Escribe una línea que cuente los callejones de `maze.grid`. Pista: 1.4.
8. Haz que `_carve_perfect` enseñe cuántas tarjetas hay en el montón en cada vuelta.
9. ¿Qué cambiarías para que el explorador empezara en la **salida**? ¿Seguiría siendo perfecto?
10. ¿Qué cambiarías para dibujar un **21** en vez de un 42?

Los tres últimos se parecen a lo que te pueden pedir en la defensa. Deshaz los cambios al terminar.

---

# PARTE 11. Chuleta

```text
N = 1   E = 2   S = 4   W = 8        cerrada = 15

¿hay pared?   celda & d              0 = se puede pasar
quitar        celda &= ~d            y en la vecina con OPPOSITE[d]
poner         celda |= d

celda (x, y)  →  grid[y][x]          primero la fila

pila          stack[-1] mirar    append poner    pop quitar
visited       todo lo pisado, no se borra
stack         el camino hasta aquí

paredes tiradas  = celdas - 1
vueltas          = 2 × celdas - 1
centro           = (ancho // 2, alto // 2)
esquina del 42   = (ancho // 2 - 3, alto // 2 - 2)
mínimo para 42   = 9x7
```

---

# PARTE 12. Soluciones

1. Este y sur (2 + 4). Está abierta por el norte y el oeste.
2. **3**. Has quitado la sur.
3. **0**, así que sí se puede pasar.
4. `(1, 0)` pasa a **11** y `(1, 1)` a **14**.
5. 12 celdas: **11** paredes y **23** vueltas.
6. Centro `(15, 10)`. Empieza en `(12, 8)`.
7. Los callejones son los que tienen tres paredes. En el 20x15 con semilla 42 salen 34, los mismos que cuenta el analizador (31 reales y 3 junto al 42):

   ```python
   sum(cell in (7, 11, 13, 14) for row in maze.grid for cell in row)
   ```

8. Un `print(len(stack))` justo después de `while stack:`. En el 3x2 con semilla 4 sale `1 2 3 4 5 4 3 4 3 2 1`: sube al avanzar y baja al retroceder.
9. Cambia `self._entry` por `self._exit` en las dos líneas del principio. Sale otro laberinto, pero **sigue siendo perfecto**: da igual por dónde se empiece.
10. Solo la plantilla `PATTERN_42`. Con el mismo tamaño (7x5) y la columna 3 vacía, todo lo demás funciona igual:

    ```text
    ###...#
    ..#...#
    ###...#
    #.....#
    ###...#
    ```

---

# A cámara lenta

Primero `source .venv/bin/activate`. Se avanza con Enter y se sale con Ctrl+C.

| Parte | Comando | Qué enseña |
|---|---|---|
| 1, 2 y 3 | `python3 -m docu.ver_martillo` | Tú das los golpes y ves cambiar los interruptores |
| 4 | `python3 -m docu.ver_explorador 3 2 4` | Cada vuelta: qué mira, por qué vale o no, y las tarjetas |
| 4.5 | `python3 -m docu.ver_codigo 3 2 4` | El código real con una flecha y sus variables |
| 6 | `python3 -m docu.ver_42 9 7` | El centro, la esquina y cada fila de la plantilla |
| Todas | `python3 -m docu.camara_lenta 9 7 42` | Solo las paredes que caen |

Los tres `ver_` que llevan números aceptan `--auto 0.3` para que avancen solos cada 0,3 segundos.
