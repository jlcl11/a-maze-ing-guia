# Todo el código en un solo documento

Copia de los archivos del repositorio, para leerlos en NotebookLM. Lo que más me cuesta está en `mazegen/generator.py`.

## `mazegen/generator.py`

El generador: fases 4, 5 y 6. **El más importante.**

```python
"""Generador de laberintos."""

import random

from mazegen.constants import ALL_WALLS, DELTA, DIRECTIONS, OPPOSITE

# Cada # es una celda del 42.
PATTERN_42: tuple[str, ...] = (
    "#.#.###",
    "#.#...#",
    "###.###",
    "..#.#..",
    "..#.###",
)
PATTERN_W: int = len(PATTERN_42[0])
PATTERN_H: int = len(PATTERN_42)


class MazeGenerator:
    """Laberinto guardado como una cuadrícula de enteros (0-15)."""

    def __init__(self, width: int, height: int,
                 entry: tuple[int, int], exit: tuple[int, int],
                 perfect: bool = True, seed: int | None = None) -> None:
        """Guarda los parámetros, todavía no crea el laberinto."""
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
        self._compute_pattern()

    def _compute_pattern(self) -> None:
        """Calcula qué celdas forman el 42, centrado.

        Si no cabe con una celda libre alrededor, no se pone. La columna
        vacía entre el 4 y el 2 deja libre el centro del laberinto.
        """
        if self._width < PATTERN_W + 2 or self._height < PATTERN_H + 2:
            return
        left = self._width // 2 - PATTERN_W // 2
        top = self._height // 2 - PATTERN_H // 2
        self._pattern = {(left + i, top + j)
                         for j, row in enumerate(PATTERN_42)
                         for i, char in enumerate(row) if char == "#"}
        self._pattern_placed = True

    def generate(self) -> None:
        """Crea el laberinto.

        Se empieza con todas las paredes puestas (15) y luego se quitan.
        """
        self._grid = [[ALL_WALLS for _ in range(self._width)]
                      for _ in range(self._height)]
        self._carve_perfect(random.Random(self._seed))

    def _carve_perfect(self, rng: random.Random) -> None:
        """Abre pasillos hasta visitar todas las celdas menos el 42.

        Avanza a una vecina sin visitar elegida al azar. Si no queda
        ninguna, vuelve atrás por la pila.
        """
        visited = set(self._pattern)
        visited.add(self._entry)
        stack = [self._entry]
        while stack:
            x, y = stack[-1]
            options = []
            for d in DIRECTIONS:
                cell = self._neighbour(x, y, d)
                if self._in_bounds(*cell) and cell not in visited:
                    options.append(d)
            if not options:
                stack.pop()
                continue
            d = rng.choice(options)
            self._open_wall(x, y, d)
            cell = self._neighbour(x, y, d)
            visited.add(cell)
            stack.append(cell)

    def _in_bounds(self, x: int, y: int) -> bool:
        """True si la celda está dentro del laberinto."""
        return 0 <= x < self._width and 0 <= y < self._height

    def _neighbour(self, x: int, y: int, d: int) -> tuple[int, int]:
        """Celda a la que se llega yendo hacia d."""
        dx, dy = DELTA[d]
        return (x + dx, y + dy)

    def _is_open(self, x: int, y: int, d: int) -> bool:
        """True si no hay pared en el lado d."""
        return self._grid[y][x] & d == 0

    def _open_wall(self, x: int, y: int, d: int) -> None:
        """Quita la pared d en la celda y en su vecina.

        Si la vecina cae fuera no hace nada, así el borde sigue cerrado.
        """
        nx, ny = self._neighbour(x, y, d)
        if not self._in_bounds(nx, ny):
            return
        self._grid[y][x] &= ~d
        self._grid[ny][nx] &= ~OPPOSITE[d]

    def _close_wall(self, x: int, y: int, d: int) -> None:
        """Vuelve a poner la pared d en la celda y en su vecina."""
        nx, ny = self._neighbour(x, y, d)
        if not self._in_bounds(nx, ny):
            return
        self._grid[y][x] |= d
        self._grid[ny][nx] |= OPPOSITE[d]

    @property
    def grid(self) -> list[list[int]]:
        """El laberinto (una copia). Ojo, es grid[y][x].

        Es una lista de filas y cada celda es un número (0-15) que dice
        qué paredes tiene. Está vacío hasta llamar a generate().
        """
        return [row[:] for row in self._grid]

    @property
    def pattern_cells(self) -> set[tuple[int, int]]:
        """Celdas (x, y) que forman el 42."""
        return set(self._pattern)

    @property
    def pattern_placed(self) -> bool:
        """True si el 42 cabe en el laberinto."""
        return self._pattern_placed

    @property
    def seed(self) -> int:
        """Número que decide qué laberinto sale.

        Misma seed, mismo laberinto. Si no nos dan una, se elige al azar.
        """
        return self._seed

    def solve(self) -> str:
        """Camino más corto en letras NESW. Por hacer."""
        return ""
```

