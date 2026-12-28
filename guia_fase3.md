# Fase 3 explicada desde cero

## 1. Para qué sirve esta fase

Tu máquina devuelve números:

```text
[[13, 3], [13, 6]]
```

Mirando eso es muy difícil saber si el laberinto está bien. En cambio, así se ve enseguida:

```text
+--+--+
|     |
+--+  +
|     |
+--+--+
```

En esta fase se hacen las herramientas para **ver** el laberinto y **comprobarlo**. En la guía se llama "Herramientas de depuración". Depurar es buscar y arreglar fallos.

Son solo para ti. No forman parte de `mazegen`, no puntúan y no son el dibujo de Compi, que irá en una ventana.

## 2. Cómo se usa

```bash
cd ~/Documents/Cursus/A-Maze-Ing
source .venv/bin/activate
python3 -m tests.preview 6 4 1 True
```

| Dato | Qué es |
|---|---|
| `6` | Ancho |
| `4` | Alto |
| `1` | Seed |
| `True` | Perfecto. Con `False` será el modo Pac-Man |

La seed y el `True`/`False` todavía no se notan, porque aún no se quitan paredes.

Tiene que ser con `-m` y desde la raíz del proyecto. Si no, Python no encuentra la carpeta `mazegen` y sale `ModuleNotFoundError`.

## 3. Los dos ficheros

- `tests/preview.py`: **el que ejecutas**. Es el jefe, va llamando a los demás.
- `tests/helpers.py`: la caja de herramientas. Si lo ejecutas solo, no enseña nada.

```text
preview.py
   |
   |-- MazeGenerator     crea el laberinto (números)
   |-- render_ascii      números -> dibujo
   |-- to_output_text    números -> texto del fichero
   |-- run_analyzer      le pasa el fichero al analizador
```

## 4. `preview.py` paso a paso

**1. Lee lo que has escrito en la terminal.** Está en `sys.argv`, una lista de textos:

```text
sys.argv[0]   el nombre del programa
sys.argv[1]   "6"
sys.argv[2]   "4"
sys.argv[3]   "1"
sys.argv[4]   "True"
```

Todo llega como texto, por eso se usa `int(...)` para convertirlo en número. Si faltan datos, enseña cómo se usa y termina.

**2. Decide la entrada y la salida.** La entrada es la esquina de arriba a la izquierda, `(0, 0)`. La salida es la de abajo a la derecha, `(ancho - 1, alto - 1)`. Se resta 1 porque se cuenta desde 0: con ancho 6, las columnas van de 0 a 5.

**3. Crea el laberinto y lo dibuja.**

**4. Lo guarda en `/tmp/preview_maze.txt`** y se lo pasa al analizador.

La variable se llama `exit_` porque `exit` ya existe en Python.

## 5. `render_ascii`: de números a dibujo

Es la función más importante de la fase. La terminal escribe de arriba abajo, así que cada fila del laberinto necesita **dos líneas**:

```text
+--+--+     top: las paredes norte
|     |     middle: las paredes oeste y el interior
```

Recorre las celdas de una en una y pregunta:

- ¿Tiene pared norte? En `top` pone `--+`. Si no, `  +`.
- ¿Tiene pared oeste? En `middle` pone `|`. Si no, un espacio.
- Después pone dos espacios, que son el interior de la celda.

### Ejemplo con la fila `[13, 3]`

13 = 1 + 4 + 8: norte, sur y oeste. 3 = 1 + 2: norte y este.

| Paso | `top` | `middle` |
|---|---|---|
| Empieza | `+` | (vacío) |
| Celda 13: tiene norte y oeste | `+--+` | `\|` y 2 espacios |
| Celda 3: tiene norte, no tiene oeste | `+--+--+` | `\|` y 5 espacios |
| Fin de fila: la última tiene este | `+--+--+` | `\|     \|` |

### ¿Por qué no pregunta por la este y la sur?

Porque ya se dibujan desde la celda vecina. La pared este de una celda es la oeste de la siguiente, y la sur es la norte de la de abajo.

Solo se miran donde ya no queda vecina: la **este** en la última columna y la **sur** en la última fila.

### Lo que va dentro de la celda

- `##` si es parte del 42.
- `..` si es parte del camino.
- Dos espacios si no es nada.

El 42 saldrá en la Fase 6. El camino se podrá dibujar cuando exista `solve()`, en la Fase 7. Habrá que pasarle a la función las celdas del camino, porque `preview.py` todavía no lo hace.

### Cosas de Python que aparecen

- `enumerate(grid)`: recorre la lista y te da la posición y el valor a la vez.
- `"--+" if cell & N else "  +"`: un `if` en una línea. Si hay pared, lo primero. Si no, lo segundo.
- `row[-1]`: el último elemento de la lista.
- `"\n".join(lines)`: une todas las líneas con un salto entre ellas.

## 6. `to_output_text`: de números a fichero

Escribe el laberinto con el formato que pide el enunciado:

```text
D3        una fila por línea
D6
          línea vacía
0,0       entrada
1,1       salida
ES        camino
```

Cada celda ocupa un solo carácter. Como del 10 al 15 tienen dos cifras, se cambian por letras:

| 10 | 11 | 12 | 13 | 14 | 15 |
|---|---|---|---|---|---|
| A | B | C | D | E | F |

Eso lo hace `format(cell, "X")`. Se llama hexadecimal.

El fichero de verdad lo escribirá Compi. Esta función solo sirve para que puedas probar con el analizador sin esperarla.

## 7. `run_analyzer`: el juez

Ejecuta `maze_analyzer.py` como si lo escribieras tú en la terminal, y te devuelve lo que dice. Para eso usa `subprocess.run`, que sirve para lanzar un programa desde otro.

### Qué significa lo que sale hoy

| Línea | Qué quiere decir |
|---|---|
| `Maze size: 6 x 4 (24 cells)` | El tamaño |
| `Exit: (5, 3) (UNREACHABLE)` | No se puede llegar a la salida |
| `Reachable region: 1 cells` | Desde la entrada solo llegas a 1 celda, la propia entrada |
| `Wall coherence: OK` | Las celdas vecinas están de acuerdo en las paredes que comparten |
| `Verdict: DEGENERATE` | La entrada está encerrada |

Que salga `DEGENERATE` es normal: todavía no se ha quitado ninguna pared. **`Wall coherence` sí tiene que salir siempre `OK`.** Si algún día falla, has cambiado una celda y te has olvidado de su vecina.

## 8. Prueba tú

Dibuja una matriz escrita a mano:

```bash
python3 -c "from tests.helpers import render_ascii; print(render_ascii([[13, 3], [13, 6]]))"
```

Cambia el `13` y el `3` de la primera fila por `15` y `11`. Vuelve a aparecer la pared que las separa.

## 9. Comprueba si lo has pillado

1. ¿Cuántas líneas ocupa el dibujo de un laberinto de 4 filas?
2. Una celda vale 5. ¿Qué se dibuja a su izquierda, una pared o un hueco?
3. ¿Qué letra se escribe en el fichero para una celda que vale 14?
4. ¿Por qué hoy sale `DEGENERATE`?

<details>
<summary>Respuestas</summary>

1. **9**: dos por cada fila (8) y una más para cerrar por abajo.
2. **Un hueco**. 5 = 1 + 4, solo tiene norte y sur.
3. La **E**.
4. Porque todas las paredes están puestas y no se puede salir de la entrada.

</details>

## 10. Qué viene ahora

La Fase 4: quitar una pared entre dos celdas, cambiando los dos números a la vez.
