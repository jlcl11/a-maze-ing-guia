"""Errores de mazegen."""


class MazeError(Exception):
    """Error base, los demás heredan de este."""


class InvalidParameterError(MazeError):
    """Parámetros que no valen (tamaño, entrada, salida...)."""
