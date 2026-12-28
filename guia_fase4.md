# Fase 4 explicada desde cero

Ve en orden y no pases al siguiente apartado hasta entender el anterior.
Las respuestas de los "Prueba tú" están al final.

## 1. Para qué sirve esta fase

`generate()` crea una caja con todas las paredes puestas. Para que haya pasillos hay que **quitar paredes**.

En esta fase se hace el martillo. Qué paredes romper se decide en la Fase 5.

## 2. Una celda es una habitación

Tiene 4 paredes y cada una vale un número fijo:

```text
        norte = 1
        +------+
oeste   |      |  este
 = 8    |      |  = 2
        +------+
        sur = 4
```

El número de la celda es **la suma de las paredes que siguen en pie**:

```text
las cuatro       1 + 2 + 4 + 8 = 15
sin la este      1 + 4 + 8     = 13
sin la sur       1 + 2 + 8     = 11
sin la norte     2 + 4 + 8     = 14
sin la oeste     1 + 2 + 4     = 7
```

## 3. Una pared, dos números

La pared que separa dos habitaciones es una, pero cada una la ve desde su lado:

```text
+------+------+        +------+------+
|  A   |  B   |   →    |  A      B   |
+------+------+        +------+------+
   15     15              13     7
```

- A pierde su **este**: 15 - 2 = 13.
- B pierde su **oeste**: 15 - 8 = 7.

Si solo cambias A, A dice "se puede pasar" y B dice "hay pared". Por eso siempre se cambian las dos.

**Prueba tú (a):** A está encima de B, las dos valen 15 y tiras la pared que las separa. ¿Cuánto valen?

## 4. Cómo se llama cada habitación

Con `(x, y)`: columna y fila, empezando en 0 arriba a la izquierda.

```text
         x=0     x=1     x=2
      +-------+-------+-------+
y=0   | (0,0) | (1,0) | (2,0) |
      +-------+-------+-------+
y=1   | (0,1) | (1,1) | (2,1) |
      +-------+-------+-------+
```

| Voy al... | Cambia |
|---|---|
| este | `x + 1` |
| oeste | `x - 1` |
| sur | `y + 1` (bajar suma) |
| norte | `y - 1` |

En el código va al revés, `grid[y][x]`, porque el laberinto es una lista de filas: primero eliges la fila y luego la columna.

## 5. Los interruptores: `&`, `|` y `~`

### Los cuatro interruptores

Imagina que cada habitación tiene un cuadro con cuatro interruptores, uno por pared. Siempre están en el mismo orden:

```text
  W     S     E     N
 [1]   [1]   [1]   [1]
  8     4     2     1
```

- **1** es encendido: hay pared.
- **0** es apagado: no hay pared.

El número de la celda es la suma de los que están encendidos. Si apagas la este:

```text
  W     S     E     N
 [1]   [1]   [0]   [1]
  8  +  4  +  0  +  1  =  13
```

El 13 y el `1101` son **lo mismo escrito de dos formas**. Tú ves un 13, y el ordenador por dentro tiene los cuatro interruptores. Eso es el binario, no hay más.

### De interruptores a número

Suma lo que vale cada uno de los encendidos:

```text
 W S E N
 1 0 1 1   →   8 + 2 + 1 = 11
 0 1 1 0   →   4 + 2     = 6
 0 0 0 0   →   0           (sin ninguna pared)
```

### De número a interruptores

Ve de mayor a menor (8, 4, 2, 1) preguntando "¿me cabe?". Si cabe, enciende y réstalo. Si no, apagado.

Con el 13:

```text
¿cabe el 8 en 13?   sí   W = 1   quedan 5
¿cabe el 4 en 5?    sí   S = 1   queda  1
¿cabe el 2 en 1?    no   E = 0   queda  1
¿cabe el 1 en 1?    sí   N = 1   queda  0

13 = 1101
```

Con el 6:

```text
¿cabe el 8 en 6?    no   W = 0   quedan 6
¿cabe el 4 en 6?    sí   S = 1   quedan 2
¿cabe el 2 en 2?    sí   E = 1   queda  0
¿cabe el 1 en 0?    no   N = 0   queda  0

6 = 0110
```

