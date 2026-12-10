# Spec Delta

## Purpose

Define la aplicación y comparación de cuatro métodos de agrupamiento —jerárquico, K-medias, espectral y DBSCAN— sobre un mismo conjunto de datos no etiquetado, con evaluación mediante el criterio de separabilidad J₄ y una métrica interna adicional, y con análisis explícito de compactación, separación, geometría y presencia de ruido.

## ADDED Requirements

### Requirement: Aplicación de los cuatro métodos sobre la misma representación

La solución SHALL aplicar los cuatro métodos sobre la misma matriz de características con el mismo preprocesamiento declarado, y SHALL reportar para cada uno el número de grupos obtenido y el número de puntos no asignados.

#### Scenario: Mismos datos para los cuatro métodos

- **WHEN** se revisan las entradas de los cuatro métodos
- **THEN** los cuatro reciben la misma matriz y el mismo escalamiento, y cada uno reporta su número de grupos y su número de puntos sin asignar

### Requirement: Dendrogramas con tres criterios de enlazamiento

La solución SHALL construir e interpretar los dendrogramas con enlazamiento simple, completo y promedio sobre la misma matriz de distancias, y SHALL analizar al menos dos puntos de corte distintos.

#### Scenario: Tres enlaces y dos cortes

- **WHEN** se revisa la sección jerárquica
- **THEN** existen tres dendrogramas con su criterio de enlazamiento declarado y, para cada uno, el resultado de al menos dos puntos de corte con el número de grupos que produce cada uno

### Requirement: Efecto de los hiperparámetros de cada método

La solución SHALL analizar el efecto del hiperparámetro principal de cada método sobre los agrupamientos obtenidos, y SHALL justificar el valor adoptado con alguna medida del propio módulo, no con el valor por defecto de la herramienta.

#### Scenario: Barrido por método

- **WHEN** se revisa el análisis de hiperparámetros
- **THEN** existe un barrido para el número de grupos del método jerárquico y de K-medias, para el número de grupos del espectral y para el radio y el mínimo de muestras de DBSCAN, con el criterio de elección declarado en cada caso

### Requirement: Evaluación con J₄ y una métrica interna adicional

La solución SHALL evaluar la calidad de cada agrupamiento con el criterio de separabilidad J₄ y con al menos una métrica interna adicional, y SHALL declarar explícitamente cuándo una métrica no es aplicable.

#### Scenario: Dos métricas por agrupamiento

- **WHEN** se lee la tabla de calidad de los agrupamientos
- **THEN** cada agrupamiento tiene su valor de J₄ y el de la métrica adicional, y las celdas no aplicables están declaradas como tales en lugar de quedar vacías

### Requirement: Comparabilidad de J₄ entre agrupamientos de distinto tamaño

La solución SHALL advertir que J₄ crece con el número de grupos y SHALL reportar junto a cada valor el número de grupos correspondiente, de modo que la comparación no favorezca al método que más grupos produce.

#### Scenario: Advertencia y contexto de cardinalidad

- **WHEN** se comparan los valores de J₄ entre los cuatro métodos
- **THEN** cada valor aparece acompañado de su número de grupos y el texto advierte que la comparación directa entre cardinalidades distintas no es concluyente por sí sola

### Requirement: Tratamiento explícito del ruido en las métricas

Cuando un método etiquete puntos como ruido o no asignados, la solución SHALL excluirlos del cálculo de las métricas de calidad o reportarlos por separado, y SHALL impedir que produzcan valores no numéricos.

#### Scenario: El ruido no contamina las métricas

- **WHEN** un método deja puntos sin asignar
- **THEN** las métricas reportadas se calculan sobre los puntos asignados o se declaran por separado, y ningún valor de calidad resulta no numérico

### Requirement: Comparación estructural de los agrupamientos

La solución SHALL comparar la estructura de los agrupamientos obtenidos en compactación, separación, geometría y presencia de ruido, apoyándose en las métricas calculadas y en una representación visual.

#### Scenario: Comparación con evidencia

- **WHEN** se revisa la comparación estructural
- **THEN** cada uno de los cuatro aspectos se trata de forma explícita y se apoya en un valor medido o en una figura del propio módulo

### Requirement: Conclusión sobre el método más apropiado

La solución SHALL concluir cuál método resulta más apropiado para el conjunto de datos empleado, justificando la elección a partir de las características de los agrupamientos y de los resultados experimentales.

#### Scenario: Elección justificada y acotada

- **WHEN** se lee la conclusión del módulo de agrupamiento
- **THEN** se nombra un método recomendado, se justifica con al menos dos medidas del módulo y se declara en qué condiciones esa recomendación dejaría de valer
