# Simulation Auth Policies

Proyecto de la Parte 3 de simulación sobre políticas de autenticación y teoría de juegos.

## Consigna resumida

Se simulan tres configuraciones del sistema:

- Configuración A: baja seguridad, usuario y contraseña.
- Configuración B: seguridad media, contraseña + bloqueo por intentos.
- Configuración C: alta seguridad, MFA + bloqueo + monitoreo.

Un agente externo elige estrategias probabilísticas:

- X: no atacar.
- Y: ataque automatizado.
- Z: ataque dirigido.

La selección de estrategias se hace exclusivamente con `Tridente-64`.

## Requisitos

- Python 3.11+
- `streamlit`
- `pandas`
- `plotly`
- `pytest`

## Instalación

Se recomienda usar un entorno virtual:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Luego instalar dependencias:

```bash
pip install -r requirements.txt
```

## Cómo correr la UI

```bash
streamlit run src/app.py
```

La interfaz incluye:

- portada;
- configuración de la simulación;
- edición del modelo;
- resultados generales;
- tabla de iteraciones;
- análisis interpretativo;
- presentación tipo slides.

## Cómo correr la simulación por CLI

```bash
python -m src.simulator --iterations 1000 --px 0.2 --py 0.5 --pz 0.3 --seed-a 104729
```

También se pueden ajustar:

- `--peso-a`
- `--peso-b`
- `--peso-costo`
- `--peso-ux`
- `--seed-b`
- `--seed-c`
- `--k1`
- `--k2`
- `--k3`

## Cómo correr tests

```bash
pytest
```

## Cómo generar slides

Las slides se generan automáticamente al ejecutar una simulación. El archivo principal queda en:

```text
outputs/slides/index.html
```

Se puede abrir directamente en el navegador sin Streamlit.

## Exportaciones

Al ejecutar una simulación se generan:

- `outputs/data/simulation_iterations.csv`
- `outputs/data/simulation_summary.csv`
- `outputs/data/model_parameters.json`
- `outputs/charts/*.html`
- `outputs/slides/index.html`

## Uso de Tridente-64

El generador original fue copiado dentro del proyecto en:

```text
src/random_generators/tridente64.py
```

La simulación no usa `random.random()`, `numpy.random` ni otro generador externo para decidir estrategias.

Un adaptador uniforme expone:

- `next_float() -> float`

Si el generador ya produce valores normalizados, se respetan. Si expusiera enteros, el adaptador los normaliza al intervalo `[0, 1)`.

## Fórmula

```text
U = -(peso_A * A + peso_B * B + peso_Costo * Costo + peso_Ux * Ux)
```

La utilidad es negativa porque modela costos y penalizaciones.

## Estructura del proyecto

```text
simulation-auth-policies/
├── README.md
├── requirements.txt
├── .gitignore
├── src/
│   ├── __init__.py
│   ├── app.py
│   ├── simulator.py
│   ├── models.py
│   ├── analysis.py
│   ├── charts.py
│   ├── slides_generator.py
│   ├── random_generators/
│   │   ├── __init__.py
│   │   ├── adapter.py
│   │   └── tridente64.py
│   └── utils/
│       ├── __init__.py
│       └── validation.py
├── tests/
├── outputs/
└── docs/
    └── parte_3_explicacion.md
```

## Interpretación esperada

- La configuración con mejor promedio suele ser la más robusta frente a ataques.
- La configuración con menor variabilidad es la más estable.
- La configuración C suele rendir mejor en escenarios adversos porque absorbe mejor el impacto del ataque, aunque tenga más costo base.
- Si aumenta la probabilidad de `Z`, el promedio cae más rápido en configuraciones menos endurecidas.