## `mazegen/constants.py`

Los valores de las paredes y las direcciones.

```python
"""Constantes de muros y direcciones.

N, E, S, W: lo que vale cada pared.
ALL_WALLS: 15, celda cerrada por los 4 lados.
DIRECTIONS: no cambiar el orden o la misma semilla dará otro laberinto.
DELTA: cuánto cambian x e y al moverse (el 0,0 está arriba a la izquierda).
OPPOSITE: el lado contrario.
LETTER: la letra de cada dirección.
"""

N: int = 1
E: int = 2
S: int = 4
W: int = 8

ALL_WALLS: int = N | E | S | W
DIRECTIONS: tuple[int, ...] = (N, E, S, W)

DELTA: dict[int, tuple[int, int]] = {
    N: (0, -1),
    E: (1, 0),
    S: (0, 1),
    W: (-1, 0),
}
OPPOSITE: dict[int, int] = {N: S, S: N, E: W, W: E}
LETTER: dict[int, str] = {N: "N", E: "E", S: "S", W: "W"}
```

## `mazegen/errors.py`

Los errores del paquete.

```python
"""Errores de mazegen."""


class MazeError(Exception):
    """Error base, los demás heredan de este."""


class InvalidParameterError(MazeError):
    """Parámetros que no valen (tamaño, entrada, salida...)."""
```

## `mazegen/__init__.py`

Lo que exporta el paquete.

```python
"""Paquete para generar laberintos."""

from mazegen.errors import InvalidParameterError, MazeError
from mazegen.generator import MazeGenerator

__all__ = ["MazeGenerator", "MazeError", "InvalidParameterError"]
```

## `tests/test_mazegen.py`

Los tests de las fases 4, 5 y 6.