### Todos los números posibles

Con cuatro interruptores hay 16 combinaciones, del 0 al 15. No hace falta aprendérselas, es para consultar:

| Número | W S E N | Paredes | | Número | W S E N | Paredes |
|---|---|---|---|---|---|---|
| 0 | `0000` | ninguna | | 8 | `1000` | W |
| 1 | `0001` | N | | 9 | `1001` | W N |
| 2 | `0010` | E | | 10 | `1010` | W E |
| 3 | `0011` | E N | | 11 | `1011` | W E N |
| 4 | `0100` | S | | 12 | `1100` | W S |
| 5 | `0101` | S N | | 13 | `1101` | W S N |
| 6 | `0110` | S E | | 14 | `1110` | W S E |
| 7 | `0111` | S E N | | 15 | `1111` | todas |

Cada número sale de una sola combinación. Por eso se usan 1, 2, 4 y 8: si fueran 1, 2, 3 y 4, un 3 podría ser "la tercera pared" o "la primera y la segunda".

Python te los enseña:

```bash
python3 -c "print(format(13, '04b'))"
```

Sale `1101`.

**Prueba tú (b):** ¿qué interruptores tiene encendidos el 9? ¿Y qué número es `1110`?

### Las direcciones también son interruptores

`N`, `E`, `S` y `W` son números con **un solo interruptor encendido**:

```text
     W S E N
N    0 0 0 1   = 1
E    0 0 1 0   = 2
S    0 1 0 0   = 4
W    1 0 0 0   = 8
```

Así que `d` sirve para señalar uno: "este de aquí". Con eso se pueden hacer tres cosas: apagarlo, encenderlo o mirarlo.

### Apagar uno: `celda & ~d`

Queremos quitar la este de una celda que vale 15. Son dos pasos.

**Paso 1: `~` cambia todos los interruptores.** Los 0 pasan a 1 y los 1 a 0:

```text
      W S E N
 E    0 0 1 0     "solo la este"
~E    1 1 0 1     "todas menos la este"
```

**Paso 2: `&` compara columna por columna.** Deja un 1 solo si hay un 1 **arriba y abajo**:

```text
           W S E N
celda      1 1 1 1     = 15
~E         1 1 0 1
           -------
           1 1 0 1     = 13
```

Mira cada columna por separado:

```text
W:  1 y 1  →  1    la pared se queda
S:  1 y 1  →  1    la pared se queda
E:  1 y 0  →  0    apagada
N:  1 y 1  →  1    la pared se queda
```

`~E` funciona como una plantilla: donde tiene un 1 deja la pared como estaba, y donde tiene un 0 la borra.

Otro ejemplo, quitar ahora la sur de ese 13:

```text
           W S E N
celda      1 1 0 1     = 13
~S         1 0 1 1
           -------
           1 0 0 1     = 9
```

La este ya estaba apagada y sigue apagada: la plantilla nunca enciende nada.

### Encender uno: `celda | d`

`|` también va columna por columna, pero deja un 1 si hay un 1 **en cualquiera de los dos**:

```text
           W S E N
celda      1 1 0 1     = 13
E          0 0 1 0
           -------
           1 1 1 1     = 15
```

La este se enciende y las demás no cambian. Aquí no hace falta `~`.

### Mirar uno: `celda & d`

Sin el `~`, `&` tapa todo menos el interruptor que señala `d`:

```text
¿tiene pared este?            ¿tiene pared norte?

        W S E N                       W S E N
celda   1 1 0 1   = 13        celda   1 1 0 1   = 13
E       0 0 1 0               N       0 0 0 1
        -------                       -------
        0 0 0 0   = 0                 0 0 0 1   = 1
```

- Si da **0**, está apagado: no hay pared.
- Si da **otra cosa**, está encendido: hay pared.

Por eso `_is_open` pregunta `celda & d == 0`: "¿está apagado?".

### El `=` del final lo guarda

`&=` y `|=` son atajos, igual que `+=`:

