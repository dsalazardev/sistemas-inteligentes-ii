# Spec Delta

## Purpose

Define las cuatro condiciones experimentales, las variables que se mantienen fijas, el protocolo de entrenamiento y generación, y las reglas para analizar los resultados y derivar una recomendación de ingeniería.

## ADDED Requirements

### Requirement: Cuatro condiciones comparables

El experimento SHALL comparar zero-shot, few-shot k=3, LoRA r=8 y LoRA r=16 sobre el mismo modelo base, el mismo conjunto de prueba y la misma configuración de decodificación.

#### Scenario: Matriz de condiciones

- **WHEN** se presenta el diseño experimental
- **THEN** existe una tabla con las cuatro condiciones y, para cada una, qué variable cambia y qué variables se mantienen fijas

#### Scenario: Mismo conjunto de prueba

- **WHEN** se generan las salidas
- **THEN** las cuatro condiciones usan exactamente los mismos 300 identificadores de prueba y ninguna condición evalúa sobre un subconjunto distinto

#### Scenario: Misma decodificación

- **WHEN** se comparan las generaciones
- **THEN** todas usan decodificación greedy, el mismo `max_new_tokens` y la misma plantilla de prompt, y solo cambia la variable que define cada condición

#### Scenario: La referencia GPT-5.4 no es una quinta condición

- **WHEN** se revisa la matriz experimental
- **THEN** la matriz tiene exactamente cuatro condiciones y la referencia GPT-5.4 aparece solo como fila ciega de calibración en la rúbrica, no como una condición del experimento

### Requirement: Baselines de prompt y selección few-shot

Los baselines SHALL usar el mismo prompt de sistema; few-shot SHALL añadir exactamente tres ejemplos del conjunto de entrenamiento, fijados antes de evaluar y nunca tomados de validación o prueba.

#### Scenario: Prompt compartido

- **WHEN** se revisan las condiciones zero-shot y few-shot
- **THEN** ambas usan el mismo mensaje de sistema y la única diferencia es que few-shot añade tres pares usuario/asistente

#### Scenario: Ejemplos de entrenamiento

- **WHEN** se eligen los tres ejemplos few-shot
- **THEN** sus identificadores pertenecen a la partición de entrenamiento, están guardados en la configuración y no se cambian después de ver los resultados de prueba

#### Scenario: LoRA se evalúa zero-shot

- **WHEN** se evalúan los modelos adaptados
- **THEN** usan el mismo prompt zero-shot que el baseline, de modo que la comparación aísla el efecto del ajuste fino y no lo confunde con el few-shot

### Requirement: Comparación LoRA controlada

Las dos configuraciones LoRA SHALL diferir únicamente en el rango y su `alpha` proporcional (r=8/alpha=16 frente a r=16/alpha=32), manteniendo módulos objetivo, dropout, tasa de aprendizaje, épocas, lote efectivo, longitud máxima y semilla.

#### Scenario: Diferencia de configuración

- **WHEN** se comparan los dos archivos de configuración
- **THEN** la única diferencia es `r` y `alpha`, y el resto de los campos coincide exactamente

#### Scenario: Mismos datos y orden

- **WHEN** se entrenan las dos configuraciones
- **THEN** ambas usan las mismas particiones, la misma semilla 42 y el mismo orden de ejemplos, y el orden queda registrado

#### Scenario: Parámetros entrenables medidos

- **WHEN** se crea cada adaptador
- **THEN** se reportan los parámetros entrenables y totales medidos, y se verifica que r=16 tiene más parámetros entrenables que r=8

### Requirement: Protocolo de entrenamiento reproducible

El entrenamiento SHALL usar el bucle manual existente con AdamW, calentamiento lineal, recorte de gradiente, AMP en CUDA y selección del mejor checkpoint por pérdida de validación, y SHALL registrar los 11 datos mínimos.

#### Scenario: Hiperparámetros fijos

- **WHEN** se revisa la configuración de entrenamiento
- **THEN** el optimizador, la tasa de aprendizaje, las épocas, el lote, la longitud máxima, el calentamiento, el recorte y la semilla están en un JSON reproducible

#### Scenario: Mejor checkpoint

- **WHEN** termina cada época
- **THEN** se mide la pérdida de validación, se conserva el estado del mejor epoch y el adaptador evaluado corresponde a ese estado; la época elegida se reporta

#### Scenario: Curvas y diagnóstico

- **WHEN** se presentan los resultados de entrenamiento
- **THEN** existen curvas de pérdida de entrenamiento y validación para ambas configuraciones, y el diagnóstico de sobreajuste o subajuste cita la brecha y la mejor época

