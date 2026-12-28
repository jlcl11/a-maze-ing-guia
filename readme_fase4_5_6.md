# Fases 4, 5 y 6 explicadas despacio

Lee un apartado, para, y pasa al siguiente solo si lo has entendido. Las fases 4 y 5 usan **el mismo laberinto pequeño**, de 3 celdas de ancho y 2 de alto. En la 6 hace falta uno mayor para que quepa el 42.

## 1. Qué queremos conseguir

Empezamos con esto, seis habitaciones cerradas:

```text
+--+--+--+
|  |  |  |
+--+--+--+
|  |  |  |
+--+--+--+
```

Y queremos acabar con esto, un laberinto:

```text
+--+--+--+
|     |  |
+--+  +  +
|        |
+--+--+--+
```

La única diferencia es que **faltan paredes**. Hacer un laberinto es solo eso: tirar paredes. Hay tres problemas:

1. **¿Cómo se tira una pared?** Eso es la Fase 4.
2. **¿Qué paredes tiro?** Eso es la Fase 5.
3. **¿Cuáles no se pueden tocar?** Eso es la Fase 6, el dibujo del 42.

## 2. Cómo se llama cada habitación

Con dos números, `(x, y)`: cuánto a la derecha y cuánto abajo. Se cuenta desde 0.

```text
         x=0     x=1     x=2
      +-------+-------+-------+
y=0   | (0,0) | (1,0) | (2,0) |
      +-------+-------+-------+
y=1   | (0,1) | (1,1) | (2,1) |
      +-------+-------+-------+
```

`(2, 1)` es: 2 a la derecha, 1 abajo.

## 3. Cómo sabe el ordenador qué paredes hay

No guarda dibujos, guarda números. Cada pared tiene un precio:

```text
          norte = 1
          +------+
oeste = 8 |      | este = 2
          +------+
           sur = 4
```

El número de una habitación es la **suma de las paredes que tiene**:

- Las cuatro: `1 + 2 + 4 + 8 = 15`
- Todas menos la este: `1 + 4 + 8 = 13`
- Solo la sur: `4`

Con todo cerrado, las seis valen 15:

```text
15  15  15
15  15  15
```

Tirar una pared es **quitarle su precio** al número. Nada más.

---

# FASE 4: cómo se tira una pared

## 4. Una pared es de dos habitaciones

Quiero pasar de `(0, 0)` a `(1, 0)`. Entre ellas hay una sola pared:

```text
+-------+-------+
| (0,0) | (1,0) |
+-------+-------+
        ^
     esta pared
```

- Para `(0, 0)` es su pared **este**.
- Para `(1, 0)` es su pared **oeste**.

Es la misma pared, pero está apuntada **en los dos números**. Hay que cambiar los dos:

```text
(0, 0):  15 - 2 (este)  = 13
(1, 0):  15 - 8 (oeste) = 7
```

Si cambiamos solo uno, una habitación dice "se puede pasar" y la otra dice "hay pared".

## 5. El método `_open_wall`

Se le dice en qué habitación estoy y hacia dónde golpeo: `_open_wall(0, 0, E)`.

```python
nx, ny = self._neighbour(x, y, d)
```
"¿Qué habitación hay al este de `(0, 0)`?" Responde `(1, 0)`. La `n` de `nx, ny` es de *neighbour*, vecina.

```python
if not self._in_bounds(nx, ny):
    return
```
"¿Existe esa habitación?" Si no existe, es que estoy golpeando la pared de la calle. `return` significa irse sin hacer nada.

```python
self._grid[y][x] &= ~d
```
Quita la pared en **mi** número: 15 → 13.

```python
self._grid[ny][nx] &= ~OPPOSITE[d]
```
Quita la pared en el número de la **vecina**: 15 → 7. `OPPOSITE` da el lado contrario: el de este es oeste.

### ¿Qué es eso de `&= ~d`?

Léelo como **"quita la pared `d`"**. Es como restar, pero más seguro: si la pared ya no estaba, no hace nada. Restando dos veces, el número quedaría mal.