```python
a += 1        # lo mismo que a = a + 1
a &= ~d       # lo mismo que a = a & ~d
a |= d        # lo mismo que a = a | d
```

Sin el `=`, Python hace la cuenta pero la celda no cambia.

Así que esta línea:

```python
self._grid[y][x] &= ~d
```

se lee: **"en esta celda, apaga la pared `d` y deja las demás como estaban"**.

### ¿Y por qué no restar?

Porque si la pared ya no está, restar estropea el número:

```text
quitar la este dos veces
restando      15 → 13 → 11    mal: 11 es "falta la sur"
con &= ~d     15 → 13 → 13    bien: no cambia nada
```

### Las tres operaciones juntas

| Código | Se lee | Ejemplo con la este |
|---|---|---|
| `celda & d` | ¿está la pared `d`? (0 = no) | `13 & 2` da `0` |
| `celda &= ~d` | quita la pared `d` | 15 → 13 |
| `celda \|= d` | pon la pared `d` | 13 → 15 |

Compruébalo en Python:

```bash
python3 -c "print(15 & ~2, 13 & ~2, 13 | 2, 13 & 2)"
```

Sale `13 13 15 0`. (Si haces `print(~2)` sale `-3`. Es normal, Python escribe así los números dados la vuelta. Al juntarlo con `&` sale bien.)

**Prueba tú (c):** ¿cuánto es `15 & ~4`? ¿Qué pared has quitado?

## 6. Los cinco métodos

Están en `mazegen/generator.py`. `d` es una dirección: `N`, `E`, `S` o `W`. El `_` del principio significa "uso interno".

| Método | Pregunta u orden |
|---|---|
| `_in_bounds(x, y)` | ¿Existe esta celda? |
| `_neighbour(x, y, d)` | ¿Qué celda hay al otro lado? |
| `_is_open(x, y, d)` | ¿Se puede pasar por ahí? |
| `_open_wall(x, y, d)` | Tira la pared |
| `_close_wall(x, y, d)` | Vuelve a ponerla |

### `_open_wall` a cámara lenta

Laberinto de 3x2 cerrado, y llamamos a `_open_wall(0, 0, E)`:

```python
nx, ny = self._neighbour(x, y, d)       # la vecina es (1, 0)
if not self._in_bounds(nx, ny):         # ¿existe? sí, así que sigue
    return
self._grid[y][x] &= ~d                  # (0, 0): quita E, 15 → 13
self._grid[ny][nx] &= ~OPPOSITE[d]      # (1, 0): quita W, 15 → 7
```

`OPPOSITE[E]` es `W`: mi este es el oeste de la vecina.

Ahora con el borde, `_open_wall(0, 0, W)`:

```python
nx, ny = self._neighbour(x, y, d)       # la vecina es (-1, 0)
if not self._in_bounds(nx, ny):         # no existe
    return                              # termina sin tocar nada
```

Así el borde nunca se rompe.

`_close_wall` es igual, pero con `|=`. Servirá en la Fase 9.

**Prueba tú (d):** en el 3x2 cerrado, ¿qué celdas cambian y cuánto valen con `_open_wall(1, 0, S)`? ¿Y con `_open_wall(2, 0, E)`?

## 7. Los tests: `tests/test_mazegen.py`

### Qué es un test

Una función que usa tu código y comprueba el resultado, para no tener que mirarlo tú a mano cada vez.

`assert` significa **"esto tiene que ser verdad"**:

```python
assert 1 + 1 == 2     # verdad: sigue
assert 1 + 1 == 3     # mentira: el test falla y te avisa
```

Todos siguen los mismos tres pasos: **preparar, hacer y comprobar**.

`pytest` busca las funciones que empiezan por `test_` y las ejecuta:

```bash
source .venv/bin/activate
pytest -q
```

Cada punto es un test que pasa. Una `F` es uno que falla.

### Las ayudas

No empiezan por `test_`, así que no son tests. Las usan los tests:

