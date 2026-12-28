# Fase 5 explicada desde cero

## 1. Para qué sirve esta fase

En la Fase 4 hicimos el martillo (`_open_wall`). Ahora hacemos a la persona que lo usa: alguien que recorre la caja cerrada y decide qué paredes tirar.

El resultado tiene que ser un laberinto **perfecto**: se llega a todas las celdas, y entre dos celdas cualesquiera hay **un solo camino**.

## 2. La idea: un explorador con migas de pan

Estás en la entrada, con todo cerrado. Repites esto:

1. Mira qué habitaciones de al lado **no has pisado nunca**.
2. Si hay alguna, elige una al azar, tira la pared y entra.
3. Si no hay ninguna, **vuelve un paso atrás** y mira otra vez.
4. Cuando hayas vuelto hasta la entrada y no quede nada por pisar, has terminado.

Se llama **DFS** (búsqueda en profundidad): avanza todo lo que puede antes de retroceder.

**¿Por qué sale perfecto?**

- Se llega a todo: no para hasta que ninguna celda pisada tiene una vecina sin pisar.
- No hay bucles: solo tira paredes hacia celdas **nuevas**. Un bucle necesitaría abrir hacia una ya pisada.

## 3. Las dos cosas que recuerda

| Nombre | Qué es | Para qué |
|---|---|---|
| `visited` | Un set de celdas | Saber cuáles he pisado ya |
| `stack` | Una lista usada como pila | Saber por dónde volver |

Una **pila** es como un montón de platos: pones encima y quitas de encima.

```python
stack = [(0, 0)]
stack.append((1, 0))   # pongo un plato: [(0, 0), (1, 0)]
stack[-1]              # miro el de arriba: (1, 0), sin quitarlo
stack.pop()            # quito el de arriba: [(0, 0)]
```

El plato de arriba es siempre **dónde estoy**. Al quitarlo, queda arriba la celda de la que venía.

## 4. A cámara lenta: un 3x2 con la semilla 4

Paso 1. Estoy en `(0, 0)` y sale este:

```text
+--+--+--+
|     |  |      pila: (0,0) (1,0)
+--+--+--+
|  |  |  |
+--+--+--+
```

Paso 2. Desde `(1, 0)` sale sur:

```text
+--+--+--+
|     |  |      pila: (0,0) (1,0) (1,1)
+--+  +--+
|  |  |  |
+--+--+--+
```

Paso 3. Desde `(1, 1)` sale este. Paso 4. Desde `(2, 1)` solo queda el norte:

```text
+--+--+--+
|     |  |      pila: (0,0) (1,0) (1,1) (2,1) (2,0)
+--+  +  +
|  |     |
+--+--+--+
```

**Atascado.** Las vecinas de `(2, 0)` ya están pisadas. Toca volver:

- quito `(2, 0)`; en `(2, 1)` tampoco hay nada nuevo
- quito `(2, 1)`; en `(1, 1)` sí: al oeste está `(0, 1)` sin pisar

Paso 5. Desde `(1, 1)` sale oeste:

```text
+--+--+--+
|     |  |      pila: (0,0) (1,0) (1,1) (0,1)
+--+  +  +
|        |
+--+--+--+
```

Ya no queda nada nuevo, así que se van quitando los platos hasta vaciar la pila. Fin.

**Prueba tú (a):** hay 6 celdas. ¿Cuántas paredes se han tirado? ¿Y en un laberinto de 100 celdas?

## 5. El código: `_carve_perfect`

*Carve* significa "tallar".

```python
visited = set(self._pattern)            # el 42, vacío hasta la Fase 6
visited.add(self._entry)
stack = [self._entry]                   # empiezo en la entrada
while stack:                            # mientras queden platos
    x, y = stack[-1]                    # dónde estoy
    options = []
    for d in DIRECTIONS:                # miro N, E, S, W
        cell = self._neighbour(x, y, d)
        if self._in_bounds(*cell) and cell not in visited:
            options.append(d)           # existe y es nueva: vale
    if not options:
        stack.pop()                     # atascado: un paso atrás
        continue                        # vuelvo al while
    d = rng.choice(options)             # elijo una al azar
    self._open_wall(x, y, d)            # martillazo
    cell = self._neighbour(x, y, d)
    visited.add(cell)                   # la apunto como pisada
    stack.append(cell)                  # y entro
```

Cosas de Python que aparecen:

- `while stack`: una lista vacía cuenta como falso, así que para sola.
- `*cell`: desempaqueta la tupla. `f(*(3, 4))` es lo mismo que `f(3, 4)`.
- `continue`: se salta el resto y empieza otra vuelta.

### ¿Por qué no una función que se llame a sí misma?

Sería la versión **recursiva**. Python solo deja unas 1000 llamadas una dentro de otra, y un laberinto grande las pasa: `RecursionError`. Con nuestra lista no hay ese límite.

## 6. La semilla

En `generate()`, después de crear la caja cerrada:

```python
self._carve_perfect(random.Random(self._seed))
```

`random.Random(4)` es un dado trucado: siempre da la misma serie de tiradas. Mismas tiradas, mismo laberinto.

Se crea **dentro** de `generate()`, así el dado empieza de cero cada vez. Por eso, si llamas dos veces a `generate()` en el mismo objeto, sale **el mismo** laberinto. Para otro distinto hay que crear otro `MazeGenerator` con otra semilla o sin semilla. Díselo a Compi, que lo necesita para la opción "regenerar" del menú.

**Prueba tú (b):** ¿por qué cambiar el orden de `DIRECTIONS` puede cambiar el laberinto con la misma semilla?

## 7. Los tests nuevos

| Test | Qué comprueba |
|---|---|
| `test_perfect_maze` | Se llega a todo, hay `celdas - 1` pasos, coherente y con borde cerrado. Con 4 tamaños y 20 semillas |
| `test_same_seed_same_maze` | Misma semilla, igual. Otra semilla, distinto |
| `test_big_maze_does_not_crash` | Un 150x150 funciona |

**¿Por qué `celdas - 1`?** Cada celda nueva cuesta un martillazo, menos la entrada, donde ya estabas. Si se llega a todo con justo esos pasos, no hay bucles.

### Rómpelo a propósito

Cambia `stack.pop()` por `break` y ejecuta `pytest -q`. El explorador se rinde en el primer atasco, quedan celdas sin pisar y fallan los tests. **Déjalo luego como estaba.**

## 8. Pruébalo

```bash
source .venv/bin/activate
python3 -m tests.preview 20 15 42 True
```

El analizador tiene que decir `PERFECT maze`. Repite con 42 y sale igual; cambia a 43 y sale otro.

## 9. Respuestas

- **(a)** **5**, y en el de 100 celdas, **99**.
- **(b)** El dado elige una **posición** de `options`, por ejemplo "la segunda". Si cambia el orden de la lista, la segunda es otra dirección.

## 10. Qué viene ahora

La Fase 6: el dibujo del 42 con celdas cerradas. El explorador ya está preparado para rodearlo, porque `visited` empieza con las celdas de `_pattern`.
