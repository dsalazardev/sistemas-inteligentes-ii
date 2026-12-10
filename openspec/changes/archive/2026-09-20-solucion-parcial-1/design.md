# Design

## Context

El proyecto es un workspace académico (`MACHINE_LEARNING`) gestionado con `uv` (Python 3.14.7) cuyas dependencias fijadas son `numpy 2.5.2`, `scikit-learn 1.9.0`, `matplotlib 3.11.1` y `jupyterlab 4.6.3`. Contiene tres notebooks del docente parcialmente ejecutados (con salidas heredadas de otro equipo), el enunciado del parcial, y `data/`/`models/` vacías. No es un repositorio git, no tiene README útil, y el material de clase disponible en Notion es **conceptual**: fórmulas, definiciones y consejos, sin una sola línea de código ni rúbrica de calificación.

Ver `proposal.md - Why` para la motivación. Las restricciones que condicionan el diseño son: (a) el $K$-fold debe implementarse sin utilidades de partición; (b) la estandarización debe calcularse dentro de cada fold; (c) nada puede escribirse fuera de `Parcial_1/Solucion/`; (d) no se admiten dependencias nuevas; (e) el entregable es un notebook con salidas embebidas.

## Goals / Non-Goals

**Goals:**

- Un entregable único, ejecutado de punta a punta, cuyas métricas sean verificables por recálculo y cuyo pipeline no tenga fuga de información.
- Evidencia numérica (no retórica) para el análisis costo/varianza del ítem 1 y para la justificación de sobre/subajuste del ítem 2.
- Trazabilidad OpenSpec: cada requisito de las specs queda cubierto por una tarea verificable.

**Non-Goals:**

- El ítem 4 (evaluación en vivo) y cualquier material para responderlo.
- Editar, normalizar o "arreglar" los notebooks del docente (sus salidas heredadas y errores obsoletos se dejan intactos).
- Construir un paquete reutilizable, CLI, pruebas automatizadas con `pytest` o un pipeline de producción: el entregable es un notebook académico.
- Optimización de hiperparámetros más allá de lo que exige el enunciado ($k$ de K-NN y sensibilidad de $\lambda$).

## Decisions

### D1. Un único notebook frente a tres notebooks separados

`Parcial_1/Solucion/Solucion_Parcial1.ipynb` con tres módulos (ítems 1, 2, 3) más una sección de verificación. El enunciado pide "un notebook de Jupyter con código, salidas y comentarios personales" y permite ambas opciones; un solo archivo garantiza una secuencia única de ejecución (*Run All*), evita duplicar la carga de datos y hace trivial comprobar que no hay celdas fuera de orden. **Alternativa considerada:** `Item1.ipynb`, `Item2.ipynb`, `Item3.ipynb` (mejor aislamiento si un módulo se rompe, pero tres verificaciones de secuencia y estado de kernel duplicado).

### D2. Estandarización manual z-score con parámetros del fold

$\mu$ y $\sigma$ se calculan con `numpy` sobre el subconjunto de entrenamiento del fold y se aplican a train y validación. **Convención declarada:** desviación estándar poblacional (`ddof=0`), consistente con el uso de `np.std`/`np.var` en el material del curso y con la semántica de la estandarización z-score que exige el enunciado. **Alternativa considerada:** `sklearn.preprocessing.StandardScaler` ajustado por fold (correcto pero innecesario y con menos control explícito); el escalador solo se usa, en una celda de control, para comprobar que la implementación manual produce la misma transformación.

La demostración de ausencia de fuga se hace con dos pruebas: invariancia (permutar las etiquetas del fold de validación no cambia $\mu,\sigma$) y contraste contra la media global.

### D3. Partición: barajado con semilla + bloques contiguos de índices

