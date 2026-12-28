# A-Maze-ing — Guía paso a paso de Jose (paquete `mazegen`)

---

## 0. Overview — qué vas a construir y en qué orden

### Qué es tu parte en una frase

Un **paquete de Python independiente** (`mazegen/`) con una clase `MazeGenerator`. Recibe un tamaño, una entrada, una salida, un modo (perfecto o Pac-Man) y una semilla. Genera una cuadrícula de enteros donde cada bit indica un muro cerrado, y sabe calcular el camino más corto. No lee ficheros, no imprime nada y no sabe que existe la app de Compi.

### Cómo encaja con lo de Compi

```text
config.txt ──► app/config.py (Compi) ──► MazeGenerator(...)  (TÚ)
                                               │ .generate()
                                               │ .grid / .pattern_cells / .pattern_placed / .seed
                                               │ .solve()
                                               ▼
                         app/output.py + app/display.py (Compi)
```

Compi solo usa la API pública. Mientras la respetes, puedes cambiar lo de dentro cuando quieras.

### Los ficheros que vas a crear

| Fichero | Qué contiene | Se entrega |
|---|---|---|
| `mazegen/__init__.py` | Exporta `MazeGenerator`, `MazeError`, `InvalidParameterError` | Sí |
| `mazegen/constants.py` | `N, E, S, W`, `DELTA`, `OPPOSITE`, `LETTER`, `ALL_WALLS` | Sí |
| `mazegen/errors.py` | `MazeError`, `InvalidParameterError` | Sí |
| `mazegen/generator.py` | La clase `MazeGenerator`: validación, 42, DFS, trenzado | Sí |
| `mazegen/solver.py` | Función `solve(grid, entry, exit) -> str` (BFS) | Sí |
| `tests/__init__.py` | Vacío (para poder hacer `python3 -m tests.preview`) | No puntúa |
| `tests/helpers.py` | Dibujo ASCII, escritura en formato de salida, lanzar el analizador | No puntúa |
| `tests/preview.py` | Script para ver un laberinto en la terminal y pasarle el analizador | No puntúa |
| `tests/test_mazegen.py` | Tests con pytest | No puntúa |

### Qué hace `generate()` por dentro (el corazón de todo)

```text
generate():
  1. grid = todo a 15 (todos los muros cerrados)
  2. rng = random.Random(seed)
  3. _carve_perfect(rng)      → DFS iterativo: laberinto perfecto que esquiva el 42
  4. si perfect es False:
       _braid(rng)            → abre muros en los callejones sin crear zonas 3×3
```

Y en `__init__`, antes de nada: validar los parámetros y calcular dónde va el 42.

### Orden de trabajo (fases)

| Fase | Qué | Cuánto (aprox.) | Cómo sabes que está |
|---|---|---|---|
| 1 | Entorno | 15 min | `flake8 --version` y `mypy --version` funcionan en el venv |
| 2 | Esqueleto + stub → **avisar a Compi** | 1 h | `from mazegen import MazeGenerator` funciona |
| 3 | Herramientas de depuración (`tests/helpers.py`, `preview.py`) | 1 h | Ves una cuadrícula en ASCII en la terminal |
| 4 | Abrir/cerrar muros | 1 h | Test de coherencia en verde |
| 5 | DFS perfecto con semilla | 2–3 h | El analizador dice `PERFECT maze` |
| 6 | Patrón 42 | 2 h | Ves el 42 en el preview y el analizador sigue diciendo `PERFECT` |
| 7 | BFS y `solve()` | 2 h | El camino lleva de la entrada a la salida sin atravesar muros |
| 8 | Validación | 1 h | Cada caso inválido lanza `InvalidParameterError` |
| 9 | Modo Pac-Man (trenzado) | 3–4 h | El analizador dice `Pac-Man-USABLE` |
| 10 | Bonus: cero callejones | 2–3 h | `--max-dead-ends 0` dice `bonus-grade` |
| 11 | Tests completos | 2 h | `pytest` en verde |
| 12 | flake8 + mypy + docstrings | 1–2 h | Los dos sin errores |
| 13 | README (tu parte) | 1 h | Las secciones escritas |
| 14 | Cierre: push, avisar a Compi, preparar la defensa | — | Compi puede construir el `.whl` |

### Las 4 reglas que no puedes romper nunca

1. **Coherencia:** si la celda A tiene muro al Este, la vecina de su derecha tiene muro al Oeste. Por eso solo tocarás los muros con `_open_wall` y `_close_wall`.
2. **Bordes cerrados:** ningún muro exterior se abre jamás.
3. **Reproducible:** misma semilla y mismos parámetros dan exactamente el mismo laberinto. Usa siempre `rng = random.Random(seed)` y nunca `random.choice` a secas.
4. **El paquete no imprime ni importa nada de `app/`.**

### Tu juez: `maze_analyzer.py`

En cada fase vas a generar un laberinto, escribirlo en el formato de salida y pasárselo al analizador. Los veredictos que verás:

| Veredicto | Significa |
|---|---|
| `INCOHERENT walls` | Has roto la regla 1. Arréglalo antes de seguir. |
| `NOT fully connected` | Hay celdas (que no son del 42) a las que no se llega. |
| `PERFECT maze` | Cero bucles. Es lo que quieres con `perfect=True`. |
| `Not Pac-Man-ready: ...` | Modo Pac-Man suspendido (pocos bucles, demasiados callejones o esquinas/centro inaccesibles). |
| `Pac-Man-USABLE ... within tolerance` | Modo Pac-Man aprobado (obligatorio). |
| `Pac-Man-USABLE ... bonus-grade` | Cero callejones: bonus conseguido. |

---

## Cómo usar esta guía