### ¿Por qué `[y][x]` y no `[x][y]`?

Porque `_grid` es una lista de **filas**. Primero dices la fila (`y`) y luego la posición dentro de ella (`x`).

> **Para aquí.** La Fase 4 es solo esto: `_open_wall` tira una pared y corrige los dos números. No sabe qué pared conviene tirar.

---

# FASE 5: qué paredes tiro

## 6. ¿Por qué no tirarlas al azar?

Porque puede salir mal de dos formas:

- Quedan habitaciones cerradas a las que no se llega.
- Se forman círculos, y hay varios caminos para ir al mismo sitio.

Hace falta una regla. Es esta:

> **Solo tiro una pared si al otro lado hay una habitación que nunca he pisado.**

## 7. El explorador

Imagina a alguien dentro del laberinto con un martillo:

1. Mira las habitaciones de al lado. ¿Hay alguna sin pisar?
2. **Sí:** elige una al azar, tira la pared y entra.
3. **No:** vuelve a la habitación de la que venía.
4. Vuelve al punto 1.

Termina cuando intenta volver atrás desde la entrada, porque ya no hay "atrás".

## 8. Lo que lleva en los bolsillos

**Una lista de habitaciones pisadas**, `visited`. Solo crece, nunca se borra nada. Sirve para saber si una habitación es nueva.

**Un montón de tarjetas**, `stack` (la pila). Cada vez que entra en una habitación, pone encima una tarjeta con su nombre:

```text
entra en (0,0)      entra en (1,0)      entra en (1,1)

                                          | (1,1) |  <- estoy aquí
                      | (1,0) |           | (1,0) |
  | (0,0) |           | (0,0) |           | (0,0) |
  +-------+           +-------+           +-------+
```

La tarjeta de **arriba** dice dónde está. Para volver atrás, tira la de arriba, y la que aparece debajo es la habitación anterior:

```text
  | (1,1) |  <- la tiro
  | (1,0) |             | (1,0) |  <- ahora estoy aquí
  | (0,0) |             | (0,0) |
  +-------+             +-------+
```

En Python:

| Quiero | Escribo |
|---|---|
| Mirar la de arriba | `stack[-1]` |
| Poner una | `stack.append(cell)` |
| Tirar la de arriba | `stack.pop()` |

**¿En qué se diferencian?** `visited` recuerda *todo* lo pisado. `stack` solo guarda el camino *desde la entrada hasta donde estoy*.

## 9. El recorrido completo, vuelta a vuelta

La `X` es donde está el explorador. Al principio está en `(0, 0)` y todo vale 15.

### Vuelta 1: estoy en (0, 0)

- Norte: es la calle. No.
- Este: `(1, 0)`, sin pisar. **Vale.**
- Sur: `(0, 1)`, sin pisar. **Vale.**
- Oeste: es la calle. No.

Puede elegir este o sur. Sale **este**. Tira la pared y entra:

```text
+--+--+--+
|   X |  |      (0,0): 15 → 13
+--+--+--+      (1,0): 15 → 7
|  |  |  |
+--+--+--+      tarjetas: (0,0) (1,0)
```

### Vuelta 2: estoy en (1, 0)

- Este: `(2, 0)`, sin pisar. **Vale.**
- Sur: `(1, 1)`, sin pisar. **Vale.**
- Oeste: `(0, 0)`, ya pisada. No.

Sale **sur**:

```text
+--+--+--+
|     |  |      (1,0): 7 → 3
+--+  +--+      (1,1): 15 → 14
|  | X|  |
+--+--+--+      tarjetas: (0,0) (1,0) (1,1)
```

### Vuelta 3: estoy en (1, 1)

Valen este `(2, 1)` y oeste `(0, 1)`. Sale **este**:

```text
+--+--+--+
|     |  |      (1,1): 14 → 12
+--+  +--+      (2,1): 15 → 7
|  |    X|
+--+--+--+      tarjetas: (0,0) (1,0) (1,1) (2,1)
```

### Vuelta 4: estoy en (2, 1)

Solo vale **norte**, `(2, 0)`:

