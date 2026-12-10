# Spec Delta

## Purpose

Define cómo se mide la calidad de una simplificación en tres familias complementarias —fidelidad, legibilidad y cumplimiento—, cómo se incorpora la referencia GPT-5.4 como silver standard, cómo se agrega la rúbrica humana y cómo se estima la incertidumbre para comparar condiciones.

## ADDED Requirements

### Requirement: Fidelidad con referencia GPT-5.4 (silver standard) y métrica propia

La evaluación SHALL reportar el `meaning_score` del par original→simplificación GPT-5.4 como referencia externa silver, SHALL documentar la ambigüedad de su definición y SHALL calcular una métrica propia de fidelidad que verifique conservación de cifras, fechas y nombres, ausencia de datos añadidos, proporción de longitud y solapamiento de contenido.

#### Scenario: Dos señales de fidelidad

- **WHEN** se evalúa una salida
- **THEN** el resultado incluye el `meaning_score` de la referencia GPT-5.4 y los componentes de la métrica propia, y el resumen reporta ambas señales por separado

#### Scenario: La métrica propia no es el `meaning_score`

- **WHEN** se revisa el cálculo de fidelidad
- **THEN** la métrica propia se obtiene del texto original y de la salida, y sus componentes están enumerados; no es una copia ni una transformación directa del `meaning_score` GPT-5.4

#### Scenario: Datos añadidos detectados

- **WHEN** una salida introduce una cifra, fecha o nombre que no aparece en el original
- **THEN** el texto se marca con `agrega_datos=True` y el caso se lista entre los errores de fidelidad

#### Scenario: Circularidad generador = juez declarada

- **WHEN** el informe usa `meaning_score` o `accessibility_delta`
- **THEN** declara que ambos son autoevaluaciones de GPT-5.4 sobre simplificaciones generadas por GPT-5.4, que no son un gold standard independiente y que las conclusiones no se apoyan solo en ellos

#### Scenario: Ambigüedad del `meaning_score` documentada

- **WHEN** se describe el `meaning_score` en la auditoría o en el informe
- **THEN** se declara que el card no precisa con exactitud el rubric, la escala ni el proceso de anotación, que es una estimación GPT-5.4 y que se trata como silver; no se interpretan diferencias pequeñas como señal fuerte

### Requirement: Legibilidad con índices estándar de español

La evaluación SHALL calcular Szigriszt-Pazos y Fernández-Huerta con un contador de sílabas declarado, además de palabras por frase y porcentaje de frases de más de 15 palabras, y SHALL aplicar la misma función a todas las condiciones y a la referencia GPT-5.4.

#### Scenario: Fórmulas y reglas compartidas

- **WHEN** se revisa el módulo de legibilidad
- **THEN** las dos fórmulas están escritas, el contador de sílabas y el separador de frases están declarados, y la misma función se aplica a las cuatro condiciones y a la referencia GPT-5.4

#### Scenario: Referencia GPT-5.4 separada

- **WHEN** se presenta la tabla de legibilidad
- **THEN** el texto original y la simplificación GPT-5.4 del dataset aparecen en filas separadas, como referencia silver, y no se cuentan como condiciones experimentales

#### Scenario: Comparación válida

- **WHEN** se comparan las condiciones
- **THEN** todas usan el mismo contador de palabras y el mismo tratamiento de signos, y ninguna condición cambia la fórmula para favorecer su resultado

### Requirement: Cumplimiento heurístico de la reescritura

La evaluación SHALL calcular un indicador de cumplimiento por texto que combine frases cortas, ausencia de jerga declarada, conservación de datos, no adición de datos y proporción de longitud, y SHALL reportar el porcentaje de textos que cumplen por condición y por la referencia GPT-5.4.

#### Scenario: Criterios explícitos

- **WHEN** se revisa el indicador de cumplimiento
- **THEN** cada criterio y su umbral están enumerados, y un texto se marca como cumplido solo si satisface todos los criterios

#### Scenario: Porcentaje por fila

- **WHEN** se resume el cumplimiento
- **THEN** existe una fila por cada una de las cuatro condiciones y por la referencia GPT-5.4, con el porcentaje de textos que cumplen y el número absoluto

### Requirement: Calibración del umbral de solapamiento 0,15

La evaluación SHALL calibrar el umbral `solape_contenido >= 0,15` en una partición distinta de la prueba, con pares de referencia GPT-5.4 como positivos y corrupciones controladas como negativos, y SHALL reportar el umbral elegido, la separación y su estabilidad antes de usarlo como criterio duro.

#### Scenario: Calibración antes de la prueba

- **WHEN** se calibra el umbral
- **THEN** se usan validación o entrenamiento, nunca la prueba, y se reportan las distribuciones de `solape_contenido` para positivos y negativos

#### Scenario: Umbral estable

- **WHEN** 0,15 separa de forma estable los pares de referencia de las corrupciones
- **THEN** se usa como compuerta dura de `mantiene_contenido` y se reporta el umbral elegido, la tasa de verdaderos positivos, la de falsos positivos y su intervalo por bootstrap

#### Scenario: Umbral inestable