- Sigue las fases en orden: cada una se apoya en la anterior.
- Las piezas de "fontanería" (constantes, errores, stub, herramientas de depuración) van con el código completo: cópialo, léelo y entiéndelo.
- Los algoritmos (DFS, 42, BFS, trenzado) van como **instrucciones numeradas línea a línea**: el código lo escribes tú. Es lo que te van a pedir modificar en la defensa, y el enunciado dice que si no sabes explicar tu código, suspendes.
- Al final de cada fase hay un **✅ Checkpoint**. No pases a la siguiente fase sin cumplirlo.
- `M03 ex4` = módulo Python03, ejercicio 4: qué repasar antes de esa fase.

---

## Fase 1 — Preparar el entorno

1. Ve al proyecto y a tu rama:
   ```bash
   cd ~/Documents/Cursus/A-Maze-Ing
   git switch dev-jose
   ```
2. Crea y activa un entorno virtual:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```
   Cada vez que abras una terminal nueva para trabajar: `source .venv/bin/activate`.
3. Instala las herramientas:
   ```bash
   pip install flake8 mypy pytest
   ```
4. Comprueba que tienes Python 3.10 o más (`python3 --version`); lo exige el enunciado y lo necesitas para escribir `int | None`.
5. **Avisa a Compi del `.gitignore`:** ahora mismo ignora `*.md`, así que `README.md` y `LICENSE.md` nunca se subirían. Debería quedar algo como:
   ```gitignore
   amazing.pdf
   subjects/
   guia_*.md
   __pycache__/
   .venv/
   .mypy_cache/
   .pytest_cache/
   *.egg-info/
   dist/
   ```

✅ **Checkpoint:** `which python3` apunta a `.venv/bin/python3` y `flake8 --version`, `mypy --version` y `pytest --version` responden.

---

## Fase 2 — Esqueleto del paquete y stub (desbloquea a Compi)

> Repasar: **M05 ex2** (The Alembic: `__init__.py` que expone solo lo público), **M02 ex3** (Making Your Own Error), **M01 ex4** (Garden Security System: atributos privados y acceso controlado)

### 2.1 Crea las carpetas

```bash
mkdir -p mazegen tests
touch tests/__init__.py
```

### 2.2 `mazegen/constants.py`

```python
"""Shared constants: wall bits and direction helpers."""

N: int = 1
E: int = 2
S: int = 4
W: int = 8

ALL_WALLS: int = N | E | S | W          # 15: celda totalmente cerrada
DIRECTIONS: tuple[int, ...] = (N, E, S, W)  # SIEMPRE iterar en este orden

DELTA: dict[int, tuple[int, int]] = {N: (0, -1), E: (1, 0), S: (0, 1), W: (-1, 0)}
OPPOSITE: dict[int, int] = {N: S, S: N, E: W, W: E}
LETTER: dict[int, str] = {N: "N", E: "E", S: "S", W: "W"}
```

`DELTA` dice cuánto suman `x` e `y` al moverte en esa dirección. Norte es `y - 1` porque el origen está arriba a la izquierda.

### 2.3 `mazegen/errors.py`

```python
"""Exceptions raised by the mazegen package."""


class MazeError(Exception):
    """Base class for every error raised by mazegen."""


class InvalidParameterError(MazeError):
    """Raised when the generator receives impossible parameters."""
```

### 2.4 `mazegen/generator.py` (stub)

Tiene la API **definitiva**. Por dentro solo cierra todos los muros.

```python
"""Maze generation: the MazeGenerator class."""

import random

from mazegen.constants import ALL_WALLS


class MazeGenerator:
    """Generate a maze on a grid of cells encoded as wall bitmasks."""

    def __init__(self, width: int, height: int,
                 entry: tuple[int, int], exit: tuple[int, int],
                 perfect: bool = True, seed: int | None = None) -> None:
        """Store the parameters. Validation comes later (Fase 8)."""
        self._width = width
        self._height = height
        self._entry = entry
        self._exit = exit
        self._perfect = perfect
        self._seed: int = (seed if seed is not None
                           else random.randrange(2 ** 32))
        self._grid: list[list[int]] = []
        self._pattern: set[tuple[int, int]] = set()
        self._pattern_placed: bool = False

    def generate(self) -> None:
        """Build the maze. Stub: every wall closed."""
        self._grid = [[ALL_WALLS for _ in range(self._width)]
                      for _ in range(self._height)]

    @property
    def grid(self) -> list[list[int]]:
        """Return a copy of the grid, accessed as grid[y][x]."""
        return [row[:] for row in self._grid]

    @property
    def pattern_cells(self) -> set[tuple[int, int]]:
        """Return the (x, y) cells of the '42' pattern."""
        return set(self._pattern)

    @property
    def pattern_placed(self) -> bool:
        """Return whether the '42' pattern fitted in the maze."""
        return self._pattern_placed

    @property
    def seed(self) -> int:
        """Return the seed actually used."""
        return self._seed

    def solve(self) -> str:
        """Return the shortest path as N/E/S/W letters. Stub: empty."""
        return ""
```

Cosas que tienes que entender de aquí, porque te las pueden preguntar:
- **¿Por qué `[[ALL_WALLS for _ in range(w)] for _ in range(h)]` y no `[[15] * w] * h`?** La segunda forma crea `h` referencias a **la misma lista**: cambiar una fila cambiaría todas.
- **¿Por qué `grid` devuelve una copia?** Para que la app no pueda romper el laberinto por accidente (encapsulación, M01 ex4).
- **¿Por qué se genera la semilla en `__init__`?** Para que `seed` devuelva la que se usó de verdad aunque te pasaran `None`, y así cualquier laberinto se pueda reproducir.

### 2.5 `mazegen/__init__.py`

```python
"""mazegen: a reusable maze generator."""

from mazegen.errors import InvalidParameterError, MazeError
from mazegen.generator import MazeGenerator

