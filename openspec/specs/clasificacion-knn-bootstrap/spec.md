# clasificacion-knn-bootstrap Specification

## Purpose

Define la evaluación del clasificador $K$-NN sobre el conjunto Iris completo mediante remuestreo bootstrap, con el fin de estimar cómo varía su desempeño y su estabilidad a medida que aumenta el número de vecinos y de identificar los regímenes de sobreajuste y subajuste.

## Requirements

### Requirement: Clasificador K-NN sobre Iris completo

La solución SHALL entrenar un clasificador de $K$ vecinos más cercanos sobre las 150 muestras de Iris usando las 4 características y las **3 clases**, sin submuestreo ni filtrado de clases.

#### Scenario: Configuración multinomial
- **WHEN** se prepara el experimento de vecinos cercanos
- **THEN** la matriz de características tiene forma $150 \times 4$ y las etiquetas contienen las tres clases con 50 muestras cada una

### Requirement: Experimento de bootstrapping con reemplazo

La evaluación SHALL realizarse por *bootstrapping*: $B = 1000$ iteraciones independientes en las que se extraen $N$ índices **con reemplazo** del conjunto de entrenamiento (mismo tamaño que el original), se ajusta el clasificador sobre esa remuestra y se mide su accuracy sobre las muestras que no fueron seleccionadas. El procedimiento SHALL repetirse para cada valor de $k$ del barrido y reportar, por cada $k$: accuracy media, desviación estándar entre iteraciones e intervalo de confianza al 95 %.

#### Scenario: Remuestreo efectivamente con reemplazo
- **WHEN** se inspecciona una remuestra generada por el experimento
- **THEN** su tamaño es igual al del conjunto de entrenamiento y contiene índices repetidos y ausentes respecto al conjunto original

#### Scenario: Métricas agregadas por vecino evaluado
- **WHEN** finaliza el barrido de vecinos
- **THEN** existen valores de accuracy media, desviación estándar e intervalo de confianza al 95 % para cada $k$ evaluado, calculados sobre las 1000 iteraciones

### Requirement: Barrido del número de vecinos

El barrido SHALL cubrir $k \in \{1,3,5,7,9,11,13,15\}$ e SHALL incluir además al menos un valor de saturación ($k \ge N/2$) que permita evidenciar el régimen de subajuste extremo del clasificador.

#### Scenario: Cobertura del barrido
- **WHEN** se revisan los valores de $k$ evaluados
- **THEN** están presentes los ocho valores impares entre 1 y 15 y al menos un valor de saturación mayor o igual a la mitad del tamaño del conjunto de datos

### Requirement: Curva de desempeño versus número de vecinos

La solución SHALL producir una figura con `matplotlib` que enfrente el número de vecinos $k$ contra el desempeño medio del clasificador, con banda o barras de dispersión, ejes rotulados, leyenda clara y anotación de los valores numéricos, de modo que la figura sea legible e interpretable de forma autónoma.

#### Scenario: Figura autónoma
- **WHEN** se observa la figura generada
- **THEN** incluye título, rótulos de ambos ejes, leyenda que identifica la serie y su dispersión, y el marcado explícito de las zonas de sobreajuste y subajuste

### Requirement: Conclusión justificada sobre el número de vecinos

La solución SHALL concluir cuál valor de $k$ produce un mejor compromiso entre sesgo y varianza, señalando explícitamente qué valores de $k$ producen sobreajuste y cuáles subajuste, justificándolo con ejemplos concretos de las gráficas obtenidas.

#### Scenario: Justificación con evidencia gráfica
- **WHEN** se lee la conclusión del experimento
- **THEN** cada afirmación sobre sobreajuste o subajuste referencia un valor de $k$ concreto y el comportamiento observado en la figura para ese valor
