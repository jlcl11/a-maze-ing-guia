"""Tests del paquete mazegen."""

from mazegen import MazeGenerator
from mazegen.constants import ALL_WALLS, DIRECTIONS, E, N, S, W


def make(width: int = 10, height: int = 8, perfect: bool = True,
         seed: int = 1) -> MazeGenerator:
    """Crea un laberinto con entrada y salida en esquinas opuestas."""
    gen = MazeGenerator(width, height, (0, 0), (width - 1, height - 1),
                        perfect, seed)
    gen.generate()
    return gen


def make_closed(width: int = 10, height: int = 8) -> MazeGenerator:
    """Igual que make, pero con todas las paredes puestas."""
    gen = make(width, height)
    gen._grid = [[ALL_WALLS] * width for _ in range(height)]
    return gen


def assert_coherent(grid: list[list[int]]) -> None:
    """Las vecinas dicen lo mismo de la pared que comparten."""
    for y, row in enumerate(grid):
        for x, cell in enumerate(row):
            if x + 1 < len(row):
                assert bool(cell & E) == bool(row[x + 1] & W), (x, y)
            if y + 1 < len(grid):
                assert bool(cell & S) == bool(grid[y + 1][x] & N), (x, y)


def assert_borders_closed(grid: list[list[int]]) -> None:
    """El borde de fuera está cerrado."""
    for x in range(len(grid[0])):
        assert grid[0][x] & N and grid[-1][x] & S
    for y in range(len(grid)):
        assert grid[y][0] & W and grid[y][-1] & E


def test_open_wall_changes_both_cells() -> None:
    """Al abrir cambian la celda y su vecina."""
    gen = make_closed()
    gen._open_wall(2, 3, E)
    assert gen._grid[3][2] == 13
    assert gen._grid[3][3] == 7
    assert gen._is_open(2, 3, E)
    assert gen._is_open(3, 3, W)
    assert_coherent(gen.grid)


def test_open_wall_keeps_borders() -> None:
    """Abrir hacia fuera no hace nada."""
    gen = make_closed()
    gen._open_wall(0, 0, N)
    gen._open_wall(0, 0, W)
    gen._open_wall(9, 7, S)
    gen._open_wall(9, 7, E)
    assert gen.grid == make_closed().grid
    assert_borders_closed(gen.grid)


def test_close_wall_undoes_open_wall() -> None:
    """Abrir y cerrar deja todo como estaba."""
    gen = make_closed()
    gen._open_wall(4, 4, S)
    gen._close_wall(4, 4, S)
    assert gen.grid == make_closed().grid


def count_reachable(gen: MazeGenerator) -> int:
    """Cuántas celdas se alcanzan desde la entrada."""
    seen = {(0, 0)}
    pending = [(0, 0)]
    while pending:
        x, y = pending.pop()
        for d in DIRECTIONS:
            cell = gen._neighbour(x, y, d)
            if gen._is_open(x, y, d) and cell not in seen:
                seen.add(cell)
                pending.append(cell)
    return len(seen)


def count_passages(grid: list[list[int]]) -> int:
    """Cuántas paredes se han quitado (mira solo este y sur)."""
    return sum((cell & E == 0) + (cell & S == 0)
               for row in grid for cell in row)


def test_perfect_maze() -> None:
    """Se llega a todo menos al 42 y no hay bucles."""
    for width, height in [(2, 2), (1, 9), (9, 7), (10, 8), (25, 20)]:
        for seed in range(20):
            gen = make(width, height, seed=seed)
            cells = width * height - len(gen.pattern_cells)
            assert count_reachable(gen) == cells
            assert count_passages(gen.grid) == cells - 1
            assert_coherent(gen.grid)
            assert_borders_closed(gen.grid)


def test_same_seed_same_maze() -> None:
    """La seed decide el laberinto."""
    assert make(seed=5).grid == make(seed=5).grid
    assert make(seed=5).grid != make(seed=6).grid


def test_big_maze_does_not_crash() -> None:
    """Con recursión este tamaño fallaría."""
    assert count_reachable(make(150, 150)) == 150 * 150 - 20


def test_pattern_is_closed_and_centre_free() -> None:
    """El 42 son 20 celdas cerradas y no tapa el centro."""
    for width, height in [(9, 7), (10, 8), (20, 15), (25, 20)]:
        gen = make(width, height)
        assert gen.pattern_placed
        assert len(gen.pattern_cells) == 20
        for x, y in gen.pattern_cells:
            assert gen.grid[y][x] == ALL_WALLS
        assert (width // 2, height // 2) not in gen.pattern_cells


def test_pattern_skipped_when_too_small() -> None:
    """Si no cabe no se pone, pero el laberinto sale igual."""
    for width, height in [(8, 7), (9, 6)]:
        gen = make(width, height)
        assert not gen.pattern_placed
        assert gen.pattern_cells == set()
        assert count_reachable(gen) == width * height
