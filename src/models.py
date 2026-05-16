from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


StrategyName = str
ConfigurationName = str


@dataclass(frozen=True)
class StrategyValues:
    a: int
    b: int
    costo: int
    ux: int


@dataclass
class ConfigurationModel:
    name: ConfigurationName
    strategies: dict[StrategyName, StrategyValues]


@dataclass
class Weights:
    peso_a: float = 10.0
    peso_b: float = 3.0
    peso_costo: float = 2.0
    peso_ux: float = 1.0


@dataclass
class Probabilities:
    x: float = 0.2
    y: float = 0.5
    z: float = 0.3

    def as_dict(self) -> dict[str, float]:
        return {"X": self.x, "Y": self.y, "Z": self.z}


@dataclass
class GeneratorParameters:
    seed_a: int = 104729
    seed_b: int = 1299709
    seed_c: int = 15485863
    k1: int = 0x9E3779B97F4A7C15
    k2: int = 0xBF58476D1CE4E5B9
    k3: int = 0x94D049BB133111EB

    def as_dict(self) -> dict[str, int]:
        return {
            "seed_a": self.seed_a,
            "seed_b": self.seed_b,
            "seed_c": self.seed_c,
            "k1": self.k1,
            "k2": self.k2,
            "k3": self.k3,
        }


@dataclass
class SimulationSettings:
    iterations: int = 1000
    probabilities: Probabilities = field(default_factory=Probabilities)
    weights: Weights = field(default_factory=Weights)
    generator: GeneratorParameters = field(default_factory=GeneratorParameters)


@dataclass
class IterationResult:
    configuration: str
    iteration: int
    random_value: float
    strategy: str
    a: int
    b: int
    costo: int
    ux: int
    utility: float
    cumulative_utility: float
    cumulative_average: float

    def as_dict(self) -> dict[str, Any]:
        return {
            "configuracion": self.configuration,
            "iteracion": self.iteration,
            "numero_aleatorio": self.random_value,
            "estrategia": self.strategy,
            "A": self.a,
            "B": self.b,
            "Costo": self.costo,
            "Ux": self.ux,
            "U": self.utility,
            "utilidad_acumulada": self.cumulative_utility,
            "promedio_acumulado": self.cumulative_average,
        }


DEFAULT_CONFIGURATIONS: dict[str, ConfigurationModel] = {
    "A": ConfigurationModel(
        name="A",
        strategies={
            "X": StrategyValues(a=0, b=0, costo=1, ux=1),
            "Y": StrategyValues(a=3, b=0, costo=1, ux=1),
            "Z": StrategyValues(a=9, b=0, costo=1, ux=1),
        },
    ),
    "B": ConfigurationModel(
        name="B",
        strategies={
            "X": StrategyValues(a=0, b=1, costo=3, ux=2),
            "Y": StrategyValues(a=1, b=2, costo=3, ux=3),
            "Z": StrategyValues(a=6, b=6, costo=3, ux=4),
        },
    ),
    "C": ConfigurationModel(
        name="C",
        strategies={
            "X": StrategyValues(a=0, b=1, costo=6, ux=5),
            "Y": StrategyValues(a=0, b=2, costo=6, ux=5),
            "Z": StrategyValues(a=2, b=6, costo=6, ux=7),
        },
    ),
}

