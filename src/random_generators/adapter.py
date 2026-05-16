from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from src.random_generators.tridente64 import MASK, Tridente64


@dataclass
class Tridente64Adapter:
    """Adaptador uniforme sobre TRIDENTE-64.

    Si el generador subyacente ya provee `next_float()`, se usa directamente.
    Si solo expone enteros, se normalizan al intervalo [0, 1).
    """

    generator: Any
    integer_upper_bound: int = MASK

    @classmethod
    def from_params(cls, params: dict[str, int]) -> "Tridente64Adapter":
        generator = Tridente64(
            seed_a=params["seed_a"],
            seed_b=params["seed_b"],
            seed_c=params["seed_c"],
            k1=params["k1"],
            k2=params["k2"],
            k3=params["k3"],
        )
        return cls(generator=generator)

    def next_float(self) -> float:
        if hasattr(self.generator, "next_float"):
            value = float(self.generator.next_float())
            if value < 0:
                return 0.0
            if value >= 1:
                return 1.0 - 1e-15
            return value

        if not hasattr(self.generator, "next_int"):
            raise AttributeError("El generador no expone next_float() ni next_int().")

        value = int(self.generator.next_int())
        if value < 0:
            value = 0
        if value > self.integer_upper_bound:
            value = value % (self.integer_upper_bound + 1)
        return value / (self.integer_upper_bound + 1)

