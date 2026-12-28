# Fase 2 explicada desde cero

## 1. Qué es el proyecto

Un programa que **crea laberintos**. Le das un fichero con el tamaño, la entrada y la salida. Él inventa un laberinto, lo dibuja y lo guarda en un fichero.

- **Tú** haces el motor (`mazegen`): inventa el laberinto y encuentra el camino.
- **Compi** hace la aplicación: lee la configuración, dibuja el laberinto en una ventana y guarda el fichero.

Tu parte no dibuja nada. Solo le entrega **números** a Compi.

## 2. Un laberinto es una hoja cuadriculada

Cada cuadradito es una **celda**. Cada celda puede tener pared en 4 lados: norte (arriba), este (derecha), sur (abajo) y oeste (izquierda).

Al principio están todas las paredes puestas:

```text
+--+--+
|  |  |
+--+--+
|  |  |
+--+--+
```

Para hacer el laberinto se **quitan paredes** hasta que haya pasillos:

```text
+--+--+
|     |
+--+  +
|     |
+--+--+
```

Aquí se han quitado tres: la que separaba las dos celdas de arriba, la que separaba las dos de abajo y la que había entre las dos de la derecha.

## 3. Cómo se convierte una celda en un número

Python no ve dibujos, así que cada pared tiene un precio:

| Pared | Precio |
|---|---|
| Norte | 1 |
| Este | 2 |
| Sur | 4 |
| Oeste | 8 |

**El número de la celda es la suma de las paredes que tiene puestas.**

| Paredes puestas | Suma | Número |
|---|---|---|
| Las cuatro | 1 + 2 + 4 + 8 | 15 |
| Todas menos la este | 1 + 4 + 8 | 13 |
| Solo norte y sur | 1 + 4 | 5 |
| Ninguna | | 0 |

¿Por qué 1, 2, 4 y 8, y no 1, 2, 3 y 4? Porque así cada suma solo sale de una forma. Con 1, 2, 3 y 4, un 3 podría ser "la pared del 3" o "la del 1 y la del 2", y no sabrías cuál. Con 1, 2, 4 y 8, un 3 solo puede ser norte y este.

## 4. La cuadrícula completa

Es una lista de filas. El primer dibujo, todo cerrado:

```python
[[15, 15],    # fila de arriba
 [15, 15]]    # fila de abajo
```

El segundo, con pasillos:

```python
[[13, 3],
 [13, 6]]
```

La celda de arriba a la izquierda vale 13 porque ha perdido la pared este.

### Cómo se busca una celda

Cada celda tiene una posición `(x, y)`: `x` es la columna, `y` es la fila. Se empieza a contar en 0 desde arriba a la izquierda.

```text
        x=0  x=1
y=0      13    3
y=1      13    6
```

En Python se escribe `grid[y][x]`, **primero la fila y luego la columna**. La celda `(1, 0)` es `grid[0][1]`, que vale 3.

## 5. `constants.py`: la chuleta

Es una hoja de apuntes con datos que nunca cambian. No hace nada por sí sola: el resto de ficheros la consultan.

¿Para qué tenerla? Compara:

```python
if celda & 2:    # ¿qué era el 2?
if celda & E:    # ah, la pared este
```

Se entiende mejor, y cada dato está escrito en un solo sitio.

### `N`, `E`, `S`, `W`

Los precios de las paredes: 1, 2, 4 y 8.

El símbolo `&` pregunta si una pared está dentro del número:

- `13 & N` da 1. No es cero, así que **hay** pared norte.
- `13 & E` da 0, así que **no hay** pared este.

### `ALL_WALLS`

Vale 15: una celda con las cuatro paredes. En el código pone `N | E | S | W`. El símbolo `|` junta las paredes, y aquí da lo mismo que sumarlas.

### `DIRECTIONS`

La lista `(N, E, S, W)`. Sirve para mirar los cuatro lados de una celda uno a uno, siempre en el mismo orden. Si el orden cambiara, la misma semilla daría otro laberinto.

### `DELTA`

Dice **cómo moverse** a la celda de al lado: cuánto hay que sumar a `x` y a `y`.

| Hacia | x | y | Qué significa |
|---|---|---|---|
| Norte | 0 | -1 | subes una fila |
| Este | +1 | 0 | una columna a la derecha |
| Sur | 0 | +1 | bajas una fila |
| Oeste | -1 | 0 | una columna a la izquierda |

Subir **resta** porque la fila 0 está arriba.

Ejemplo: estás en `(2, 1)` y vas al este. `DELTA[E]` es `(1, 0)`, así que acabas en `(3, 1)`.

### `OPPOSITE`

