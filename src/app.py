from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.analysis import build_base_matrix
from src.charts import (
    chart_boxplot,
    chart_comparison,
    chart_cumulative_average,
    chart_cumulative_utility,
    chart_heatmap,
    chart_histogram,
    chart_mean_utility,
    chart_strategy_frequency,
)
from src.models import (
    DEFAULT_CONFIGURATIONS,
    ConfigurationModel,
    GeneratorParameters,
    Probabilities,
    SimulationSettings,
    StrategyValues,
    Weights,
)
from src.simulator import export_results, run_simulation


st.set_page_config(
    page_title="Simulacion de politicas de autenticacion",
    page_icon="🔐",
    layout="wide",
)


def _load_default_model_rows() -> pd.DataFrame:
    rows = []
    for configuration in DEFAULT_CONFIGURATIONS.values():
        for strategy, values in configuration.strategies.items():
            rows.append(
                {
                    "configuracion": configuration.name,
                    "estrategia": strategy,
                    "A": values.a,
                    "B": values.b,
                    "Costo": values.costo,
                    "Ux": values.ux,
                }
            )
    return pd.DataFrame(rows)


def _build_configurations_from_editor(df: pd.DataFrame) -> dict[str, ConfigurationModel]:
    configurations: dict[str, ConfigurationModel] = {}
    for configuration_name, group in df.groupby("configuracion"):
        strategies: dict[str, StrategyValues] = {}
        for _, row in group.iterrows():
            strategies[str(row["estrategia"])] = StrategyValues(
                a=int(row["A"]),
                b=int(row["B"]),
                costo=int(row["Costo"]),
                ux=int(row["Ux"]),
            )
        configurations[configuration_name] = ConfigurationModel(name=configuration_name, strategies=strategies)
    return configurations


def _settings_from_sidebar() -> SimulationSettings:
    with st.sidebar:
        st.header("Configuracion")
        iterations = st.number_input("Iteraciones por configuracion", min_value=100, value=1000, step=100)
        px = st.number_input("P(X)", min_value=0.0, max_value=1.0, value=0.2, step=0.01, format="%.2f")
        py = st.number_input("P(Y)", min_value=0.0, max_value=1.0, value=0.5, step=0.01, format="%.2f")
        pz = st.number_input("P(Z)", min_value=0.0, max_value=1.0, value=0.3, step=0.01, format="%.2f")
        probability_sum = px + py + pz
        if abs(probability_sum - 1.0) <= 1e-9:
            st.success(f"Suma actual: {probability_sum:.6f}")
        else:
            st.warning(f"Suma actual: {probability_sum:.6f} (debe ser 1)")
        peso_a = st.number_input("peso_A", value=10.0, step=0.5)
        peso_b = st.number_input("peso_B", value=3.0, step=0.5)
        peso_costo = st.number_input("peso_Costo", value=2.0, step=0.5)
        peso_ux = st.number_input("peso_Ux", value=1.0, step=0.5)

        st.subheader("Tridente-64")
        seed_a = st.number_input("seed_a", value=104729, step=1)
        seed_b = st.number_input("seed_b", value=1299709, step=1)
        seed_c = st.number_input("seed_c", value=15485863, step=1)
        k1 = st.text_input("k1", value=str(0x9E3779B97F4A7C15))
        k2 = st.text_input("k2", value=str(0xBF58476D1CE4E5B9))
        k3 = st.text_input("k3", value=str(0x94D049BB133111EB))

    probabilities = Probabilities(x=float(px), y=float(py), z=float(pz))
    return SimulationSettings(
        iterations=int(iterations),
        probabilities=probabilities,
        weights=Weights(
            peso_a=float(peso_a),
            peso_b=float(peso_b),
            peso_costo=float(peso_costo),
            peso_ux=float(peso_ux),
        ),
        generator=GeneratorParameters(
            seed_a=int(seed_a),
            seed_b=int(seed_b),
            seed_c=int(seed_c),
            k1=int(k1, 0),
            k2=int(k2, 0),
            k3=int(k3, 0),
        ),
    )


def _render_metrics(summary_df: pd.DataFrame, iterations_df: pd.DataFrame) -> None:
    st.subheader("Resultados generales")
    top = summary_df.sort_values("promedio_u", ascending=False).iloc[0]
    bottom = summary_df.sort_values("promedio_u", ascending=True).iloc[0]
    stable = summary_df.sort_values("desvio_u").iloc[0]
    worst_case = summary_df.sort_values("peor_caso", ascending=False).iloc[0]
    most_frequent_strategy = iterations_df["estrategia"].value_counts().idxmax()

    cols = st.columns(6)
    cols[0].metric("Mejor promedio", top["configuracion"])
    cols[1].metric("Peor promedio", bottom["configuracion"])
    cols[2].metric("Menor variabilidad", stable["configuracion"])
    cols[3].metric("Mejor peor caso", worst_case["configuracion"])
    cols[4].metric("Estrategia mas frecuente", most_frequent_strategy)
    cols[5].metric("Iteraciones totales", f"{len(iterations_df):,}")


def _render_summary_table(summary_df: pd.DataFrame) -> None:
    st.dataframe(
        summary_df[
            [
                "configuracion",
                "promedio_u",
                "mediana_u",
                "minimo_u",
                "maximo_u",
                "desvio_u",
                "percentil_5",
                "percentil_95",
                "frecuencia_x",
                "frecuencia_y",
                "frecuencia_z",
                "porcentaje_x",
                "porcentaje_y",
                "porcentaje_z",
            ]
        ],
        use_container_width=True,
    )


