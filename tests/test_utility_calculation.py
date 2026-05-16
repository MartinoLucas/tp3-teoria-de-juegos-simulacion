from src.models import StrategyValues, Weights
from src.simulator import compute_utility


def test_utility_formula_known_case():
    values = StrategyValues(a=3, b=2, costo=5, ux=7)
    weights = Weights(peso_a=10, peso_b=3, peso_costo=2, peso_ux=1)
    assert compute_utility(values, weights) == -(30 + 6 + 10 + 7)

