from src.models import GeneratorParameters, Probabilities, SimulationSettings
from src.simulator import run_simulation


def test_simulation_reproducible():
    settings = SimulationSettings(
        iterations=20,
        probabilities=Probabilities(0.2, 0.5, 0.3),
        generator=GeneratorParameters(
            seed_a=104729,
            seed_b=1299709,
            seed_c=15485863,
            k1=0x9E3779B97F4A7C15,
            k2=0xBF58476D1CE4E5B9,
            k3=0x94D049BB133111EB,
        ),
    )
    result_a = run_simulation(settings)
    result_b = run_simulation(settings)
    assert result_a.iterations_df.equals(result_b.iterations_df)
    assert result_a.summary_df.equals(result_b.summary_df)

