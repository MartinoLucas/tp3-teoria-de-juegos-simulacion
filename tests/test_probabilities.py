from src.models import Probabilities
from src.utils.validation import validate_probabilities


def test_probabilities_sum_to_one():
    validate_probabilities(Probabilities(0.2, 0.5, 0.3))


def test_probabilities_reject_negative():
    try:
        validate_probabilities(Probabilities(-0.1, 0.6, 0.5))
    except ValueError as exc:
        assert "entre 0 y 1" in str(exc)
    else:
        raise AssertionError("Se esperaba ValueError.")


def test_probabilities_reject_greater_than_one():
    try:
        validate_probabilities(Probabilities(1.1, 0.0, -0.1))
    except ValueError as exc:
        assert "entre 0 y 1" in str(exc)
    else:
        raise AssertionError("Se esperaba ValueError.")

