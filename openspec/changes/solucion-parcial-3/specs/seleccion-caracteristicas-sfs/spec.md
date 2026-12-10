# Spec Delta

## Purpose

Define la evaluación comparada de dos estrategias de selección secuencial hacia adelante —criterio de separabilidad de clase y desempeño del clasificador— sobre un mismo conjunto de datos numérico, con el corte del número de características decidido sin fuga de información y con evidencia suficiente para concluir sobre relevancia y redundancia.

## ADDED Requirements

### Requirement: Partición de evaluación barajada y estratificada

El esquema de partición empleado para estimar el desempeño SHALL barajar las muestras y preservar la proporción global de clases en cada pliegue, de modo que la estimación no dependa del orden en que las muestras aparecen en el archivo de origen.

#### Scenario: Invariancia frente al orden del archivo

- **WHEN** se comparan los pliegues obtenidos sobre el archivo en su orden original contra los obtenidos sobre el mismo archivo permutado
- **THEN** la composición de clases de cada pliegue es equivalente y la métrica agregada difiere en menos de 0.02

#### Scenario: Pliegues sin colapso de clase

- **WHEN** se inspecciona la composición de clases de cada pliegue sobre un conjunto de datos ordenado por clase
- **THEN** cada pliegue contiene muestras de las dos clases y su proporción de clase minoritaria difiere de la global en menos de 0.02

### Requirement: Línea base con el conjunto completo de características

La solución SHALL estimar y reportar el desempeño del clasificador de vecinos más cercanos usando todas las características disponibles, como referencia contra la cual se mide el efecto de la selección.

#### Scenario: Línea base reportada

- **WHEN** se lee el módulo de selección de características
- **THEN** existe un valor de accuracy con su dispersión entre pliegues para el conjunto completo, junto con el número de características empleadas

### Requirement: Selección hacia adelante con criterio tipo filtro

La solución SHALL ejecutar la selección secuencial hacia adelante con al menos un criterio de separabilidad de clase y SHALL registrar el orden completo de incorporación, de modo que el resultado sea una familia anidada de subconjuntos evaluables y no un único subconjunto.

#### Scenario: Orden completo registrado

- **WHEN** se revisa la salida del procedimiento de filtro
- **THEN** se listan las características en el orden en que fueron incorporadas y el número de subconjuntos anidados evaluables coincide con el número de características disponibles

#### Scenario: Característica de varianza nula tratada explícitamente

- **WHEN** el conjunto de datos contiene una característica con varianza nula
- **THEN** el procedimiento la excluye o regulariza antes de calcular el criterio, la evaluación no produce valores no numéricos y el notebook documenta cuál de las dos decisiones se tomó y por qué

### Requirement: Selección hacia adelante con criterio tipo envolvente

La solución SHALL ejecutar la selección secuencial hacia adelante usando el desempeño del clasificador como criterio, con la misma partición y el mismo clasificador que la línea base, y SHALL registrar el orden completo de incorporación.

#### Scenario: Condiciones pareadas entre estrategias

- **WHEN** se contrastan las dos estrategias de selección
- **THEN** ambas emplean el mismo clasificador, el mismo número de pliegues y la misma semilla, y la única diferencia entre ellas es el criterio de evaluación

### Requirement: Corte del número de características sin usar el conjunto de prueba

El número de características retenido SHALL decidirse con validación cruzada sobre el conjunto de entrenamiento, y el conjunto de prueba SHALL evaluarse una sola vez, con ese tamaño ya fijado.

#### Scenario: Ausencia de sesgo de selección

- **WHEN** se rastrea el uso del conjunto de prueba en el orden de ejecución del notebook
- **THEN** ninguna decisión de tamaño o de criterio se toma después de consultarlo y existe una única evaluación final reportada

### Requirement: Comparación de las dos estrategias

La solución SHALL comparar los subconjuntos obtenidos por ambas estrategias en coincidencia, dimensionalidad, desempeño y costo computacional medido, y SHALL declarar cuál resulta preferible para este conjunto de datos.

#### Scenario: Tabla comparativa completa

- **WHEN** se lee la sección de comparación
- **THEN** figuran para cada estrategia el subconjunto retenido, el número de características, el accuracy con su dispersión y el tiempo de cómputo, junto con la intersección entre ambos subconjuntos

#### Scenario: Selección no degenerada

- **WHEN** se cuentan las características retenidas por cada estrategia
- **THEN** ambas cifras son mayores que cero y menores que el total disponible, o bien el notebook explica por qué la selección quedó en uno de esos extremos

### Requirement: Conclusión sobre relevancia y redundancia

La solución SHALL concluir sobre la relevancia y la redundancia de las características apoyándose en los subconjuntos retenidos y en los valores medidos, sin afirmaciones genéricas.

#### Scenario: Justificación con evidencia numérica

- **WHEN** se lee la conclusión del módulo de selección
- **THEN** cada afirmación sobre relevancia o redundancia cita al menos una característica concreta y un valor medido que la respalda
