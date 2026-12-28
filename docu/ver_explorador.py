"""El explorador a cámara lenta: todas las vueltas, también al retroceder.

Uso: python3 -m docu.ver_explorador ANCHO ALTO SEED [--auto SEGUNDOS]
"""

import linecache
import sys
from types import FrameType
from typing import Any

from docu.comun import NAMES, clear, draw, names, pause, read_args, run
from mazegen import MazeGenerator
from mazegen.constants import DIRECTIONS


class Watcher:
    """Mira por dentro _carve_perfect mientras se ejecuta."""

    def __init__(self, maze: MazeGenerator, auto: float | None) -> None:
        self.maze = maze
        self.auto = auto
        self.turn = 0

    def trace(self, frame: FrameType, event: str, arg: Any) -> Any:
        """Python llama aquí en cada línea del explorador."""
        if frame.f_code.co_name != "_carve_perfect":
            return None
        line = linecache.getline(frame.f_code.co_filename, frame.f_lineno)
        if event == "line" and line.strip() == "if not options:":
            self.show(frame.f_locals)
        return self.trace

    def why(self, cell: tuple[int, int],
            visited: set[tuple[int, int]]) -> str:
        """Por qué vale o no vale una vecina."""
        if not self.maze._in_bounds(*cell):
            return "no existe, es el borde"
        if cell in self.maze._pattern:
            return "es del 42, cree que ya la pisó"
        return "ya pisada" if cell in visited else "NUEVA, vale"

    def show(self, data: dict[str, Any]) -> None:
        """Enseña una vuelta del bucle."""
        self.turn += 1
        x, y, stack = data["x"], data["y"], data["stack"]
        visited, options = data["visited"], data["options"]
        marks = {cell: " ." for cell in visited}
        marks.update({cell: "::" for cell in stack})
        marks.update({cell: "##" for cell in self.maze._pattern})
        marks[(x, y)] = "@@"
        clear()
        print(f"VUELTA {self.turn}   estoy en {(x, y)}\n")
        print(draw(self.maze._grid, marks))
        print("\n@@ yo   :: camino de vuelta   . ya pisada   ## el 42\n")
        for d in DIRECTIONS:
            cell = self.maze._neighbour(x, y, d)
            print(f"  {NAMES[d]:6}{str(cell):10}{self.why(cell, visited)}")
        shown = " ".join(f"({a},{b})" for a, b in stack[-6:])
        dots = "... " if len(stack) > 6 else ""
        print(f"\nopciones: {names(options)}")
        print(f"tarjetas ({len(stack)}): {dots}{shown}  <- la de arriba")
        if options:
            print("\nAVANZO: elijo una al azar y tiro la pared.")
        elif len(stack) > 1:
            print(f"\nATASCADO: tiro mi tarjeta y vuelvo a {stack[-2]}.")
        else:
            print("\nATASCADO: tiro la última tarjeta. No quedan: FIN.")
        pause(self.auto)


def main() -> None:
    """Crea el laberinto mirando cada vuelta."""
    (width, height, seed), auto = read_args(__doc__, 3)
    maze = MazeGenerator(width, height, (0, 0), (width - 1, height - 1),
                         True, seed)
    watcher = Watcher(maze, auto)
    sys.settrace(watcher.trace)
    try:
        maze.generate()
    finally:
        sys.settrace(None)
    clear()
    print(draw(maze.grid, {cell: "##" for cell in maze.pattern_cells}))
    cells = width * height - len(maze.pattern_cells)
    print(f"\n{watcher.turn} vueltas: {cells - 1} avances y {cells}"
          " retrocesos.")


if __name__ == "__main__":
    run(main)