__all__ = ["MazeGenerator", "MazeError", "InvalidParameterError"]
```

### 2.6 Comprueba y sube

```bash
python3 -c "from mazegen import MazeGenerator; m = MazeGenerator(4, 3, (0, 0), (3, 2)); m.generate(); print(m.grid, m.seed)"
flake8 mazegen
mypy mazegen --disallow-untyped-defs
git add mazegen tests/__init__.py
git commit -m "mazegen: package skeleton and MazeGenerator stub"
git push -u origin dev-jose
```

Después **avisa a Compi**: ya puede programar contra el stub.

✅ **Checkpoint:** el `python3 -c` imprime 3 filas de `[15, 15, 15, 15]` y una semilla, y flake8 y mypy no dicen nada.

---

## Fase 3 — Herramientas de depuración

Sin ver lo que generas vas a ciegas. Antes de los algoritmos, prepárate tres herramientas. No se entregan, pero las usarás en todas las fases.

### 3.1 `tests/helpers.py`

```python
"""Debug helpers: ASCII rendering, output format and analyzer runner."""

import subprocess
import sys

from mazegen.constants import E, N, S, W


def render_ascii(grid: list[list[int]],
                 pattern: set[tuple[int, int]] | None = None,
                 path_cells: set[tuple[int, int]] | None = None) -> str:
    """Draw the grid with +--+ walls, ## for the 42 and .. for the path."""
    pattern = pattern or set()
    path_cells = path_cells or set()
    height, width = len(grid), len(grid[0])
    lines: list[str] = []
    for y in range(height):
        top = "+"
        mid = ""
        for x in range(width):
            cell = grid[y][x]
            top += ("--" if cell & N else "  ") + "+"
            mid += "|" if cell & W else " "
            if (x, y) in pattern:
                mid += "##"
            elif (x, y) in path_cells:
                mid += ".."
            else:
                mid += "  "
        mid += "|" if grid[y][width - 1] & E else " "
        lines += [top, mid]
    bottom = "+" + "".join(("--" if grid[height - 1][x] & S else "  ") + "+"
                           for x in range(width))
    lines.append(bottom)
    return "\n".join(lines)


def to_output_text(grid: list[list[int]], entry: tuple[int, int],
                   exit: tuple[int, int], path: str) -> str:
    """Return the maze in the subject's output file format."""
    rows = ["".join(format(cell, "X") for cell in row) for row in grid]
    return ("\n".join(rows) + "\n\n"
            f"{entry[0]},{entry[1]}\n{exit[0]},{exit[1]}\n{path}\n")


def run_analyzer(output_path: str, *extra: str) -> str:
    """Run maze_analyzer.py on a file and return its report."""
    result = subprocess.run(
        [sys.executable, "maze_analyzer.py", output_path, *extra],
        capture_output=True, text=True, check=False)
    return result.stdout + result.stderr
```

### 3.2 `tests/preview.py`

```python
"""Preview: python3 -m tests.preview WIDTH HEIGHT SEED PERFECT [args...]."""

import sys

from mazegen import MazeGenerator
from tests.helpers import render_ascii, run_analyzer, to_output_text


def main() -> None:
    """Generate, draw, write /tmp/preview_maze.txt and analyze it."""
    width, height, seed = (int(a) for a in sys.argv[1:4])
    perfect = sys.argv[4] == "True"
    entry, exit_ = (0, 0), (width - 1, height - 1)
    gen = MazeGenerator(width, height, entry, exit_, perfect, seed)
    gen.generate()
    print(render_ascii(gen.grid, gen.pattern_cells))
    print("pattern_placed:", gen.pattern_placed)
    path = gen.solve()
    with open("/tmp/preview_maze.txt", "w") as f:
        f.write(to_output_text(gen.grid, entry, exit_, path))
    print(run_analyzer("/tmp/preview_maze.txt", *sys.argv[5:]))


if __name__ == "__main__":
    main()
```

Uso (siempre desde la raíz del proyecto):

```bash
python3 -m tests.preview 20 15 42 True                       # perfecto
python3 -m tests.preview 20 15 42 False                      # Pac-Man
python3 -m tests.preview 20 15 42 False --max-dead-ends 0    # bonus
```

✅ **Checkpoint:** `python3 -m tests.preview 6 4 1 True` dibuja una cuadrícula de cajas cerradas. El analizador se quejará (`DEGENERATE`), y es normal porque aún no has abierto nada.

---

## Fase 4 — Abrir y cerrar muros

> Repasar: **M01 ex4** (métodos privados), **M03 ex2** (Position Tracker: coordenadas como tuplas)

Escribe estos tres métodos privados en `MazeGenerator`. Añade `from mazegen.constants import ALL_WALLS, DELTA, DIRECTIONS, OPPOSITE` arriba.

### 4.1 `_in_bounds(self, x: int, y: int) -> bool`

1. Devuelve `True` si `0 <= x < self._width` y `0 <= y < self._height`.

### 4.2 `_open_wall(self, x: int, y: int, d: int) -> None`

1. Saca `dx, dy` de `DELTA[d]`.
2. Calcula el vecino: `nx, ny = x + dx, y + dy`.
3. Si el vecino **no** está dentro (`_in_bounds`), haz `return` sin tocar nada. Esto garantiza la regla 2: los bordes exteriores nunca se abren.
4. En la celda actual, pon a 0 el bit `d`: `self._grid[y][x] &= ~d`.
5. En la vecina, pon a 0 el bit opuesto: `self._grid[ny][nx] &= ~OPPOSITE[d]`.

### 4.3 `_close_wall(self, x: int, y: int, d: int) -> None`

Igual que `_open_wall`, pero poniendo los bits a 1: `|= d` y `|= OPPOSITE[d]`.

### 4.4 `_is_open(self, x: int, y: int, d: int) -> bool`

1. Devuelve `self._grid[y][x] & d == 0`.

### 4.5 `_neighbour(self, x: int, y: int, d: int) -> tuple[int, int]`

1. Devuelve `(x + DELTA[d][0], y + DELTA[d][1])`. Lo usarás en todos los algoritmos.

### 4.6 Primer test: `tests/test_mazegen.py`

```python
"""Tests for the mazegen package."""

