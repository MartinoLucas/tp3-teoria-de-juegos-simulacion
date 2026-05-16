from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio
from plotly.subplots import make_subplots


def _base_layout(fig: go.Figure, title: str) -> go.Figure:
    fig.update_layout(
        title=title,
        template="plotly_white",
        legend_title_text="",
        margin=dict(l=40, r=20, t=60, b=40),
        font=dict(size=14),
    )
    return fig


def chart_mean_utility(summary_df: pd.DataFrame) -> go.Figure:
    fig = go.Figure(
        data=[
            go.Bar(
                x=summary_df["configuracion"],
                y=summary_df["promedio_u"],
                marker_color=["#0f766e", "#2563eb", "#f97316"],
            )
        ]
    )
    fig.update_yaxes(title_text="Utilidad promedio")
    fig.update_xaxes(title_text="Configuracion")
    return _base_layout(fig, "Utilidad promedio por configuracion")


def chart_boxplot(iterations_df: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    for configuration, group in iterations_df.groupby("configuracion"):
        fig.add_trace(go.Box(y=group["U"], name=configuration, boxmean=True))
    fig.update_yaxes(title_text="U")
    return _base_layout(fig, "Distribucion de utilidad por configuracion")


def chart_histogram(iterations_df: pd.DataFrame) -> go.Figure:
    fig = make_subplots(rows=1, cols=3, shared_yaxes=True, subplot_titles=["A", "B", "C"])
    colors = {"A": "#0f766e", "B": "#2563eb", "C": "#f97316"}
    for idx, configuration in enumerate(["A", "B", "C"], start=1):
        group = iterations_df[iterations_df["configuracion"] == configuration]
        fig.add_trace(
            go.Histogram(x=group["U"], nbinsx=25, marker_color=colors[configuration], showlegend=False),
            row=1,
            col=idx,
        )
    fig.update_xaxes(title_text="U")
    fig.update_yaxes(title_text="Frecuencia")
    return _base_layout(fig, "Histograma de U por configuracion")


def chart_cumulative_average(iterations_df: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    for configuration, group in iterations_df.groupby("configuracion"):
        fig.add_trace(
            go.Scatter(
                x=group["iteracion"],
                y=group["promedio_acumulado"],
                mode="lines",
                name=configuration,
            )
        )
    fig.update_xaxes(title_text="Iteracion")
    fig.update_yaxes(title_text="Promedio acumulado")
    return _base_layout(fig, "Serie acumulada del promedio de U")


def chart_strategy_frequency(iterations_df: pd.DataFrame) -> go.Figure:
    freq = (
        iterations_df.groupby(["configuracion", "estrategia"])
        .size()
        .reset_index(name="cantidad")
    )
    fig = go.Figure()
    for strategy, color in [("X", "#0f766e"), ("Y", "#2563eb"), ("Z", "#f97316")]:
        subset = freq[freq["estrategia"] == strategy]
        fig.add_trace(
            go.Bar(
                x=subset["configuracion"],
                y=subset["cantidad"],
                name=strategy,
                marker_color=color,
            )
        )
    fig.update_layout(barmode="group")
    fig.update_xaxes(title_text="Configuracion")
    fig.update_yaxes(title_text="Frecuencia")
    return _base_layout(fig, "Frecuencia de estrategias por configuracion")


def chart_cumulative_utility(iterations_df: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    for configuration, group in iterations_df.groupby("configuracion"):
        fig.add_trace(
            go.Scatter(
                x=group["iteracion"],
                y=group["utilidad_acumulada"],
                mode="lines",
                name=configuration,
            )
        )
    fig.update_xaxes(title_text="Iteracion")
    fig.update_yaxes(title_text="Utilidad acumulada")
    return _base_layout(fig, "Utilidad acumulada por configuracion")


def chart_heatmap(base_matrix: pd.DataFrame) -> go.Figure:
    pivot = base_matrix.pivot(index="configuracion", columns="estrategia", values="U_base")
    fig = go.Figure(
        data=go.Heatmap(
            z=pivot.values,
            x=list(pivot.columns),
            y=list(pivot.index),
            colorscale="Viridis",
            text=pivot.values,
            texttemplate="%{text:.0f}",
        )
    )
    fig.update_xaxes(title_text="Estrategia")
    fig.update_yaxes(title_text="Configuracion")
    return _base_layout(fig, "Mapa de calor de utilidad base")


def chart_comparison(summary_df: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Bar(x=summary_df["configuracion"], y=summary_df["peor_caso"], name="Peor caso"))
    fig.add_trace(go.Bar(x=summary_df["configuracion"], y=summary_df["promedio_u"], name="Promedio"))
    fig.add_trace(go.Bar(x=summary_df["configuracion"], y=summary_df["mejor_caso"], name="Mejor caso"))
    fig.update_layout(barmode="group")
    fig.update_yaxes(title_text="U")
    return _base_layout(fig, "Comparacion de peor caso, promedio y mejor caso")


def save_chart_html(fig: go.Figure, output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    pio.write_html(fig, file=str(output_path), include_plotlyjs="inline", full_html=True)
    return output_path