```python
"""Tests del paquete mazegen."""

from mazegen import MazeGenerator
from mazegen.constants import ALL_WALLS, DIRECTIONS, E, N, S, W


def make(width: int = 10, height: int = 8, perfect: bool = True,
         seed: int = 1) -> MazeGenerator:
    """Crea un laberinto con entrada y salida en esquinas opuestas."""
    gen = MazeGenerator(width, height, (0, 0), (width - 1, height - 1),
                        perfect, seed)
    gen.generate()
    return gen


def make_closed(width: int = 10, height: int = 8) -> MazeGenerator:
    """Igual que make, pero con todas las paredes puestas."""
    gen = make(width, height)
    gen._grid = [[ALL_WALLS] * width for _ in range(height)]
    return gen


def assert_coherent(grid: list[list[int]]) -> None:
    """Las vecinas dicen lo mismo de la pared que comparten."""
    for y, row in enumerate(grid):
        for x, cell in enumerate(row):
            if x + 1 < len(row):
                assert bool(cell & E) == bool(row[x + 1] & W), (x, y)
            if y + 1 < len(grid):
                assert bool(cell & S) == bool(grid[y + 1][x] & N), (x, y)


def assert_borders_closed(grid: list[list[int]]) -> None:
    """El borde de fuera está cerrado."""
    for x in range(len(grid[0])):
        assert grid[0][x] & N and grid[-1][x] & S
    for y in range(len(grid)):
        assert grid[y][0] & W and grid[y][-1] & E


def test_open_wall_changes_both_cells() -> None:
    """Al abrir cambian la celda y su vecina."""
    gen = make_closed()
    gen._open_wall(2, 3, E)
    assert gen._grid[3][2] == 13
    assert gen._grid[3][3] == 7
    assert gen._is_open(2, 3, E)
    assert gen._is_open(3, 3, W)
    assert_coherent(gen.grid)


def test_open_wall_keeps_borders() -> None:
    """Abrir hacia fuera no hace nada."""
    gen = make_closed()
    gen._open_wall(0, 0, N)
    gen._open_wall(0, 0, W)
    gen._open_wall(9, 7, S)
    gen._open_wall(9, 7, E)
    assert gen.grid == make_closed().grid
    assert_borders_closed(gen.grid)


def test_close_wall_undoes_open_wall() -> None:
    """Abrir y cerrar deja todo como estaba."""
    gen = make_closed()
    gen._open_wall(4, 4, S)
    gen._close_wall(4, 4, S)
    assert gen.grid == make_closed().grid


def count_reachable(gen: MazeGenerator) -> int:
    """Cuántas celdas se alcanzan desde la entrada."""
    seen = {(0, 0)}
    pending = [(0, 0)]
    while pending:
        x, y = pending.pop()
        for d in DIRECTIONS:
            cell = gen._neighbour(x, y, d)
            if gen._is_open(x, y, d) and cell not in seen:
                seen.add(cell)
                pending.append(cell)
    return len(seen)


def count_passages(grid: list[list[int]]) -> int:
    """Cuántas paredes se han quitado (mira solo este y sur)."""
    return sum((cell & E == 0) + (cell & S == 0)
               for row in grid for cell in row)


def test_perfect_maze() -> None:
    """Se llega a todo menos al 42 y no hay bucles."""
    for width, height in [(2, 2), (1, 9), (9, 7), (10, 8), (25, 20)]:
        for seed in range(20):
            gen = make(width, height, seed=seed)
            cells = width * height - len(gen.pattern_cells)
            assert count_reachable(gen) == cells
            assert count_passages(gen.grid) == cells - 1
            assert_coherent(gen.grid)
            assert_borders_closed(gen.grid)


def test_same_seed_same_maze() -> None:
    """La seed decide el laberinto."""
    assert make(seed=5).grid == make(seed=5).grid
    assert make(seed=5).grid != make(seed=6).grid


def test_big_maze_does_not_crash() -> None:
    """Con recursión este tamaño fallaría."""
    assert count_reachable(make(150, 150)) == 150 * 150 - 20


def test_pattern_is_closed_and_centre_free() -> None:
    """El 42 son 20 celdas cerradas y no tapa el centro."""
    for width, height in [(9, 7), (10, 8), (20, 15), (25, 20)]:
        gen = make(width, height)
        assert gen.pattern_placed
        assert len(gen.pattern_cells) == 20
        for x, y in gen.pattern_cells:
            assert gen.grid[y][x] == ALL_WALLS
        assert (width // 2, height // 2) not in gen.pattern_cells


def test_pattern_skipped_when_too_small() -> None:
    """Si no cabe no se pone, pero el laberinto sale igual."""
    for width, height in [(8, 7), (9, 6)]:
        gen = make(width, height)
        assert not gen.pattern_placed
        assert gen.pattern_cells == set()
        assert count_reachable(gen) == width * height
```

## `tests/helpers.py`

Dibuja el laberinto y lanza el analizador.

```python
"""Ayudas para ver y comprobar los laberintos."""

import subprocess
import sys

from mazegen.constants import E, N, S, W


def render_ascii(grid: list[list[int]],
                 pattern: set[tuple[int, int]] | None = None,
                 path_cells: set[tuple[int, int]] | None = None) -> str:
    """Convierte la matriz en un dibujo.

    Por cada fila se hacen dos líneas: la de arriba con las paredes norte
    y la del medio con las paredes oeste. El 42 sale con ## y el camino
    con puntos.
    """
    pattern = pattern or set()
    path_cells = path_cells or set()
    lines: list[str] = []
    for y, row in enumerate(grid):
        top = "+"
        middle = ""
        for x, cell in enumerate(row):
            top += "--+" if cell & N else "  +"
            middle += "|" if cell & W else " "
            if (x, y) in pattern:
                middle += "##"
            elif (x, y) in path_cells:
                middle += ".."
            else:
                middle += "  "
        middle += "|" if row[-1] & E else " "
        lines.append(top)
        lines.append(middle)
    bottom = "+"
    for cell in grid[-1]:
        bottom += "--+" if cell & S else "  +"
    lines.append(bottom)
    return "\n".join(lines)


def to_output_text(grid: list[list[int]], entry: tuple[int, int],
                   exit: tuple[int, int], path: str) -> str:
    """Pasa el laberinto al formato del fichero de salida."""
    text = ""
    for row in grid:
        for cell in row:
            text += format(cell, "X")
        text += "\n"
    text += "\n"
    text += f"{entry[0]},{entry[1]}\n"
    text += f"{exit[0]},{exit[1]}\n"
    text += f"{path}\n"
    return text


def run_analyzer(output_path: str, *extra: str) -> str:
    """Lanza maze_analyzer.py con un fichero y devuelve lo que dice."""
    result = subprocess.run(
        [sys.executable, "maze_analyzer.py", output_path, *extra],
        capture_output=True, text=True, check=False)
    return result.stdout + result.stderr
```

## `tests/preview.py`

Genera un laberinto y lo enseña.

