"""Cómo se coloca el 42, paso a paso.

Uso: python3 -m docu.ver_42 ANCHO ALTO [--auto SEGUNDOS]
"""

from docu.comun import clear, draw, pause, read_args, run
from mazegen import MazeGenerator
from mazegen.constants import ALL_WALLS
from mazegen.generator import PATTERN_42, PATTERN_H, PATTERN_W


def main() -> None:
    """Tamaño, centro, esquina, celdas y laberinto final."""
    (width, height), auto = read_args(__doc__, 2)
    maze = MazeGenerator(width, height, (0, 0), (width - 1, height - 1),
                         True, 42)
    closed = [[ALL_WALLS] * width for _ in range(height)]

    clear()
    print("PASO 1. ¿Cabe?\n")
    print(f"  ancho {width}, hace falta {PATTERN_W} + 2 = {PATTERN_W + 2}")
    print(f"  alto  {height}, hace falta {PATTERN_H} + 2 = {PATTERN_H + 2}")
    if not maze.pattern_placed:
        print("\n  NO cabe. pattern_placed = False y el laberinto va sin 42.")
        return
    print("\n  Sí cabe.")
    pause(auto)

    centre = (width // 2, height // 2)
    clear()
    print("PASO 2. Busco el centro (CC)\n")
    print(f"  x: {width} // 2 = {centre[0]}")
    print(f"  y: {height} // 2 = {centre[1]}\n")
    print(draw(closed, {centre: "CC"}))
    pause(auto)

    left = centre[0] - PATTERN_W // 2
    top = centre[1] - PATTERN_H // 2
    clear()
    print("PASO 3. Retrocedo media plantilla hasta la esquina (EE)\n")
    print(f"  left = {centre[0]} - {PATTERN_W} // 2 = {left}")
    print(f"  top  = {centre[1]} - {PATTERN_H} // 2 = {top}\n")
    print(draw(closed, {centre: "CC", (left, top): "EE"}))
    pause(auto)

    marks = {centre: "CC"}
    for j, row in enumerate(PATTERN_42):
        clear()
        print(f"PASO 4. Copio la plantilla, fila j = {j}\n")
        for k, text in enumerate(PATTERN_42):
            print(("  --> " if k == j else "      ") + text)
        print()
        for i, char in enumerate(row):
            if char == "#":
                cell = (left + i, top + j)
                marks[cell] = "##"
                print(f"  i={i}: ({left} + {i}, {top} + {j}) = {cell}")
        print("\n" + draw(closed, marks))
        pause(auto)
    assert {c for c in marks if marks[c] == "##"} == maze.pattern_cells

    maze.generate()
    clear()
    print("PASO 5. El explorador lo rodea. Nadie toca el 42.\n")
    print(draw(maze.grid, marks))
    print(f"\n  {len(maze.pattern_cells)} celdas a 15 y el centro libre.")


if __name__ == "__main__":
    run(main)