from mazegen import MazeGenerator
from mazegen.constants import E, N, S, W


def make(width: int = 10, height: int = 8, perfect: bool = True,
         seed: int = 1) -> MazeGenerator:
    """Build and generate a maze with entry/exit in opposite corners."""
    gen = MazeGenerator(width, height, (0, 0), (width - 1, height - 1),
                        perfect, seed)
    gen.generate()
    return gen


def assert_coherent(grid: list[list[int]]) -> None:
    """Every shared wall is encoded the same way by both neighbours."""
    for y, row in enumerate(grid):
        for x, cell in enumerate(row):
            if x + 1 < len(row):
                assert bool(cell & E) == bool(row[x + 1] & W), (x, y)
            if y + 1 < len(grid):
                assert bool(cell & S) == bool(grid[y + 1][x] & N), (x, y)


def assert_borders_closed(grid: list[list[int]]) -> None:
    """The outer border is fully closed."""
    for x in range(len(grid[0])):
        assert grid[0][x] & N and grid[-1][x] & S
    for y in range(len(grid)):
        assert grid[y][0] & W and grid[y][-1] & E


def test_open_wall_is_symmetric() -> None:
    gen = make()
    gen._grid = [[15] * 10 for _ in range(8)]   # empezar todo cerrado
    gen._open_wall(2, 3, E)
    assert not gen._grid[3][2] & E
    assert not gen._grid[3][3] & W
    gen._open_wall(0, 0, N)                     # hacia fuera: no hace nada
    assert gen._grid[0][0] & N
```

Lanza `pytest -q`.

✅ **Checkpoint:** el test pasa (en los tests puedes tocar `_grid` directamente: aquí sí es aceptable).

---

## Fase 5 — Generación perfecta (`PERFECT=True`)

> Repasar: **M00 ex6** (Count to Harvest: iterativo vs recursivo), **M03 ex3** (Achievement Hunter: `random`)

### Qué algoritmo y por qué

**Recursive backtracker (DFS) en versión iterativa, con una lista como pila.**
- Es el más fácil de explicar en la defensa.
- Siempre produce un **árbol de expansión**: un único camino entre dos celdas cualesquiera, así que es perfecto por construcción.
- Hace pasillos largos y retorcidos, que quedan bien visualmente.
- Iterativo porque en un 100×100 la recursión pasaría el límite de Python (`RecursionError`).

### 5.1 `_carve_perfect(self, rng: random.Random) -> None`

1. Crea `visited: set[tuple[int, int]] = set(self._pattern)`. Las celdas del 42 cuentan como visitadas desde el principio, así que el DFS nunca entra en ellas y se quedan a 15. Mientras no exista el 42 será un conjunto vacío.
2. Crea `stack: list[tuple[int, int]] = [self._entry]` y añade la entrada a `visited`.
3. Mientras `stack` no esté vacía:
   1. `x, y = stack[-1]` (mira la cima **sin sacarla**).
   2. Construye `options`: las direcciones `d` de `DIRECTIONS` (en ese orden, para que sea reproducible) cuyo vecino está dentro y no está en `visited`.
   3. Si `options` tiene algo:
      1. `d = rng.choice(options)`.
      2. `self._open_wall(x, y, d)`.
      3. Calcula el vecino con `_neighbour`, añádelo a `visited` y a `stack` (`append`).
   4. Si no tiene nada: `stack.pop()` (callejón: retrocede).

### 5.2 Rellena `generate(self) -> None`

1. `self._grid = [[ALL_WALLS for _ in range(self._width)] for _ in range(self._height)]`
2. `rng = random.Random(self._seed)` (dentro de `generate`, para que llamarlo dos veces dé lo mismo).
3. `self._carve_perfect(rng)`
4. (Lo de Pac-Man lo añadirás en la Fase 9.)

### 5.3 Pruébalo

```bash
python3 -m tests.preview 20 15 42 True
```

Todavía no hay `solve()`, así que el pie del fichero llevará un camino vacío. No pasa nada: el analizador no comprueba el camino.

### 5.4 Tests que añadir

```python
def test_perfect_is_coherent_and_closed() -> None:
    for seed in range(20):
        grid = make(seed=seed).grid
        assert_coherent(grid)
        assert_borders_closed(grid)


def test_same_seed_same_maze() -> None:
    assert make(seed=7).grid == make(seed=7).grid
    assert make(seed=7).grid != make(seed=8).grid


def count_open_passages(grid: list[list[int]]) -> int:
    """Count each open interior wall once (looking only East and South)."""
    total = 0
    for y, row in enumerate(grid):
        for x, cell in enumerate(row):
            if x + 1 < len(row) and not cell & E:
                total += 1
            if y + 1 < len(grid) and not cell & S:
                total += 1
    return total


def test_perfect_is_a_tree() -> None:
    gen = make(20, 15, seed=3)
    cells = 20 * 15 - len(gen.pattern_cells)
    assert count_open_passages(gen.grid) == cells - 1   # árbol: aristas = nodos - 1
```

✅ **Checkpoint:** el preview dibuja un laberinto, el analizador dice **`PERFECT maze`**, `pytest` pasa, y repetir el comando con la misma semilla da el mismo dibujo.

Haz commit: `git commit -am "mazegen: perfect maze with iterative DFS"` (o `git add` + `commit` si hay ficheros nuevos).

---

## Fase 6 — Patrón 42

> Repasar: **M03** (sets, tuplas; comprehensions de M03 ex6)

### 6.1 La plantilla (en `generator.py`, a nivel de módulo)

```python
PATTERN_42: tuple[str, ...] = (
    "#.#.###",
    "#.#...#",
    "###.###",
    "..#.#..",
    "..#.###",
)
PATTERN_W = 7
PATTERN_H = 5
```

`#` es una celda del 42, que quedará totalmente cerrada (15). Dibújala en papel para verlo: a la izquierda un "4" y a la derecha un "2", separados por la columna 3, que está vacía.

