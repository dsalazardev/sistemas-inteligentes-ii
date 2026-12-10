# kfold-validacion Specification

## Purpose

Define la evaluación de clasificadores sobre Iris (versicolor vs virginica) mediante una validación cruzada $K$-fold construida sin librerías de partición y con estandarización calculada dentro de cada fold, de modo que las métricas reportadas sean una estimación honesta del desempeño fuera de muestra.

## Requirements

### Requirement: Partición K-fold implementada sin librerías de partición

El notebook SHALL generar sus propias particiones de validación cruzada usando únicamente primitivas de `numpy` (por ejemplo, permutación de índices y división en bloques contiguos). Ninguna utilidad de partición o validación de `scikit-learn` (`KFold`, `StratifiedKFold`, `cross_val_score`, `train_test_split` o equivalentes de otro paquete) SHALL aparecer en el código de esta capacidad.

#### Scenario: Inspección de la solución
- **WHEN** se inspecciona el código del módulo de validación cruzada
- **THEN** las particiones se obtienen exclusivamente de operaciones de `numpy` y no existe ninguna llamada a utilidades de partición de librerías externas

#### Scenario: Particiones válidas y exhaustivas
- **WHEN** se generan $k$ folds sobre las 100 muestras de versicolor y virginica para cualquier $k \in \{2,5,10\}$
- **THEN** cada muestra pertenece a exactamente un fold de validación, los folds de validación son mutuamente excluyentes y cada iteración entrena con las muestras restantes

### Requirement: Conjunto de datos y comparación de clasificadores

La solución SHALL cargar `sklearn.datasets.load_iris`, conservar únicamente las clases versicolor y virginica (100 muestras) usando las **4 características**, y entrenar y comparar dos clasificadores: un Naive Bayes gaussiano y un clasificador por mínimos cuadrados con regularización ridge con parámetro $\lambda$ explícito.

#### Scenario: Filtrado del conjunto de datos
- **WHEN** se prepara el conjunto de datos
- **THEN** la matriz de características tiene forma $100 \times 4$ y el vector de etiquetas contiene exactamente dos clases distintas, cada una con 50 muestras

### Requirement: Estandarización calculada dentro de cada fold (sin fuga de información)

En cada fold, el notebook SHALL calcular la media $\mu$ y la desviación estándar $\sigma$ **exclusivamente** con el subconjunto de entrenamiento de ese fold, y SHALL transformar tanto el subconjunto de entrenamiento como el de validación con esos mismos parámetros. Las muestras de validación del fold SHALL NOT influir en los valores de $\mu$ y $\sigma$ utilizados.

#### Scenario: Invariancia frente al fold de validación
- **WHEN** se alteran o permutan las etiquetas de las muestras del fold de validación antes de calcular la estandarización
- **THEN** los valores de $\mu$ y $\sigma$ empleados para transformar el fold permanecen idénticos

#### Scenario: Diferencia frente a la estandarización global
- **WHEN** se comparan las $\mu$ y $\sigma$ usadas en un fold contra las calculadas sobre el conjunto completo
- **THEN** los valores difieren, evidenciando que la transformación no fue ajustada con datos de validación

### Requirement: Reporte de métricas por valor de k

Para cada $k \in \{2, 5, 10\}$ y para cada uno de los dos clasificadores, el notebook SHALL reportar: accuracy promedio entre folds, matriz de confusión promedio de $2 \times 2$ y varianza del accuracy entre folds. Las salidas SHALL quedar embebidas en el notebook junto con el detalle por fold.

#### Scenario: Salidas completas por configuración
- **WHEN** se ejecuta la evaluación para los tres valores de $k$
- **THEN** existen tres bloques de resultados (uno por $k$) con accuracy promedio, matriz de confusión promedio y varianza entre folds para ambos clasificadores

#### Scenario: Consistencia numérica de las métricas
- **WHEN** se recalcula la matriz de confusión promedio a partir de las matrices por fold y la varianza a partir de los accuracies por fold
- **THEN** los valores reportados coinciden con el recálculo

### Requirement: Análisis del balance entre varianza y costo computacional

El notebook SHALL incluir un análisis en Markdown que discuta el balance entre la varianza de la estimación y el costo computacional al variar $k$, apoyándose en los valores numéricos medidos (varianza del accuracy y número de ajustes realizados) y no en afirmaciones genéricas.

#### Scenario: Análisis sustentado en resultados
- **WHEN** se lee la sección de discusión del módulo
- **THEN** la argumentación cita los valores de varianza y el número de entrenamientos observados para $k \in \{2,5,10\}$
