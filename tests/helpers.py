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
