"""El martillo a cámara lenta, interruptor a interruptor.

Uso: python3 -m docu.ver_martillo
Escribe una celda y una dirección (por ejemplo: 0 0 E). Enter solo, salir.
"""

from docu.comun import NAMES, bits, clear, draw, pause, run
from mazegen import MazeGenerator
from mazegen.constants import ALL_WALLS, LETTER, OPPOSITE

WIDTH, HEIGHT = 3, 2


def show_operation(cell: tuple[int, int], value: int, d: int) -> None:
    """Enseña celda & ~d con los interruptores."""
    print(f"  Celda {cell}, quito su pared {NAMES[d]} (vale {d})\n")
    print("              O S E N")
    print(f"    celda     {bits(value)}     {value}")
    print(f"  & ~{d}        {bits(~d)}     todos menos el {NAMES[d]}")
    print("              -------")
    print(f"    queda     {bits(value & ~d)}     {value & ~d}")
    if not value & d:
        print("\n  Esa pared ya no estaba: no cambia nada.")
        if value >= d:
            print(f"  Restando saldría {value} - {d} = {value - d}, que es"
                  f" {bits(value - d)}: ¡otras paredes!")


def hit(maze: MazeGenerator, x: int, y: int, d: int) -> None:
    """Un martillazo, línea a línea."""
    nx, ny = maze._neighbour(x, y, d)
    clear()
    print(f"_open_wall({x}, {y}, {LETTER[d]})\n")
    print("1. nx, ny = self._neighbour(x, y, d)")
    print(f"   ¿Qué hay al {NAMES[d]} de {(x, y)}?  ->  {(nx, ny)}")
    pause()
    print("\n2. if not self._in_bounds(nx, ny): return")
    if not maze._in_bounds(nx, ny):
        print(f"   {(nx, ny)} no existe: es el borde. Me voy sin tocar nada.")
        maze._open_wall(x, y, d)
        return
    print(f"   {(nx, ny)} existe: sigo.")
    pause()
    print("\n3. self._grid[y][x] &= ~d\n")
    show_operation((x, y), maze._grid[y][x], d)
    pause()
    print("\n4. self._grid[ny][nx] &= ~OPPOSITE[d]")
    print(f"   Mi {NAMES[d]} es el {NAMES[OPPOSITE[d]]} de la vecina.\n")
    show_operation((nx, ny), maze._grid[ny][nx], OPPOSITE[d])
    pause()
    maze._open_wall(x, y, d)


def main() -> None:
    """Pide golpes hasta que se pulsa Enter sin escribir nada."""
    maze = MazeGenerator(WIDTH, HEIGHT, (0, 0), (WIDTH - 1, HEIGHT - 1))
    maze._grid = [[ALL_WALLS] * WIDTH for _ in range(HEIGHT)]
    letters = {letter: d for d, letter in LETTER.items()}
    while True:
        marks = {(x, y): f"{c:2}" for y, row in enumerate(maze._grid)
                 for x, c in enumerate(row)}
        print("\nDentro de cada celda, su número:\n")
        print(draw(maze._grid, marks))
        answer = input("\nGolpe (x y N/E/S/W), por ejemplo 0 0 E: ").split()
        if not answer:
            break
        if (len(answer) != 3 or not answer[0].isdecimal()
                or not answer[1].isdecimal()
                or answer[2].upper() not in letters
                or not maze._in_bounds(int(answer[0]), int(answer[1]))):
            print("No lo entiendo. x va de 0 a 2, y va de 0 a 1.")
            continue
        hit(maze, int(answer[0]), int(answer[1]), letters[answer[2].upper()])


if __name__ == "__main__":
    run(main)
