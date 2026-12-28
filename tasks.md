# A-Maze-ing — Reparto de tareas

Para tachar una tarea, cambia `[ ]` por `[x]`.

`M03 ex4` = módulo 03 de Python, ejercicio 4: qué repasar antes de cada apartado.

---

## Convenciones (fijas, ambos las respetan)

### Representación del laberinto

- `grid: list[list[int]]`, acceso `grid[y][x]`; coordenadas `(x, y)` con origen arriba a la izquierda (igual que `ENTRY`/`EXIT`)
- Cada celda es un `int` 0–15, **bit a 1 = muro cerrado**: N=1, E=2, S=4, W=8 (coincide con el fichero de salida: `format(cell, "X")`)
- Constantes compartidas en `mazegen/constants.py`:

  ```python
  N, E, S, W = 1, 2, 4, 8
  DELTA = {N: (0, -1), E: (1, 0), S: (0, 1), W: (-1, 0)}
  OPPOSITE = {N: S, S: N, E: W, W: E}
  ```

- Celdas del 42 expuestas aparte como `set[tuple[int, int]]`

### API de `MazeGenerator`

```python
class MazeGenerator:
    def __init__(self, width: int, height: int,
                 entry: tuple[int, int], exit: tuple[int, int],
                 perfect: bool = True, seed: int | None = None) -> None: ...
    def generate(self) -> None: ...
    @property
    def grid(self) -> list[list[int]]: ...
    @property
    def pattern_cells(self) -> set[tuple[int, int]]: ...
    @property
    def pattern_placed(self) -> bool: ...
    @property
    def seed(self) -> int: ...          # la usada de verdad, aunque fuese None
    def solve(self) -> str: ...         # "NNEESW..."
```

### Excepciones

> Repasar: M02 ex3 (jerarquía `GardenError` → `PlantError`, mensajes por defecto)

- Paquete (`mazegen/errors.py`): `MazeError(Exception)` base + `InvalidParameterError(MazeError)` → las lanza `MazeGenerator`
- App: `ConfigError(Exception)` → la lanza el parser del config
- El 42 que no cabe **no es excepción**: `pattern_placed = False` y la app imprime el error (el paquete no escribe en stdout)

### Bonus

- Solo hacemos uno: modo `PERFECT=False` **sin ningún callejón sin salida** (`maze_analyzer.py --max-dead-ends 0`)
- No hay animación, así que la API no necesita `steps()` ni `on_step`

### Estructura del repo

> Repasar: M05 ex2–4 (`__init__.py` que expone solo lo público, imports absolutos/relativos, evitar imports circulares)

```
A-Maze-ing/
├── a_maze_ing.py          # Compi
├── config.txt             # Compi
├── Makefile               # Compi
├── pyproject.toml         # Compi
├── README.md              # los dos (cada uno su parte)
├── LICENSE.md             # Compi
├── mazegen/
│   ├── __init__.py        # Jose — exporta MazeGenerator y excepciones
│   ├── constants.py       # Jose
│   ├── errors.py          # Jose
│   ├── generator.py       # Jose
│   └── solver.py          # Jose
├── app/                   # Compi
│   ├── config.py
│   ├── output.py
│   └── display.py
└── tests/                 # cada uno los suyos
```

### Responsabilidades

- **Jose es dueño del código de `mazegen/`**: generación, 42, Pac-Man, bonus sin callejones, validación de parámetros y solución
- **Compi es dueña de todo lo demás**: config, errores de la app, fichero de salida, menú, Makefile, infraestructura y empaquetado de `mazegen` (`pyproject.toml`, `.whl`, `LICENSE.md`)
- El reparto está equilibrado por horas: Jose tiene menos tareas pero toda la algoritmia; Compi más tareas pero más predecibles
- `mazegen` no importa nada de `app/` ni imprime nada; la app solo usa la API pública de arriba
- Un cambio en la API de `MazeGenerator` se avisa antes y se actualiza aquí
- Dependencias: Compi necesita el stub (al principio) y que el código de `mazegen/` esté listo para construir el `.whl` final; Jose no depende de Compi

---

## 1. Jose — Motor (paquete `mazegen`)

### Arranque (lo primero, desbloquea a Compi)

> Repasar: M05 ex2 (`__init__.py` exportando solo `MazeGenerator` y las excepciones), M02 ex3

