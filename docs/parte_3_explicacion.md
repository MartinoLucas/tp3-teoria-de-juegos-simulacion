# Parte 3 - Explicacion metodologica

## Idea general

La Parte 3 convierte la decision de autenticacion en una simulacion repetida. En lugar de evaluar una sola matriz, se observa el comportamiento de cada configuracion frente a un agente externo que elige estrategias segun probabilidades fijas.

## Modelo

Cada iteracion sigue estos pasos:

1. Se genera un numero pseudoaleatorio con Tridente-64.
2. Ese numero selecciona una estrategia:
   - X: no atacar.
   - Y: ataque automatizado.
   - Z: ataque dirigido.
3. Se leen los valores `A`, `B`, `Costo` y `Ux` de la configuracion actual.
4. Se calcula la utilidad:

```text
U = -(peso_A * A + peso_B * B + peso_Costo * Costo + peso_Ux * Ux)
```

## Criterios de analisis

- Promedio: configura la alternativa mas conveniente en el largo plazo.
- Desvio estandar: mide estabilidad.
- Percentiles: permiten ver escenarios moderadamente malos o buenos.
- Peor caso: sirve para un criterio conservador.

## Reproducibilidad

La corrida es reproducible porque:

- el generador es propio;
- la semilla y parametros son configurables;
- la asignacion de estrategias depende solo de Tridente-64 y de las probabilidades cargadas.

## Lectura esperada de resultados

En general, la configuracion C deberia comportarse mejor ante ataques severos, aun cuando implique mayor costo base. A y B pueden quedar mejor posicionadas solo si el escenario de ataque es liviano o si las probabilidades favorecen a `X`.

