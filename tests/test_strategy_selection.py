from src.models import Probabilities
from src.simulator import select_strategy


def test_r_zero_selects_x():
    assert select_strategy(0.0, Probabilities(0.2, 0.5, 0.3)) == "X"


def test_r_inside_x_range_selects_x():
    assert select_strategy(0.19, Probabilities(0.2, 0.5, 0.3)) == "X"


def test_r_inside_y_range_selects_y():
    assert select_strategy(0.35, Probabilities(0.2, 0.5, 0.3)) == "Y"


def test_r_inside_z_range_selects_z():
    assert select_strategy(0.9, Probabilities(0.2, 0.5, 0.3)) == "Z"


def test_r_near_one_selects_z():
    assert select_strategy(0.999999999, Probabilities(0.2, 0.5, 0.3)) == "Z"