- [x] Crear `mazegen/` con `__init__.py`, `constants.py` y `errors.py` según las convenciones
- [x] Stub de `MazeGenerator` con la API definitiva (cuadrícula con todos los muros cerrados) y subirlo

### Modelo de datos

> Repasar: M01 ex4 (encapsulación con `_grid` y acceso controlado), M03 (tuplas para coordenadas, sets para las celdas del 42)

- [x] Estructura del laberinto con la cuadrícula de celdas
- [x] Abrir/cerrar un muro siempre en las dos celdas vecinas
- [x] Bordes exteriores siempre cerrados

### Generación perfecta (`PERFECT=True`)

> Repasar: M00 ex6 (iterativo vs recursivo: aquí iterativo con una lista como pila), M03 ex3 (`random`)

- [x] Algoritmo elegido, iterativo (sin recursión)
- [x] Semilla con `random.Random(seed)` para que sea reproducible
- [x] Conectividad total (salvo el 42) y un único camino entre entrada y salida

### Patrón 42

> Repasar: M03 (sets y tuplas)

- [x] Plantilla del "42" con celdas totalmente cerradas
- [x] Colocarlo sin tapar el centro
- [x] Si el laberinto es demasiado pequeño: omitirlo y poner `pattern_placed = False` (la app imprime el error)

### Modo Pac-Man (`PERFECT=False`)

> Repasar: M03 ex6 (comprehensions para localizar callejones sin salida)

- [ ] Quitar callejones sin salida a partir del laberinto perfecto
- [ ] Comprobar que ningún muro quitado crea una zona abierta de 3x3
- [ ] Esquinas y centro como pasillos abiertos
- [ ] Al menos dos rutas independientes (más de un bucle)
- [ ] Pasar `maze_analyzer.py` en modo jugable

### Camino más corto (`mazegen/solver.py`)

> Repasar: M03 (listas, dicts para guardar el padre de cada celda); la cola de BFS con `collections.deque` (stdlib, no visto en los módulos)

- [ ] BFS desde la entrada hasta la salida
- [ ] Traducir el camino a letras N/E/S/W
- [ ] Exponerlo como `MazeGenerator.solve()`
- [ ] Usarlo en los tests: camino único en modo perfecto, varias rutas en modo Pac-Man

### Validación dentro de `MazeGenerator`

> Repasar: M02 ex1 (`raise` con mensaje claro), M02 ex3

- [ ] Entrada y salida dentro de los límites y distintas
- [ ] Entrada y salida fuera del patrón 42
- [ ] Tamaños inválidos (cero, negativos...)
- [ ] Lanzar `InvalidParameterError` en todos estos casos

### Bonus (el único que hacemos)

- [ ] Modo `PERFECT=False` sin ningún callejón sin salida (seguir quitando hasta llegar a cero)
- [ ] Resolver los callejones junto al 42 y a los bordes sin crear zonas de 3x3
- [ ] Pasar `maze_analyzer.py --max-dead-ends 0` con varios tamaños y semillas

### README (tu parte)

> Repasar: M05 ex2–3 (cómo se instala e importa un paquete)

- [ ] Algoritmo elegido y por qué
- [ ] Qué parte es reutilizable y cómo
- [ ] Doc del módulo: instanciarlo, pasar parámetros (tamaño, semilla), acceder a la estructura y a la solución

### Calidad

> Los tests no se entregan ni puntúan (lo dice el enunciado): son para vosotros

- [ ] flake8 y mypy sin errores en tu código
- [ ] Type hints y docstrings PEP 257
- [ ] Tests de tu parte

---

## 2. Compi — Aplicación (`a_maze_ing.py`)

### Arranque

> Repasar: M01 ex0 (`if __name__ == "__main__":`), M03 ex0 (`sys.argv`)

- [x] Crear `a_maze_ing.py`, `app/` y `tests/` según las convenciones
- [ ] Trabajar contra el stub de `MazeGenerator` hasta que el motor esté listo

### Parseo del config

> Repasar: M04 ex0 (abrir y leer), M03 ex4 (parsear `clave:valor` a dict descartando duplicados: casi el mismo problema), M03 ex2 (parsear `x,y` a tupla), M09 ex0–1 (Pydantic)