### 6.2 `_compute_pattern(self) -> None`

Llámalo en `__init__`, después de guardar los parámetros (y en la Fase 8, después de validar el tamaño).

1. Si `self._width < PATTERN_W + 2` o `self._height < PATTERN_H + 2`, el 42 no cabe con una celda de margen alrededor:
   1. `self._pattern = set()`
   2. `self._pattern_placed = False`
   3. `return`. **Sin excepción ni `print`**: la app es quien avisa.
2. Calcula la esquina superior izquierda para centrarlo:
   - `ox = self._width // 2 - 3`
   - `oy = self._height // 2 - 2`
3. Construye el set con una comprehension: para cada `(j, fila)` de `enumerate(PATTERN_42)` y cada `(i, c)` de `enumerate(fila)`, si `c == "#"`, añade `(ox + i, oy + j)`.
4. `self._pattern_placed = True`.

**¿Por qué así?** La columna 3 de la plantilla cae justo en `x = width // 2` y está vacía, así que la celda central nunca queda tapada (el modo Pac-Man necesita el centro libre). Con un ancho par, el analizador acepta cualquiera de las celdas centrales, y la de `width // 2` siempre está libre.

**¿Por qué el margen de 1?** Sin margen, los huecos de la plantilla pegados al borde podrían quedar encerrados entre el 42 y el borde, y habría celdas aisladas.

### 6.3 Conecta el 42 con el DFS

Ya lo hiciste en la Fase 5: `visited` empieza con `self._pattern`. Solo tienes que asegurarte de que `_compute_pattern()` se ejecuta en `__init__` antes de cualquier `generate()`.

### 6.4 Pruébalo

```bash
python3 -m tests.preview 20 15 42 True    # deberías ver el 42 en ## en el centro
python3 -m tests.preview 8 6 42 True      # pattern_placed: False
```

### 6.5 Tests

```python
def test_pattern_is_closed_and_centre_free() -> None:
    gen = make(20, 15)
    assert gen.pattern_placed
    assert len(gen.pattern_cells) == 20          # cuenta los # de la plantilla
    for x, y in gen.pattern_cells:
        assert gen.grid[y][x] == 15
    assert (20 // 2, 15 // 2) not in gen.pattern_cells


def test_pattern_skipped_when_too_small() -> None:
    gen = make(8, 6)
    assert not gen.pattern_placed
    assert gen.pattern_cells == set()
```

(Cuenta tú los `#` de la plantilla y comprueba que salen 20.)

✅ **Checkpoint:** ves el 42 en el centro y el analizador sigue diciendo **`PERFECT maze`** (sin "NOT fully connected").

---

## Fase 7 — Camino más corto (`mazegen/solver.py`)

> Repasar: **M03** (dicts). La cola es `collections.deque`: no se vio en los módulos, así que mira su documentación (`append`, `popleft`).

### Por qué BFS

Explora por capas de distancia: primero todas las celdas a 1 paso, luego a 2... La primera vez que toca la salida lo hace por el camino más corto. Con DFS no tendrías esa garantía en el modo Pac-Man, donde hay varios caminos.

### 7.1 `solve(grid: list[list[int]], entry: tuple[int, int], exit: tuple[int, int]) -> str`

Función suelta en `solver.py` (no un método), para que se pueda reutilizar con cualquier cuadrícula.

1. `height, width = len(grid), len(grid[0])`.
2. `parent: dict[tuple[int, int], tuple[tuple[int, int], int] | None] = {entry: None}`: para cada celda visitada, de qué celda vino y con qué dirección.
3. `queue = deque([entry])`.
4. Mientras `queue` no esté vacía:
   1. `x, y = queue.popleft()`.
   2. Si `(x, y) == exit`: `break`.
   3. Para cada `d` en `DIRECTIONS`:
      1. Si el muro está cerrado (`grid[y][x] & d`), sigue con la siguiente dirección.
      2. Calcula el vecino `(nx, ny)` con `DELTA[d]`.
      3. Si está fuera de los límites o ya está en `parent`, sigue.
      4. `parent[(nx, ny)] = ((x, y), d)` y `queue.append((nx, ny))`.
5. Si `exit` no está en `parent`: `raise MazeError("exit is not reachable from entry")`.
6. Reconstruye el camino:
   1. `letters: list[str] = []`, `current = exit`.
   2. Mientras `parent[current]` no sea `None`: saca `(prev, d)`, añade `LETTER[d]` a `letters` y haz `current = prev`.
   3. Devuelve `"".join(reversed(letters))` (lo has construido de la salida a la entrada, así que hay que darle la vuelta).

### 7.2 `MazeGenerator.solve(self) -> str`

1. Si `self._grid` está vacío (aún no se llamó a `generate`): `raise MazeError("call generate() before solve()")`.
2. Devuelve `solve(self._grid, self._entry, self._exit)` (impórtalo con un alias para que no choque con el nombre del método: `from mazegen.solver import solve as bfs_solve`).

### 7.3 Pinta el camino en el preview (opcional, pero ayuda mucho)

En `preview.py`, convierte las letras en celdas (empieza en `entry` y suma `DELTA` por cada letra) y pásalas como `path_cells` a `render_ascii`.

### 7.4 Tests

