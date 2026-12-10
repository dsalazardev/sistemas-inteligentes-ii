# Design

## Context

Ver `proposal.md — Why` para la motivación. Este documento fija las decisiones técnicas que las specs dejan abiertas.

Estado actual, verificado leyendo y ejecutando los archivos:

- `Parcial_3/` contiene el enunciado (1 página, 3.806 caracteres, sin imágenes) y los tres notebooks del docente: `7 - Selección_características`, `8 - Decision_Trees` y `10 - Clustering`.
- El notebook de entrega tiene **una sola celda**: el snippet autogenerado por UCI, ejecutado en un entorno Linux con Python 3.13 (`/usr/local/lib/python3.13/dist-packages`), ajeno al `.venv` del proyecto (Windows, Python 3.14.7). Descarga el dataset por red.
- `Parcial_3/data/ionosphere/` ya contiene el release original de Ionosphere (`Index`, `ionosphere.data`, `ionosphere.names`), con `ionosphere.zip` al lado, en `Parcial_3/data/`. Verificado idéntico al CSV oficial de la API de UCI: 351×35, `allclose(atol=0)`, mismo orden de etiquetas, `sha256 46d52186…`.
- Los notebooks del docente están a medio ejecutar: `7` tiene 9 de 12 celdas ejecutadas, `8` tiene 5 de 8 y una celda con `ValueError`, `10` tiene 13 de 16.

Restricciones:

- Sin dependencias nuevas: `numpy`, `pandas`, `scikit-learn`, `scipy` y `matplotlib` ya están en `pyproject.toml` y `uv.lock`.
- El material del docente y los datasets importados son intocables.
- El notebook debe correr sin red desde el `.venv` del proyecto.

## Goals / Non-Goals

**Goals:**

- Un notebook único, ejecutado de punta a punta, con los tres módulos del enunciado y uno de sustentación.
- Que cada procedimiento herede la corrección de los defectos verificados en el código del docente, no copiado.
- Que la comparación entre estrategias sea pareada y la estimación de desempeño sea honesta.

**Non-Goals:**

- No se reescriben ni se corrigen los notebooks del docente: se citan y se documenta qué se corrigió.
- No se toca `Parcial_1/` ni `Parcial_2/`.
- No se monta una suite de verificación automatizada como la del Parcial 1; ver la decisión D11.
- No se cubre el módulo de sustentación: el ítem 4 se resuelve en clase y el notebook solo lo encuadra en una celda, sin respuestas escritas. Lo que se sustenta es el procedimiento de los módulos 1 a 3, documentado celda por celda.

## Decisions

### D1 — Tres conjuntos de datos, uno por ítem

Ionosphere (id 52) para el ítem 1, Car Evaluation (id 19) para el ítem 2 y Glass Identification (id 42) para el ítem 3.

Criterio: el enunciado repite "escoger una base de datos" en los tres ítems y además exige un tipo distinto en cada uno (numérica; categórica, numérica o mixta; apta para no supervisado).

- **Ionosphere**: 351×34, binaria, 0 nulos. Su valor es que la línea base deja margen real. Medido con partición barajada y estratificada: 1-NN 0.8575, 5-NN 0.8404. Con la selección baja a 3 características y sube a 0.9259 (envolvente) y 0.8917 (filtro).
- **Car Evaluation**: 1728×6, seis variables ordinales, cuatro clases. Su valor es que el sobreajuste y la poda **sí** producen efecto medible: profundidad 0.7002 (d=1) a 0.9763 (sin límite) con entrenamiento llegando a 1.0000, y poda de 92 a 4 hojas.
- **Glass**: 214×9, seis clases solapadas y desbalanceadas (76/70/29/17/13/9). Su valor es que los cuatro métodos **discrepan**, que es lo que el enunciado premia, y que n=214 y p=9 hacen viables el espectral (O(n³)) y DBSCAN.

