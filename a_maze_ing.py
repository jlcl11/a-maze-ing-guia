"""Programa principal del proyecto."""

import sys

from app.config import ConfigError, read_config


def main() -> int:
    """Comprueba los argumentos y devuelve el código de salida."""
    if len(sys.argv) != 2:
        print("Usage: python3 a_maze_ing.py config.txt", file=sys.stderr)
        return 1
    config_path: str = sys.argv[1]
    try:
        data = read_config(config_path)
    except ConfigError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    except UnicodeDecodeError:
        print(f"Error: '{config_path}' is not a text file", file=sys.stderr)
        return 1
    except OSError as error:
        print(f"Error: cannot read '{config_path}': {error.strerror}",
              file=sys.stderr)
        return 1
    print(data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
