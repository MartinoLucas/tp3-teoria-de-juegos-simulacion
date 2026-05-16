from __future__ import annotations

import argparse
import hashlib
import json
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.analysis import build_base_matrix, interpret_results, summarize_iterations
from src.charts import (
    chart_boxplot,
    chart_comparison,
    chart_cumulative_average,
    chart_cumulative_utility,
    chart_heatmap,
    chart_histogram,
    chart_mean_utility,
    chart_strategy_frequency,
    save_chart_html,
)
from src.models import (
    DEFAULT_CONFIGURATIONS,
    ConfigurationModel,
    GeneratorParameters,
    IterationResult,
    Probabilities,
    SimulationSettings,
    StrategyValues,
    Weights,
)
from src.random_generators import Tridente64Adapter
from src.utils.validation import validate_iterations, validate_probabilities, validate_weights


OUTPUT_DIR = Path("outputs")
DATA_DIR = OUTPUT_DIR / "data"
CHARTS_DIR = OUTPUT_DIR / "charts"
SLIDES_DIR = OUTPUT_DIR / "slides"


@dataclass
class SimulationResult:
    iterations_df: pd.DataFrame
    summary_df: pd.DataFrame
    base_matrix_df: pd.DataFrame
    interpretation: str
    configurations: dict[str, ConfigurationModel]
    chart_paths: dict[str, Path]
    presentation_path: Path


def _config_salt(configuration_name: str) -> int:
    digest = hashlib.sha256(configuration_name.encode("utf-8")).digest()
    return int.from_bytes(digest[:8], "big")


def derive_generator_params(params: GeneratorParameters, configuration_name: str) -> dict[str, int]:
    salt = _config_salt(configuration_name)
    return {
        "seed_a": (params.seed_a ^ salt) & ((1 << 64) - 1),
        "seed_b": (params.seed_b + salt) & ((1 << 64) - 1),
        "seed_c": (params.seed_c ^ (salt << 1)) & ((1 << 64) - 1),
        "k1": params.k1,
        "k2": params.k2,
        "k3": params.k3,
    }


def select_strategy(random_value: float, probabilities: Probabilities) -> str:
    validate_probabilities(probabilities)
    if random_value < probabilities.x:
        return "X"
    if random_value < probabilities.x + probabilities.y:
        return "Y"
    return "Z"


def compute_utility(values: StrategyValues, weights: Weights) -> float:
    return -(
        weights.peso_a * values.a
        + weights.peso_b * values.b
        + weights.peso_costo * values.costo
        + weights.peso_ux * values.ux
    )


def _build_base_matrix(configurations: dict[str, ConfigurationModel], weights: Weights) -> pd.DataFrame:
    rows: list[dict[str, object]] = []
    for configuration in configurations.values():
        for strategy, values in configuration.strategies.items():
            rows.append(
                {
                    "configuracion": configuration.name,
                    "estrategia": strategy,
                    "A": values.a,
                    "B": values.b,
                    "Costo": values.costo,
                    "Ux": values.ux,
                    "U_base": compute_utility(values, weights),
                }
            )
    return pd.DataFrame(rows)


def run_single_configuration(
    configuration: ConfigurationModel,
    settings: SimulationSettings,
) -> pd.DataFrame:
    generator_params = derive_generator_params(settings.generator, configuration.name)
    rng = Tridente64Adapter.from_params(generator_params)
    cumulative_utility = 0.0
    rows: list[IterationResult] = []
    for iteration in range(1, settings.iterations + 1):
        random_value = rng.next_float()
        strategy = select_strategy(random_value, settings.probabilities)
        values = configuration.strategies[strategy]
        utility = compute_utility(values, settings.weights)
        cumulative_utility += utility
        rows.append(
            IterationResult(
                configuration=configuration.name,
                iteration=iteration,
                random_value=random_value,
                strategy=strategy,
                a=values.a,
                b=values.b,
                costo=values.costo,
                ux=values.ux,
                utility=utility,
                cumulative_utility=cumulative_utility,
                cumulative_average=cumulative_utility / iteration,
            )
        )
    return pd.DataFrame([row.as_dict() for row in rows])


def run_simulation(
    settings: SimulationSettings,
    configurations: dict[str, ConfigurationModel] | None = None,
) -> SimulationResult:
    validate_iterations(settings.iterations)
    validate_probabilities(settings.probabilities)
    validate_weights(settings.weights)

    configs = configurations or DEFAULT_CONFIGURATIONS
    iterations_frames = [run_single_configuration(config, settings) for config in configs.values()]
    iterations_df = pd.concat(iterations_frames, ignore_index=True)
    summary_df = summarize_iterations(iterations_df)
    base_matrix_df = _build_base_matrix(configs, settings.weights)
    interpretation = interpret_results(summary_df, iterations_df)
    return SimulationResult(
        iterations_df=iterations_df,
        summary_df=summary_df,
        base_matrix_df=base_matrix_df,
        interpretation=interpretation,
        configurations=configs,
        chart_paths={},
        presentation_path=SLIDES_DIR / "index.html",
    )


