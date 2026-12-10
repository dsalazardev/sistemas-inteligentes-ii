# Spec Delta

## Purpose

Define cómo se descarga, audita, filtra y particiona el dataset público sintético de simplificación en español, documentando su procedencia GPT-5.4, la ambigüedad de sus puntajes y el sesgo de autoevaluación, de modo que el experimento sea reproducible y no haya fuga entre entrenamiento, validación y prueba.

## ADDED Requirements

### Requirement: Descarga reproducible, licencia y procedencia

La preparación SHALL descargar el dataset desde la fuente declarada, registrar licencia, tamaño, filas, campos y hash SHA-256, y SHALL documentar que es sintético (tag del card, GPT-5.4) y que deriva de `MarcOrfilaCarreras/spanish-news` (10.2K artículos de 80 periódicos).

#### Scenario: Descarga y verificación en una sesión limpia

- **WHEN** se ejecuta la celda de descarga en una sesión limpia de Colab
- **THEN** el notebook registra la licencia Apache-2.0, las 20.387 filas, los 13 campos, el 100 % de filas en español, el tag sintético/GPT-5.4, el origen `MarcOrfilaCarreras/spanish-news` con 10.2K artículos y 80 periódicos, y el hash SHA-256 del archivo `data.jsonl`

#### Scenario: Archivo distinto al auditado

- **WHEN** el hash o el número de filas descargados no coinciden con la auditoría de referencia
- **THEN** el notebook muestra la diferencia, detiene el experimento y no continúa con un dataset distinto sin una decisión explícita

#### Scenario: Procedencia sintética declarada

- **WHEN** se revisa la ficha del dataset
- **THEN** se declara que es sintético, generado con GPT-5.4, y no se presenta como un corpus escrito o validado por personas

### Requirement: Ambigüedad del `meaning_score` y circularidad generador = juez

La preparación SHALL documentar que `meaning_score` es una estimación GPT-5.4 cuya definición operativa (rubric, escala y proceso) no está precisada en el card, y SHALL declarar que `meaning_score` y `accessibility_delta` son autoevaluaciones del mismo modelo que generó las simplificaciones.

#### Scenario: Ambigüedad documentada

- **WHEN** la auditoría o el informe describen `meaning_score`
- **THEN** declaran que el card no precisa el rubric, la escala ni el proceso de anotación, que es una estimación GPT-5.4 y que se trata como silver standard; no se interpretan diferencias pequeñas como señal fuerte

#### Scenario: Circularidad generador = juez

- **WHEN** se usan `meaning_score` o `accessibility_delta` como referencia
- **THEN** se declara que fueron generados por GPT-5.4 para evaluar simplificaciones de GPT-5.4, que pueden estar inflados y que no son un gold standard independiente

#### Scenario: No se presenta como gold

- **WHEN** se revisa el informe
- **THEN** la referencia se llama silver o GPT-5.4, nunca humana ni gold, y las conclusiones se apoyan también en métricas independientes y en la rúbrica humana

### Requirement: Auditoría de composición y calidad

La preparación SHALL auditar y reportar la composición del dataset y la distribución de `meaning_score` y `accessibility_delta`, incluyendo de forma explícita los pares descartados por el filtro (13 de 20.387).

#### Scenario: Informe de auditoría completo

- **WHEN** se ejecuta la auditoría
- **THEN** el reporte incluye las 12 categorías con sus conteos, los tres tamaños de longitud (6.811 short, 6.789 medium y 6.787 long), los 80 periódicos, el 100 % de filas en español y los valores mínimo, medio y máximo de `meaning_score` y `accessibility_delta`

#### Scenario: Pares problemáticos visibles

- **WHEN** la auditoría encuentra pares con `meaning_score` bajo o con `accessibility_delta` negativo
- **THEN** el notebook reporta el total de pares descartados (13 de 20.387), muestra al menos tres ejemplos con su categoría, su `meaning_score` y su `accessibility_delta`, y los interpreta como la cola del sesgo de autoevaluación, no como un dataset masivamente ruidoso

### Requirement: Filtro de calidad mínimo y contabilizado