```python
"""Uso: python3 -m tests.preview ANCHO ALTO SEED True/False."""

import sys

from mazegen import MazeGenerator
from tests.helpers import render_ascii, run_analyzer, to_output_text


def main() -> None:
    """Genera un laberinto, lo dibuja y le pasa el analizador."""
    if len(sys.argv) < 5:
        print(__doc__)
        return
    width = int(sys.argv[1])
    height = int(sys.argv[2])
    seed = int(sys.argv[3])
    perfect = sys.argv[4] == "True"
    entry = (0, 0)
    exit_ = (width - 1, height - 1)

    maze = MazeGenerator(width, height, entry, exit_, perfect, seed)
    maze.generate()
    print(render_ascii(maze.grid, maze.pattern_cells))

    text = to_output_text(maze.grid, entry, exit_, maze.solve())
    with open("/tmp/preview_maze.txt", "w") as file:
        file.write(text)
    print(run_analyzer("/tmp/preview_maze.txt", *sys.argv[5:]))


if __name__ == "__main__":
    main()
```

## `docu/camara_lenta.py`

Enseña el laberinto paso a paso.

```python
"""Uso: python3 -m docu.camara_lenta ANCHO ALTO SEED (Enter para avanzar)."""

import sys

from mazegen import MazeGenerator
from mazegen.constants import LETTER
from tests.helpers import render_ascii


class SlowMaze(MazeGenerator):
    """Igual que MazeGenerator, pero se para en cada pared que tira."""

    step = 0

    def _open_wall(self, x: int, y: int, d: int) -> None:
        nx, ny = self._neighbour(x, y, d)
        before = (self._grid[y][x], self._grid[ny][nx])
        super()._open_wall(x, y, d)
        self.step += 1
        print(f"\nPaso {self.step}: desde {(x, y)} hacia {LETTER[d]}")
        print(f"  {(x, y)}: {before[0]} -> {self._grid[y][x]}")
        print(f"  {(nx, ny)}: {before[1]} -> {self._grid[ny][nx]}")
        print(render_ascii(self._grid, self._pattern, path_cells={(nx, ny)}))
        input("Enter para seguir...")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    w, h, s = (int(arg) for arg in sys.argv[1:])
    SlowMaze(w, h, (0, 0), (w - 1, h - 1), True, s).generate()
    print("\nNo queda ninguna celda por pisar. Fin.")
```

## `a_maze_ing.py`

El programa principal. De momento solo lee el config.

```python
"""Programa principal del proyecto."""

import sys

from app.config import ConfigError, read_config


def main() -> int:
    """Comprueba los argumentos y devuelve el código de salida."""
    if len(sys.argv) != 2:
        print("Usage: python3 a_maze_ing.py config.txt", file=sys.stderr)
        return 1
    config_path: str = sys.argv[1]
    try:
        data = read_config(config_path)
    except ConfigError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    except UnicodeDecodeError:
        print(f"Error: '{config_path}' is not a text file", file=sys.stderr)
        return 1
    except OSError as error:
        print(f"Error: cannot read '{config_path}': {error.strerror}",
              file=sys.stderr)
        return 1
    print(data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

## `app/config.py`

Lee el fichero de configuración.

```python
"""Lectura y validación del fichero de configuración."""


class ConfigError(Exception):
    """Error en el fichero de configuración."""


def read_config(path: str) -> dict[str, str]:
    """Lee el fichero y devuelve sus claves y valores como texto."""
    data: dict[str, str] = {}
    with open(path, encoding="utf-8") as file:
        for number, raw_line in enumerate(file, start=1):
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" not in line:
                raise ConfigError(f"Line {number}: expected KEY=VALUE")
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip()
            if key in data:
                raise ConfigError(f"Line {number}: duplicate key '{key}'")
            data[key] = value
    return data
