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
