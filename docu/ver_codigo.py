"""El código real del explorador, línea a línea, con sus variables.

Uso: python3 -m docu.ver_codigo ANCHO ALTO SEED [--auto SEGUNDOS]
Enter: siguiente línea.  v + Enter: saltar a la siguiente vuelta.
"""

import inspect
import sys
from types import FrameType
from typing import Any

from docu.comun import clear, draw, names, pause, read_args, run
from mazegen import MazeGenerator
from mazegen.constants import LETTER


class Stepper:
    """Se para antes de cada línea de _carve_perfect."""

    def __init__(self, maze: MazeGenerator, auto: float | None) -> None:
        self.maze = maze
        self.auto = auto
        self.skip = False
        lines, self.first = inspect.getsourcelines(
            MazeGenerator._carve_perfect)
        self.lines = [line.rstrip()[4:] for line in lines]
        self.start = next(i for i, line in enumerate(self.lines)
                          if line.strip().startswith("visited ="))

    def trace(self, frame: FrameType, event: str, arg: Any) -> Any:
        """Python llama aquí en cada línea del explorador."""
        if frame.f_code.co_name != "_carve_perfect":
            return None
        if event == "line":
            current = frame.f_lineno - self.first
            if self.lines[current].strip().startswith("while"):
                self.skip = False
            if not self.skip:
                self.show(current, frame.f_locals)
        return self.trace

    def show(self, current: int, data: dict[str, Any]) -> None:
        """Enseña el código, la flecha, las variables y el dibujo."""
        clear()
        for i in range(self.start, len(self.lines)):
            if self.lines[i]:
                print(("--> " if i == current else "    ") + self.lines[i])
        print("\nVARIABLES (la línea con flecha todavía no se ha ejecutado)")
        marks = {cell: "##" for cell in self.maze._pattern}
        if "x" in data:
            print(f"  x, y    = {data['x']}, {data['y']}")
            marks[(data["x"], data["y"])] = "@@"
        if "options" in data:
            print(f"  options = [{names(data['options'])}]")
        if "d" in data:
            print(f"  d       = {LETTER[data['d']]}")
        if "cell" in data:
            print(f"  cell    = {data['cell']}")
        if "stack" in data:
            print(f"  stack   = {data['stack'][-5:]}")
        if "visited" in data:
            print(f"  visited = {len(data['visited'])} celdas")
        print("\n" + draw(self.maze._grid, marks))
        answer = pause(self.auto, "Enter: otra línea, v: otra vuelta")
        self.skip = answer == "v"


def main() -> None:
    """Crea el laberinto parándose en cada línea."""
    (width, height, seed), auto = read_args(__doc__, 3)
    maze = MazeGenerator(width, height, (0, 0), (width - 1, height - 1),
                         True, seed)
    sys.settrace(Stepper(maze, auto).trace)
    try:
        maze.generate()
    finally:
        sys.settrace(None)
    print("\nEl while ha terminado: no quedan tarjetas.")


if __name__ == "__main__":
    run(main)