```text
+--+--+--+
|     | X|      (2,1): 7 → 6
+--+  +  +      (2,0): 15 → 11
|  |     |
+--+--+--+      tarjetas: (0,0) (1,0) (1,1) (2,1) (2,0)
```

### Vuelta 5: estoy en (2, 0) y no puedo seguir

- Sur: `(2, 1)`, ya pisada. No.
- Oeste: `(1, 0)`, ya pisada. **No, aunque esté justo al lado.**

Si tirase esa pared oeste se formaría un círculo: `(1,0)`, `(1,1)`, `(2,1)`, `(2,0)` y otra vez `(1,0)`. La regla del apartado 6 lo evita.

No hay opciones, así que tira la tarjeta de arriba. **No toca ninguna pared.**

```text
tarjetas: (0,0) (1,0) (1,1) (2,1)
```

### Vuelta 6: estoy otra vez en (2, 1)

Ya no queda nada nuevo al lado. Tira otra tarjeta:

```text
tarjetas: (0,0) (1,0) (1,1)
```

### Vuelta 7: estoy otra vez en (1, 1)

Al oeste está `(0, 1)`, que **sigue sin pisar**. Para esto servía volver atrás. Sale **oeste**:

```text
+--+--+--+
|     |  |      (1,1): 12 → 4
+--+  +  +      (0,1): 15 → 13
| X      |
+--+--+--+      tarjetas: (0,0) (1,0) (1,1) (0,1)
```

### Vueltas 8 a 11: a casa

Ya están las seis pisadas. En cada vuelta mira, no encuentra nada y tira una tarjeta: `(0,1)`, `(1,1)`, `(1,0)` y `(0,0)`. No quedan tarjetas. **Fin.**

Los números finales:

```text
13   3  11
13   4   6
```

## 10. Ahora sí, el código

Es exactamente lo que acabas de leer:

```python
visited = set(self._pattern)       # las del 42 (Fase 6); aquí, ninguna
visited.add(self._entry)           # ya he pisado la entrada
stack = [self._entry]              # y pongo su tarjeta

while stack:                       # mientras queden tarjetas
    x, y = stack[-1]               # miro la de arriba: estoy aquí

    options = []                   # MIRAR alrededor
    for d in DIRECTIONS:           # norte, este, sur, oeste
        cell = self._neighbour(x, y, d)
        if self._in_bounds(*cell) and cell not in visited:
            options.append(d)      # existe y es nueva: vale

    if not options:                # ATASCADO
        stack.pop()                # tiro la tarjeta
        continue                   # y empiezo otra vuelta

    d = rng.choice(options)        # AVANZAR: elijo una al azar
    self._open_wall(x, y, d)       # tiro la pared  <-- FASE 4
    cell = self._neighbour(x, y, d)
    visited.add(cell)              # la apunto como pisada
    stack.append(cell)             # pongo su tarjeta: he entrado
```

En cada vuelta pasa **una de dos cosas**: o avanza y tira una pared, o retrocede y tira una tarjeta.

En la vuelta 1, por ejemplo: `x, y` es `(0, 0)`, `options` es `[E, S]`, `d` es `E` y `cell` acaba siendo `(1, 0)`.

> **Para aquí.** La Fase 5 es solo esto: el explorador pisa todas las habitaciones nuevas que puede, y para avanzar tira paredes.

---

# FASE 6: el dibujo del 42

## 11. Qué queremos conseguir

El enunciado pide que en el laberinto se vea un **42**, hecho con habitaciones cerradas por los cuatro lados. En uno de 9x7 queda así (`##` es una celda del 42):

```text
+--+--+--+--+--+--+--+--+--+
|                          |
+--+--+  +--+--+--+--+--+  +
|  |##|  |##|  |##|##|##|  |
+  +--+  +--+  +--+--+--+  +
|  |##|  |##|        |##|  |
+  +--+--+--+  +--+--+--+  +
|  |##|##|##|  |##|##|##|  |
+  +--+--+--+  +--+--+--+  +
|        |##|  |##|        |
+  +  +--+--+  +--+--+--+  +
|  |     |##|  |##|##|##|  |
+  +--+  +--+  +--+--+--+  +
|     |                    |
+--+--+--+--+--+--+--+--+--+
```