```python
from mazegen.constants import DELTA

LETTER_TO_DIR = {"N": N, "E": E, "S": S, "W": W}


def walk(grid: list[list[int]], start: tuple[int, int], path: str) -> tuple[int, int]:
    """Follow the path, failing if it crosses a wall."""
    x, y = start
    for letter in path:
        d = LETTER_TO_DIR[letter]
        assert not grid[y][x] & d, f"wall crossed at {(x, y)}"
        x, y = x + DELTA[d][0], y + DELTA[d][1]
    return x, y


def test_solve_reaches_exit() -> None:
    for seed in range(10):
        gen = make(20, 15, seed=seed)
        assert walk(gen.grid, (0, 0), gen.solve()) == (19, 14)
```

✅ **Checkpoint:** el test pasa y en el preview el camino `..` une la entrada con la salida.

---

## Fase 8 — Validación de parámetros

> Repasar: **M02 ex1** (`raise` con mensaje claro), **M02 ex3**

### 8.1 `_validate(self) -> None`

Llámalo en `__init__` en este orden: guardar parámetros → `_validate_size()` → `_compute_pattern()` → `_validate_points()`. El patrón tiene que estar calculado antes de comprobar si la entrada o la salida caen en él.

**`_validate_size`**: lanza `InvalidParameterError` con mensajes concretos si:
1. `width` o `height` no son `int`, **o son `bool`** (`True` es un `int` en Python: compruébalo con `isinstance(v, bool)`).
2. `width < 1` o `height < 1`.

**`_validate_points`**: para `entry` y `exit`:
1. Si no es una tupla de 2 enteros → error.
2. Si está fuera de los límites → `f"entry {entry} is outside the {w}x{h} maze"`.
3. Si `entry == exit` → error.
4. Si `entry in self._pattern` o `exit in self._pattern` → `f"entry {entry} is inside the '42' pattern"`.

Además valida que `seed`, si viene, es un `int`.

### 8.2 Tests

```python
import pytest

from mazegen import InvalidParameterError


@pytest.mark.parametrize("args", [
    (0, 10, (0, 0), (1, 1)),          # ancho cero
    (10, -3, (0, 0), (1, 1)),         # alto negativo
    (10, 10, (0, 0), (0, 0)),         # entrada == salida
    (10, 10, (10, 0), (1, 1)),        # entrada fuera
    (10, 10, (0, 0), (5, 99)),        # salida fuera
    (20, 15, (7, 5), (0, 0)),         # entrada dentro del 42 (comprueba que (7,5) es '#')
])
def test_invalid_parameters(args: tuple) -> None:
    with pytest.raises(InvalidParameterError):
        MazeGenerator(*args)
```

(Para el caso del 42, calcula a mano una celda `#` con `ox = 20 // 2 - 3 = 7`, `oy = 15 // 2 - 2 = 5`: `(7, 5)` es la esquina superior izquierda de la plantilla y es `#`.)

✅ **Checkpoint:** todos los casos lanzan `InvalidParameterError`, y ninguno lanza otra cosa (`TypeError`, `IndexError`...).

Haz commit y push: ya tienes **toda la parte obligatoria del modo perfecto**. Avisa a Compi de que puede usar el generador real.

---

## Fase 9 — Modo Pac-Man (`PERFECT=False`)

> Repasar: **M03 ex6** (Data Alchemist: comprehensions)

### Idea

Parte del laberinto perfecto y **trénzalo** (*braiding*): busca los callejones sin salida y ábreles un muro. Cada muro que abres en un árbol crea un bucle, así que:
- **Bucles ≥ 2**: tendrás decenas.
- **Conectividad**: abrir muros nunca desconecta nada.
- **Esquinas**: siguen conectadas; si alguna es callejón, el trenzado la arregla.
- **Centro**: nunca está en el 42 (Fase 6).

Lo único que puede salir mal es crear una **zona abierta de 3×3** (prohibida por el enunciado), así que eso es lo que hay que vigilar.

### 9.1 `_is_dead_end(self, x: int, y: int) -> bool`

1. Si `(x, y)` está en `self._pattern`: `False`.
2. Cuenta los muros cerrados: `bin(self._grid[y][x]).count("1")`.
3. Devuelve `True` si son exactamente 3 (un solo hueco).

### 9.2 `_dead_ends(self) -> list[tuple[int, int]]`

1. Comprehension: todas las `(x, y)` de la cuadrícula con `_is_dead_end(x, y)`. Recorre siempre `y` por fuera y `x` por dentro, para que el orden sea siempre el mismo (reproducibilidad).

### 9.3 `_window_open(self, ox: int, oy: int) -> bool`

Dice si el bloque 3×3 con esquina superior izquierda en `(ox, oy)` está totalmente abierto por dentro.
1. Para `j` en `0, 1, 2` y para `i` en `0, 1`: si `self._grid[oy + j][ox + i] & E` → `return False` (hay un muro vertical interno).
2. Para `i` en `0, 1, 2` y para `j` en `0, 1`: si `self._grid[oy + j][ox + i] & S` → `return False` (hay un muro horizontal interno).
3. `return True`.

### 9.4 `_creates_open_area(self, x: int, y: int, d: int) -> bool`

Se llama **justo después** de abrir el muro `d` de `(x, y)`.
1. `cells = [(x, y), self._neighbour(x, y, d)]`.
2. Para cada `(cx, cy)` de `cells`, para cada `ox` de `cx - 2` a `cx` y cada `oy` de `cy - 2` a `cy` (los 9 bloques 3×3 que contienen esa celda):
   1. Si el bloque no cabe (`ox < 0`, `oy < 0`, `ox + 2 >= width` o `oy + 2 >= height`), sáltalo.
   2. Si `_window_open(ox, oy)`: `return True`.
3. `return False`.

### 9.5 `_braid(self, rng: random.Random) -> None`

