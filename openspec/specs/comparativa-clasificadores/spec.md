# comparativa-clasificadores Specification

## Purpose

Define el informe comparativo de los tres clasificadores estudiados en la unidad (geométrico-ridge, bayesiano y basado en instancias) frente a criterios teóricos y de costo, para justificar cuándo conviene cada enfoque y conectarlos con aplicaciones reales.

## Requirements

### Requirement: Comparación bajo criterios explícitos

El notebook SHALL contener una sección en Markdown que compare los tres clasificadores —por mínimos cuadrados con regularización ridge (geométrico), Bayes gaussiano (generativo) y $K$ vecinos más cercanos (basado en instancias)— organizada en una matriz que cubra, como mínimo: (a) suposiciones teóricas de cada modelo, (b) requerimientos computacionales de entrenamiento e inferencia en tiempo y memoria, y (c) comportamiento del desempeño ante el aumento de dimensiones del espacio de características.

#### Scenario: Cobertura de los tres criterios
- **WHEN** se revisa la sección comparativa
- **THEN** existen tres bloques o filas explícitas por clasificador, una para cada criterio exigido, sin criterios ausentes

#### Scenario: Coherencia con el material del curso
- **WHEN** se contrastan las afirmaciones de la comparativa con los resultados medidos y con el material de clase
- **THEN** no hay afirmaciones contradictorias (por ejemplo, costos de entrenamiento o supuestos distribucionales incompatibles con los modelos usados)

### Requirement: Ejemplos realistas de aplicación

Cada uno de los tres clasificadores SHALL vincularse con un ejemplo realista de aplicación, en el contexto colombiano o en la experiencia personal del autor, indicando por qué las propiedades del modelo lo hacen adecuado (o inadecuado) para ese caso.

#### Scenario: Un ejemplo por clasificador
- **WHEN** se leen los casos de aplicación
- **THEN** hay exactamente un caso por clasificador, cada uno con el dominio, el rol del modelo y la razón técnica de su idoneidad