```

## `config.txt`

La configuración por defecto.

```text
# Configuración por defecto
WIDTH=20
HEIGHT=15
ENTRY=0,0
EXIT=19,14
OUTPUT_FILE=maze.txt
PERFECT=True
SEED=42
```

## `requirements.txt`

Las dependencias.

```text
flake8
mypy
pydantic
```

## `maze_analyzer.py`

El analizador que da 42. No es nuestro.

```python
#!/usr/bin/env python3
"""a_maze_ing - maze output analyzer.

Reads a maze output file and reports two things:

* **Wall coherence** - every shared wall must be encoded the same way by both
  neighbouring cells.
* **Perfect vs. playable** - whether the maze reachable from the entry is a
  *perfect* maze (a single path, i.e. no loops, as required with
  ``PERFECT=True``) or a *playable* board (no dead-ends besides the ones
  enclosed by the mandatory "42" pattern, plus several independent routes, as
  required by default so the maze can be reused as a Pac-Man-like board).

A malformed file produces a clear message and a non-zero exit code rather than
an error trace, so the tool is safe to run on any input.

Wall encoding (per the subject): one hexadecimal digit per cell, where a set
bit means the wall is *closed* - bit 0 = North, 1 = East, 2 = South, 3 = West.
After a blank line the footer holds the entry "x,y", the exit "x,y" and the
shortest path.

Usage::

    python3 maze_analyzer.py <output_file> [--min-loops N] [--max-dead-ends N]

For the playable (non-perfect) mode the two thresholds are quantifiable and
adjustable: ``--min-loops`` (default 2) is the minimum number of independent
routes, and ``--max-dead-ends`` (default 2) the number of real dead-ends
tolerated -- run with ``--max-dead-ends 0`` to check the no-dead-end bonus.
"""

from __future__ import annotations

import argparse
import sys
from collections import deque
from dataclasses import dataclass
from enum import IntFlag
from functools import cached_property
from typing import Dict, FrozenSet, Iterator, List, Optional, Set, Tuple

Cell = Tuple[int, int]                 # an immutable (row, col) position


class Direction(IntFlag):
    """A wall side. The integer value is the bit used in the file encoding."""

    NORTH = 1
    EAST = 2
    SOUTH = 4
    WEST = 8

    @property
    def opposite(self) -> "Direction":
        """The same wall seen from the neighbouring cell."""
        return _OPPOSITE[self]

    @property
    def step(self) -> Cell:
        """The (row, col) offset to the neighbour on this side."""
        return _STEP[self]


_OPPOSITE: Dict[Direction, Direction] = {
    Direction.NORTH: Direction.SOUTH,
    Direction.SOUTH: Direction.NORTH,
    Direction.EAST: Direction.WEST,
    Direction.WEST: Direction.EAST,
}
_STEP: Dict[Direction, Cell] = {
    Direction.NORTH: (-1, 0),
    Direction.EAST: (0, 1),
    Direction.SOUTH: (1, 0),
    Direction.WEST: (0, -1),
}
ALL_WALLS = Direction.NORTH | Direction.EAST | Direction.SOUTH | Direction.WEST

DEFAULT_MIN_LOOPS = 2
DEFAULT_MAX_DEAD_ENDS = 2
EXIT_OK = 0
EXIT_MALFORMED = 2

HEX_DIGITS = frozenset("0123456789abcdefABCDEF")


class MazeError(Exception):
    """Raised when the input file cannot be parsed as a maze grid."""