`np.random.seed(42)` → permutación de los 100 índices → `np.array_split` en $k$ bloques. Como 100 es divisible por 2, 5 y 10, los folds tienen exactamente 50/20/10 muestras. **Alternativa considerada:** partición estratificada manual por clase (más código, y con versicolor/virginica balanceadas 50/50 y bloques de tamaño exacto el barajado simple ya produce composición cuasi-exacta). La composición por clase de cada fold se imprime en la salida para dejarlo evidenciado.

### D4. $\lambda$ del clasificador ridge: valor de referencia más barrido de sensibilidad

Evaluación principal con $\lambda = 1$ (es el valor que usa el material del curso: `RidgeClassifier(alpha=1)` en la libreta 1 del docente) y una tabla de sensibilidad con $\lambda \in \{10^{-2}, 10^{-1}, 1, 10, 100\}$ sobre las mismas particiones, para responder "¿por qué ese $\lambda$?" con datos. **Alternativa considerada:** fijar $\lambda$ sin justificar (más corto, pero deja abierta la pregunta más obvia del evaluador).

### D5. Métricas del ítem 1 calculadas a mano, con matriz de confusión en dos implementaciones

Accuracy = media de aciertos con `numpy`; matriz de confusión $2\times2$ construida con conteos booleanos por fold y promediada elemento a elemento entre folds. La matriz de un fold se contrasta además contra `sklearn.metrics.confusion_matrix` en una celda de control: las métricas no son utilidades de partición, pero construirlas a mano deja el módulo blindado frente a la restricción "sin librerías". **Varianza entre folds:** `np.var` con `ddof=0` (valor por defecto de numpy, usado en el material del curso); se reporta también la desviación estándar y se declara la convención en el texto del notebook.

**Alternativa considerada:** `accuracy_score` y `confusion_matrix` de scikit-learn directamente (más breve, pero mezcla la restricción del enunciado con utilidades de métricas y oscurece el cálculo).

### D6. Bootstrap del ítem 2: $B=1000$ con reemplazo y evaluación *out-of-bag*

Cada iteración extrae $N=150$ índices **con reemplazo**, entrena el $K$-NN sobre esa remuestra y evalúa el accuracy sobre las muestras **no seleccionadas** (OOB, ≈36.8 % de los datos). Es la definición de bootstrap que usan los apuntes de clase ("validación incorporada de fábrica", regla 63.2 %/36.8 %) y la única que evita la circularidad de evaluar sobre las muestras de entrenamiento. Se reportan media, desviación estándar e intervalo de confianza al 95 % (media $\pm 1.96\,\sigma/\sqrt{B}$) por cada $k$.

**Alternativa considerada:** el esquema de la libreta 2 del docente (remuestreo **sin** reemplazo de 80/20), que en realidad es un *hold-out* repetido y no un bootstrap; se menciona en el texto por fidelidad al material, pero no se adopta como método.

### D7. Barrido de $k$ ampliado con un punto de saturación

Barrido exigido $\{1,3,5,7,9,11,13,15\}$ más un valor de saturación $k=99$ ($\gg N/3$) que hace colapsar la predicción hacia la clase mayoritaria del vecindario. **Razón y ajuste durante la implementación:** Iris es un problema de baja complejidad y, al medir con $B=1000$, se comprobó que **la dispersión entre remuestras no discrimina entre valores de $k$** (desviaciones de 0.0220 a 0.0262 en toda la zona 3–15, del mismo orden que el piso de ruido binomial de evaluar sobre ≈55 muestras OOB). Por eso la evidencia del sobreajuste se ancló en una medición adicional incorporada al diseño final: la **brecha entre el accuracy *in-bag* (sobre la propia remuestra) y el accuracy OOB**, que cae de 0.0446 en $k=1$ a 0.0130 en $k=11$ y vuelve a crecer en $k=99$ (0.0718) ya no por memorización sino por sesgo. El punto de saturación sigue cumpliendo su función: hace visible el colapso por subajuste (accuracy OOB 0.6088 con dispersión de 0.1653). **Alternativa considerada:** quedarse solo con los impares hasta 15 (fiel al enunciado, pero sin evidencia del régimen de subajuste extremo ni del gradiente de memorización).

