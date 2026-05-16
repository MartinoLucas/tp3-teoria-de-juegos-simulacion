from src.models import Probabilities, SimulationSettings
from src.simulator import run_simulation


def test_iteration_count_3000_rows():
    settings = SimulationSettings(iterations=1000, probabilities=Probabilities(0.2, 0.5, 0.3))
    result = run_simulation(settings)
    assert len(result.iterations_df) == 3000