def _render_plots(iterations_df: pd.DataFrame, summary_df: pd.DataFrame, base_matrix_df: pd.DataFrame) -> None:
    st.plotly_chart(chart_mean_utility(summary_df), use_container_width=True)
    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(chart_boxplot(iterations_df), use_container_width=True)
    with col2:
        st.plotly_chart(chart_histogram(iterations_df), use_container_width=True)
    st.plotly_chart(chart_cumulative_average(iterations_df), use_container_width=True)
    st.plotly_chart(chart_strategy_frequency(iterations_df), use_container_width=True)
    st.plotly_chart(chart_cumulative_utility(iterations_df), use_container_width=True)
    st.plotly_chart(chart_heatmap(base_matrix_df), use_container_width=True)
    st.plotly_chart(chart_comparison(summary_df), use_container_width=True)


def _render_iterations_view(iterations_df: pd.DataFrame) -> None:
    st.subheader("Vista de iteraciones")
    configurations = sorted(iterations_df["configuracion"].unique())
    strategies = sorted(iterations_df["estrategia"].unique())
    col1, col2 = st.columns(2)
    with col1:
        selected_configs = st.multiselect("Configuraciones", configurations, default=configurations)
    with col2:
        selected_strategies = st.multiselect("Estrategias", strategies, default=strategies)

    filtered = iterations_df[
        iterations_df["configuracion"].isin(selected_configs)
        & iterations_df["estrategia"].isin(selected_strategies)
    ]
    st.dataframe(filtered, use_container_width=True, height=420)
    st.download_button(
        "Descargar iteraciones CSV",
        filtered.to_csv(index=False).encode("utf-8"),
        file_name="simulation_iterations.csv",
        mime="text/csv",
    )


def _render_model_section(base_matrix_df: pd.DataFrame, settings: SimulationSettings) -> None:
    st.subheader("Valores del modelo")
    st.dataframe(base_matrix_df, use_container_width=True, hide_index=True)
    st.latex(r"U = -(peso_A \cdot A + peso_B \cdot B + peso_{Costo} \cdot Costo + peso_{Ux} \cdot Ux)")


def _render_presentation(path: Path) -> None:
    if path.exists():
        html = path.read_text(encoding="utf-8")
        components.html(html, height=900, scrolling=True)
    else:
        st.info("Genera una simulacion para crear la presentacion.")


def main() -> None:
    st.title("Simulacion de politicas de autenticacion")
    st.subheader("Parte 3 - Simulacion con generador Tridente-64")
    st.write(
        "Se simula el comportamiento de tres configuraciones frente a un agente externo "
        "que elige estrategias segun probabilidades fijas y un generador pseudoaleatorio propio."
    )

    settings = _settings_from_sidebar()

    st.markdown(
        """
        **Portada**  
        Formula de utilidad:
        """
    )

    model_editor = st.data_editor(
        _load_default_model_rows(),
        use_container_width=True,
        num_rows="dynamic",
        key="model_editor",
    )
    configurations = _build_configurations_from_editor(model_editor)

    if "result" not in st.session_state:
        st.session_state.result = None
        st.session_state.settings = settings
        st.session_state.configurations = configurations

    run_clicked = st.button("Ejecutar simulacion", type="primary")
    export_clicked = st.button("Exportar resultados")
    presentation_clicked = st.button("Generar presentacion")

    if run_clicked:
        try:
            result = run_simulation(settings, configurations)
            result = export_results(result, settings)
            st.session_state.result = result
            st.session_state.settings = settings
            st.session_state.configurations = configurations
            st.success("Simulacion ejecutada y exportada correctamente.")
        except Exception as exc:
            st.error(str(exc))
            return

    result = st.session_state.result
    if result is None:
        st.info("Ajusta la configuracion y pulsa 'Ejecutar simulacion' para ver resultados.")
        return

    if export_clicked:
        export_results(result, st.session_state.settings)
        st.success("Resultados exportados.")

    if presentation_clicked:
        export_results(result, st.session_state.settings)
        st.success("Presentacion generada.")

    _render_metrics(result.summary_df, result.iterations_df)

    tab1, tab2, tab3, tab4 = st.tabs(["Resultados generales", "Vista de iteraciones", "Analisis", "Presentacion"])
    with tab1:
        _render_model_section(result.base_matrix_df, settings)
        _render_summary_table(result.summary_df)
        _render_plots(result.iterations_df, result.summary_df, result.base_matrix_df)
    with tab2:
        _render_iterations_view(result.iterations_df)
    with tab3:
        st.subheader("Analisis interpretativo")
        st.write(result.interpretation)
        st.download_button(
            "Descargar resumen CSV",
            result.summary_df.to_csv(index=False).encode("utf-8"),
            file_name="simulation_summary.csv",
            mime="text/csv",
        )
        st.download_button(
            "Descargar parametros JSON",
            Path("outputs/data/model_parameters.json").read_bytes() if Path("outputs/data/model_parameters.json").exists() else b"{}",
            file_name="model_parameters.json",
            mime="application/json",
        )
    with tab4:
        _render_presentation(Path("outputs/slides/index.html"))


if __name__ == "__main__":
    main()
