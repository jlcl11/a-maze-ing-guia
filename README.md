# A-Maze-ing: código y material de estudio

Código y apuntes de un generador de laberintos en Python, hecho como proyecto de 42. Este repositorio está pensado para usarlo como fuente en NotebookLM.

## Lo que más me cuesta: las fases 4, 5 y 6

**Es en lo que hay que centrarse.** El documento principal es [manual_completo.md](manual_completo.md); [readme_fase4_5_6.md](readme_fase4_5_6.md) es una versión más corta.

| Fase | Qué hace | Comparación | Método |
|---|---|---|---|
| 4 | Tira una pared y corrige los números de las dos celdas | El martillo | `_open_wall` |
| 5 | Decide qué pared tirar, con DFS y una pila | El explorador | `_carve_perfect` |
| 6 | Reserva las celdas del dibujo del 42 para que no se toquen | El cartel de "no pasar" | `_compute_pattern` |

Lo que necesito entender bien:

1. Por qué una celda es un número del 0 al 15 (N=1, E=2, S=4, W=8).
2. Por qué al tirar una pared cambian dos celdas.
3. Qué hace `&= ~d`.
4. Cómo funciona la pila y qué significa volver atrás.
5. En qué se diferencian `visited` y `stack`.
6. Por qué el laberinto sale sin bucles.
7. Cómo se calcula el centro y dónde se coloca el 42.
8. Por qué el explorador rodea el 42.
9. Cómo se conectan las tres fases.

## Cómo quiero que se me explique

- En español y desde cero, como si no supiera nada del tema.
- Con dibujos, comparaciones sencillas y ejemplos con números.
- Paso a paso, con un laberinto pequeño de 3x2.
- Usando siempre las mismas comparaciones: martillo, explorador, montón de tarjetas y cartel de "no pasar".
- Con preguntas al final para comprobar si lo he entendido. Tengo que saber defenderlo en una evaluación.

## Los documentos

| Documento | Qué contiene | Importancia |
|---|---|---|
| [manual_completo.md](manual_completo.md) | Todo desde cero: operaciones, algoritmos, defensa y ejercicios | **La principal** |
| [readme_fase4_5_6.md](readme_fase4_5_6.md) | Las fases 4, 5 y 6 juntas y despacio | Alta |
| [CONTEXTO.md](CONTEXTO.md) | Por dónde va el proyecto y cómo montarlo en otro equipo | Contexto |
| [guia_fase4.md](guia_fase4.md) | Más detalle de la fase 4: los bits | Alta |
| [guia_fase5.md](guia_fase5.md) | Más detalle de la fase 5: la pila y la semilla | Alta |
| [codigo_completo.md](codigo_completo.md) | Todo el código en un solo documento | Alta |
| [guia_fase2.md](guia_fase2.md) | Cómo se guarda un laberinto con números | Base |
| [guia_fase3.md](guia_fase3.md) | Cómo se dibuja en la terminal | Base |
| [guia_jose.md](guia_jose.md) | Plan de todas las fases | Contexto |
| [tasks.md](tasks.md) | Reparto de tareas | Contexto |

Las fases 4, 5 y 6 ya están hechas. De la 7 en adelante, `guia_jose.md` describe lo que falta por hacer. Si dos documentos no coinciden, vale `manual_completo.md`.

## El código

| Archivo | Qué hace |
|---|---|
| [mazegen/generator.py](mazegen/generator.py) | El generador. **Aquí están las fases 4, 5 y 6** |
| [mazegen/constants.py](mazegen/constants.py) | Los valores de las paredes y las direcciones |
| [mazegen/errors.py](mazegen/errors.py) | Los errores del paquete |
| [tests/](tests/) | Los tests y las herramientas para ver laberintos |
| [docu/](docu/) | Los programas a cámara lenta |
| [a_maze_ing.py](a_maze_ing.py) y [app/](app/) | El programa principal, hecho por Compi. Sin terminar |
| [maze_analyzer.py](maze_analyzer.py) | El analizador que da 42 para comprobar laberintos |

Para probarlo:

```bash
python3 -m docu.ver_martillo
python3 -m docu.ver_explorador 3 2 4
python3 -m docu.ver_codigo 3 2 4
python3 -m docu.ver_42 9 7
python3 -m docu.camara_lenta 3 2 4
python3 -m tests.preview 20 15 42 True
```

"Compi" es la otra persona del equipo.

## Peticiones para NotebookLM

**Presentación**

> Crea una presentación en español para alguien que empieza de cero, solo sobre las fases 4, 5 y 6. Una idea por diapositiva, con un dibujo en cada una. Usa el laberinto de 3x2 y enseña en cada paso cómo cambian las paredes, los números y la pila.

**Infografía**

> Haz una infografía en español que conecte las tres fases: el martillo (4), el explorador (5) y el cartel de "no pasar" (6). Que se vea quién llama a quién.

**Vídeo o audio**

> Explica las fases 4, 5 y 6 despacio y sin dar nada por sabido. Dedica más tiempo a la pila, a volver atrás y a por qué cambian dos celdas a la vez.

**Preguntas**

> Hazme preguntas de evaluación sobre las fases 4, 5 y 6, de una en una. Si fallo, explícamelo con un ejemplo nuevo.