def export_results(
    result: SimulationResult,
    settings: SimulationSettings,
    output_dir: Path = OUTPUT_DIR,
) -> SimulationResult:
    data_dir = output_dir / "data"
    charts_dir = output_dir / "charts"
    slides_dir = output_dir / "slides"
    data_dir.mkdir(parents=True, exist_ok=True)
    charts_dir.mkdir(parents=True, exist_ok=True)
    slides_dir.mkdir(parents=True, exist_ok=True)

    iterations_path = data_dir / "simulation_iterations.csv"
    summary_path = data_dir / "simulation_summary.csv"
    params_path = data_dir / "model_parameters.json"

    result.iterations_df.to_csv(iterations_path, index=False)
    result.summary_df.to_csv(summary_path, index=False)
    with params_path.open("w", encoding="utf-8") as handle:
        json.dump(
            {
                "iterations": settings.iterations,
                "probabilities": settings.probabilities.as_dict(),
                "weights": asdict(settings.weights),
                "generator": settings.generator.as_dict(),
                "configurations": {
                    name: {
                        strategy: asdict(values)
                        for strategy, values in config.strategies.items()
                    }
                    for name, config in result.configurations.items()
                },
            },
            handle,
            indent=2,
            ensure_ascii=False,
        )

    chart_paths = {
        "mean": save_chart_html(chart_mean_utility(result.summary_df), charts_dir / "mean_utility.html"),
        "box": save_chart_html(chart_boxplot(result.iterations_df), charts_dir / "boxplot.html"),
        "histogram": save_chart_html(chart_histogram(result.iterations_df), charts_dir / "histogram.html"),
        "cumulative_average": save_chart_html(
            chart_cumulative_average(result.iterations_df), charts_dir / "cumulative_average.html"
        ),
        "strategy_frequency": save_chart_html(
            chart_strategy_frequency(result.iterations_df), charts_dir / "strategy_frequency.html"
        ),
        "cumulative_utility": save_chart_html(
            chart_cumulative_utility(result.iterations_df), charts_dir / "cumulative_utility.html"
        ),
        "heatmap": save_chart_html(chart_heatmap(result.base_matrix_df), charts_dir / "heatmap.html"),
        "comparison": save_chart_html(chart_comparison(result.summary_df), charts_dir / "comparison.html"),
    }

    from src.slides_generator import generate_slides_html

    presentation_path = generate_slides_html(result, settings, slides_dir / "index.html", chart_paths)
    result.chart_paths = chart_paths
    result.presentation_path = presentation_path
    return result


def build_settings_from_cli(args: argparse.Namespace) -> SimulationSettings:
    return SimulationSettings(
        iterations=args.iterations,
        probabilities=Probabilities(x=args.px, y=args.py, z=args.pz),
        weights=Weights(
            peso_a=args.peso_a,
            peso_b=args.peso_b,
            peso_costo=args.peso_costo,
            peso_ux=args.peso_ux,
        ),
        generator=GeneratorParameters(
            seed_a=args.seed_a,
            seed_b=args.seed_b,
            seed_c=args.seed_c,
            k1=args.k1,
            k2=args.k2,
            k3=args.k3,
        ),
    )


def parse_args(argv: Iterable[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Simulacion de politicas de autenticacion")
    parser.add_argument("--iterations", type=int, default=1000)
    parser.add_argument("--px", type=float, default=0.2)
    parser.add_argument("--py", type=float, default=0.5)
    parser.add_argument("--pz", type=float, default=0.3)
    parser.add_argument("--peso-a", dest="peso_a", type=float, default=10.0)
    parser.add_argument("--peso-b", dest="peso_b", type=float, default=3.0)
    parser.add_argument("--peso-costo", dest="peso_costo", type=float, default=2.0)
    parser.add_argument("--peso-ux", dest="peso_ux", type=float, default=1.0)
    parser.add_argument("--seed-a", dest="seed_a", type=int, default=104729)
    parser.add_argument("--seed-b", dest="seed_b", type=int, default=1299709)
    parser.add_argument("--seed-c", dest="seed_c", type=int, default=15485863)
    parser.add_argument("--k1", type=int, default=0x9E3779B97F4A7C15)
    parser.add_argument("--k2", type=int, default=0xBF58476D1CE4E5B9)
    parser.add_argument("--k3", type=int, default=0x94D049BB133111EB)
    return parser.parse_args(argv)


def main(argv: Iterable[str] | None = None) -> int:
    args = parse_args(argv)
    settings = build_settings_from_cli(args)
    result = export_results(run_simulation(settings), settings)
    print(result.summary_df.to_string(index=False))
    print(f"\nPresentacion generada en: {result.presentation_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