Dice cuál es el lado contrario: norte con sur, este con oeste.

Hace falta porque una pared la comparten dos celdas:

```text
+--+--+
| A| B|
+--+--+
```

La pared del medio es la **este de A** y también la **oeste de B**. Si la quitas, hay que cambiar los dos números:

- A pierde la este: 15 - 2 = 13
- B pierde la oeste: 15 - 8 = 7

Si cambias solo uno, A dice que se puede pasar y B dice que no. `OPPOSITE[E]` da `W`, y así sabes qué pared quitarle a la vecina.

### `LETTER`

Pasa del número a la letra: 1 es `"N"`, 2 es `"E"`, etc. Se usará para escribir el camino final, por ejemplo `"EESSW"`.

### ¿Se usa ya todo?

No. Ahora mismo solo se usa `ALL_WALLS`. `DIRECTIONS`, `DELTA` y `OPPOSITE` harán falta al quitar paredes, y `LETTER` al escribir el camino.

## 6. `errors.py`: los avisos

Aquí están los nombres de los errores de tu paquete. Si alguien pide un laberinto imposible, por ejemplo de ancho -5, el motor avisará con uno de ellos.

- `MazeError`: el general, "ha fallado algo del laberinto".
- `InvalidParameterError`: más concreto, "los datos que me has dado no valen". Es un tipo de `MazeError`.

Las clases están casi vacías porque lo que importa es el nombre. Todavía no se usan, eso llega en la Fase 8.

## 7. `generator.py`: la máquina

`MazeGenerator` es una máquina de hacer laberintos:

```python
m = MazeGenerator(4, 3, (0, 0), (3, 2))  # la configuras
m.generate()                             # pulsas el botón
print(m.grid)                            # miras lo que ha salido
```

1. **Configurar.** 4 de ancho, 3 de alto, entrada en `(0, 0)` y salida en `(3, 2)`. Solo se guardan los datos, aún no hay laberinto.
2. **Pulsar el botón.** `generate()` crea la cuadrícula. Hoy solo hace el primer paso: la hoja con todas las paredes puestas.
3. **Mirar.** `m.grid` te da los números.

Sale esto:

```text
[[15, 15, 15, 15], [15, 15, 15, 15], [15, 15, 15, 15]]
```

Tres filas de cuatro celdas, todas cerradas. Dibujado:

```text
+--+--+--+--+
|  |  |  |  |
+--+--+--+--+
|  |  |  |  |
+--+--+--+--+
|  |  |  |  |
+--+--+--+--+
```

Lo demás que puedes pedirle a la máquina:

| Pides | Te da | Hoy |
|---|---|---|
| `m.seed` | La semilla | Ya funciona |
| `m.solve()` | El camino de la entrada a la salida | Vacío |
| `m.pattern_cells` | Las celdas que dibujan el 42 | Vacío |
| `m.pattern_placed` | Si el 42 cabía | Siempre `False` |

### Qué es la semilla

El laberinto se hará al azar, pero el azar del ordenador sale de un número inicial: la semilla. Con la misma semilla y los mismos datos sale siempre el mismo laberinto. Si no le das una, la máquina la elige y la guarda para que puedas repetirlo.

### Por qué `grid` da una copia

Te da una fotocopia de la cuadrícula. Si alguien escribe encima, tu original sigue bien.

## 8. `__init__.py`: la puerta de entrada

Le dice a Python que `mazegen` es un paquete y qué se puede usar desde fuera. Gracias a él, Compi escribe `from mazegen import MazeGenerator` sin saber en qué fichero está.

## 9. Para qué sirve ya, si no hace laberintos

Para que Compi pueda empezar. Ya sabe qué botones tiene la máquina y qué le devuelve. Tú irás mejorando lo de dentro y su código no tendrá que cambiar.

Lo siguiente es la Fase 3 (dibujar la cuadrícula en la terminal) y la Fase 4 (quitar paredes).

## 10. Comprueba si lo has pillado

1. Una celda tiene pared al norte y al oeste, y nada más. ¿Qué número es?
2. Una celda vale 11. ¿Qué pared le falta?
3. Estás en `(2, 2)` y vas al norte. ¿A qué celda llegas?
4. Dos celdas están una encima de otra, las dos valen 15. Quitas la pared que comparten. ¿Cuánto vale cada una?

<details>
<summary>Respuestas</summary>

1. 1 + 8 = **9**.
2. 15 - 11 = 4, le falta la **sur**.
3. A **(2, 1)**: subir resta 1 a la `y`.
4. La de arriba pierde la sur: 15 - 4 = **11**. La de abajo pierde la norte: 15 - 1 = **14**.

</details>
