# Contexto para continuar en otro equipo

Resumen para mí y para Claude Code. Estado a 28 de diciembre de 2026.

## Dónde vamos

| Fase | Qué | Estado |
|---|---|---|
| 1 a 3 | Entorno, esqueleto, herramientas para ver laberintos | Hecho |
| 4 | Martillo: `_open_wall`, `_close_wall`, `_is_open`, `_neighbour`, `_in_bounds` | Hecho |
| 5 | Laberinto perfecto: `_carve_perfect`, DFS con pila | Hecho |
| 6 | El 42: `_compute_pattern` | Hecho |
| **7** | **Camino más corto: `mazegen/solver.py` con BFS y `solve()`** | **Siguiente, sin empezar** |
| 8 | Validar tamaño, entrada, salida y semilla | Pendiente |
| 9 y 10 | Modo Pac-Man y bonus sin callejones | Pendiente |
| 11 a 14 | Tests, calidad, README y defensa | Pendiente |

- Rama `dev-jose`. Último commit: `6528fc9`, "add 42 pattern with tests", subido.
- 8 tests pasan; flake8 y mypy sin errores.
- El plan de cada fase está en `guia_jose.md`.

## Cosas que no hay que olvidar

- `solve()` devuelve `""` hasta la Fase 7. `perfect=False` todavía no hace nada.
- Si la entrada o la salida caen encima del 42, el laberinto sale mal. Se arregla en la Fase 8.
- `generate()` dos veces en el mismo objeto da el mismo laberinto. Para "regenerar" en el menú hay que crear otro `MazeGenerator` con otra semilla.
- La app debe avisar cuando `pattern_placed` es `False`. Es la parte de Compi, la otra persona del equipo.

## Cómo quiero trabajar con Claude

- Explicaciones en español, desde cero, con comparaciones, dibujos ASCII y ejemplos con números.
- Comparaciones que ya usamos: martillo (4), explorador y montón de tarjetas (5), cartel de "no pasar" (6), agua que avanza (7).
- No empezar una fase hasta que yo la pida.
- En cada fase nueva: código, tests, tareas tachadas en `tasks.md`, explicación en `docu/` y un programa a cámara lenta que use el código real y reutilice `docu/comun.py`.
- Comentarios y docstrings en español, cortos y naturales.
- Los commits los hago yo; Claude me da el comando. Mensajes en inglés, cortos y en minúscula.
- `docu/` no se sube al repo de 42. Se guarda en `github.com/jlcl11/a-maze-ing-guia`, sin nombres ni logins, ni el PDF del enunciado.

## Montarlo en el equipo nuevo

Hace falta Python 3.10 o más, y que las claves SSH del equipo nuevo estén añadidas en la intra de 42 y en GitHub.

```bash
cd ~/Documents/Cursus
git clone URL_DEL_REPO_DE_42 A-Maze-Ing        # la URL está en la intra
git clone https://github.com/jlcl11/a-maze-ing-guia.git

cd A-Maze-Ing
git switch dev-jose
mkdir -p docu
cp ../a-maze-ing-guia/docu/*.py docu/
cp ../a-maze-ing-guia/*.md docu/
rm docu/README.md docu/tasks.md docu/codigo_completo.md
printf 'docu/\n.pytest_cache/\n' >> .git/info/exclude

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt pytest
pytest -q                                      # 8 passed
```

El PDF del enunciado se descarga otra vez de la intra.

Después, abre Claude Code en `A-Maze-Ing` y escribe:

> Lee docu/CONTEXTO.md y guarda en tu memoria cómo quiero trabajar. Luego dime por dónde vamos.