1. Repite como máximo, por ejemplo, 10 pasadas:
   1. `dead = self._dead_ends()`. Si está vacía: `return`.
   2. `rng.shuffle(dead)` (para que no se trencen siempre los de arriba a la izquierda).
   3. `changed = False`.
   4. Para cada `(x, y)` de `dead`:
      1. Si ya no es callejón (lo arregló la apertura de otro vecino): `continue`.
      2. `options`: las direcciones `d` de `DIRECTIONS` cuyo muro está **cerrado**, con el vecino **dentro** y **fuera del 42**.
      3. Ordena `options` poniendo primero las que llevan a otro callejón: `options.sort(key=lambda d: not self._is_dead_end(*self._neighbour(x, y, d)))` (`False` va antes que `True`). Así arreglas dos callejones con un solo muro.
      4. Para cada `d` de `options`:
         1. `self._open_wall(x, y, d)`.
         2. Si `self._creates_open_area(x, y, d)`: `self._close_wall(x, y, d)` y prueba la siguiente.
         3. Si no: `changed = True` y `break`.
   5. Si `changed` es `False`: `return` (ya no se puede arreglar nada más).

### 9.6 Llámalo desde `generate`

Después de `self._carve_perfect(rng)`:

```python
if not self._perfect:
    self._braid(rng)
```

### 9.7 Pruébalo

```bash
python3 -m tests.preview 20 15 42 False
python3 -m tests.preview 30 20 7 False
python3 -m tests.preview 9 7 1 False
```

### 9.8 Tests

```python
def has_open_3x3(grid: list[list[int]]) -> bool:
    """True if any 3x3 block has no interior wall."""
    h, w = len(grid), len(grid[0])
    for oy in range(h - 2):
        for ox in range(w - 2):
            if all(not grid[oy + j][ox + i] & E for j in range(3) for i in range(2)) \
                    and all(not grid[oy + j][ox + i] & S for i in range(3) for j in range(2)):
                return True
    return False


def test_pacman_mode() -> None:
    for seed in range(20):
        gen = make(20, 15, perfect=False, seed=seed)
        grid = gen.grid
        assert_coherent(grid)
        assert_borders_closed(grid)
        assert not has_open_3x3(grid)
        cells = 20 * 15 - len(gen.pattern_cells)
        assert count_open_passages(grid) - (cells - 1) >= 2     # bucles
        assert walk(grid, (0, 0), gen.solve()) == (19, 14)
```

### 9.9 Caso límite: laberintos diminutos

En tamaños muy pequeños (p. ej. 4×4) a veces quedan pocos callejones que trenzar y sale **un solo bucle**: el analizador lo suspende (`only 1 independent route`). Para cubrirlo, al final de `_braid`:
1. Calcula los bucles: muros internos abiertos − (celdas fuera del 42 − 1).
2. Mientras haya menos de 2, abre un muro interno cerrado al azar (con `rng`, entre celdas fuera del 42) que no cree un 3×3.
3. Pon un límite de intentos para no entrar en un bucle infinito si es imposible (en un 2×2, por ejemplo, no caben 2 bucles).

✅ **Checkpoint:** el analizador dice **`Pac-Man-USABLE`** con varios tamaños y semillas (incluido 4×4), y `pytest` pasa. Commit y push: **parte obligatoria completa**.

---

## Fase 10 — Bonus: cero callejones

1. Mira primero cuántos te quedan: `python3 -m tests.preview 30 20 1 False --max-dead-ends 0`. Es posible que el trenzado de la Fase 9 ya deje cero casi siempre.
2. Si quedan, suelen ser:
   - **Pegados al 42 o a un borde**: no tienen muros abribles hacia celdas válidas. El analizador **no los cuenta** como reales (los llama *enclosed* y los tolera), así que no tienes que hacer nada.
   - **Los que solo se arreglan creando un 3×3**: estos sí cuentan.
3. Para los segundos, añade reintentos en `generate()` cuando `perfect` es `False`:
   1. Para `attempt` en `range(MAX_ATTEMPTS)` (por ejemplo, 20):
      1. Resetea `self._grid` a todo 15.
      2. `self._carve_perfect(rng)` (el mismo `rng`, que sigue avanzando: sigue siendo reproducible).
      3. `self._braid(rng)`.
      4. Si `_count_real_dead_ends() == 0`: `break`.
   2. `_count_real_dead_ends` cuenta solo los callejones que tienen al menos un muro cerrado hacia una celda dentro del mapa y fuera del 42 (igual que `_has_openable_wall` del analizador).
4. Prueba muchas combinaciones de golpe:
   ```bash
   for s in 1 2 3 4 5 6 7 8 9 10; do
     python3 -m tests.preview 25 18 $s False --max-dead-ends 0 | grep Verdict
   done
   ```
   Repite con 9×7, 15×10, 50×40 y algún tamaño par y otro impar.

✅ **Checkpoint:** todos los veredictos dicen **`bonus-grade (perfectly braided)`**.

---

## Fase 11 — Tests completos

Asegúrate de que `tests/test_mazegen.py` cubre todo esto (la mayoría ya los tienes):

- [ ] Coherencia y bordes en los dos modos y con muchas semillas
- [ ] Reproducibilidad (misma semilla → mismo grid) y `seed` devuelve un `int` aunque se pase `None`
- [ ] Modo perfecto: es un árbol (aristas = celdas − 1)
- [ ] Modo Pac-Man: sin 3×3 y con ≥ 2 bucles
- [ ] 42: cerrado, centro libre, `pattern_placed = False` si no cabe
- [ ] `solve()` llega a la salida sin atravesar muros, y en modo perfecto es el único camino
- [ ] Validación: todos los casos de la Fase 8
- [ ] `solve()` antes de `generate()` lanza `MazeError`
- [ ] Integración con el analizador:

