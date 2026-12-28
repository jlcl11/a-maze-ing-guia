"""Piezas que comparten los programas a cámara lenta."""

import sys
import time
from collections.abc import Callable

from mazegen.constants import E, LETTER, N, S, W

Cell = tuple[int, int]
NAMES = {N: "norte", E: "este", S: "sur", W: "oeste"}


def read_args(doc: str | None, count: int) -> tuple[list[int], float | None]:
    """Lee los números y, si está, la opción --auto SEGUNDOS."""
    args = sys.argv[1:]
    auto = None
    try:
        if "--auto" in args:
            i = args.index("--auto")
            auto = float(args[i + 1])
            del args[i:i + 2]
        numbers = [int(arg) for arg in args]
    except (ValueError, IndexError):
        sys.exit(doc)
    if len(numbers) != count or min(numbers[:2]) < 1 or (auto or 0) < 0:
        sys.exit(doc)
    return numbers, auto


def pause(auto: float | None = None, text: str = "Enter para seguir") -> str:
    """Espera a Enter, o unos segundos si es automático."""
    if auto is not None:
        time.sleep(auto)
        return ""
    return input(f"\n[{text}] ").strip().lower()


def clear() -> None:
    """Limpia la pantalla."""
    if sys.stdout.isatty():
        print("\033[2J\033[H", end="")
    else:
        print("\n" + "=" * 60)


def bits(value: int) -> str:
    """El número en interruptores: oeste, sur, este, norte."""
    return " ".join(format(value & 15, "04b"))


def draw(grid: list[list[int]], marks: dict[Cell, str]) -> str:
    """Dibuja el laberinto con dos letras dentro de cada celda."""
    lines = []
    for y, row in enumerate(grid):
        lines.append("+" + "".join("--+" if c & N else "  +" for c in row))
        line = "".join(("|" if c & W else " ") + marks.get((x, y), "  ")
                       for x, c in enumerate(row))
        lines.append(line + ("|" if row[-1] & E else " "))
    lines.append("+" + "".join("--+" if c & S else "  +" for c in grid[-1]))
    return "\n".join(lines)


def names(directions: list[int]) -> str:
    """Direcciones en letras."""
    return ", ".join(LETTER[d] for d in directions) or "ninguna"


def run(main: Callable[[], None]) -> None:
    """Ejecuta el programa y sale sin errores con Ctrl+C o Ctrl+D."""
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nHasta luego.")
