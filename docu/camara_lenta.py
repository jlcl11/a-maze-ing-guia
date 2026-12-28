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
