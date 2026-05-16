from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

import pandas as pd

from src.models import SimulationSettings

if TYPE_CHECKING:
    from src.simulator import SimulationResult


def _figure_frame_from_path(path: Path) -> str:
    relative_src = f"../charts/{path.name}"
    return (
        f'<iframe src="{relative_src}" '
        'style="width:100%;height:72vh;border:0;border-radius:18px;background:#fff;"></iframe>'
    )


def _table_html(df: pd.DataFrame) -> str:
    return df.to_html(index=False, classes="table", border=0, escape=False)


def _slide(title: str, body: str, extra_class: str = "") -> str:
    return f'<section class="slide {extra_class}"><div class="slide-inner"><h1>{title}</h1>{body}</div></section>'


def generate_slides_html(
    result: SimulationResult,
    settings: SimulationSettings,
    output_path: Path,
    chart_paths: dict[str, Path],
) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    summary = result.summary_df.copy()
    base_matrix = result.base_matrix_df.copy()

    summary_table = _table_html(summary)
    base_table = _table_html(base_matrix)

    slides = [
        _slide(
            "Simulacion de politicas de autenticacion",
            """
            <p class="subtitle">Parte 3 - Simulacion con generador Tridente-64</p>
            <p>Analisis dinamico de configuraciones de autenticacion frente a un agente externo con estrategias probabilisticas.</p>
            <p class="formula">U = -(peso_A * A + peso_B * B + peso_Costo * Costo + peso_Ux * Ux)</p>
            """,
        ),
        _slide(
            "Problema",
            """
            <ul>
              <li>Plataforma web con informacion sensible.</li>
              <li>Politicas A, B y C.</li>
              <li>Agente externo adaptativo.</li>
            </ul>
            """,
        ),
        _slide(
            "Objetivo de la simulacion",
            """
            <ul>
              <li>Analizar comportamiento en multiples iteraciones.</li>
              <li>Comparar desempeno de A, B y C.</li>
              <li>Usar numeros pseudoaleatorios propios.</li>
            </ul>
            """,
        ),
        _slide(
            "Modelo de utilidad",
            f"""
            <p class="formula">U = -(peso_A * A + peso_B * B + peso_Costo * Costo + peso_Ux * Ux)</p>
            <p>Los terminos A, B, Costo y Ux representan costo de ataque, bloqueo, costo operacional y costo de experiencia.</p>
            <p>La utilidad es negativa porque modela penalizaciones acumuladas.</p>
            """,
        ),
        _slide(
            "Estrategias del agente",
            f"""
            <ul>
              <li>X: no atacar.</li>
              <li>Y: ataque automatizado.</li>
              <li>Z: ataque dirigido.</li>
            </ul>
            <p>Probabilidades usadas: X={settings.probabilities.x:.3f}, Y={settings.probabilities.y:.3f}, Z={settings.probabilities.z:.3f}</p>
            """,
        ),
        _slide(
            "Generador Tridente-64",
            f"""
            <p>Se usa el generador propio del TP N°2, copiado dentro de este proyecto.</p>
            <pre>{settings.generator.as_dict()}</pre>
            <p>No se usa random externo para decidir estrategias.</p>
            """,
        ),
        _slide(
            "Algoritmo de simulacion",
            """
            <pre>Para cada configuracion:
  Para cada iteracion:
    generar r con Tridente-64
    seleccionar estrategia segun probabilidades
    tomar valores A, B, Costo, Ux
    calcular U
    acumular resultados</pre>
            """,
        ),
        _slide("Valores base del modelo", base_table),
        _slide("Resultados resumen", summary_table),
        _slide("Distribucion de resultados", _figure_frame_from_path(chart_paths["box"])),
        _slide("Frecuencia de estrategias", _figure_frame_from_path(chart_paths["strategy_frequency"])),
        _slide("Utilidad acumulada", _figure_frame_from_path(chart_paths["cumulative_utility"])),
        _slide(
            "Comparacion de configuraciones",
            _figure_frame_from_path(chart_paths["comparison"]),
        ),
        _slide(
            "Interpretacion",
            """
            <ul>
              <li>La configuracion recomendada depende del criterio: promedio, estabilidad o peor caso.</li>
              <li>Si sube la probabilidad de ataque dirigido, la utilidad se deteriora mas rapido.</li>
              <li>C suele ser mas robusta aunque tenga mayor costo base.</li>
            </ul>
            """,
        ),
        _slide(
            "Relacion con Parte 1 y Parte 2",
            """
            <ul>
              <li>Parte 1: matriz de decision.</li>
              <li>Parte 2: interaccion estrategica.</li>
              <li>Parte 3: comportamiento dinamico por simulacion.</li>
            </ul>
            """,
        ),
        _slide(
            "Conclusion",
            """
            <ul>
              <li>La configuracion recomendada surge del promedio y del criterio conservador.</li>
              <li>Las limitaciones dependen de las probabilidades asumidas y de los parametros del generador.</li>
              <li>Se pueden extender las metricas con escenarios adicionales.</li>
            </ul>
            """,
        ),
        _slide(
            "Anexo tecnico",
            f"""
            <ul>
              <li>CSV de iteraciones: outputs/data/simulation_iterations.csv</li>
              <li>CSV resumen: outputs/data/simulation_summary.csv</li>
              <li>JSON parametros: outputs/data/model_parameters.json</li>
              <li>Slides: outputs/slides/index.html</li>
            </ul>
            <p>Reproducibilidad: misma semilla y mismos parametros producen la misma secuencia.</p>
            """,
        ),
    ]

    html = f"""
    <!DOCTYPE html>
    <html lang="es">
    <head>
      <meta charset="utf-8" />
      <meta name="viewport" content="width=device-width, initial-scale=1" />
      <title>Simulacion de politicas de autenticacion</title>
      <style>
        :root {{
          --bg: #08121f;
          --panel: rgba(10, 19, 33, 0.92);
          --text: #e5eefb;
          --muted: #9fb3c8;
          --accent: #22c55e;
          --accent2: #38bdf8;
          --border: rgba(255,255,255,0.12);
        }}
        * {{ box-sizing: border-box; }}
        body {{
          margin: 0;
          font-family: Inter, system-ui, sans-serif;
          background: radial-gradient(circle at top left, #17324f, var(--bg));
          color: var(--text);
          overflow: hidden;
        }}
        .toolbar {{
          position: fixed;
          top: 16px;
          right: 16px;
          z-index: 20;
          display: flex;
          gap: 8px;
        }}
        .toolbar button {{
          background: var(--panel);
          color: var(--text);
          border: 1px solid var(--border);
          border-radius: 999px;
          padding: 10px 14px;
          cursor: pointer;
        }}
        .deck {{
          height: 100vh;
          width: 100vw;
          position: relative;
        }}
        .slide {{
          position: absolute;
          inset: 0;
          opacity: 0;
          transform: translateX(24px);
          transition: opacity 260ms ease, transform 260ms ease;
          pointer-events: none;
          padding: 56px 72px;
        }}
        .slide.active {{
          opacity: 1;
          transform: translateX(0);
          pointer-events: auto;
        }}
        .slide-inner {{
          background: var(--panel);
          border: 1px solid var(--border);
          border-radius: 28px;
          padding: 28px;
          height: calc(100vh - 112px);
          overflow: auto;
          box-shadow: 0 18px 80px rgba(0,0,0,0.32);
        }}
        h1 {{ margin-top: 0; font-size: 42px; }}
        .subtitle {{ font-size: 22px; color: var(--accent2); }}
        .formula {{
          padding: 14px 18px;
          border-left: 4px solid var(--accent);
          background: rgba(255,255,255,0.04);
          border-radius: 12px;
          font-family: ui-monospace, SFMono-Regular, monospace;
        }}
        ul {{ line-height: 1.7; font-size: 20px; }}
        .table {{
          width: 100%;
          border-collapse: collapse;
          font-size: 14px;
          background: rgba(255,255,255,0.04);
        }}
        .table th, .table td {{
          border: 1px solid rgba(255,255,255,0.1);
          padding: 8px 10px;
        }}
        .table th {{ background: rgba(255,255,255,0.08); }}
        pre {{
          white-space: pre-wrap;
          background: rgba(255,255,255,0.05);
          padding: 16px;
          border-radius: 14px;
          border: 1px solid rgba(255,255,255,0.1);
        }}
        .footer {{
          position: fixed;
          left: 24px;
          bottom: 16px;
          color: var(--muted);
          z-index: 20;
        }}
      </style>
    </head>
    <body>
      <div class="toolbar">
        <button onclick="prevSlide()">Anterior</button>
        <button onclick="nextSlide()">Siguiente</button>
        <button onclick="document.documentElement.requestFullscreen?.()">Pantalla completa</button>
      </div>
      <div class="footer" id="counter"></div>
      <div class="deck">
        {''.join(slides)}
      </div>
      <script>
        const slides = Array.from(document.querySelectorAll('.slide'));
        let index = 0;
        function showSlide(i) {{
          index = (i + slides.length) % slides.length;
          slides.forEach((slide, idx) => slide.classList.toggle('active', idx === index));
          document.getElementById('counter').textContent = `Slide ${{index + 1}} / ${{slides.length}}`;
        }}
        function nextSlide() {{ showSlide(index + 1); }}
        function prevSlide() {{ showSlide(index - 1); }}
        document.addEventListener('keydown', (event) => {{
          if (event.key === 'ArrowRight' || event.key === ' ') nextSlide();
          if (event.key === 'ArrowLeft') prevSlide();
          if (event.key === 'Home') showSlide(0);
          if (event.key === 'End') showSlide(slides.length - 1);
        }});
        showSlide(0);
      </script>
    </body>
    </html>
    """
    output_path.write_text(html, encoding="utf-8")
    return output_path
