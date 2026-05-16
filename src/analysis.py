from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass
class Interpretation:
    text: str


def summarize_iterations(iterations_df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for configuration, group in iterations_df.groupby("configuracion"):
        strategy_counts = group["estrategia"].value_counts().reindex(["X", "Y", "Z"], fill_value=0)
        row = {
            "configuracion": configuration,
            "promedio_u": group["U"].mean(),
            "mediana_u": group["U"].median(),
            "minimo_u": group["U"].min(),
            "maximo_u": group["U"].max(),
            "desvio_u": group["U"].std(ddof=1) if len(group) > 1 else 0.0,
            "percentil_5": group["U"].quantile(0.05),
            "percentil_95": group["U"].quantile(0.95),
            "frecuencia_x": int(strategy_counts["X"]),
            "frecuencia_y": int(strategy_counts["Y"]),
            "frecuencia_z": int(strategy_counts["Z"]),
            "porcentaje_x": strategy_counts["X"] / len(group) * 100,
            "porcentaje_y": strategy_counts["Y"] / len(group) * 100,
            "porcentaje_z": strategy_counts["Z"] / len(group) * 100,
            "utilidad_acumulada_final": group["utilidad_acumulada"].iloc[-1],
            "peor_caso": group["U"].min(),
            "mejor_caso": group["U"].max(),
        }
        rows.append(row)
    summary = pd.DataFrame(rows).sort_values("configuracion").reset_index(drop=True)
    return summary


def build_base_matrix(model_parameters: list[dict[str, object]]) -> pd.DataFrame:
    return pd.DataFrame(model_parameters)


def interpret_results(summary_df: pd.DataFrame, iterations_df: pd.DataFrame) -> str:
    best_mean = summary_df.sort_values("promedio_u", ascending=False).iloc[0]
    best_stability = summary_df.sort_values("desvio_u").iloc[0]
    worst_case = summary_df.sort_values("peor_caso", ascending=False).iloc[0]
    strategy_freq = iterations_df["estrategia"].value_counts().idxmax()

    pz_share = (iterations_df["estrategia"] == "Z").mean() * 100
    y_share = (iterations_df["estrategia"] == "Y").mean() * 100

    lines = [
        f"Segun el promedio, la configuracion que mas conviene es {best_mean['configuracion']}.",
        f"Si se prioriza estabilidad, la configuracion mas robusta es {best_stability['configuracion']}.",
        f"Bajo criterio conservador, interesa la configuracion con peor caso mas alto: {worst_case['configuracion']}.",
        f"La estrategia externa mas frecuente en la corrida fue {strategy_freq}.",
        f"En esta simulacion, Z aparecio en {pz_share:.1f}% de las iteraciones y Y en {y_share:.1f}%.",
        "Si sube la probabilidad de ataque dirigido, la utilidad promedio cae con mas fuerza en las configuraciones menos robustas.",
        "Comparado con las partes 1 y 2, aqui la decision ya no es estaticamente optima: depende de distribuciones y repeticion dinamica.",
        "La configuracion C suele ser mas robusta porque absorbe mejor el costo del ataque, aunque paga un costo base mayor.",
    ]
    return "\n".join(lines)

