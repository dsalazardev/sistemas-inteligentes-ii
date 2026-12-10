# Spec Delta

## Purpose

Define el entrenamiento, la interpretación y la comparación de un árbol CART y un bosque aleatorio sobre un mismo conjunto de datos con variables categóricas o mixtas, cubriendo la extracción de reglas con su pureza y cobertura, el efecto de la profundidad y de la poda, y el contraste entre la importancia de variables y las reglas del árbol.

## ADDED Requirements

### Requirement: Codificación de variables categóricas que respeta el orden

La solución SHALL declarar el tipo de cada variable y, cuando sus valores sean ordinales, SHALL codificarlos preservando esa jerarquía; las variables nominales SHALL codificarse sin introducir un orden inexistente.

#### Scenario: Jerarquía preservada y justificada

- **WHEN** se revisa la codificación aplicada a una variable de valores jerárquicos como muy alto, alto, medio y bajo
- **THEN** la codificación asigna valores crecientes en el mismo orden que la jerarquía y el notebook justifica por qué no se empleó codificación one-hot

### Requirement: Estructura del árbol CART

La solución SHALL reportar la estructura del árbol entrenado: profundidad efectiva, número de hojas, criterio de impureza y las condiciones de división de los primeros niveles.

#### Scenario: Estructura visible y legible

- **WHEN** se lee la sección del árbol
- **THEN** figuran la profundidad, el número de nodos y de hojas, y una representación legible de al menos los dos primeros niveles de división

### Requirement: Reglas de clasificación con pureza y cobertura

La solución SHALL extraer las reglas de clasificación más relevantes del árbol y, para cada una, SHALL reportar su pureza —proporción de la clase dominante en la hoja— su cobertura —cantidad de muestras que la cumplen— y un juicio de interpretabilidad.

#### Scenario: Reglas con métricas propias

- **WHEN** se revisan las reglas extraídas
- **THEN** cada regla presentada incluye su clase predicha, su pureza, su cobertura y una valoración de su facilidad de lectura

### Requirement: Efecto de la profundidad y de la poda

La solución SHALL medir el efecto de limitar la profundidad máxima y de aplicar poda por complejidad sobre el desempeño del árbol, con una curva que enfrente el hiperparámetro contra el desempeño estimado fuera de muestra y contra el de entrenamiento.

#### Scenario: Curva de compromiso

- **WHEN** se revisa la sección de profundidad y poda
- **THEN** existen al menos cinco valores del hiperparámetro evaluados y la gráfica muestra simultáneamente el desempeño fuera de muestra y el de entrenamiento, evidenciando el régimen de sobreajuste

### Requirement: Comparación entre CART y bosque aleatorio

La solución SHALL comparar el árbol CART y el bosque aleatorio con validación cruzada bajo condiciones experimentales idénticas —mismas particiones, misma semilla, mismas métricas— y SHALL reportar la dispersión entre pliegues de ambos.

#### Scenario: Comparación pareada

- **WHEN** se contrastan los dos modelos
- **THEN** comparten particiones y semilla, y para cada uno se reportan el accuracy y una métrica macro promediada con su dispersión entre pliegues

### Requirement: Métrica adecuada al desbalance de clases

Cuando la clase mayoritaria supere el 50 % de las muestras, la solución SHALL reportar, además del accuracy, al menos una métrica macro promediada y la matriz de confusión, y SHALL declarar el desempeño de un clasificador trivial que siempre predice la clase mayoritaria.

#### Scenario: Línea base trivial declarada

- **WHEN** se lee la evaluación del módulo de árboles
- **THEN** figura la proporción de la clase mayoritaria como referencia explícita del accuracy, junto con las métricas macro y la matriz de confusión

### Requirement: Importancia de variables contrastada con las reglas

La solución SHALL reportar la importancia de variables obtenida del bosque aleatorio y SHALL contrastarla con las variables efectivamente usadas por las reglas del árbol.

#### Scenario: Contraste explícito

- **WHEN** se revisa la sección de importancia de variables
- **THEN** existe un ranking de importancia y una comparación que identifica qué variables son relevantes para el bosque pero no aparecen en las reglas, o la situación inversa

### Requirement: Conclusión sobre generalización, complejidad e interpretabilidad

La solución SHALL concluir sobre la capacidad de generalización, la complejidad y la interpretabilidad de ambos modelos, y sobre sus limitaciones en este conjunto de datos.

#### Scenario: Conclusión apoyada en las mediciones

- **WHEN** se lee la conclusión del módulo de árboles
- **THEN** cada afirmación remite a un valor medido dentro del propio módulo y se nombra al menos una limitación concreta del modelo recomendado