Alternativas descartadas: WDBC para el ítem 1 (ya está en `data/`, pero 5-NN da 0.9631: no hay margen en desempeño, solo en dimensionalidad); Mushroom para el ítem 2 (accuracy 1.0, no hay poda que analizar); Wine y Seeds para el ítem 3 (demasiado separables: los cuatro métodos coinciden). Se descartaron también los conjuntos con más de 5.000 instancias o más de 60 variables, donde el SFS envolvente o el clustering espectral dejan de ser viables en el equipo del estudiante.

### D2 — Carga local con respaldo remoto declarado

El notebook lee `Parcial_3/data/` y no descarga nada. Si el archivo no existe, aborta con un mensaje que indica de dónde obtenerlo. El snippet de `ucimlrepo` se elimina.

Razón: reproducibilidad sin red y coherencia con el `.venv` del proyecto. `ucimlrepo` sigue declarado en `pyproject.toml` y no se retira.

### D3 — Partición barajada y estratificada, con semilla fija

Toda estimación usa partición aleatoria estratificada con semilla constante. Se reemplaza el esquema del docente, que asigna pliegues con `i mod 10` sin barajar.

Evidencia del defecto: sobre Ionosphere ese esquema produce pliegues con priori distinta (g=25/b=10 en unos, g=19/b=16 en otros). Y el archivo está **ordenado por clase**: las filas 250 a 350 son 99 `g` y 2 `b`, frente a las primeras 250, que están balanceadas.

Consecuencia documentada: el `.names` reporta 92.1 % para el vecino más cercano. Ese valor se reproduce (0.9205) solo con el corte del paper —primeras 200 muestras como entrenamiento y las 151 últimas como prueba—, donde el conjunto de prueba queda 82 % clase mayoritaria. Con partición estratificada honesta el mismo clasificador da 0.8575. El notebook reporta ambas cifras y explica la diferencia.

### D4 — El SFS se usa como orden, no como punto de parada

El procedimiento del docente detiene la búsqueda cuando el criterio deja de mejorar. Sobre Ionosphere eso produce resultados degenerados, verificados ejecutando su código tal cual:

| Criterio | Resultado con las 34 columnas | Resultado sin la columna degenerada |
|---|---|---|
| 1 | 33 características | 33 de 33 (no reduce) |
| 2 | `LinAlgError: Singular matrix` | 33 de 33 (no reduce) |
| 3 | `[]` vacío, sin excepción | 33 de 33 (no reduce) |
| 4 | `[]` vacío, sin excepción | 1 característica (para de inmediato) |

Decisión: conservar el orden de incorporación como familia anidada y elegir el tamaño m por validación cruzada, evaluando la curva de desempeño contra m. Así el criterio de parada deja de ser una propiedad del algoritmo y pasa a ser una decisión medida.

Alternativa considerada: reescribir el SFS desde cero. Se descarta porque la comparación contra el código del docente es material directo de sustentación.

### D5 — La columna de varianza nula se excluye, y se distingue su efecto

`Attribute2` de Ionosphere tiene desviación estándar cero. Se excluye antes de cualquier criterio.

Precisión que debe quedar escrita en el notebook: excluirla **no cambia** el desempeño del clasificador de vecinos más cercanos, porque una columna constante aporta cero a la distancia euclídea (medido: 0.8575 con y sin ella). Lo que cambia es la existencia de los criterios: la vuelve singular a `SW` y hace que `J₄` evalúe 0/0. La justificación es numérica, no de desempeño.

### D6 — Codificación ordinal explícita para Car Evaluation

Las seis variables de Car Evaluation son ordinales (`vhigh > high > med > low`, `5more` como máximo de puertas, `more` como máximo de ocupantes). Se codifican preservando el orden. No se usa one-hot: destruiría la jerarquía y obligaría al árbol a reconstruirla con más profundidad.

### D7 — Accuracy acompañado de métricas macro en Car Evaluation