| Ayuda | Qué hace |
|---|---|
| `make()` | Crea un laberinto de 10x8 con `generate()` |
| `make_closed()` | Lo mismo, con todas las celdas a 15 |
| `assert_coherent(grid)` | Las vecinas dicen lo mismo de su pared común |
| `assert_borders_closed(grid)` | El borde está cerrado |

Ahora `make` y `make_closed` dan lo mismo. En la Fase 5 `generate()` hará pasillos, y estos tests seguirán necesitando una caja cerrada.

`assert_coherent` mira en cada celda solo la vecina del este y la del sur. Basta con eso: así pasa por todas las paredes una vez.

### Test 1: al abrir cambian las dos celdas

```python
gen = make_closed()              # preparar: todo a 15
gen._open_wall(2, 3, E)          # hacer: tirar la este de (2, 3)
assert gen._grid[3][2] == 13     # comprobar: la celda ha perdido su este
assert gen._grid[3][3] == 7      # la vecina (3, 3) ha perdido su oeste
assert gen._is_open(2, 3, E)     # se puede ir
assert gen._is_open(3, 3, W)     # y se puede volver
assert_coherent(gen.grid)        # y nadie se contradice
```

Ojo: la celda `(2, 3)` es `_grid[3][2]`, primero la fila.

### Test 2: el borde no se rompe

```python
gen = make_closed()
gen._open_wall(0, 0, N)          # esquina de arriba a la izquierda
gen._open_wall(0, 0, W)
gen._open_wall(9, 7, S)          # esquina de abajo a la derecha
gen._open_wall(9, 7, E)
assert gen.grid == make_closed().grid
assert_borders_closed(gen.grid)
```

Da cuatro martillazos hacia la calle. El penúltimo paso compara con una caja nueva: tiene que estar igual.

La última esquina es `(9, 7)` porque en un 10x8 se cuenta desde 0.

### Test 3: cerrar deshace abrir

```python
gen = make_closed()
gen._open_wall(4, 4, S)
gen._close_wall(4, 4, S)
assert gen.grid == make_closed().grid
```

Tira una pared y la vuelve a poner. Tiene que quedar como nueva.

### Rómpelo a propósito

Es la mejor forma de entender para qué sirven. En `_open_wall`, pon un `#` delante de la última línea:

```python
# self._grid[ny][nx] &= ~OPPOSITE[d]
```

Ahora solo cambia una de las dos celdas. Ejecuta `pytest -q` y verás algo así:

```text
F..
E       assert 15 == 7
1 failed, 2 passed
```

Se lee: "la vecina vale 15 y debería valer 7". El test ha pillado el error. **Quita el `#`** y vuelve a ejecutarlo: tienen que pasar los 3.

## 8. Usa el martillo a mano

`tests.preview` sigue saliendo cerrado, porque `generate()` todavía no usa el martillo. Pruébalo tú:

```bash
python3 -c "
from mazegen import MazeGenerator
from mazegen.constants import E, S
from tests.helpers import render_ascii
m = MazeGenerator(3, 2, (0, 0), (2, 1))
m.generate()
m._open_wall(0, 0, E)
m._open_wall(1, 0, S)
print(m.grid)
print(render_ascii(m.grid))
"
```

Sale esto:

```text
[[13, 3, 15], [15, 14, 15]]
+--+--+--+
|     |  |
+--+  +--+
|  |  |  |
+--+--+--+
```

La celda `(1, 0)` vale 3 porque ha perdido dos paredes: 15 - 8 - 4.

Añade `m._open_wall(1, 1, E)` antes de los `print` y ya se puede llegar a la salida.

## 9. Respuestas

- **(a)** A vale **11** (pierde su sur, 15 - 4) y B vale **14** (pierde su norte, 15 - 1).
- **(b)** El 9 tiene encendidos **W y N** (8 + 1). `1110` es **14** (8 + 4 + 2).
- **(c)** **11**. Has quitado la sur.
- **(d)** Con la primera, `(1, 0)` pasa a **11** y `(1, 1)` a **14**. Con la segunda no cambia **nada**: `(3, 0)` no existe.

## 10. Qué viene ahora

La Fase 5: un algoritmo que va usando `_open_wall` para crear un laberinto de verdad.