## 12. El truco: no hay que dibujar nada

Al empezar, **todas** las habitaciones están cerradas (15). Las del 42 tienen que **acabar** cerradas. Así que basta con que el explorador **no entre** en ellas.

¿Y en qué habitaciones no entra nunca? En las que ya están en `visited`. Pues le mentimos: antes de empezar, le decimos que las del 42 ya las ha pisado.

```python
visited = set(self._pattern)     # "estas ya las has pisado" (mentira)
visited.add(self._entry)         # esta sí la ha pisado
```

Cuando mira alrededor y ve una celda del 42, piensa "ya pisada" y la rodea. Nadie golpea sus paredes y se queda a 15.

Esa línea ya estaba en la Fase 5, pero `_pattern` estaba vacío. **La Fase 6 solo tiene que rellenarlo.**

## 13. La plantilla

El dibujo está escrito con texto. Cada `#` es una celda del 42:

```text
        i = 0123456
    j = 0   #.#.###
    j = 1   #.#...#
    j = 2   ###.###
    j = 3   ..#.#..
    j = 4   ..#.###
            ---  ---
             4    2
```

Mide 7 de ancho y 5 de alto, y tiene 20 `#`. La columna 3 está vacía: separa el 4 del 2.

`i` y `j` son la posición **dentro de la plantilla**. No son todavía `x` e `y` del laberinto.

## 14. Dónde se coloca

Es como pegar una pegatina en el centro de una hoja: hay que saber dónde va su **esquina de arriba a la izquierda**.

```python
left = self._width // 2 - PATTERN_W // 2
top = self._height // 2 - PATTERN_H // 2
```

`//` divide y quita los decimales. "Voy al centro y retrocedo media pegatina". En el 9x7:

```text
left = 9 // 2 - 7 // 2 = 4 - 3 = 1
top  = 7 // 2 - 5 // 2 = 3 - 2 = 1
```

La pegatina empieza en `(1, 1)`. Para cada `#` se suma su posición a la de la esquina:

| `#` en la plantilla `(i, j)` | Celda del laberinto `(left + i, top + j)` |
|---|---|
| `(0, 0)` | `(1, 1)` |
| `(2, 0)` | `(3, 1)` |
| `(6, 4)` | `(7, 5)` |

**El centro queda libre.** La columna vacía de la plantilla, la 3, cae justo en el centro. Hace falta para el modo Pac-Man, donde el jugador empieza ahí.

## 15. ¿Y si no cabe?

Hace falta una celda libre alrededor para que el explorador pueda rodearlo:

```text
ancho: 1 + 7 + 1 = 9
alto:  1 + 5 + 1 = 7
```

Si el laberinto mide menos de **9x7**, no se pone el 42. El laberinto se crea igual, sin él. No es un error de nuestro paquete: `pattern_placed` se queda en `False`, y la app de Compi lo mira y escribe el aviso.

## 16. El código: `_compute_pattern`

```python
if self._width < PATTERN_W + 2 or self._height < PATTERN_H + 2:
    return                                      # no cabe: me voy
left = self._width // 2 - PATTERN_W // 2        # esquina de la pegatina
top = self._height // 2 - PATTERN_H // 2
self._pattern = {(left + i, top + j)
                 for j, row in enumerate(PATTERN_42)
                 for i, char in enumerate(row) if char == "#"}
self._pattern_placed = True                     # sí cabe
```

Lo de las llaves es un bucle escrito en corto. Hace lo mismo que esto:

```python
for j, row in enumerate(PATTERN_42):      # cada fila, con su número
    for i, char in enumerate(row):        # cada letra, con su número
        if char == "#":
            self._pattern.add((left + i, top + j))
```

`enumerate` da cada cosa con su posición: `0, "#.#.###"`, luego `1, "#.#...#"`...

Se llama desde `__init__`, así el 42 ya está calculado cuando el explorador empieza.