- [x] Leer `KEY=VALUE` por línea, ignorando comentarios (`#`) y líneas vacías
- [ ] Claves obligatorias: `WIDTH`, `HEIGHT`, `ENTRY`, `EXIT`, `OUTPUT_FILE`, `PERFECT`
- [ ] Claves opcionales (`SEED`...)
- [ ] Errores de sintaxis: clave que falta, valor no numérico, formato `x,y` incorrecto, `PERFECT` no booleano, claves duplicadas o desconocidas
- [ ] Validar valores con un modelo Pydantic (`Field` para rangos, `model_validator` para `ENTRY` ≠ `EXIT`)
- [ ] Convertir `ValidationError` de Pydantic en `ConfigError` con un mensaje claro

### Gestión de errores

> Repasar: M02 entero, M04 ex2 (errores a `stderr`), M04 ex3 (`with`)

- [ ] `ConfigError` para los errores del config
- [ ] Imprimir el error del 42 cuando `pattern_placed` sea `False`
- [ ] `main` que captura todo (`ConfigError`, `MazeError`, `OSError`) y muestra mensajes claros (nunca crashea)
- [x] Argumentos incorrectos (sin config o con más de uno)
- [ ] Fichero de config inexistente o sin permisos
- [ ] Fichero de salida que no se puede escribir
- [ ] Context managers para todos los ficheros

### Fichero de salida

> Repasar: M04 ex1 y ex3 (escribir ficheros con `with`)

- [ ] Obtener el camino con `MazeGenerator.solve()`
- [ ] Un dígito hexadecimal por celda, una fila por línea
- [ ] Línea vacía + entrada + salida + camino
- [ ] Todas las líneas acaban en `\n`

### Visualización en la terminal (ASCII)

> Repasar: no visto en los módulos: Códigos de color ANSI

- [ ] Dibujar los muros
- [ ] Marcar entrada y salida
- [ ] Dibujar el camino más corto
- [ ] Color propio para el 42 (opcional)

### Menú interactivo

> Repasar: M03 ex2 (bucle de `input()` que reintenta hasta recibir algo válido)

- [ ] Regenerar un laberinto nuevo y mostrarlo
- [ ] Mostrar / ocultar el camino más corto
- [ ] Cambiar el color de los muros
- [ ] Salir limpiamente

### Paquete reutilizable (`mazegen`)

> Repasar: M05 ex0 (venv, `pyproject.toml`, Poetry)

- [ ] `pyproject.toml`
- [ ] Construir `mazegen-*.whl` (o `.tar.gz`) con `poetry build` (o `python -m build`) y dejarlo en la raíz del repo
- [ ] Comprobar que se reconstruye desde cero en un virtualenv limpio
- [ ] `LICENSE.md` con una licencia que permita reutilizarlo (p. ej. MIT)

### Infraestructura

> Repasar: M05 ex0 (venv, `requirements.txt` / `pyproject.toml`), M05 ex1 (`.gitignore`)

- [ ] Makefile: `install`, `run`, `debug`, `clean`, `lint` (+ `lint-strict` opcional)
- [x] `.gitignore` (excluir el PDF del enunciado, `__pycache__`, `.venv`, `.mypy_cache`, ficheros de prueba sueltos)
- [x] `config.txt` por defecto

### README (tu parte)

- [ ] Primera línea en cursiva: `This project has been created as part of the 42 curriculum by login1, login2`
- [ ] Description
- [ ] Instructions
- [ ] Formato completo del config
- [ ] Resources (referencias)

### Calidad

> Los tests no se entregan ni puntúan (lo dice el enunciado): son para vosotros

- [ ] flake8 y mypy sin errores en tu código
- [ ] Type hints y docstrings PEP 257
- [ ] Tests de tu parte

---

## 3. Al final — Juntos

- [ ] Probar ambos modos con `maze_analyzer.py` (y el bonus con `--max-dead-ends 0`)
- [ ] Probar configs rotos para confirmar que nada crashea
- [ ] `make lint` limpio en todo el repo
- [ ] README: roles, planificación y cómo evolucionó, qué funcionó y qué mejorar, herramientas usadas
- [ ] README: cómo se ha usado la IA y en qué partes
- [ ] Cada uno lee y entiende el código del otro (posible modificación en la evaluación)
- [ ] Revisar nombres de ficheros antes de entregar