```python
from tests.helpers import run_analyzer, to_output_text


@pytest.mark.parametrize("perfect, expected", [
    (True, "PERFECT maze"), (False, "bonus-grade")])
def test_analyzer(tmp_path, perfect: bool, expected: str) -> None:
    for seed in range(5):
        gen = make(25, 18, perfect=perfect, seed=seed)
        out = tmp_path / "maze.txt"
        out.write_text(to_output_text(gen.grid, (0, 0), (24, 17), gen.solve()))
        assert expected in run_analyzer(str(out), "--max-dead-ends", "0")
```

✅ **Checkpoint:** `pytest -q` todo en verde.

---

## Fase 12 — Calidad (flake8, mypy, docstrings)

1. Ejecuta lo mismo que hará el `make lint` de Compi:
   ```bash
   flake8 mazegen tests
   mypy mazegen tests --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs
   mypy mazegen --strict      # recomendado
   ```
2. Corrige todo lo que salga. Lo típico:
   - Líneas de más de 79 caracteres → pártelas.
   - Funciones sin tipos → añade los hints a parámetros y retorno.
   - `def test_x(args: tuple)` → `tuple[int, int, tuple[int, int], tuple[int, int]]`.
3. Docstrings PEP 257 (estilo Google) en el módulo, la clase y **cada** método, también los privados. Ejemplo:
   ```python
   def _open_wall(self, x: int, y: int, d: int) -> None:
       """Open the wall on side d of (x, y) and the matching neighbour wall.

       Args:
           x: Column of the cell.
           y: Row of the cell.
           d: Wall bit (N, E, S or W).
       """
   ```
4. Busca prints olvidados: `grep -rn "print(" mazegen` no debe devolver nada.
5. Comprueba que no importas nada de la app: `grep -rn "app" mazegen` tampoco.

✅ **Checkpoint:** los tres comandos sin errores y los dos `grep` vacíos.

---

## Fase 13 — Tu parte del README

> Repasar: **M05 ex2–3** (cómo se instala e importa un paquete)

Escríbela en inglés (recomendado por el enunciado). Pásasela a Compi o añádela al `README.md` común.

1. **Maze generation algorithm**: DFS iterativo (recursive backtracker) con una pila explícita. Para `PERFECT=False`, trenzado de callejones con control de zonas 3×3.
2. **Why this algorithm**: perfecto por construcción (árbol de expansión), simple, reproducible con semilla, sin recursión (soporta tamaños grandes) y fácil de extender al modo Pac-Man.
3. **What is reusable and how**: todo `mazegen/`, que no depende de la app. Se instala con `pip install mazegen-1.0.0-py3-none-any.whl`.
4. **Usage**:
   ```python
   from mazegen import MazeGenerator, InvalidParameterError

   try:
       gen = MazeGenerator(20, 15, entry=(0, 0), exit=(19, 14),
                           perfect=True, seed=42)
   except InvalidParameterError as err:
       print(err)
   gen.generate()
   grid = gen.grid           # grid[y][x]; bit set = wall closed (N=1, E=2, S=4, W=8)
   path = gen.solve()        # e.g. "EESSWN..."
   gen.seed                  # seed actually used (useful when seed=None)
   gen.pattern_cells         # set of (x, y) cells of the "42"
   gen.pattern_placed        # False if the maze was too small for the "42"
   ```
5. **Parameters**: tabla con `width`, `height`, `entry`, `exit`, `perfect`, `seed`, qué significa cada uno y qué hace que sea inválido.
6. Para la sección de equipo: tu rol ("motor `mazegen`: generación, 42, Pac-Man, bonus, validación y solución").

✅ **Checkpoint:** alguien que no conoce el proyecto podría usar `mazegen` leyendo solo esa sección.

---

## Fase 14 — Cierre y preparación de la defensa

1. Último repaso: `pytest -q`, `flake8`, `mypy`, y el preview en los dos modos.
2. `git push` y avisa a Compi de que `mazegen/` está terminado y puede construir el `.whl` final.
3. Haced juntos la sección "Al final — Juntos" de `tasks.md`.
4. **Lee y entiende el código de Compi**, porque en la evaluación os pueden pedir modificar cualquier parte.

### Modificaciones típicas que te pueden pedir en la defensa (practícalas)

- **Cambiar el "42" por otro texto o forma** → solo tocas `PATTERN_42`, `PATTERN_W` y `PATTERN_H`. Comprueba que el centro sigue libre.
- **Que el laberinto tenga pasillos más rectos** → en el DFS, con cierta probabilidad, repite la dirección anterior si está disponible.
- **Empezar el DFS en otra celda** (p. ej. la salida) → cambia el elemento inicial de `stack`.
- **Exponer otra información** (p. ej. número de callejones o la longitud del camino) → añade una `@property`.
- **Cambiar el orden de bits** → solo cambias `constants.py`; si todo usa `N, E, S, W`, nada más se rompe.
- **Permitir zonas de 2 de ancho pero no de 3** → explica `_window_open` y `_creates_open_area`.

### Preguntas que debes saber responder

- ¿Por qué tu laberinto perfecto tiene exactamente un camino? → Porque el DFS forma un árbol: cada celda se visita una vez y se conecta con un solo muro a la que la descubrió.
- ¿Por qué BFS y no DFS para resolver? → BFS garantiza el camino más corto; DFS solo encuentra *un* camino.
- ¿Cómo garantizas la reproducibilidad? → `random.Random(seed)` propio, orden fijo de direcciones y recorrido fijo de la cuadrícula.
- ¿Cómo garantizas la coherencia de muros? → Todo pasa por `_open_wall` y `_close_wall`, que tocan siempre las dos celdas.
- ¿Por qué iterativo? → La recursión tiene un límite (~1000 llamadas) y un laberinto de 100×100 lo supera.
- ¿Qué pasa si el laberinto es pequeño para el 42? → `pattern_placed = False`, sin excepción, y la app imprime el aviso.
