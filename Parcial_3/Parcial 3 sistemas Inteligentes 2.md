# Sustentación tercer examen parcial — Sistemas Inteligentes II

**Docente:** Jorge Alberto Jaramillo Garzón
**Universidad:** Universidad de Caldas
**Curso:** Sistemas Inteligentes II
**Documento de origen:** `Parcial 3 sistemas Inteligentes 2.pdf`

---

## Estructura del documento

| Elemento | Cantidad |
|---|---|
| Secciones numeradas | 3 |
| Tareas prácticas (viñetas) | 6 (2 por sección) |
| Preguntas de explicación | 9 (3 por sección) |

Cada sección sigue el mismo patrón: una instrucción general que remite a un punto del parcial, dos tareas prácticas con viñetas, y un bloque **Explique:** con tres preguntas conceptuales.

Las tres secciones remiten a los tres puntos del parcial, es decir, cada una trabaja sobre el conjunto de datos de su propio ítem.

---

## 1) Escalamiento y redundancia en la selección de características

En el punto 1 del parcial se aplicó selección secuencial hacia adelante (SFS), utilizando criterios tipo filtro (*filter*) y tipo envolvente (*wrapper*). Modifique el experimento para analizar el efecto del escalamiento y de la redundancia de las características:

- Repita la selección de características mediante ambos criterios, comparando los resultados obtenidos con y sin escalamiento de las variables.
- Agregue una característica redundante, construida como una combinación lineal de dos características originales. Repita la selección y compare los subconjuntos seleccionados y el desempeño del clasificador K-NN.

**Explique:**

- ¿Por qué el escalamiento de las variables puede afectar de manera diferente los resultados de ambos criterios de selección?
- ¿Por qué una característica relevante para la clasificación no necesariamente debe pertenecer al subconjunto final de características seleccionadas?
- ¿Por qué los métodos tipo filtro y tipo envolvente pueden seleccionar diferentes subconjuntos de características?

---

## 2) Número de árboles y selección aleatoria de características

En el punto 2 del parcial se entrenó un árbol de decisión usando CART y se comparó su desempeño con el de Random Forest. Modifique el experimento para analizar el efecto del número de árboles y de la selección aleatoria de características:

- Entrene modelos Random Forest utilizando diferentes valores del número de árboles (`n_estimators`). Compare el desempeño y el tiempo de entrenamiento de los modelos obtenidos.
- Repita el experimento modificando el número de características candidatas en cada división (`max_features`). Compare los resultados entre sí y con los obtenidos mediante CART, utilizando las mismas particiones de validación cruzada.

**Explique:**

- ¿Por qué aumentar el número de árboles en Random Forest no necesariamente conduce a un mejor desempeño?
- ¿Qué efecto tiene la selección aleatoria de características sobre la diversidad de los árboles y la capacidad de generalización del modelo?
- ¿Por qué Random Forest no necesariamente supera el desempeño de un árbol CART individual?

---

## 3) Sensibilidad de los métodos de agrupamiento a valores atípicos

En el punto 3 del parcial se compararon cuatro métodos de agrupamiento: clustering jerárquico, K-medias, clustering espectral y DBSCAN. Modifique el experimento para analizar la sensibilidad de los métodos a la presencia de valores atípicos:

- Introduzca de manera controlada un conjunto de valores atípicos en la base de datos y repita el agrupamiento mediante los cuatro métodos, conservando inicialmente los hiperparámetros utilizados en el experimento original.
- Compare los agrupamientos obtenidos antes y después de introducir los valores atípicos, utilizando el criterio J₄ y la métrica interna adicional empleada en el parcial, cuando sean aplicables. Especifique cómo se manejan las muestras identificadas como ruido por DBSCAN.

**Explique:**

- ¿Cuál de los métodos resultó más sensible a la presencia de valores atípicos y por qué?
- ¿Cómo se relaciona la sensibilidad a los valores atípicos con los principios de funcionamiento de cada algoritmo de agrupamiento?
- ¿Por qué un método capaz de identificar muestras como ruido no necesariamente obtiene mejores valores en las métricas internas de clustering?

---

## Trazabilidad de la transcripción

- **Origen:** `Parcial 3 sistemas Inteligentes 2.pdf`, 227.975 bytes, 1 página.
- **Naturaleza del PDF:** imagen escaneada. Generado con *3-Heights Image to PDF Converter 4.12.26.3* y procesado con *iLovePDF*. Contiene **una sola imagen de 1262 × 1650 px y cero caracteres de capa de texto**, por lo que fue necesario leerla con reconocimiento visual.
- **Método:** extracción de la imagen incrustada (`X0.jpg`, 239.712 bytes) y transcripción visual en dos pasadas —página completa, luego mitad superior y mitad inferior a resolución original— para verificar la fidelidad.
- **Criterio de transcripción:** el texto es literal. Lo único adaptado a Markdown es la jerarquía de títulos, el resaltado en negrita de **Explique:** y el uso de comillas invertidas para `n_estimators` y `max_features`. La cursiva de *filter* y *wrapper* se conserva tal como aparece en el original.
- **Forma del criterio:** en el documento el criterio de separabilidad aparece escrito como **J₄**, con el 4 en subíndice. La frase exacta es «cuando sean aplicables».