La clase `unacc` es el 70.02 % del conjunto, y con `max_depth=1` el modelo obtiene exactamente 0.7002: predice solo esa clase. Por tanto el módulo reporta accuracy, F1 macro y matriz de confusión, y declara la línea base trivial. Sin esto, el ítem se puede aprobar con un modelo inútil.

### D8 — Etiquetas y columnas de identificación saneadas antes de agrupar

Glass etiqueta sus clases como `{1, 2, 3, 5, 6, 7}`: falta la 4. El cálculo de `J₄` del docente resta uno a las etiquetas y luego indexa por posición, de modo que busca la clase 3 y falla. Se recodifican las etiquetas a índices contiguos.

Además, la primera columna de Glass (`Id_number`) y la de WDBC (`ID`) son identificadores con escala muy superior a la de las variables: se excluyen antes de calcular cualquier distancia.

### D9 — El ruido de DBSCAN no entra en las métricas

DBSCAN etiqueta como `-1` los puntos que no asigna. Al agrupar por esa etiqueta, un grupo de un solo punto produce una covarianza no definida y `J₄` se vuelve `NaN` sin avisar. Se calculan las métricas sobre los puntos asignados y el ruido se reporta como un porcentaje aparte, con su propio renglón en la tabla.

### D10 — J₄ nunca se compara solo

`J₄` crece con el número de grupos y no tiene cota superior, así que comparar cuatro métodos con distinta cardinalidad favorece al que más grupos produce. Cada valor de `J₄` se reporta junto a su número de grupos y acompañado de una métrica interna adicional, con las celdas no aplicables declaradas.

### D11 — Verificación ligera: hashes y README, sin suite automatizada

Se registran los hashes de los cinco archivos intocables del parcial y se documenta el entorno y los comandos en un `README.md`. No se construye un `checks.py`.

Razón: el Parcial 1 montó una suite de 16 KB y un reporte que certificaba "TODO OK" sobre un notebook que después fue renombrado y editado; hoy ese reporte describe un archivo que ya no existe. La suite no evitó la desincronización. Un archivo de hashes y un README cumplen la misma función verificable sin crear documentación que envejezca mal.

### D12 — Un solo conjunto de prueba, consultado una vez

En el ítem 1 el conjunto de prueba se aparta antes de cualquier decisión, el tamaño m se elige con validación cruzada sobre el entrenamiento y la prueba se evalúa una única vez al final. Es la corrección explícita del sesgo de selección que se sustentó en el Parcial 2.

## Risks / Trade-offs

- **El enunciado puede exigir una sola base de datos para los tres ítems** → Se adopta la lectura de tres bases por la repetición literal en cada ítem. Si el docente exige una sola, las capacidades no cambian: solo los conjuntos del diseño, y el ítem 3 requeriría un conjunto que además sirva para clasificar.
- **Los conjuntos de los ítems 2 y 3 aún no están importados** → Se importan con el mismo esquema que Ionosphere antes de escribir esos módulos; el notebook falla con un mensaje claro si faltan.
- **El SFS envolvente puede volverse lento con más variables** → Medido sobre Ionosphere: 23,3 s con 33 características y 10 pliegues. Se fija un techo de 60 variables para el conjunto del ítem 1.
- **Glass tiene clases de 9 y 13 muestras** → Las métricas de calidad pueden volverse inestables con grupos pequeños. Se reporta el tamaño de cada grupo junto a su valor.
- **La celda de Colab existente se reemplaza** → Se pierde el historial de esa ejecución, que de todos modos ocurría en un entorno distinto al del proyecto. El notebook nuevo se ejecuta íntegro en el `.venv`.
- **La sustentación oral vale 2.0 de 5.0** → El módulo 4 solo deja respuestas razonadas; la defensa en vivo no se puede automatizar.

## Open Questions

- Si el docente acepta tres bases distintas o exige una sola para los tres ítems.
- Si la sustentación del tercer parcial se apoya en el notebook o en un documento aparte, como ocurrió con los PDF y DOCX marcados "Anterior" de los parciales 1 y 2.
