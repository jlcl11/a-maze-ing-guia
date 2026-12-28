"""Paquete para generar laberintos."""

from mazegen.errors import InvalidParameterError, MazeError
from mazegen.generator import MazeGenerator

__all__ = ["MazeGenerator", "MazeError", "InvalidParameterError"]