### Requirement: Protocolo de generación y costo

La generación SHALL ser por lotes con padding izquierdo y máscara de atención, SHALL medir tiempo y VRAM por condición, y SHALL verificar que el resultado no cambia entre lote 1 y lote 8 en una muestra de control.

#### Scenario: Lote contra individual

- **WHEN** se generan ocho textos de control con lote 1 y con lote 8
- **THEN** las salidas son idénticas y la verificación queda registrada en el notebook

#### Scenario: Tiempo y VRAM

- **WHEN** termina cada condición
- **THEN** se reportan segundos totales, segundos por texto y VRAM máxima observada durante la generación

#### Scenario: Sin fuga de padding

- **WHEN** se decodifican las salidas por lotes
- **THEN** solo se decodifican los tokens nuevos de cada secuencia y el padding no aparece en el texto final

### Requirement: Análisis comparativo con evidencia

El análisis SHALL comparar las cuatro condiciones con las métricas de las tres familias, SHALL explicar por qué una configuración gana o pierde y SHALL diagnosticar sobreajuste, subajuste y errores con figuras y ejemplos.

#### Scenario: Comparación completa

- **WHEN** se presenta la tabla de resultados
- **THEN** contiene las cuatro condiciones y las tres familias de métricas, y una figura muestra el compromiso entre fidelidad y legibilidad

#### Scenario: Comparación con la referencia GPT-5.4

- **WHEN** se presentan los resultados de la rúbrica
- **THEN** se incluye la fila de la referencia GPT-5.4, se compara con las cuatro condiciones, se contrasta su calificación humana con su `meaning_score` y se discute si el modelo la iguala o supera, sin tratarla como gold humano

#### Scenario: Explicación causal

- **WHEN** se afirma que una condición gana o pierde
- **THEN** la afirmación cita al menos una métrica, una curva o un ejemplo medido, y no se apoya solo en la impresión cualitativa

#### Scenario: Sobreajuste y subajuste

- **WHEN** se analizan las curvas de las dos configuraciones LoRA
- **THEN** se compara la mejor época con la última, se reporta la brecha entrenamiento-validación y se explica si el rango mayor ayudó o sobreajustó

#### Scenario: Errores y casos donde LoRA pierde

- **WHEN** se analizan los errores
- **THEN** se incluyen al menos tres ejemplos y al menos un caso en el que una configuración LoRA pierde frente al baseline, con la causa identificada

### Requirement: Recomendación de ingeniería derivada

La recomendación SHALL derivarse de los resultados y SHALL comparar desempeño contra costo (tiempo de entrenamiento, tiempo de generación, VRAM, tamaño del adaptador, parámetros entrenables y complejidad de despliegue), nombrando una configuración y las condiciones en que dejaría de valer.

#### Scenario: Recomendación con cifras

- **WHEN** se lee la recomendación
- **THEN** nombra una de las cuatro condiciones y cita al menos dos valores medidos del experimento

#### Scenario: Costo explícito

- **WHEN** se justifica la recomendación
- **THEN** una tabla compara las condiciones en tiempo de entrenamiento, segundos por texto, VRAM, tamaño del adaptador y parámetros entrenables

#### Scenario: Condiciones de validez

- **WHEN** se declara la recomendación
- **THEN** se indica en qué condiciones otra configuración sería preferible, por ejemplo sin GPU, con requisito de latencia o con una diferencia de calidad no significativa

#### Scenario: Recomendación no genérica

- **WHEN** se revisa la recomendación
- **THEN** se comprueba que depende de los resultados: si el baseline few-shot empata con LoRA, la recomendación no puede ser adoptar LoRA sin justificar el costo

### Requirement: Limitaciones y validez

El análisis SHALL declarar las limitaciones que afectan la validez: una sola ejecución, un solo evaluador humano, métricas heurísticas, `meaning_score` GPT-5.4 (silver, generador = juez, definición ambigua), cuantización 4-bit, tamaño del modelo y posible sesgo del dataset.

#### Scenario: Lista de limitaciones

- **WHEN** se cierra el análisis
- **THEN** cada limitación declarada indica cómo afecta la conclusión y qué se necesitaría para reducirla

#### Scenario: Sesgo de autoevaluación declarado

- **WHEN** se discuten las limitaciones
- **THEN** se declara que la referencia y sus puntajes fueron generados por GPT-5.4, que generador = juez y que por eso no se usan como gold standard independiente

#### Scenario: Resultado nulo

- **WHEN** una diferencia entre condiciones no se distingue de cero según el intervalo de confianza
- **THEN** se reporta como resultado nulo o no concluyente, no como una victoria de la condición con el promedio más alto
