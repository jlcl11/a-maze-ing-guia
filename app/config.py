"""Lectura y validación del fichero de configuración."""


class ConfigError(Exception):
    """Error en el fichero de configuración."""


def read_config(path: str) -> dict[str, str]:
    """Lee el fichero y devuelve sus claves y valores como texto."""
    data: dict[str, str] = {}
    with open(path, encoding="utf-8") as file:
        for number, raw_line in enumerate(file, start=1):
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" not in line:
                raise ConfigError(f"Line {number}: expected KEY=VALUE")
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip()
            if key in data:
                raise ConfigError(f"Line {number}: duplicate key '{key}'")
            data[key] = value
    return data