### D8. Sustento empírico del ítem 3

La comparativa se apoya en mediciones propias del notebook (tiempo de entrenamiento e inferencia con `time.perf_counter`, y estimación de memoria del modelo: parámetros de `coef_`/`intercept_` para ridge y Bayes, matriz de entrenamiento completa para $K$-NN) además de la teoría de clase (supuestos, $O(d^3)$ de la inversión de la Gram y su solución vía SVD, maldición de la dimensionalidad). **Casos de aplicación elegidos:** scoring de riesgo crediticio con variables correlacionadas (geométrico-ridge), clasificación de casos con baja prevalencia en salud (bayesiano, enlazando con el ejemplo de falacia de la tasa base) y clasificación de variedades/categorías de producto por características físico-químicas en el agro colombiano (basado en instancias). **Alternativa considerada:** tres ejemplos genéricos de dominio internacional (menos alineados con el requisito explícito de contexto colombiano o experiencia propia).

### D9. Ejecución y verificación automatizada del entregable

El notebook se ejecuta con `jupyter nbconvert --to notebook --execute --inplace` usando el kernel del `.venv` (`python3`). Verificación posterior por script: (a) todas las celdas de código con `execution_count` y secuencia creciente sin huecos; (b) ausencia de `KFold`/`StratifiedKFold`/`cross_val_score`/`train_test_split` verificada con **análisis AST** del código de cada celda (una comprobación por `sys.modules` no es válida: `sklearn.linear_model` importa internamente `sklearn.model_selection`); (c) hashes de los archivos originales idénticos antes y después; (d) **determinismo**: segunda ejecución completa y comparación de los valores numéricos clave extraídos de las salidas, con tolerancia $5\cdot10^{-5}$ coherente con la precisión de impresión de 4 decimales; (e) recálculo independiente de las métricas de ambos ítems. El script genera además `verificacion/reporte_verificacion.md`. **Alternativa considerada:** ejecución manual y revisión visual (no deja evidencia verificable en el reporte).

## Risks / Trade-offs

- **[La media de accuracy en Iris puede no discriminar entre $k$ pequeños y medianos]** → la evidencia de sobreajuste se ancla en la dispersión (desviación estándar/IC entre remuestras) y en el punto de saturación; se declara explícitamente en el notebook que Iris es un problema casi separable y que la media es poco sensible.
- **[Costo de cómputo del bootstrap: 9 valores de $k$ × 1000 iteraciones]** → $150\times4$ por ajuste de $K$-NN es trivial; se mide el tiempo del primer $k$ y se reporta el tiempo total por $k$ para que el lector evalúe el costo real, sin reducir $B$ (1000 está exigido).
- **[Riesgo de escribir fuera de la carpeta de solución al ejecutar el notebook]** → el notebook no escribe archivos (todas las salidas quedan embebidas) y la verificación compara hashes de los originales antes/después.
- **[Varianza con `ddof=0` frente a `ddof=1`]** → se declara la convención en el texto; la diferencia es de escala y no altera las comparaciones entre $k$.
- **[Partición no estratificada explícita]** → se mitiga imprimiendo la composición por clase de cada fold; con 50/50 y tamaños exactos, el desbalance esperado es nulo o de una muestra.
- **[Confusión heredada del material: la libreta 1 del docente evalúa el modelo sobre su propio conjunto de entrenamiento (`test=Xm`)]** → el diseño evita explícitamente ese patrón (validación real por fold) y lo señala en el texto del notebook como buena práctica.

## Open Questions

- Si conviene añadir una comparación con `StratifiedKFold` de scikit-learn como control externo de las particiones manuales (no cambia ninguna spec y puede añadirse al final del módulo 1 sin costo).
- Si el proyecto debería pasar a control de versiones (`git init`) para preservar la trazabilidad de los entregables académicos; el workspace hoy no es un repositorio y la decisión no afecta a las specs ni a las tareas.
