from __future__ import annotations

from dataclasses import asdict
from math import isclose

from src.models import Probabilities, Weights


def validate_probability_value(value: float, name: str) -> None:
    if value < 0 or value > 1:
        raise ValueError(f"La probabilidad {name} debe estar entre 0 y 1.")


def validate_probabilities(probabilities: Probabilities, tolerance: float = 1e-9) -> None:
    values = probabilities.as_dict()
    for name, value in values.items():
        validate_probability_value(value, name)
    if not isclose(sum(values.values()), 1.0, abs_tol=tolerance):
        raise ValueError("La suma de probabilidades debe ser 1.")


def validate_weights(weights: Weights) -> None:
    values = asdict(weights)
    for name, value in values.items():
        if value < 0:
            raise ValueError(f"El peso {name} no puede ser negativo.")


def validate_iterations(iterations: int) -> None:
    if iterations < 1:
        raise ValueError("La cantidad de iteraciones debe ser mayor a cero.")