La preparación SHALL aplicar el filtro de `meaning_score` y `accessibility_delta`, y SHALL reportar el resultado real: 13 de 20.387 pares descartados (0,06 %), 20.374 restantes, con desglose por regla y sensibilidad 80/90/95 como control.

#### Scenario: Conteos reales

- **WHEN** se aplica el filtro
- **THEN** la salida muestra el total inicial de 20.387, los 13 eliminados, el total final de 20.374 y el desglose de los 13 entre `meaning_score` bajo, `accessibility_delta <= 0`, duplicados y campos vacíos

#### Scenario: Sensibilidad del umbral

- **WHEN** se comparan los umbrales 80, 90 y 95
- **THEN** existe una tabla con el total resultante para cada uno, se reporta que el filtro elegido descarta solo 13 pares y se concluye que no es una limpieza masiva sino una guardia mínima

#### Scenario: El filtro no usa la prueba

- **WHEN** se revisa el orden de ejecución
- **THEN** el umbral se fija antes de construir las particiones y no se ajusta con ejemplos del conjunto de prueba

### Requirement: Particiones estratificadas y sin fuga

La preparación SHALL construir particiones con tamaños objetivo de 4.000, 500 y 1.000 ejemplos, estratificadas por `category` y con semilla 42, y SHALL garantizar que ningún `source_hash` ni par duplicado aparezca en más de una partición.

#### Scenario: Tamaños y estratificación

- **WHEN** se construyen las particiones
- **THEN** los tamaños reales no se desvían más del 2 % de los objetivos (3.920-4.080 de entrenamiento, 490-510 de validación y 980-1.020 de prueba), y la proporción de cada categoría en cada partición no se desvía más de dos puntos porcentuales de la proporción global

#### Scenario: Intersección vacía

- **WHEN** se comparan las particiones
- **THEN** la intersección de `source_hash` es vacía y no existe ningún par `(text, simplified)` repetido entre entrenamiento, validación y prueba

#### Scenario: La prueba se consulta una sola vez

- **WHEN** se revisa el flujo del notebook
- **THEN** los textos de prueba no se usan para entrenar ni para elegir el prompt, los ejemplos few-shot, el umbral de filtro o los hiperparámetros; se usan en los baselines y en la evaluación comparativa, que son evaluación y no selección

### Requirement: Muestras de evaluación fijas y reproducibles

La preparación SHALL seleccionar de la partición de prueba una muestra estratificada de 300 textos para evaluación automática y 12 textos fuente, uno por categoría, para la rúbrica humana, con semilla 42 y listas de identificadores guardadas.

#### Scenario: Muestras reproducibles

- **WHEN** se repite la selección con semilla 42
- **THEN** se obtienen exactamente los mismos identificadores de 300 textos y de 12 textos fuente

#### Scenario: La muestra de la rúbrica es subconjunto de la automática

- **WHEN** se comparan las dos listas
- **THEN** los 12 identificadores de la rúbrica pertenecen a la muestra de 300 y hay exactamente uno por categoría

#### Scenario: Referencia GPT-5.4 disponible para las 12 fuentes

- **WHEN** se construye la rúbrica
- **THEN** cada una de las 12 fuentes tiene su simplificación GPT-5.4 del dataset disponible para entrar como quinta fila ciega

#### Scenario: Tamaño insuficiente declarado

- **WHEN** una categoría no alcanza el número requerido en la muestra
- **THEN** el notebook reporta la categoría y el faltante, y no completa la muestra con ejemplos de entrenamiento o validación

### Requirement: Trazabilidad del dataset

La preparación SHALL guardar una ficha del dataset con la fuente, licencia, hash, naturaleza sintética, generador GPT-5.4, origen, conteos (20.387 iniciales y 20.374 filtrados), umbral, tamaños de partición y listas de identificadores, de modo que otra ejecución pueda reconstruir las mismas particiones.

#### Scenario: Reconstrucción por un tercero

- **WHEN** otra persona lee la ficha y repite el proceso con semilla 42
- **THEN** obtiene los mismos tamaños de partición, las mismas listas de identificadores y las mismas intersecciones vacías

#### Scenario: Artefactos guardados y referenciados

- **WHEN** termina la preparación
- **THEN** existen los CSV/JSON de auditoría, particiones y muestras, con sus conteos de filas, y el notebook los referencia por nombre
