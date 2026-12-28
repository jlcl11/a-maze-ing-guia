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