- **WHEN** las distribuciones se solapan o el umbral no es estable
- **THEN** 0,15 no se usa como compuerta dura: `solape_contenido` se reporta de forma continua, `mantiene_contenido` se excluye del compuesto y la fidelidad semántica se apoya en la rúbrica humana

#### Scenario: Sensibilidad del umbral

- **WHEN** se reporta la calibración
- **THEN** se incluye una tabla con al menos 0,10, 0,15 y 0,20, el número de textos que cada uno clasifica y la decisión de usar o no la compuerta

### Requirement: Rúbrica humana 0-2 sobre una muestra equilibrada

La evaluación SHALL aplicar una rúbrica humana de 0 a 2 en simplicidad, fidelidad y naturalidad a 12 textos fuente × cinco filas —las cuatro condiciones y la referencia GPT-5.4—, para un total de 60 filas, con etiquetas de condición y referencia ocultas y orden barajado.

#### Scenario: 60 filas ciegas

- **WHEN** se genera la hoja de rúbrica
- **THEN** contiene 60 filas, no muestra la columna de condición ni una columna de referencia, y existe una clave separada que asocia cada `rating_id` con su fila, incluida `referencia_gpt54`

#### Scenario: La referencia GPT-5.4 es una fila más

- **WHEN** se construye la muestra
- **THEN** las 12 simplificaciones GPT-5.4 del dataset se incluyen como filas ciegas, no se muestran como respuesta correcta y no se cuentan como una quinta condición experimental

#### Scenario: Anclajes de la rúbrica

- **WHEN** el evaluador abre la hoja
- **THEN** las tres dimensiones tienen descritos los niveles 0, 1 y 2, y cada fila muestra el texto original y la salida a evaluar; la fidelidad se juzga contra el original, no contra la referencia GPT-5.4

#### Scenario: Resultados por fila

- **WHEN** se une la hoja puntuada con la clave
- **THEN** se reportan las medias de las cuatro condiciones y de la referencia GPT-5.4, se contrasta la calificación humana de la referencia con su `meaning_score` y se discute si el modelo iguala o supera a la referencia; la hoja cruda queda guardada sin modificar

#### Scenario: Un solo evaluador declarado

- **WHEN** la rúbrica la completa una sola persona
- **THEN** el informe lo declara como limitación; si hay más de un evaluador, reporta el acuerdo entre ellos

### Requirement: Agregación e incertidumbre

La evaluación SHALL reportar media, mediana y desviación estándar por condición y por la referencia GPT-5.4, y SHALL estimar intervalos de confianza pareados al 95 % para las diferencias contra el baseline zero-shot, con bootstrap de 1.000 remuestras y semilla 42.

#### Scenario: Tabla resumen

- **WHEN** se agregan las métricas
- **THEN** cada condición y la referencia GPT-5.4 tienen media, mediana y desviación estándar para las métricas principales, y la tabla declara la unidad de cada una

#### Scenario: Bootstrap reproducible

- **WHEN** se repite el bootstrap con semilla 42
- **THEN** se obtienen los mismos intervalos; el remuestreo es pareado por identificador de texto y el intervalo incluye cero cuando la diferencia es nula

#### Scenario: No se reporta solo el promedio

- **WHEN** se presentan los resultados
- **THEN** al menos una figura o tabla muestra la dispersión o el intervalo de confianza, no únicamente el promedio

### Requirement: Comparabilidad y manejo de salidas inválidas

La evaluación SHALL usar la misma tokenización, el mismo contador de palabras y el mismo tratamiento de salidas vacías o truncadas en las cuatro condiciones y en la referencia GPT-5.4, y SHALL declarar cualquier salida descartada en lugar de eliminarla en silencio.

#### Scenario: Misma función para todas las filas

- **WHEN** se calculan las métricas
- **THEN** la misma función recibe los mismos tipos de argumentos y el mismo preprocesamiento para las cuatro condiciones y la referencia GPT-5.4

#### Scenario: Salidas inválidas declaradas

- **WHEN** una salida está vacía, repite el original o queda truncada
- **THEN** se cuenta en una fila separada, se marca en el CSV por texto y se reporta su porcentaje, sin borrarla del denominador

#### Scenario: Trazabilidad por texto

- **WHEN** se revisa el CSV de métricas
- **THEN** existe una fila por condición o referencia y por identificador de texto, con las banderas de salida inválida y los componentes de fidelidad

### Requirement: Análisis de errores

La evaluación SHALL clasificar los errores en una taxonomía declarada (omisión, adición, cambio de sentido, copia sin simplificar, español roto, truncamiento y rechazo) y SHALL presentar al menos tres ejemplos con original, referencia GPT-5.4 y salidas.

#### Scenario: Taxonomía y conteo

- **WHEN** se analizan los errores
- **THEN** cada tipo de error tiene una definición y un conteo por condición, y los conteos son coherentes con las banderas del CSV

#### Scenario: Ejemplos comparativos

- **WHEN** se presentan los errores
- **THEN** al menos tres ejemplos muestran el original, la referencia GPT-5.4 y las salidas de las condiciones, y cada uno está etiquetado con su tipo de error

#### Scenario: Errores no ocultos

- **WHEN** se eligen los ejemplos
- **THEN** el análisis incluye los peores casos según las métricas, no solo los mejores, y explica qué falló en cada uno
