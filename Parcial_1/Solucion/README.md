# Solución del Primer Parcial — Sistemas Inteligentes II

Carpeta de entregables del **Parcial 1** (Sistemas Inteligentes II, Universidad de Caldas).
Resuelve los ítems **1, 2 y 3** del enunciado (`Parcial_1/Parcial1.pdf`). El ítem 4 es una
evaluación presencial en clase y no se incluye.

## Contenido de la carpeta

| Archivo | Descripción |
|---|---|
| `Solucion_Parcial1.ipynb` | **Entregable principal.** Notebook con los tres módulos (K-fold manual anti-leakage, K-NN con bootstrapping OOB y comparativa teórica) ejecutado de punta a punta, con todas las salidas y figuras embebidas |
| `README.md` | Este documento: entorno, reproducción y reglas de la entrega |
| `verificacion/linea_base_hashes.txt` | SHA-256, tamaño y fecha de los archivos originales del curso (evidencia de que no se modificaron) |
| `verificacion/checks.py` | Suite de verificación automatizada (hashes, patrones prohibidos por AST, secuencia de ejecución, recálculo independiente, determinismo) |
| `verificacion/reporte_verificacion.md` | Resultado de la última ejecución completa de la suite |
| `verificacion/evidencia_runA.ipynb` | Notebook de la ejecución anterior usada como referencia en la prueba de determinismo |
| `verificacion/build_notebook.py` | Generador del notebook (procedencia del entregable; no forma parte de lo evaluado) |

## Entorno requerido

- Python **3.14.7** gestionado con **uv** (`.venv` del proyecto, ver `pyproject.toml` / `uv.lock`).
- Dependencias: `numpy 2.5.2`, `scikit-learn 1.9.0`, `matplotlib 3.11.1`, `jupyterlab 4.6.3`
  (ninguna dependencia nueva respecto a lo ya fijado en `uv.lock`).

## Reproducción

Desde la raíz del proyecto (`MACHINE_LEARNING`):

```bash
# 1) ejecutar el notebook completo y guardar las salidas
uv run jupyter nbconvert --to notebook --execute --inplace "Parcial_1/Solucion/Solucion_Parcial1.ipynb"

# 2) (opcional) abrirlo de forma interactiva
uv run jupyter lab "Parcial_1/Solucion/Solucion_Parcial1.ipynb"

# 3) correr la suite de verificación
uv run python "Parcial_1/Solucion/verificacion/checks.py" \
    --prev "Parcial_1/Solucion/verificacion/evidencia_runA.ipynb"
```

En Windows también funciona invocando directamente el intérprete del entorno:
`.venv/Scripts/python.exe -m jupyter nbconvert ...` y `.venv/Scripts/python.exe Parcial_1/Solucion/verificacion/checks.py`.

**Reproducibilidad.** Todos los procesos aleatorios usan la semilla `SEED = 42`. Dos ejecuciones
consecutivas producen exactamente las mismas métricas; la suite lo verifica comparando los valores
extraídos de dos corridas (los tiempos de cómputo son la única magnitud que varía, por ser
mediciones del equipo).

## Reglas de la entrega (verificadas)

1. **Aislamiento.** Todo el código nuevo vive en `Parcial_1/Solucion/`. Los archivos del docente
   (`Parcial_1/1..3 *.ipynb`, `Parcial1.md`, `Parcial1.pdf`), el zip y el notebook de la raíz
   **no se modifican**: sus hashes están registrados y `checks.py` los revalida.
2. **Sin librerías de partición.** El $K$-fold se construye con `numpy`; no se usan `KFold`,
   `StratifiedKFold`, `cross_val_score` ni `train_test_split`. Se audita con análisis AST del
   código de cada celda.
3. **Cero *data leakage*.** La estandarización z-score de cada fold se ajusta **solo** con el
   subconjunto de entrenamiento de ese fold; el notebook incluye pruebas internas de invariancia
   frente a alteraciones del fold de validación.

## Resultados principales

| Ítem | Resultado |
|---|---|
| 1 | `RidgeClassifier(λ=1)` supera a `GaussianNB` en los tres valores de $k$: 0.98 / 0.96 / 0.97 frente a 0.94 / 0.93 / 0.93 (accuracy promedio en $k = 2, 5, 10$). Mejor combinación: $k = 10$ con ridge. Meseta de estabilidad para $\lambda \in [0.01, 10]$; $\lambda = 100$ degrada por exceso de regularización |
| 2 | $K$-NN con $k = 11$ (zona de equilibrio 11–15): accuracy OOB **0.9596** para $B = 1000$ remuestras. Sobreajuste máximo en $k = 1$ (brecha in-bag/OOB = 0.0446) y colapso por subajuste en $k = 99$ (accuracy OOB 0.6088) |
| 3 | Comparativa de los tres clasificadores (suposiciones, costo, alta dimensionalidad) con benchmark propio: `RidgeClassifier` 1.94 ms/ajuste y 0.18 ms por predicción; `GaussianNB` 0.71 / 0.16 ms; $K$-NN 0.64 ms de ajuste pero 1.15 ms por predicción y memoria que crece con el número de muestras |

## Cómo está organizado el notebook

| Módulo | Secciones | Contenido |
|---|---|---|
| 0 | — | Entorno, semilla y declaración de reglas |
| 1 | 1.1 – 1.7 | Ítem 1: datos, partición manual, estandarización por fold con pruebas anti-leakage, evaluación `GaussianNB` vs `RidgeClassifier`, controles externos, sensibilidad a $\lambda$ y análisis varianza/costo |
| 2 | 2.1 – 2.4 | Ítem 2: bootstrap con reemplazo, evaluación *out-of-bag*, barrido de $k$, figura de tres paneles y conclusión justificada |
| 3 | 3.1 – 3.3 | Ítem 3: benchmark de tiempos y memoria, matriz comparativa 3×3 y tres casos de aplicación en contexto colombiano |
| 4 | 4.1 – 4.3 | Verificación interna, cumplimiento de reglas y conclusiones generales |