# --------------------------------------------------------------------------- #
# Model
# --------------------------------------------------------------------------- #
class Maze:
    """A parsed maze: the wall grid plus the entry and exit cells.

    The grid stores one integer per cell whose set bits mark *closed* walls,
    so the whole connectivity analysis is pure bit-twiddling over a graph
    whose edges are the open passages between adjacent cells.
    """

    def __init__(self, grid: List[List[int]], entry: Optional[Cell],
                 exit: Optional[Cell]) -> None:
        self.grid = grid
        self.entry = entry
        self.exit = exit
        self.rows = len(grid)
        self.cols = len(grid[0]) if grid else 0

    # -- construction ------------------------------------------------------- #
    @classmethod
    def from_file(cls, path: str) -> "Maze":
        """Parse *path*. Raise :class:`MazeError` on a malformed grid."""
        grid: List[List[int]] = []
        footer: List[str] = []
        reading_grid = True
        with open(path, encoding="utf-8", errors="replace") as stream:
            for number, raw in enumerate(stream, start=1):
                line = raw.rstrip("\n\r")
                if reading_grid:
                    if not line.strip():
                        reading_grid = False
                        continue
                    cells = line.strip(" \t")
                    grid.append(cls._parse_row(cells, number, grid))
                elif line.strip():
                    footer.append(line.strip())
        if not grid:
            raise MazeError("no grid rows were found before the footer.")
        entry = cls._parse_coordinate(footer[0]) if footer else None
        exit_ = cls._parse_coordinate(footer[1]) if len(footer) > 1 else None
        return cls(grid, entry, exit_)

    @staticmethod
    def _parse_row(text: str, number: int, grid: List[List[int]]) -> List[int]:
        row = []
        for column, char in enumerate(text, start=1):
            if char not in HEX_DIGITS:
                raise MazeError(
                    f"line {number}, column {column}: {char!r} is not a "
                    f"hexadecimal digit (the grid must use digits 0-F)."
                )
            row.append(int(char, 16))
        if grid and len(row) != len(grid[0]):
            raise MazeError(
                f"line {number}: row has {len(row)} cells but the first row "
                f"has {len(grid[0])} (the grid must be rectangular)."
            )
        return row

    @staticmethod
    def _parse_coordinate(text: str) -> Optional[Cell]:
        try:
            x_text, y_text = text.split(",")
            return int(y_text), int(x_text)
        except ValueError:
            return None

    # -- grid access -------------------------------------------------------- #
    def __contains__(self, cell: Cell) -> bool:
        row, col = cell
        return 0 <= row < self.rows and 0 <= col < self.cols

    def __iter__(self) -> Iterator[Cell]:
        for row in range(self.rows):
            for col in range(self.cols):
                yield row, col

    def walls(self, cell: Cell) -> int:
        return self.grid[cell[0]][cell[1]]

    def is_fully_closed(self, cell: Cell) -> bool:
        """True for the isolated cells that draw the mandatory "42" pattern."""
        return self.walls(cell) == ALL_WALLS

    # -- graph -------------------------------------------------------------- #
    def neighbour(self, cell: Cell, side: Direction) -> Cell:
        return cell[0] + side.step[0], cell[1] + side.step[1]

    def is_open(self, cell: Cell, side: Direction) -> bool:
        """True if the wall on *side* is open from both adjacent cells."""
        other = self.neighbour(cell, side)
        if other not in self:
            return False
        return not (self.walls(cell) & side) \
            and not (self.walls(other) & side.opposite)

    def passages(self, cell: Cell) -> Iterator[Cell]:
        """Yield the neighbours *cell* shares an open passage with."""
        for side in Direction:
            if self.is_open(cell, side):
                yield self.neighbour(cell, side)

    def region_of(self, start: Cell) -> FrozenSet[Cell]:
        """Breadth-first set of cells reachable from *start*."""
        seen = {start}
        queue = deque([start])
        while queue:
            for nxt in self.passages(queue.popleft()):
                if nxt not in seen:
                    seen.add(nxt)
                    queue.append(nxt)
        return frozenset(seen)

    def largest_region(self) -> FrozenSet[Cell]:
        """Largest connected component, found in a single linear sweep."""
        seen: Set[Cell] = set()
        best: FrozenSet[Cell] = frozenset()
        for cell in self:
            if cell in seen:
                continue
            component = self.region_of(cell)
            seen |= component
            if len(component) > len(best):
                best = component
        return best

    def incoherent_cells(self) -> Tuple[Cell, ...]:
        """Cells whose wall encoding disagrees with a neighbour."""
        return tuple(
            cell
            for cell in self
            if any(
                self.neighbour(cell, side) in self
                and bool(self.walls(cell) & side)
                != bool(self.walls(self.neighbour(cell, side)) & side.opposite)
                for side in Direction
            )
        )


