# Proposal

## Why

El Primer Parcial de *Sistemas Inteligentes II* (U. Caldas) exige entregar un notebook con código, salidas y comentarios personales que resuelva tres ítems evaluables: (1) validación cruzada $K$-fold **sin librerías**, comparando `GaussianNB` vs un clasificador ridge con estandarización por fold; (2) `K`-NN sobre Iris completo evaluado con *bootstrapping*; y (3) una comparativa teórica de los tres clasificadores vistos en clase. Hoy el workspace `MACHINE_LEARNING` **no contiene ninguna solución**: solo tiene el material del docente (3 notebooks parcialmente ejecutados, con salidas heredadas de otro equipo) y el enunciado. El ítem 1 exige además evitar *data leakage* — estandarizar con $\mu,\sigma$ calculados **solo** con el train de cada fold —, una regla que no está documentada en los apuntes de Notion (`estandariz*`/`leakage`: 0 ocurrencias) y que es el punto de mayor riesgo técnico del parcial.

## What Changes

- **Nuevo entregable aislado** en `Parcial_1/Solucion/`: notebook principal ejecutado de punta a punta con todas las salidas embebidas, más un `README.md` de reproducción. Cero escrituras fuera de esa carpeta.
- **Ítem 1 — $K$-Fold manual (sin `sklearn.model_selection`):** partición de índices con `numpy` puro (barajado con semilla + `np.array_split`), Iris filtrado a **versicolor vs virginica** con las **4 características**, estandarización z-score **calculada dentro de cada fold** (anti-leakage), entrenamiento de `GaussianNB` y `RidgeClassifier(alpha=λ)`, y reporte por $k \in \{2,5,10\}$ de **accuracy promedio**, **matriz de confusión promedio** y **varianza del accuracy entre folds**, con análisis del balance varianza/costo computacional.
- **Ítem 2 — $K$-NN + bootstrapping:** `KNeighborsClassifier` sobre Iris completo (3 clases, 4 características); experimento de *bootstrapping* con $B=1000$ muestras **con reemplazo**, barriendo $k \in \{1,3,5,7,9,11,13,15\}$; gráfico de accuracy media $\pm$ desviación estándar (o IC) vs $k$, y análisis justificado de sobreajuste (alta varianza) vs subajuste (alto sesgo) con el $k$ óptimo.
- **Ítem 3 — Comparativa teórica:** sección en Markdown dentro del notebook con matriz de los tres clasificadores frente a los tres criterios exigidos (suposiciones, requerimientos de cómputo/memoria, comportamiento con la dimensionalidad) y un **caso realista colombiano** por clasificador.
- **Reproducibilidad:** semillas fijas (`np.random.seed(42)`), versiones fijadas por `uv.lock`, y notebook reiniciado y ejecutado en orden (*Run All*) para descartar estados fuera de secuencia.
- **Ítem 4 excluido** (evaluación en vivo, no entregable).
- **Herramientas:** se inicializa el root de OpenSpec en el proyecto (`openspec/`) para dar trazabilidad spec → tareas → implementación de este trabajo.

## Capabilities

### New Capabilities

- `kfold-validacion`: partición $K$-fold manual con `numpy`, estandarización z-score calculada por fold (sin fuga de información entre train y validación) y reporte comparativo de `GaussianNB` vs `RidgeClassifier` para $k \in \{2,5,10\}$ con las tres métricas exigidas.
- `clasificacion-knn-bootstrap`: clasificación $K$-NN multinomial sobre Iris con evaluación por *bootstrapping* ($B=1000$, con reemplazo), barrido del número de vecinos $k$ y curva de desempeño con dispersión que evidencie las zonas de sobreajuste y subajuste.
- `comparativa-clasificadores`: informe comparativo de los tres enfoques (geométrico-ridge, bayesiano y basado en instancias) según suposiciones, costo computacional y comportamiento en alta dimensionalidad, con un caso de aplicación realista por modelo.
- `entregables-reproducibles`: el entregable vive exclusivamente en `Parcial_1/Solucion/`, con semillas fijas, salidas embebidas y ejecución completa del notebook verificada, sin modificar el material original del docente.

### Modified Capabilities

<!-- Ninguna: el proyecto no tiene specs previas (openspec/specs está vacío). -->

## Impact

- **Archivos nuevos:** `openspec/` (root OpenSpec del proyecto), `Parcial_1/Solucion/Solucion_Parcial1.ipynb`, `Parcial_1/Solucion/README.md`.
- **Archivos intocados (requisito explícito):** `Parcial_1/1 - Introducción al aprendizaje de máquina.ipynb`, `Parcial_1/2 - Clasificadores_generativos y validación.ipynb`, `Parcial_1/3 - Inferencia bayesiana.ipynb`, `Parcial_1/Parcial1.{md,pdf}`, `Parcial_1.zip`, `1 - Introducción al aprendizaje de máquina versión estudiantes.ipynb`, `data/`, `models/`.
- **Dependencias:** ninguna nueva. Se usan solo las ya instaladas y fijadas en `uv.lock` (`numpy`, `scikit-learn`, `matplotlib`, `jupyterlab`), consistente con la regla del proyecto de no introducir dependencias sin justificación.
- **Entorno:** Python 3.14.7 (`.venv` gestionado por `uv`); el notebook se ejecuta con el kernel del propio `.venv`.
- **Costo de cómputo:** $10^3$ iteraciones de bootstrap × 8 valores de $k$ sobre 150 muestras ⇒ segundos por configuración; el ítem más costoso es el 2 por el número de ajustes, no por el tamaño de datos.
