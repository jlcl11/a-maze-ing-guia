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