# --------------------------------------------------------------------------- #
# Analysis
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class MazeReport:
    """Connectivity measurements over the playable region of a maze.

    Raw counts are stored once; every ratio or verdict is derived lazily, so a
    report is a cheap, self-describing snapshot of one maze.
    """

    maze: Maze
    region: FrozenSet[Cell]
    entry: Cell
    entry_from_footer: bool
    incoherent: Tuple[Cell, ...]

    @cached_property
    def open_passages(self) -> int:
        """Edges of the region graph (each counted once)."""
        return sum(
            1
            for cell in self.region
            for nxt in self.maze.passages(cell)
            if nxt in self.region and nxt > cell
        )

    @cached_property
    def potential_passages(self) -> int:
        """Edges the region would have with every interior wall opened."""
        return sum(
            ((r, c + 1) in self.region) + ((r + 1, c) in self.region)
            for r, c in self.region
        )

    @property
    def loops(self) -> int:
        """Independent cycles: ``edges - nodes + 1`` for one component."""
        return self.open_passages - len(self.region) + 1

    @property
    def max_loops(self) -> int:
        return max(self.potential_passages - max(len(self.region) - 1, 0), 0)

    @property
    def path_ratio(self) -> float:
        return self.loops / self.max_loops if self.max_loops else 0.0

    @property
    def isolated(self) -> int:
        return self.maze.rows * self.maze.cols - len(self.region)

    @cached_property
    def disconnected_corridors(self) -> int:
        """Cells outside the playable region that are not "42" walls.

        These are corridors a player could never reach -- in a Pac-Man level
        their pacgums would be uncollectable, so the level is unwinnable.
        """
        return sum(
            1
            for cell in self.maze
            if cell not in self.region and not self.maze.is_fully_closed(cell)
        )

    @property
    def exit_reachable(self) -> Optional[bool]:
        if self.maze.exit is None:
            return None
        return self.maze.exit in self.region

    @cached_property
    def dead_ends(self) -> Tuple[int, int]:
        """``(real, "42"-enclosed)`` counts of single-opening cells.

        A dead-end is *real* when one closed wall could be opened toward a
        normal cell; it is *enclosed* - and tolerated - when every closed wall
        faces a fully closed "42" cell or the outer border.
        """
        real = enclosed = 0
        for cell in self.region:
            if sum(1 for _ in self.maze.passages(cell)) != 1:
                continue
            if self._has_openable_wall(cell):
                real += 1
            else:
                enclosed += 1
        return real, enclosed

    def _has_openable_wall(self, cell: Cell) -> bool:
        return any(
            (self.maze.walls(cell) & side)
            and self.maze.neighbour(cell, side) in self.maze
            and not self.maze.is_fully_closed(self.maze.neighbour(cell, side))
            for side in Direction
        )

    @cached_property
    def unreachable_key_cells(self) -> Tuple[Cell, ...]:
        """Pac-Man needs the four corners and the centre as corridors.

        With an odd row/column count the centre is a single cell; with an
        even one there is no cell dead in the middle, so any of the (up to
        four) cells surrounding the middle is accepted as the start.
        """
        rows, cols = self.maze.rows, self.maze.cols
        corners = {(0, 0), (0, cols - 1), (rows - 1, 0), (rows - 1, cols - 1)}
        missing = {cell for cell in corners if cell not in self.region}
        centre_candidates = self._centre_candidates()
        if not any(cell in self.region for cell in centre_candidates):
            missing |= centre_candidates
        return tuple(sorted(missing))

    def _centre_candidates(self) -> FrozenSet[Cell]:
        """The cell(s) around the middle, accounting for even dimensions."""
        rows, cols = self.maze.rows, self.maze.cols
        row_mid = {rows // 2} if rows % 2 else {rows // 2 - 1, rows // 2}
        col_mid = {cols // 2} if cols % 2 else {cols // 2 - 1, cols // 2}
        return frozenset((r, c) for r in row_mid for c in col_mid)


def analyze(maze: Maze) -> MazeReport:
    """Pick the playable region (entry, or the largest one) and measure it."""
    if maze.entry is not None and maze.entry in maze:
        region, from_footer = maze.region_of(maze.entry), True
        entry = maze.entry
    else:
        region = maze.largest_region()
        entry = min(region) if region else (0, 0)
        from_footer = False
    return MazeReport(
        maze, region, entry, from_footer, maze.incoherent_cells()
    )


# --------------------------------------------------------------------------- #
# Verdict & reporting
# --------------------------------------------------------------------------- #
def verdict(report: MazeReport, min_loops: int, max_dead_ends: int) -> str:
    """Return the one-line conclusion for *report*.

    Two adjustable, quantifiable thresholds drive the playable (non-perfect)
    verdict:

    * *min_loops* - independent routes a Pac-Man board must keep (default 2;
      a single loop, i.e. a perfect maze with one wall removed, is not enough);
    * *max_dead_ends* - real dead-ends tolerated (default 2; set 0 to require a
      perfectly braided board, which is the no-dead-end bonus).
    """
    real_dead_ends = report.dead_ends[0]
    if report.incoherent:
        return (
            f"INCOHERENT walls: {len(report.incoherent)} cell(s) encode a "
            f"shared wall differently from their neighbour - the maze is "
            f"invalid (fix the encoding first)."
        )
    if len(report.region) <= 1:
        return (
            "DEGENERATE: the entry has no open passage (no navigable "
            "corridors) - check the wall encoding and the entry cell."
        )
    if report.disconnected_corridors:
        return (
            f"NOT fully connected: {report.disconnected_corridors} corridor "
            f"cell(s) cannot be reached from the entry - a Pac-Man level here "
            f"would be unwinnable (only the '42' cells may be isolated)."
        )
    if report.loops == 0:
        return (
            "PERFECT maze: a single path, no loop -> matches PERFECT=True "
            "(this is not a multi-route board for Pac-Man)."
        )
    if report.unreachable_key_cells:
        return (
            "Not Pac-Man-ready: the player start (centre) or a corner is not "
            "an open corridor - ghosts, super-pacgums or the player can't be "
            "placed."
        )
    if report.loops < min_loops:
        return (
            f"Not Pac-Man-ready: only {report.loops} independent route(s); a "
            f"usable board needs at least {min_loops} so a chased player "
            f"always has an alternative."
        )
    if real_dead_ends > max_dead_ends:
        return (
            f"Not Pac-Man-ready: {real_dead_ends} real dead-ends (at most "
            f"{max_dead_ends} tolerated) - too many traps for a chased player."
        )
    extra = (
        "no real dead-end -> bonus-grade (perfectly braided)"
        if real_dead_ends == 0 else
        f"{real_dead_ends} real dead-end(s) within tolerance "
        f"(0 would be bonus-grade)"
    )
    return (
        f"Pac-Man-USABLE: fully connected, corners and centre reachable, "
        f"{report.loops} independent routes; {extra}."
    )


def render(report: MazeReport, min_loops: int, max_dead_ends: int) -> str:
    """Build the full human-readable report."""
    maze = report.maze
    real, enclosed = report.dead_ends
    lines = [
        f"Maze size        : {maze.cols} x {maze.rows} "
        f"({maze.rows * maze.cols} cells)",
        f"Entry            : {_xy(report.entry)}   Exit: {_exit(report)}",
    ]
    if not report.entry_from_footer:
        lines.append("                   (no valid entry in footer; using the "
                     "largest reachable region)")
    lines += [
        f"Reachable region : {len(report.region)} cells "
        f"({report.disconnected_corridors} corridor(s) unreachable)",
        f"Independent loops: {report.loops} / {report.max_loops} possible "
        f"(path ratio {report.path_ratio:.0%})",
        f"Dead-ends        : {real} real + {enclosed} enclosed by the '42' "
        f"(tolerated)",
        f"Corners + centre : {_key_cells(report.unreachable_key_cells)}",
        f"Wall coherence   : {_coherence(report.incoherent)}",
        "",
        f"Verdict: {verdict(report, min_loops, max_dead_ends)}",
    ]
    return "\n".join(lines)


def _xy(cell: Cell) -> str:
    """Render an internal ``(row, col)`` cell as the subject's ``(x, y)``."""
    return f"({cell[1]}, {cell[0]})"


def _exit(report: MazeReport) -> str:
    if report.maze.exit is None:
        return "?"
    states: Dict[Optional[bool], str] = {
        True: " (reachable)", False: " (UNREACHABLE)",
    }
    state = states.get(report.exit_reachable, "")
    return f"{_xy(report.maze.exit)}{state}"


def _key_cells(cells: Tuple[Cell, ...]) -> str:
    if not cells:
        return "all reachable"
    return "NOT reachable -> " + ", ".join(_xy(cell) for cell in cells)


def _coherence(cells: Tuple[Cell, ...]) -> str:
    if not cells:
        return "OK (all shared walls match)"
    shown = ", ".join(_xy(cell) for cell in cells[:5])
    extra = "" if len(cells) <= 5 else f", ... (+{len(cells) - 5} more)"
    return f"{len(cells)} mismatching cell(s) -> {shown}{extra}"


# --------------------------------------------------------------------------- #
# Entry point
# --------------------------------------------------------------------------- #
def parse_args(argv: List[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Analyze an a_maze_ing output file: wall coherence and "
                    "whether the maze is perfect or a playable Pac-Man board.",
    )
    parser.add_argument("output_file", help="maze output file to analyze")
    parser.add_argument(
        "--min-loops", type=int, default=DEFAULT_MIN_LOOPS, metavar="N",
        help="independent routes a playable (non-perfect) maze must keep "
             "(default: %(default)s)",
    )
    parser.add_argument(
        "--max-dead-ends", type=int, default=DEFAULT_MAX_DEAD_ENDS,
        metavar="N",
        help="real dead-ends tolerated; use 0 for the no-dead-end bonus "
             "(default: %(default)s)",
    )
    return parser.parse_args(argv)


def main(argv: List[str]) -> int:
    """Read, analyze and report; return the process exit code."""
    args = parse_args(argv)
    try:
        maze = Maze.from_file(args.output_file)
    except FileNotFoundError:
        print(f"Error: file not found: {args.output_file}")
        return EXIT_MALFORMED
    except (OSError, MazeError) as error:
        print(f"Malformed maze file: {error}")
        return EXIT_MALFORMED
    print(render(analyze(maze), args.min_loops, args.max_dead_ends))
    return EXIT_OK


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except KeyboardInterrupt:
        sys.exit(130)
    except Exception as error:        # stay safe on any unexpected input
        print(f"Unexpected error while analyzing the maze: {error}")
        sys.exit(EXIT_MALFORMED)
```