**Ojo:** todavía no se comprueba que la entrada o la salida no caigan **encima** del 42. Si pasa, el laberinto sale mal. Se arregla en la Fase 8.

---

# LAS TRES JUNTAS

## 17. Cómo se conectan

| Fase | Quién es | Qué sabe |
|---|---|---|
| 4 | El martillo | Cómo se tira una pared |
| 5 | El explorador | Qué pared tirar |
| 6 | El cartel de "no pasar" | Qué celdas no se tocan |

```text
__init__()
   _compute_pattern()               FASE 6: apunta las celdas del 42

generate()
   1. pone todas las celdas a 15
   2. _carve_perfect()              FASE 5: el explorador
          visited = el 42             <- lo que apuntó la Fase 6
          _open_wall()                <- el martillo de la Fase 4
          _open_wall()
          ... una vez por cada habitación nueva
```

Las conexiones son **dos líneas** de `_carve_perfect`:

```python
visited = set(self._pattern)     # Fase 6 → Fase 5
self._open_wall(x, y, d)         # Fase 5 → Fase 4
```

## 18. Míralo moverse

```bash
source .venv/bin/activate
python3 -m docu.camara_lenta 3 2 4       # el recorrido del apartado 9
python3 -m docu.camara_lenta 9 7 42      # rodeando el 42
```

Pulsa Enter para dar cada paso. Los puntos `..` son la celda en la que acaba de entrar y `##` es el 42. Solo se ven los pasos que tiran pared, no los de volver atrás: cuando un paso salga desde una celda que no es la última en la que entró, es que ha retrocedido.

Para ver el laberinto acabado y pasarle el analizador:

```bash
python3 -m tests.preview 20 15 42 True
python3 -m tests.preview 8 6 42 True     # demasiado pequeño: sin 42
```

## 19. Los tests

| Test | Fase | Qué comprueba |
|---|---|---|
| `test_open_wall_changes_both_cells` | 4 | Cambian los dos números |
| `test_open_wall_keeps_borders` | 4 | El borde no se rompe |
| `test_close_wall_undoes_open_wall` | 4 | Cerrar deshace abrir |
| `test_perfect_maze` | 5 y 6 | Se llega a todo menos al 42, sin círculos |
| `test_same_seed_same_maze` | 5 | Misma semilla, mismo laberinto |
| `test_big_maze_does_not_crash` | 5 | Un 150x150 funciona |
| `test_pattern_is_closed_and_centre_free` | 6 | 20 celdas a 15 y el centro libre |
| `test_pattern_skipped_when_too_small` | 6 | Si no cabe, no se pone |

## 20. Comprueba si lo has pillado

1. ¿Cuánto vale una habitación con norte y oeste?
2. ¿Por qué `_open_wall` cambia dos números?
3. ¿Qué pasa cuando el explorador no tiene habitaciones nuevas al lado?
4. En la vuelta 5, ¿por qué no tira la pared entre `(2, 0)` y `(1, 0)`?
5. Si hay 6 habitaciones, ¿por qué se tiran 5 paredes?
6. ¿Por qué las celdas del 42 acaban valiendo 15?
7. En uno de 20x15, ¿en qué celda empieza la pegatina?
8. En uno de 20x15 (300 celdas), ¿cuántas paredes se tiran?

**Respuestas**

1. `1 + 8 = 9`.
2. Porque la pared es de dos habitaciones y está apuntada en las dos.
3. Tira la tarjeta de arriba y aparece en la habitación anterior.
4. Porque `(1, 0)` ya está pisada, y se formaría un círculo.
5. Porque tira una para entrar en cada habitación, menos en la primera, donde ya estaba.
6. Porque empiezan a 15 y nadie las toca: el explorador cree que ya las ha pisado.
7. En `(7, 5)`: `20 // 2 - 3 = 7` y `15 // 2 - 2 = 5`.
8. **279**. Se quitan las 20 del 42, quedan 280, y la entrada no cuesta pared.

## 21. Qué viene ahora

La Fase 7: encontrar el camino más corto de la entrada a la salida (`solve()`).
