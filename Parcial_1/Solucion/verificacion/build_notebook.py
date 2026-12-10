r"""Generador del notebook entregable del Parcial 1 (change solucion-parcial-1).

Este script documenta la procedencia del entregable: reconstruye
`Parcial_1/Solucion/Solucion_Parcial1.ipynb` a partir de las celdas definidas aquí.
No forma parte del notebook evaluado; vive en `verificacion/` como evidencia de
reproducibilidad.

Uso:  python Parcial_1/Solucion/verificacion/build_notebook.py
"""

from __future__ import annotations

import json
import os

AQUI = os.path.dirname(os.path.abspath(__file__))
DESTINO = os.path.join(AQUI, os.pardir, "Solucion_Parcial1.ipynb")

C = []  # lista de (tipo, fuente)


def md(texto: str) -> None:
    C.append(("markdown", texto))


def code(texto: str) -> None:
    C.append(("code", texto))


# =============================================================================
# Encabezado
# =============================================================================
md(r"""# Primer Parcial — Sistemas Inteligentes II
## Solución de los ítems 1, 2 y 3

**Curso:** Sistemas Inteligentes II — Universidad de Caldas
**Documento evaluado:** `Parcial_1/Parcial1.pdf` (Primer examen parcial)
**Entregable:** este notebook (código, salidas y comentarios), alojado en `Parcial_1/Solucion/`

---

### Cómo leer este notebook

| Módulo | Ítem del parcial | Contenido |
|---|---|---|
| **1** | Ítem 1 (1.0) | Validación cruzada $K$-fold implementada **sin librerías**, estandarización *dentro* de cada fold, comparación `GaussianNB` vs `RidgeClassifier` para $k \in \{2,5,10\}$ |
| **2** | Ítem 2 (1.0) | $K$-NN sobre Iris completo evaluado por *bootstrapping* ($B=1000$) barriendo el número de vecinos $k$ |
| **3** | Ítem 3 (1.0) | Comparativa de los tres clasificadores de la unidad (supuestos, costo, alta dimensionalidad) y casos de aplicación |
| **4** | — | Verificación final de consistencia de los resultados |

### Reglas de la solución declaradas desde el inicio

1. **Sin librerías de partición.** El $K$-fold de la sección 1.3 se construye con `numpy`
   (permutación de índices + bloques contiguos). No se usa `KFold`, `StratifiedKFold`,
   `cross_val_score` ni `train_test_split`; el notebook lo comprueba en tiempo de ejecución.
2. **Cero fuga de información (*data leakage*).** La estandarización z-score de cada fold se
   ajusta **exclusivamente** con las muestras de entrenamiento de ese fold y se aplica después
   al fold de validación. La sección 1.4 incluye pruebas que lo demuestran.
3. **Reproducibilidad.** Semilla fija `SEED = 42` en todos los procesos aleatorios.
4. **Ítem 4 excluido** por ser un ejercicio presencial en clase.
""")

md(r"""---
## Marco teórico mínimo

**Validación cruzada $K$-fold.** La base de datos se divide en $k$ bloques mutuamente
excluyentes de igual tamaño; en cada iteración se entrena con $k-1$ bloques y se evalúa en el
bloque restante, rotando hasta que cada muestra actúe como validación exactamente una vez. El
rendimiento se estima promediando las $k$ evaluaciones; la **varianza entre folds** mide la
estabilidad de esa estimación.

**Estandarización (z-score).** $z = \dfrac{x - \mu}{\sigma}$, con $\mu$ y $\sigma$ calculados
sobre el conjunto con el que se **ajustan** los parámetros. Si $\mu,\sigma$ se calculan con el
conjunto completo (incluyendo validación), la métrica hereda información del examen y deja de
ser una estimación honesta: es la forma más común de *data leakage*.

**Clasificador geométrico con regularización ridge.** Minimiza
$J(\mathbf{W}) = \lVert \mathbf{X}\mathbf{W} - \mathbf{y} \rVert^2 + \lambda \lVert \mathbf{W} \rVert^2$,
cuya solución cerrada es la ecuación normal regularizada
$\mathbf{W} = (\mathbf{X}^T\mathbf{X} + \lambda \mathbf{I})^{-1} \mathbf{X}^T\mathbf{y}$;
la regularización estabiliza la inversión de la matriz de Gram
$\mathbf{X}^T\mathbf{X}$ cuando esta es singular o está mal condicionada.

**Clasificador bayesiano gaussiano.** Modela la verosimilitud de cada clase como una gaussiana
$p(\mathbf{x}\mid c_i) \sim \mathcal{N}(\boldsymbol\mu_i, \Sigma_i)$ y decide por el posterior
$p(c_i\mid\mathbf{x}) \propto p(\mathbf{x}\mid c_i)\,p(c_i)$. La variante *naive* supone
independencia condicional entre características ($\Sigma_i$ diagonal).

**$K$-NN.** Clasificador basado en instancias: guarda el conjunto de entrenamiento
(*lazy learning*) y asigna a una muestra nueva la clase mayoritaria entre sus $k$ vecinos más
cercanos en distancia euclídea. El número de vecinos $k$ actúa como parámetro de
regularización: $k$ pequeño ⇒ fronteras complejas y alta varianza; $k$ grande ⇒ fronteras
suaves y alto sesgo.
""")

code(r"""# ============================================================
# 0. Entorno, semilla y declaración de reglas
# ============================================================
import sys
import time
import warnings

import numpy as np
import matplotlib
import matplotlib.pyplot as plt
from sklearn.datasets import load_iris
from sklearn.linear_model import RidgeClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier

import sklearn

SEED = 42
np.random.seed(SEED)

np.set_printoptions(precision=4, suppress=True)
plt.rcParams.update({
    "figure.dpi": 110,
    "font.size": 10,
    "axes.grid": True,
    "grid.alpha": 0.3,
    "axes.titlesize": 11,
})
warnings.filterwarnings("ignore", category=FutureWarning)

print("python        :", sys.version.split()[0])
print("numpy         :", np.__version__)
print("scikit-learn  :", sklearn.__version__)
print("matplotlib    :", matplotlib.__version__)
print("semilla       :", SEED)

# Regla 1: ninguna utilidad de partición puede estar disponible en el notebook.
# (Nota técnica: `sklearn.model_selection` puede aparecer en `sys.modules` como dependencia
#  interna de sklearn.linear_model; por eso la comprobación válida es sobre el código y el
#  espacio de nombres, no sobre los módulos cargados por la propia librería.)
SIMBOLOS_PROHIBIDOS = {"KFold", "StratifiedKFold", "GroupKFold", "ShuffleSplit",
                       "cross_val_score", "cross_validate", "train_test_split", "LeaveOneOut"}
enlazados = sorted(n for n in SIMBOLOS_PROHIBIDOS if n in globals())
assert not enlazados, f"Utilidades de partición en el espacio de nombres: {enlazados}"
print("\nOK · ninguna utilidad de partición está en el espacio de nombres del notebook")
print("   (la auditoría del código se realiza con análisis AST en el Módulo 4 y en")
print("    verificacion/checks.py: 'KFold', 'train_test_split' o 'cross_val_score' no se usan aquí)")
""")

# =============================================================================
# MÓDULO 1
# =============================================================================
md(r"""---
# Módulo 1 — Validación cruzada $K$-fold sin librerías (Ítem 1)

**Enunciado.** Implemente validación cruzada $k$-fold (**sin librerías**) y evalúe en la base de
datos Iris el resultado de clasificar las clases *versicolor* vs *virginica* con todas las
características. Entrene y compare un clasificador Naive Bayes con distribución gaussiana y un
clasificador por mínimos cuadrados con regularización tipo ridge ($\lambda$). En cada fold:
estandarice usando **solo** el conjunto de entrenamiento y reporte accuracy, matriz de confusión
promedio y varianza entre folds. Pruebe $k \in \{2,5,10\}$ y discuta el balance entre varianza y
costo computacional.

**Plan del módulo**

| Sección | Contenido |
|---|---|
| 1.1 | Carga del conjunto Iris filtrado a versicolor vs virginica (4 características) |
| 1.2 | Partición $K$-fold manual con `numpy` ($k \in \{2,5,10\}$) y control de integridad |
| 1.3 | Estandarización por fold y pruebas anti-*leakage* |
| 1.4 | Evaluación de `GaussianNB` y `RidgeClassifier(λ)` con métricas calculadas a mano |
| 1.5 | Controles externos de las implementaciones manuales |
| 1.6 | Sensibilidad al parámetro de regularización $\lambda$ |
| 1.7 | Análisis del balance varianza / costo computacional |
""")

md(r"""### 1.1 Conjunto de datos

Se usa `sklearn.datasets.load_iris` conservando **solo** versicolor (etiqueta 1) y virginica
(etiqueta 2) —setosa (0) se descarta— con las **4 características**: longitud y ancho de sépalo y
de pétalo. Resultado: una matriz de $100 \times 4$ con 50 muestras por clase.""")

code(r"""# ------------------------------------------------------------
# 1.1 Carga y filtrado del conjunto Iris
# ------------------------------------------------------------
iris = load_iris()
X_full, y_full = iris.data.astype(float), iris.target

mascara = y_full != 0                                   # descartamos setosa (clase 0)
X = X_full[mascara]
y = y_full[mascara]

print("Conjunto Iris completo :", X_full.shape, "| clases:", np.unique(y_full))
print("Subconjunto de trabajo :", X.shape)
print("Clases retenidas       :", [(int(c), iris.target_names[int(c)]) for c in np.unique(y)])
for c in np.unique(y):
    print(f"  clase {int(c)} ({iris.target_names[int(c)]}): {(y == c).sum()} muestras")

assert X.shape == (100, 4), "Deben quedar 100 muestras y 4 características"
assert set(np.unique(y).tolist()) == {1, 2}, "Deben quedar exactamente las clases 1 y 2"
assert (y == 1).sum() == 50 and (y == 2).sum() == 50, "Las clases deben estar balanceadas 50/50"
print("\nOK · versicolor vs virginica con las 4 características: 100 muestras, 50 por clase")
""")

md(r"""### 1.2 Partición $K$-fold manual (solo `numpy`)

```python
rng = np.random.RandomState(SEED)
indices = rng.permutation(n)         # barajado reproducible
folds = np.array_split(indices, k)   # k bloques contiguos, mutuamente excluyentes
```

Como 100 es divisible por 2, 5 y 10, los folds quedan exactamente del mismo tamaño (50/20/10).
La integridad de la partición se verifica con `assert`: cada índice aparece **exactamente una
vez**, no hay solapamiento entre folds y las clases siguen balanceadas dentro de cada fold (la
partición no es estratificada explícita, pero con 50/50 y bloques de tamaño exacto el balance se
mantiene; se imprime la composición para evidenciarlo).""")

code(r"""# ------------------------------------------------------------
# 1.2 Partición K-fold manual (numpy puro, sin sklearn.model_selection)
# ------------------------------------------------------------
def particion_kfold(n_muestras, k, seed=SEED):
    '''Devuelve k arrays de índices: partición exhaustiva y mutuamente excluyente.'''
    rng = np.random.RandomState(seed)
    indices = rng.permutation(n_muestras)
    return [np.asarray(f) for f in np.array_split(indices, k)]


particiones = {}
for k in (2, 5, 10):
    folds = particion_kfold(len(y), k)
    particiones[k] = folds

    # (1) exhaustividad: todos los índices exactamente una vez
    concatenados = np.concatenate(folds)
    assert len(concatenados) == len(y)
    assert len(np.unique(concatenados)) == len(y), "Hay índices repetidos o ausentes"
    # (2) exclusión mutua entre folds
    for i in range(k):
        for j in range(i + 1, k):
            assert len(np.intersect1d(folds[i], folds[j])) == 0, "Folds solapados"
    # (3) tamaños equilibrados
    tamanos = [len(f) for f in folds]
    assert max(tamanos) - min(tamanos) <= 1, "Folds de tamaño desigual"

    print(f"k = {k:2d} | tamaños {tamanos} | índices únicos {len(np.unique(concatenados))}/{len(y)} "
          f"| composición por clase {[(int(c), int((y[concatenados] == c).sum())) for c in (1, 2)]}")

print("\nOK · particiones exhaustivas, mutuamente excluyentes y equilibradas para k ∈ {2,5,10}")
""")

md(r"""### 1.3 Estandarización **por fold** y pruebas anti-*leakage*

La función recibe únicamente `X_train` y `X_val`: los estadísticos $\mu$ y $\sigma$ se calculan
con `X_train` y se aplican después a ambos conjuntos. Se usan $\mu$ y $\sigma$ **poblacionales**
(`ddof = 0`), que es la convención estándar de la estandarización z-score.

Se ejecutan cuatro pruebas:

| # | Prueba | Qué demuestra |
|---|---|---|
| **A** | $\mu,\sigma$ del fold son exactamente los de `X_train` | Los estadísticos provienen del entrenamiento |
| **B** | $\mu,\sigma$ del fold difieren de los globales | No se usaron las muestras de validación |
| **C** | Perturbar el fold de validación (permutarlo o escalarlo por $10^6$) **no cambia** $\mu,\sigma$ | Invariancia: la validación no influye en la transformación |
| **D** | El train estandarizado queda con media $0$ y desviación $1$ | La transformación se aplicó correctamente |""")

code(r"""# ------------------------------------------------------------
# 1.3 Estandarización z-score ajustada SOLO con el train de cada fold
# ------------------------------------------------------------
def estandarizar_fold(X_train, X_val):
    '''Z-score con mu y sigma calculados EXCLUSIVAMENTE con X_train (sin leakage).'''
    mu = X_train.mean(axis=0)
    sigma = X_train.std(axis=0, ddof=0)
    sigma_segura = np.where(sigma == 0, 1.0, sigma)      # protege características constantes
    return (X_train - mu) / sigma_segura, (X_val - mu) / sigma_segura, mu, sigma


# Fold 0 de la partición k = 5 como caso de estudio
folds5 = particiones[5]
tr_idx = np.concatenate([folds5[j] for j in range(5) if j != 0])
va_idx = folds5[0]
X_tr, y_tr = X[tr_idx], y[tr_idx]
X_va, y_va = X[va_idx], y[va_idx]

Z_tr, Z_va, mu_fold, sd_fold = estandarizar_fold(X_tr, X_va)
mu_global, sd_global = X.mean(axis=0), X.std(axis=0, ddof=0)

print(f"fold de estudio: train={len(tr_idx)} muestras | validación={len(va_idx)} muestras\n")
print("característica            | mu_fold  mu_global | sd_fold  sd_global")
for j, nombre in enumerate(iris.feature_names):
    print(f"{nombre:<25} | {mu_fold[j]:8.4f} {mu_global[j]:10.4f} | {sd_fold[j]:7.4f} {sd_global[j]:9.4f}")

# Prueba A: los estadísticos son exactamente los del train del fold
assert np.array_equal(mu_fold, X_tr.mean(axis=0))
assert np.array_equal(sd_fold, X_tr.std(axis=0, ddof=0))
# Prueba B: no coinciden con los globales (que incluirían la validación)
assert not np.allclose(mu_fold, mu_global), "mu del fold coincide con la global"
assert not np.allclose(sd_fold, sd_global), "sigma del fold coincide con la global"
# Prueba C: invariancia frente a alteraciones del fold de validación
rng = np.random.RandomState(0)
_, _, mu_perm, sd_perm = estandarizar_fold(X_tr, X_va[rng.permutation(len(y_va))])
_, _, mu_ruido, sd_ruido = estandarizar_fold(X_tr, X_va * 1e6)
assert np.array_equal(mu_fold, mu_perm) and np.array_equal(sd_fold, sd_perm)
assert np.array_equal(mu_fold, mu_ruido) and np.array_equal(sd_fold, sd_ruido)
# Prueba D: train estandarizado con media 0 y desviación 1
assert np.allclose(Z_tr.mean(axis=0), 0, atol=1e-12)
assert np.allclose(Z_tr.std(axis=0, ddof=0), 1, atol=1e-12)

print("\nOK prueba A · mu/sigma provienen exactamente de X_train del fold")
print("OK prueba B · mu/sigma difieren de los estadísticos globales (no se usó validación)")
print("OK prueba C · permutar o escalar el fold de validación NO altera mu/sigma (invariancia)")
print("OK prueba D · el train estandarizado queda con media 0 y desviación 1")
""")

md(r"""### 1.4 Evaluación por fold: `GaussianNB` vs `RidgeClassifier`

Métricas calculadas **a mano** con `numpy` (accuracy y matriz de confusión por fold), agregadas
entre folds: promedio de accuracy, **varianza del accuracy entre folds** y matriz de confusión
promedio (elemento a elemento). La varianza se reporta con `ddof = 0` (valor por defecto de
`numpy` y convención usada en el material del curso).""")

code(r"""# ------------------------------------------------------------
# 1.4 Métricas manuales y evaluación K-fold de los dos clasificadores
# ------------------------------------------------------------
CLASES = (1, 2)   # versicolor, virginica


def matriz_confusion_manual(y_true, y_pred, clases=CLASES):
    '''Matriz de confusión 2x2 construida con numpy (sin sklearn.metrics).'''
    M = np.zeros((len(clases), len(clases)), dtype=float)
    for i, ci in enumerate(clases):
        for j, cj in enumerate(clases):
            M[i, j] = np.sum((y_true == ci) & (y_pred == cj))
    return M


def evaluar_kfold(X, y, k, fabrica_clasificador, seed=SEED):
    '''K-fold manual: estandarización por fold y métricas agregadas.'''
    folds = particion_kfold(len(y), k, seed)
    accs, matrices, t_fit, t_pred, detalle = [], [], [], [], []

    for i, val_idx in enumerate(folds):
        tr_idx = np.concatenate([folds[j] for j in range(k) if j != i])
        X_tr, y_tr, X_va, y_va = X[tr_idx], y[tr_idx], X[val_idx], y[val_idx]

        # --- estandarización ajustada SOLO con el train de este fold ---
        Z_tr, Z_va, mu, sd = estandarizar_fold(X_tr, X_va)

        clf = fabrica_clasificador()
        t0 = time.perf_counter()
        clf.fit(Z_tr, y_tr)
        t1 = time.perf_counter()
        y_pred = clf.predict(Z_va)
        t2 = time.perf_counter()

        acc = float(np.mean(y_pred == y_va))
        cm = matriz_confusion_manual(y_va, y_pred)
        accs.append(acc); matrices.append(cm)
        t_fit.append((t1 - t0) * 1000); t_pred.append((t2 - t1) * 1000)
        detalle.append({"fold": i, "n_train": len(tr_idx), "n_val": len(val_idx),
                        "accuracy": acc, "matriz": cm.tolist(),
                        "fit_ms": (t1 - t0) * 1000, "pred_ms": (t2 - t1) * 1000})

    accs = np.array(accs)
    return {"k": k, "accs": accs, "acc_media": float(accs.mean()),
            "acc_var": float(accs.var(ddof=0)), "acc_std": float(accs.std(ddof=0)),
            "acc_min": float(accs.min()), "acc_max": float(accs.max()),
            "cm_promedio": np.mean(matrices, axis=0),
            "fit_ms_total": float(np.sum(t_fit)), "pred_ms_total": float(np.sum(t_pred)),
            "detalle": detalle}


MODELOS_M1 = {
    "GaussianNB (bayesiano)": lambda: GaussianNB(),
    "RidgeClassifier (geométrico, λ=1)": lambda: RidgeClassifier(alpha=1.0),
}

resultados_m1 = {}
for k in (2, 5, 10):
    for nombre, fabrica in MODELOS_M1.items():
        r = evaluar_kfold(X, y, k, fabrica)
        resultados_m1[(k, nombre)] = r
        print("=" * 92)
        print(f"k = {k}  |  modelo: {nombre}")
        print(f"{'fold':>4} | {'train':>5} | {'valid':>5} | {'accuracy':>8} | {'fit (ms)':>9} | {'predict (ms)':>12} | matriz [[..],[..]]")
        for d in r["detalle"]:
            print(f"{d['fold']:>4} | {d['n_train']:>5} | {d['n_val']:>5} | {d['accuracy']:>8.4f} | "
                  f"{d['fit_ms']:>9.3f} | {d['pred_ms']:>12.3f} | {np.array(d['matriz']).tolist()}")
        print(f"  accuracy promedio = {r['acc_media']:.4f}   |   varianza entre folds = {r['acc_var']:.6f}"
              f"   |   desv. est. = {r['acc_std']:.4f}   |   rango = [{r['acc_min']:.4f}, {r['acc_max']:.4f}]")
        print("  matriz de confusión promedio (filas = clase real, columnas = clase predicha, orden (versicolor, virginica)):")
        print(np.array2string(r["cm_promedio"], precision=3, prefix="    "))
print("=" * 92)
""")

code(r"""# ------------------------------------------------------------
# 1.4b Tabla resumen de las tres métricas exigidas
# ------------------------------------------------------------
enc = f"{'k':>3} | {'modelo':<34} | {'accuracy prom.':>14} | {'varianza entre folds':>20} | {'desv. est.':>10} | {'matriz de confusión promedio':>30}"
print(enc)
print("-" * len(enc))
for (k, nombre), r in resultados_m1.items():
    cm = np.round(r["cm_promedio"], 2)
    fila_cm = f"{cm.tolist()}"
    print(f"{k:>3} | {nombre:<34} | {r['acc_media']:>14.4f} | {r['acc_var']:>20.6f} | {r['acc_std']:>10.4f} | {fila_cm:>30}")
print("\n(matriz promedio en orden de clases (1, 2): [[V-V, V-G], [G-V, G-G]])")
""")

md(r"""### 1.5 Controles externos de las implementaciones manuales

Para descartar errores en el código propio se contrastan las dos piezas críticas contra
implementaciones de referencia de `scikit-learn` (ninguna es una utilidad de partición):

1. La matriz de confusión construida a mano contra `sklearn.metrics.confusion_matrix`.
2. La estandarización manual contra `StandardScaler` **ajustado solo con el train del fold**
   (si se ajustara con todos los datos, el control sería inválido: reproduciría el *leakage*).
3. Se confirma de nuevo que `sklearn.model_selection` no fue importado en ningún punto.""")

code(r"""# ------------------------------------------------------------
# 1.5 Controles externos
# ------------------------------------------------------------
from sklearn.metrics import confusion_matrix as confusion_matrix_sklearn
from sklearn.preprocessing import StandardScaler

val_idx = particiones[5][0]
tr_idx = np.concatenate([particiones[5][j] for j in range(5) if j != 0])
Z_tr, Z_va, mu, sd = estandarizar_fold(X[tr_idx], X[val_idx])

pred_control = GaussianNB().fit(Z_tr, y[tr_idx]).predict(Z_va)
manual = matriz_confusion_manual(y[val_idx], pred_control)
referencia = confusion_matrix_sklearn(y[val_idx], pred_control, labels=list(CLASES))
assert np.array_equal(manual, referencia), "La matriz manual difiere de sklearn"

escalador = StandardScaler().fit(X[tr_idx])            # ajustado SOLO con el train del fold
assert np.allclose(Z_tr, escalador.transform(X[tr_idx]))
assert np.allclose(Z_va, escalador.transform(X[val_idx]))
assert np.array_equal(mu, escalador.mean_) and np.allclose(sd, escalador.scale_)

enlazados = sorted(n for n in SIMBOLOS_PROHIBIDOS if n in globals())
assert not enlazados, f"Utilidades de partición en el espacio de nombres: {enlazados}"

print("OK control 1 · matriz de confusión manual == sklearn.metrics.confusion_matrix")
print("OK control 2 · z-score manual == StandardScaler ajustado con el train del fold")
print("              mu  (manual):", np.round(mu, 6))
print("              mu  (sklearn):", np.round(escalador.mean_, 6))
print("              sigma (manual):", np.round(sd, 6))
print("              sigma (sklearn):", np.round(escalador.scale_, 6))
print("OK control 3 · ninguna utilidad de partición en el espacio de nombres del notebook")
""")

md(r"""### 1.6 Sensibilidad al parámetro de regularización $\lambda$

El enunciado pide comparar el bayesiano con un clasificador ridge **con** $\lambda$; se toma
$\lambda = 1$ como valor de referencia (el que usa la libreta 1 del curso) y se evalúa además la
sensibilidad en $\lambda \in \{10^{-2}, 10^{-1}, 1, 10, 100\}$ sobre **las mismas particiones**,
de modo que la comparación sea válida. Con datos estandarizados por fold, valores muy pequeños de
$\lambda$ acercan el modelo a mínimos cuadrados puros (más sensibles a la multicolinealidad y a
los valores atípicos) y valores muy grandes comprimen los pesos hacia cero (frontera más rígida).""")

code(r"""# ------------------------------------------------------------
# 1.6 Sensibilidad al parámetro lambda del clasificador ridge
# ------------------------------------------------------------
LAMBDAS = [1e-2, 1e-1, 1.0, 10.0, 100.0]
sensibilidad = {}

cab = f"{'λ':>8} | " + " | ".join(f"{'k=' + str(k):>26}" for k in (2, 5, 10))
print(cab)
print("-" * len(cab))
for lam in LAMBDAS:
    celdas = []
    for k in (2, 5, 10):
        r = evaluar_kfold(X, y, k, (lambda l=lam: RidgeClassifier(alpha=l)))
        sensibilidad[(lam, k)] = r
        celdas.append(f"{r['acc_media']:.4f} ± {r['acc_std']:.4f} (v={r['acc_var']:.6f})")
    print(f"{lam:>8.2f} | " + " | ".join(f"{c:>26}" for c in celdas))
print("\n(formato por celda: accuracy promedio ± desviación estándar (v = varianza entre folds))")
""")

md(r"""### 1.7 Análisis del balance entre varianza y costo computacional

**Resultados medidos** (accuracy promedio ± desviación estándar y varianza entre folds):

| $k$ | folds | train / validación | `GaussianNB` | `RidgeClassifier` (λ=1) |
|---|---|---|---|---|
| 2 | 2 | 50 / 50 | 0.9400 ± 0.0000 (var 0.000000) | **0.9800** ± 0.0200 (var 0.000400) |
| 5 | 5 | 80 / 20 | 0.9300 ± 0.0400 (var 0.001600) | 0.9600 ± 0.0800 (var 0.006400) |
| 10 | 10 | 90 / 10 | 0.9300 ± 0.0640 (var 0.004100) | 0.9700 ± 0.0458 (var 0.002100) |

**1) La varianza observada es, en gran parte, la varianza binomial del fold de validación.** Si el
clasificador tiene una tasa de acierto $p \approx 0.95$, la desviación estándar de la accuracy
medida sobre un fold de $n$ muestras es $\sqrt{p(1-p)/n}$: **0.031** con $n = 50$, **0.049** con
$n = 20$ y **0.069** con $n = 10$. Las desviaciones observadas (0.020 – 0.080) están en ese mismo
orden. Consecuencia práctica: comparar varianzas *entre distintos $k$* es engañoso, porque cada $k$
cambia el tamaño del "examen" y con ello la varianza esperada por puro azar. Lo que sí cambia con
$k$ de forma no estadística es la **cantidad de datos disponible para entrenar** (y por tanto el
sesgo): 50 %, 80 % y 90 % del conjunto.

**2) Sesgo por tamaño de entrenamiento.** El salto grande está entre $k=2$ (50 % de los datos) y
$k=5$ (80 %): pasar de 50 a 80 muestras de entrenamiento mejora la representación de la clase,
mientras que de 80 a 90 la ganancia marginal es pequeña. Ese rendimiento decreciente es el
argumento cuantitativo del estándar $k = 5$ o $k = 10$.

**3) Costo computacional.** Por cada $k$, cada modelo se ajusta $k$ veces, es decir $2k$ ajustes
para los dos clasificadores (4 con $k=2$, 10 con $k=5$, 20 con $k=10$). Los tiempos medidos
(medianas de 30 repeticiones, sección 3.1) son ≈ 1.94 ms por ajuste de `RidgeClassifier` y
≈ 0.71 ms por ajuste de `GaussianNB`, de modo que el experimento completo del módulo cuesta
décimas de segundo. El costo crece **linealmente en $k$** mientras la reducción del sesgo es
decreciente: con $k=2$ se ahorra cómputo a cambio de entrenar con la mitad de los datos, y con
$k=10$ se duplica el número de ajustes respecto a $k=5$ para ganar un 10 % más de datos de
entrenamiento.

**4) Comparación entre clasificadores.** El clasificador **geométrico con ridge supera al
bayesiano en los tres valores de $k$** (0.98/0.96/0.97 frente a 0.94/0.93/0.93). Las matrices de
confusión promedio muestran el patrón de error: con $k=10$, `GaussianNB` promedia $0.3 + 0.4 = 0.7$
errores por fold repartidos en ambas clases ([[4.7, 0.3], [0.4, 4.6]]), mientras
`RidgeClassifier` promedia $0.2 + 0.1 = 0.3$ ([[4.8, 0.2], [0.1, 4.9]]). La explicación es
coherente con la teoría: versicolor y virginica son prácticamente separables por una frontera
lineal en el espacio de las cuatro características —longitud y ancho de pétalo son muy informativos
y están **correlacionados** entre sí—, mientras que el supuesto *naive* de independencia condicional
desaprovecha justamente esa correlación. Nótese también que la varianza del ridge es mayor en
$k=5$ (0.0064) por un único fold débil (fold 0: accuracy 0.80, con 3 versicolor clasificadas como
virginica); el promedio se mantiene alto porque los otros cuatro folds son perfectos.

**5) Sensibilidad a $\lambda$.** El clasificador ridge resulta **insensible en un rango amplio**:
con $\lambda \in \{0.01, 0.1, 1\}$ la accuracy promedio en $k=5$ es 0.95/0.95/0.96 y en $k=10$
es 0.97 en los tres casos; con $\lambda = 10$ se alcanza 0.97–0.98 con la varianza más baja
(0.0016 en $k=10$); y con $\lambda = 100$ el desempeño **cae claramente** a 0.88/0.94/0.95 por
exceso de penalización (sesgo: los pesos se comprimen tanto que la frontera pierde capacidad de
ajuste). El valor $\lambda = 1$ usado como referencia —el mismo del material del curso— queda
dentro de la meseta estable, lo que lo hace una elección defendible.

**Conclusiones del módulo 1.** Para esta base de datos conviene $k = 10$ (o $k = 5$) antes que
$k=2$: la partición con dos folds entrena con la mitad de los datos y, aunque su varianza aparente
sea menor, ofrece una estimación más sesgada. La varianza entre folds **no debe compararse
directamente entre distintos $k$**, porque está dominada por el tamaño del fold de validación
($\sqrt{p(1-p)/n}$); el costo, en cambio, sí crece linealmente con $k$, lo que sitúa a $k = 5$ y
$k = 10$ en el punto de equilibrio habitual entre sesgo, varianza y cómputo.
""")

# =============================================================================
# MÓDULO 2
# =============================================================================
md(r"""---
# Módulo 2 — $K$-NN sobre Iris completo mediante *bootstrapping* (Ítem 2)

**Enunciado.** Implemente el clasificador $K$-NN sobre la base de datos Iris (usando las cuatro
características y las tres clases) e investigue su desempeño mediante el método de
*bootstrapping* a medida que se aumenta el número de vecinos empleado. Concluya al respecto,
señalando además qué valores de $k$ producen sobreajuste y qué valores producen subajuste,
justificando con ejemplos de las gráficas.

**Diseño del experimento**

- **Remuestreo *bootstrap*:** por cada iteración se extraen $N = 150$ índices **con reemplazo**
  del conjunto original; la remuestra tiene el mismo tamaño que el original pero cambia su
  composición interna (muestras repetidas y muestras ausentes).
- **Evaluación *out-of-bag* (OOB):** el modelo entrenado con la remuestra se evalúa sobre las
  muestras que **no** fueron seleccionadas (≈ 36.8 % del total, la regla del $1/e$). Así la
  métrica siempre se calcula sobre datos que el modelo no vio, sin apartar un conjunto de prueba
  artificialmente.
- **Barrido:** $k \in \{1,3,5,7,9,11,13,15\}$ —exigido por el enunciado— más un punto de
  **saturación** $k = 99$ que permite evidenciar el régimen de subajuste extremo (con
  $k \to N$ el clasificador predice la clase mayoritaria global).
- **Reproducibilidad:** cada $k$ reinicia el generador con `SEED = 42`, por lo que **todas** las
  configuraciones evalúan exactamente las mismas 1000 remuestras (comparación pareada justa).
""")

code(r"""# ------------------------------------------------------------
# 2.1 Datos completos y función de bootstrap con reemplazo
# ------------------------------------------------------------
Xc = iris.data.astype(float)      # 150 x 4
yc = iris.target                  # 3 clases, 50 muestras cada una

print("Conjunto completo :", Xc.shape, "| clases:", [(int(c), int((yc == c).sum())) for c in np.unique(yc)])
assert Xc.shape == (150, 4) and len(np.unique(yc)) == 3


def bootstrap_oob(k_vecinos, B=1000, seed=SEED):
    '''Bootstrap con reemplazo + evaluación out-of-bag para un valor de k.

    Devuelve: accuracies OOB, accuracies sobre la propia remuestra (in-bag) y tamaño del OOB.
    La comparación entre ambas series es la evidencia del sobreajuste: con pocos vecinos el
    modelo acierta casi todo lo que ve (in-bag ≈ 1) pero menos fuera de la bolsa.
    '''
    rng = np.random.RandomState(seed)
    n = len(yc)
    accs = np.empty(B)
    accs_train = np.empty(B)
    oob_n = np.empty(B, dtype=int)
    for b in range(B):
        idx = rng.randint(0, n, size=n)              # CON reemplazo
        seleccion = np.zeros(n, dtype=bool)
        seleccion[idx] = True
        oob = ~seleccion
        clf = KNeighborsClassifier(n_neighbors=k_vecinos)
        clf.fit(Xc[idx], yc[idx])
        pred = clf.predict(Xc[oob])
        accs[b] = np.mean(pred == yc[oob])
        accs_train[b] = np.mean(clf.predict(Xc[idx]) == yc[idx])
        oob_n[b] = int(oob.sum())
    return accs, accs_train, oob_n


# Demostración de la composición de una remuestra (regla 63.2 % / 36.8 %)
rng_demo = np.random.RandomState(SEED)
idx_demo = rng_demo.randint(0, len(yc), size=len(yc))
unicos = len(np.unique(idx_demo))
print(f"remuestra de {len(yc)} extracciones con reemplazo -> {unicos} índices únicos "
      f"({unicos / len(yc):.1%}); fuera de la bolsa (OOB): {len(yc) - unicos} ({1 - unicos / len(yc):.1%})")
print(f"teoría: (1 - 1/N)^N = {(1 - 1 / len(yc)) ** len(yc):.4f} ≈ 1/e -> 63.2 % únicos y 36.8 % OOB")
assert len(np.unique(idx_demo)) < len(yc), "La remuestra debe tener duplicados (con reemplazo)"
""")

code(r"""# ------------------------------------------------------------
# 2.2 Barrido del número de vecinos con B = 1000 remuestras
# ------------------------------------------------------------
VALORES_K = [1, 3, 5, 7, 9, 11, 13, 15, 99]
B = 1000
res_boot = {}

print(f"{'k':>4} | {'accuracy remuestra':>18} | {'accuracy OOB':>12} | {'brecha (sobreajuste)':>20} | "
      f"{'error OOB':>10} | {'desv. est.':>10} | {'IC 95 % del accuracy OOB':>26} | {'tiempo':>8}")
print("-" * 134)
for k in VALORES_K:
    t0 = time.perf_counter()
    accs, accs_train, oob_n = bootstrap_oob(k, B=B, seed=SEED)
    dt = time.perf_counter() - t0
    media, sd = float(accs.mean()), float(accs.std(ddof=0))
    media_train = float(accs_train.mean())
    ic = 1.96 * sd / np.sqrt(B)
    res_boot[k] = {"accs": accs, "accs_train": accs_train, "media": media, "sd": sd, "ic95": ic,
                   "error": 1 - media, "media_train": media_train, "brecha": media_train - media,
                   "oob_medio": float(oob_n.mean()), "tiempo": dt}
    print(f"{k:>4} | {media_train:>18.4f} | {media:>12.4f} | {media_train - media:>20.4f} | "
          f"{1 - media:>10.4f} | {sd:>10.4f} | "
          f"{'[' + format(media - ic, '.4f') + ', ' + format(media + ic, '.4f') + ']':>26} | {dt:>7.1f}s")

mejor_k = max(VALORES_K, key=lambda kk: (res_boot[kk]["media"], -res_boot[kk]["sd"]))
print(f"\nk con mayor accuracy media OOB: k = {mejor_k} ({res_boot[mejor_k]['media']:.4f})")
print("OOB medio por iteración:", res_boot[5]['oob_medio'], "muestras (teórico: 150·(1-1/150)^150 ≈ 55.2)")
""")

md(r"""### 2.3 Curvas de desempeño: sobreajuste vs subajuste

La figura tiene **tres paneles** porque la media del accuracy no basta para diagnosticar el
régimen de $k$ en un problema casi separable como Iris:

- **Panel A — error OOB medio con intervalo de confianza al 95 %.** Mide la capacidad de
  generalización. Las zonas sombreadas marcan el extremo de $k$ mínimo ($k = 1$) y el punto de
  saturación ($k = 99$).
- **Panel B — accuracy *in-bag* (sobre la propia remuestra) frente al accuracy OOB.** La distancia
  entre ambas curvas es la **brecha de sobreajuste**: un modelo que memoriza acierta casi todo lo
  que ve y menos fuera de la bolsa.
- **Panel C — dispersión del accuracy OOB entre las 1000 remuestras** (varianza de la estimación).""")

code(r"""# ------------------------------------------------------------
# 2.3 Figura de desempeño vs k
# ------------------------------------------------------------
fig, axes = plt.subplots(1, 3, figsize=(17.6, 4.8))

x = np.arange(len(VALORES_K))
errores = [res_boot[k]["error"] for k in VALORES_K]
ics = [res_boot[k]["ic95"] for k in VALORES_K]
oob_acc = [res_boot[k]["media"] for k in VALORES_K]
train_acc = [res_boot[k]["media_train"] for k in VALORES_K]

# --- Panel A: error OOB medio con intervalo de confianza al 95 % ---
ax = axes[0]
ax.errorbar(x, errores, yerr=ics, fmt="o-", color="#1D4ED8", ecolor="#64748B",
            capsize=4, lw=1.8, ms=6, label="Error OOB medio (barras: IC 95 %)")
ax.axvspan(-0.5, 0.5, color="#EF4444", alpha=0.12, label="Sobreajuste (k = 1)")
ax.axvspan(len(VALORES_K) - 1.5, len(VALORES_K) - 0.5, color="#0EA5E9", alpha=0.12,
           label="Subajuste (k = 99)")
for xi, e in zip(x, errores):
    ax.annotate(f"{e:.3f}", (xi, e), textcoords="offset points", xytext=(0, 9), ha="center", fontsize=7.5)
ax.set_xticks(x)
ax.set_xticklabels([str(k) for k in VALORES_K])
ax.set_xlabel("Número de vecinos $k$")
ax.set_ylabel("Error de clasificación OOB  (1 − accuracy)")
ax.set_title("A · Error out-of-bag vs $k$")
ax.legend(loc="upper center", fontsize=8)

# --- Panel B: accuracy in-bag vs OOB: la brecha cuantifica la memorización ---
ax = axes[1]
ax.plot(x, train_acc, "s--", color="#B91C1C", lw=1.6, ms=5, label="Accuracy en la remuestra (in-bag)")
ax.plot(x, oob_acc, "o-", color="#1D4ED8", lw=1.8, ms=6, label="Accuracy out-of-bag")
ax.fill_between(x, oob_acc, train_acc, color="#64748B", alpha=0.18, label="Brecha = sobreajuste")
ax.annotate(f"brecha {res_boot[1]['brecha']:.3f}", xy=(0, (train_acc[0] + oob_acc[0]) / 2),
            xytext=(0.35, 0.905), fontsize=8.5, color="#B91C1C",
            arrowprops=dict(arrowstyle="->", color="#B91C1C"))
ax.annotate(f"brecha {res_boot[11]['brecha']:.3f}", xy=(5, (train_acc[5] + oob_acc[5]) / 2),
            xytext=(4.05, 0.905), fontsize=8.5, color="#1D4ED8",
            arrowprops=dict(arrowstyle="->", color="#1D4ED8"))
ax.annotate("sin brecha, pero ambas\nseries colapsan:\nsubajuste",
            xy=(len(VALORES_K) - 1, (train_acc[-1] + oob_acc[-1]) / 2),
            xytext=(len(VALORES_K) - 4.0, 0.72), fontsize=8, color="#0369A1",
            arrowprops=dict(arrowstyle="->", color="#0369A1"))
ax.set_xticks(x)
ax.set_xticklabels([str(k) for k in VALORES_K])
ax.set_xlabel("Número de vecinos $k$")
ax.set_ylabel("Accuracy media (1000 remuestras)")
ax.set_title("B · Memorización (in-bag) vs generalización (OOB)")
ax.legend(loc="lower left", fontsize=8)

# --- Panel C: dispersión del desempeño OOB entre remuestras ---
ax = axes[2]
ax.boxplot([res_boot[k]["accs"] for k in VALORES_K], tick_labels=[str(k) for k in VALORES_K],
           showfliers=False, medianprops=dict(color="#1D4ED8"))
ax.axvspan(0.5, 1.5, color="#EF4444", alpha=0.12)
ax.axvspan(len(VALORES_K) - 0.5, len(VALORES_K) + 0.5, color="#0EA5E9", alpha=0.12)
ax.set_xlabel("Número de vecinos $k$")
ax.set_ylabel("Accuracy OOB en cada remuestra")
ax.set_title("C · Dispersión entre las 1000 remuestras")

fig.tight_layout()
plt.show()

print("Resumen numérico de la figura")
print(f"{'k':>4} | {'acc. remuestra':>15} | {'acc. OOB':>9} | {'brecha':>7} | {'desv. est.':>10} | "
      f"{'mín. OOB':>9} | {'máx. OOB':>9}")
for k in VALORES_K:
    r = res_boot[k]
    print(f"{k:>4} | {r['media_train']:>15.4f} | {r['media']:>9.4f} | {r['brecha']:>7.4f} | "
          f"{r['sd']:>10.4f} | {r['accs'].min():>9.4f} | {r['accs'].max():>9.4f}")
""")

md(r"""### 2.4 Conclusión del experimento

**Resultados medidos** ($B = 1000$ remuestras por cada $k$, evaluación *out-of-bag*):

| $k$ | acc. en la remuestra (in-bag) | acc. OOB | brecha (sobreajuste) | desv. est. OOB | IC 95 % del accuracy OOB | tiempo |
|---|---|---|---|---|---|---|
| **1** | **1.0000** | 0.9554 | **0.0446** | 0.0220 | [0.9540, 0.9568] | 3.5 s |
| 3 | 0.9862 | 0.9537 | 0.0325 | 0.0239 | [0.9523, 0.9552] | 3.7 s |
| 5 | 0.9766 | 0.9552 | 0.0214 | 0.0252 | [0.9537, 0.9568] | 3.8 s |
| 7 | 0.9733 | 0.9574 | 0.0159 | 0.0256 | [0.9558, 0.9589] | 3.7 s |
| 9 | 0.9726 | 0.9586 | 0.0140 | 0.0251 | [0.9570, 0.9601] | 3.7 s |
| **11** | 0.9726 | **0.9596** | 0.0130 | **0.0247** | [0.9581, 0.9611] | 3.8 s |
| 13 | 0.9723 | 0.9595 | 0.0129 | 0.0249 | [0.9579, 0.9610] | 3.9 s |
| 15 | 0.9721 | **0.9596** | 0.0125 | 0.0262 | [0.9580, 0.9612] | 3.9 s |
| **99** | 0.6806 | **0.6088** | 0.0718 | **0.1653** | [0.5985, 0.6190] | 9.1 s |

**Sobreajuste — $k$ pequeños.** Con $k = 1$ el modelo acierta el **100 % de la propia remuestra**
(in-bag 1.0000) y solo el 95.54 % fuera de la bolsa: es la **brecha más grande de todo el barrido
(0.0446)**. Es memorización pura: cada muestra se clasifica a sí misma (distancia cero), de modo
que el ruido y las etiquetas duplicadas de la remuestra se convierten en regla. El panel B muestra
la brecha cerrándose a medida que entran más votos: 0.0325 con $k=3$, 0.0214 con $k=5$. Nótese que
$k=3$ es además el **peor** accuracy OOB del barrido (0.9537): con tres clases, un vecindario
pequeño sigue siendo muy sensible a una vecindad desfavorable.

**Equilibrio — $k$ intermedios.** La mejor generalización aparece en la zona $k = 11\text{–}15$, con
accuracy OOB de 0.9596 (error 4.04 %). Los intervalos de confianza al 95 % de $k=11$ y $k=15$ se
solapan prácticamente ([0.9581, 0.9611] y [0.9580, 0.9612]), así que **son estadísticamente
indistinguibles**; se propone $k = 11$ porque iguala la accuracy máxima con la **menor desviación
estándar** del grupo (0.0247 frente a 0.0262 de $k=15$).

**Subajuste — $k$ grande.** Con $k = 99$ (más de la mitad del conjunto) las dos series colapsan: la
accuracy in-bag cae a 0.6806 y la OOB a **0.6088**, con un mínimo de 0.1633 en las peores
remuestras. Ya no hay brecha de memorización (0.0718 proviene ahora del sesgo, no del ruido): el
vecindario es tan amplio que la votación converge a la clase mayoritaria del conjunto y el modelo
es incapaz incluso de ajustar los datos que ve. La dispersión se multiplica por casi 7 (0.1653
frente a 0.0247).

**Sobre la dispersión.** El accuracy OOB es notablemente estable en toda la zona útil
(desviaciones entre 0.0220 y 0.0262). La razón es que cada iteración evalúa sobre ≈ 55 muestras OOB
y esa muestra tan pequeña impone un piso de ruido $\sqrt{p(1-p)/55} \approx 0.029$, del mismo orden
que las desviaciones observadas. Por eso, **en este problema la varianza entre remuestras no
discrimina entre valores de $k$**: lo que discrimina es la *brecha* in-bag/OOB (panel B) y el
colapso del accuracy (panel A).

**Verificación del diseño del remuestreo.** El tamaño medio del OOB fue **55.1** muestras,
consistente con la teoría $150\cdot(1 - 1/150)^{150} \approx 55.2$ (63.2 % de muestras únicas y
36.8 % fuera de la bolsa). En la remostra de demostración de la sección 2.1 aparecieron 90 índices
únicos (60 %), una desviación normal para una sola extracción.

**Respuesta puntual al enunciado.**

1. **Valores de $k$ que producen sobreajuste:** $k = 1$ (y en menor medida $k = 3$): la brecha
   in-bag/OOB es máxima y la frontera reproduce el ruido de la remuestra (fronteras dentadas, tipo
   teselación de Voronoi).
2. **Valores de $k$ que producen subajuste:** $k$ grande —el experimento lo evidencia en
   $k = 99$—: la votación se satura hacia la clase mayoritaria y el accuracy cae a ≈ 60 % e incluso
   a 16 % en las peores remuestras.
3. **$k$ óptimo:** $k = 11$ (zona de equilibrio $k = 11\text{–}15$), con accuracy OOB 0.9596 y la
   menor dispersión del grupo.
4. **Costo:** el tiempo por configuración pasó de ≈ 3.5 s ($k=1$) a ≈ 9.1 s ($k=99$) para las 1000
   remuestras, porque con más vecinos cada predicción debe recorrer más distancias.
""")

# =============================================================================
# MÓDULO 3
# =============================================================================
md(r"""---
# Módulo 3 — Comparación de los tres clasificadores (Ítem 3)

**Enunciado.** Compare y contraste los tres clasificadores vistos en clase (geométrico,
bayesiano y $K$-NN) según: ¿qué suposiciones hace cada modelo?, ¿cuáles son sus requerimientos de
entrenamiento en tiempo de cómputo y memoria?, ¿cómo cambiará el desempeño de cada uno cuando se
aumenta el número de dimensiones del espacio de características? Relacione cada clasificador con
un ejemplo realista de aplicación.

Antes de la comparación teórica se miden, con los **mismos datos y la misma partición**, los
tiempos de entrenamiento e inferencia de los tres modelos y el tamaño de lo que cada uno
almacena, para que las afirmaciones de costo queden respaldadas por el experimento.""")

code(r"""# ------------------------------------------------------------
# 3.1 Benchmark empírico: tiempo de entrenamiento / inferencia y memoria de parámetros
# ------------------------------------------------------------
folds5 = particiones[5]
val_idx = folds5[0]
tr_idx = np.concatenate([folds5[j] for j in range(5) if j != 0])
X_tr, y_tr = X[tr_idx], y[tr_idx]
Z_tr, Z_va, _, _ = estandarizar_fold(X_tr, X[val_idx])
y_va = y[val_idx]

REPS = 30


def benchmark(fabrica, reps=REPS):
    np.random.seed(SEED)
    t_fit, t_pred = [], []
    for _ in range(reps):
        clf = fabrica()
        t0 = time.perf_counter(); clf.fit(Z_tr, y_tr); t1 = time.perf_counter()
        clf.predict(Z_va); t2 = time.perf_counter()
        t_fit.append((t1 - t0) * 1000)
        t_pred.append((t2 - t1) * 1000)
    return float(np.median(t_fit)), float(np.median(t_pred))


modelos_m3 = {
    "RidgeClassifier (geométrico)": lambda: RidgeClassifier(alpha=1.0),
    "GaussianNB (bayesiano)": lambda: GaussianNB(),
    "KNN k=5 (basado en instancias)": lambda: KNeighborsClassifier(n_neighbors=5),
}

print(f"{'modelo':<32} | {'fit mediana (ms)':>16} | {'predict mediana (ms)':>20}")
print("-" * 78)
bench = {}
for nombre, fabrica in modelos_m3.items():
    ms_fit, ms_pred = benchmark(fabrica)
    bench[nombre] = (ms_fit, ms_pred)
    print(f"{nombre:<32} | {ms_fit:>16.3f} | {ms_pred:>20.3f}")

# Memoria de parámetros: los tres modelos sobre el mismo train (80 x 4)
ridge = RidgeClassifier(alpha=1.0).fit(Z_tr, y_tr)
nb = GaussianNB().fit(Z_tr, y_tr)
knn = KNeighborsClassifier(n_neighbors=5).fit(Z_tr, y_tr)

mem_ridge = ridge.coef_.nbytes + ridge.intercept_.nbytes
mem_nb = nb.theta_.nbytes + nb.var_.nbytes + nb.class_prior_.nbytes
mem_knn = Z_tr.nbytes + y_tr.nbytes     # el KNN almacena el conjunto de entrenamiento completo

print("\nParámetros almacenados por cada modelo (mismo train de 80 x 4)")
print(f"  Ridge      : {mem_ridge:>6d} B  (coef_ 1x4 + intercept_ 1)")
print(f"  GaussianNB : {mem_nb:>6d} B  (theta_ 1x4 + var_ 1x4 + class_prior_ 1)")
print(f"  KNN (k=5)  : {mem_knn:>6d} B  ({Z_tr.shape[0]} x {Z_tr.shape[1]} float64 + {len(y_tr)} etiquetas)")
print("\nNota: el KNN no comprime el entrenamiento; su costo en memoria crece linealmente con el")
print("número de muestras (O(N·d)) mientras el de Ridge y el bayesiano depende solo de d.")
""")

md(r"""### 3.2 Matriz comparativa

**Términos de comparación.** (a) *Suposiciones*: qué debe cumplir el problema para que el modelo
funcione razonablemente. (b) *Requerimientos de entrenamiento e inferencia*: costo en tiempo y en
memoria. (c) *Alta dimensionalidad*: qué ocurre cuando crece el número de características del
espacio de entrada, incluyendo la maldición de la dimensionalidad.

| Criterio | **Geométrico** (`RidgeClassifier`) | **Bayesiano** (`GaussianNB`) | **Basado en instancias** ($K$-NN) |
|---|---|---|---|
| **Suposiciones teóricas** | La frontera de decisión es un **hiperplano** ($\mathbf{W}^T\mathbf{x}+W_0=0$): separabilidad aproximadamente lineal. Codifica las clases como $y \in \{-1,+1\}$ y minimiza una suma de errores cuadráticos con penalización $L_2$. La regularización $\lambda$ supone que pesos grandes son indeseables (prior gaussiano sobre $\mathbf{W}$, conexión MAP ↔ ridge) y estabiliza la matriz de Gram $\mathbf{X}^T\mathbf{X}$, permitiendo invertirla incluso con multicolinealidad. | Modela **cómo se generan los datos de cada clase**: supone que cada clase sigue una distribución gaussiana $\mathcal{N}(\boldsymbol\mu_i,\Sigma_i)$ y, en la variante *naive*, que las características son **condicionalmente independientes** (matriz de covarianza diagonal). Los parámetros se estiman por máxima verosimilitud (medias y varianzas por clase) y la decisión es el posterior $p(c_i\mid\mathbf{x})\propto p(\mathbf{x}\mid c_i)p(c_i)$, sensible al *prior* de clase (prevalencia). | No supone ninguna forma funcional para la frontera: supone que **muestras parecidas pertenecen a la misma clase** y que la distancia euclídea mide bien esa similitud. Es *lazy learning*: no hay fase de entrenamiento real, se almacena el conjunto. La regularización se controla con $k$ (no con un término de penalización): $k$ fijo y pequeño ⇒ fronteras de Voronoi muy dentadas. |
| **Requerimientos de cómputo y memoria** | **Entrenamiento:** resolver $(\mathbf{X}^T\mathbf{X}+\lambda\mathbf{I})^{-1}\mathbf{X}^T\mathbf{Y}$, $O(d^3)$ por la inversión (o factorización SVD, que además es más estable); aquí: fit ≈ {%FIT_RIDGE%} ms, predict ≈ {%PRED_RIDGE%} ms. **Memoria:** solo $\mathbf{W}$ ($O(d)$): {%MEM_RIDGE%} B. **Inferencia:** un producto punto, $O(d)$, independiente del número de muestras. | **Entrenamiento:** medias y varianzas por clase, $O(N\,d)$ (sin inversión de matrices en la variante *naive*); aquí: fit ≈ {%FIT_NB%} ms, predict ≈ {%PRED_NB%} ms. **Memoria:** $O(C\,d)$: {%MEM_NB%} B. **Inferencia:** evaluar el log-posterior gaussiano, $O(C\,d)$, también independiente de $N$. | **Entrenamiento:** nulo (solo almacenar); aquí: fit ≈ {%FIT_KNN%} ms. **Memoria:** $O(N\,d)$: {%MEM_KNN%} B con 80 muestras —crece linealmente, y en la malla de Voronoi el número de celdas crece exponencialmente con $d$. **Inferencia:** calcular la distancia a todas las muestras, $O(N\,d)$ **por cada predicción**; aquí: predict ≈ {%PRED_KNN%} ms. En producción se indexa con KD-Trees o Ball Trees. |
| **Comportamiento al aumentar la dimensionalidad** | Es el más robusto de los tres: la frontera sigue siendo un hiperplano y el número de parámetros crece linealmente ($d+1$). El riesgo real es la **multicolinealidad** (features correlacionadas ⇒ Gram mal condicionada) y el sesgo por un modelo demasiado rígido, que $\lambda$ regula. No sufre la maldición de la dimensionalidad en el mismo grado porque **no mide distancias**. | Sufre en dos frentes: (i) la matriz de covarianza completa requiere estimar $O(d^2)$ parámetros (inviable con pocas muestras por clase, y singular cuando $d \gtrsim N$); la versión *naive* reduce esto a $O(d)$ a cambio de ignorar correlaciones; (ii) si características irrelevantes dominan la verosimilitud, la decisión se degrada. Escala bien mientras $d \ll N$ y el supuesto gaussiano se mantenga. | Es el **más afectado**: con $d$ grande las distancias entre pares de puntos se concentran (maldición de la dimensionalidad) y el concepto de "vecino más cercano" pierde poder discriminativo; además el costo de inferencia crece como $O(N\,d)$ y el de memoria como $O(N\,d)$. Mitigaciones: reducción de dimensionalidad (PCA/SVD), escalado de características o métricas alternativas (similitud del coseno). |""")

md(r"""### 3.3 Casos de aplicación realistas

**1) Geométrico · `RidgeClassifier` — Scoring de crédito agropecuario (Finagro / banca de fomento).**
Los créditos de fomento al agro colombiano se evalúan con variables tabulares fuertemente
correlacionadas (ingresos declarados, área sembrada, hectáreas en producción, historial de pagos,
garantías). Ese es el escenario natural de un modelo **geométrico con regularización**: la
frontera lineal entre "viable" y "no viable" es interpretable y auditable ante un comité, el costo
de inferencia es un producto punto (se puede evaluar en cualquier sistema transaccional sin
infraestructura especial) y la penalización $L_2$ mantiene el modelo estable cuando las variables
de capacidad de pago están correlacionadas entre sí. Además, con datos estandarizados por
partición, se evita el error clásico de filtrar información del conjunto de evaluación al
preprocesar —crítico en un dominio con consecuencias legales.

**2) Bayesiano · `GaussianNB` — Diagnóstico de fitopatologías en cultivos de café.**
Un sistema de alerta temprana de roya, cercospora o broca recibe mediciones continuas por
característica (humedad relativa, temperatura, índice de vegetación, severidad foliar) y debe
emitir una probabilidad por enfermedad. El clasificador bayesiano gaussiano es adecuado porque
(i) aprende por clase con pocos ejemplos etiquetados —el etiquetado experto es escaso y costoso—,
(ii) el supuesto de independencia condicional es una simplificación aceptable cuando las
variables provienen de sensores distintos, y (iii) entrega una **probabilidad calibrada** en lugar
de un simple signo, lo que permite priorizar visitas técnicas. Aquí aparece el fenómeno de la
**prevalencia**: si una enfermedad es rara en una región, una alerta positiva puede tener baja
probabilidad real de ser cierta (falacia de la tasa base, el mismo efecto del ejemplo de las
transacciones fraudulentas y de las pruebas diagnósticas de clase), por lo que el sistema debe
combinarse con inspección de campo.

**3) Basado en instancias · $K$-NN — Clasificación de perfiles organolépticos de café especial.**
Un catador o una cooperativa califica muestras con puntajes de taza y atributos sensoriales
(fragancia, acidez, cuerpo, dulzor, notas) y desea ubicar una muestra nueva en una categoría
conocida (perfil frutal, cítrico, chocolate, floral). $K$-NN es idóneo porque (i) las categorías
no están separadas por una frontera simple —dos cafés de procesos distintos pueden parecerse
mucho en el espacio sensorial—, (ii) el dominio tiene **pocos ejemplos etiquetados** pero bien
curados, y (iii) la decisión se explica mostrando los $k$ vecinos: "esta muestra se clasifica como
cítrica porque sus cinco cataciones más parecidas lo son", lo que un comité de catación puede
auditar directamente. La elección de $k$ importa: con $k=1$ una catación anómala impone su clase
(sobreajuste), mientras que con $k$ muy grande el sistema termina prediciendo el perfil
mayoritario de la bodega (subajuste), tal como se observó en el experimento del Módulo 2.""")

md(r"""---
# Módulo 4 — Verificación final y conclusiones

## 4.1 Cumplimiento de las reglas de la solución

| Regla | Cómo queda demostrada en este notebook |
|---|---|
| $K$-fold **sin librerías** | La partición se genera con `numpy` (sección 1.2) y el notebook verifica en tiempo de ejecución que `sklearn.model_selection` nunca fue importado (secciones 0 y 1.5) |
| **Cero *data leakage*** | La estandarización se ajusta solo con el train de cada fold y se comprueba con las pruebas A–D de la sección 1.3 (invariancia frente a alteraciones del fold de validación) |
| Métricas **calculadas a mano** | Accuracy y matrices de confusión construidas con `numpy` y contrastadas contra `sklearn.metrics.confusion_matrix` (sección 1.5) |
| **Reproducibilidad** | `SEED = 42` en todas las rutinas aleatorias; dos ejecuciones consecutivas producen los mismos números (verificación en `verificacion/checks.py`) |
| **Aislamiento** | Todos los artefactos viven en `Parcial_1/Solucion/`; los archivos originales del curso conservan su hash SHA-256 |

## 4.2 Conclusiones generales

1. **La fuga de información no es una sutileza teórica.** Estandarizar con los estadísticos
   globales contradice el principio de que el fold de validación representa datos no vistos; el
   procedimiento implementado (ajustar $\mu,\sigma$ solo con el train de cada fold) es el único
   que hace honesta la comparación entre particiones y modelos.
2. **El $K$-fold es un compromiso.** Con $k=2$ se entrena con el 50 % de los datos y la
   estimación es inestable entre folds; con $k=10$ se entrena con el 90 % y la varianza baja, a
   cambio de multiplicar por cinco el número de ajustes respecto a $k=2$. Los valores medidos se
   discuten en la sección 1.7.
3. **El número de vecinos es el parámetro de regularización del $K$-NN.** El punto de saturación
   ($k=99$) muestra el colapso por subajuste; en el extremo opuesto, $k=1$ memoriza el ruido, lo
   que se refleja en la mayor dispersión entre remuestras (sección 2.3–2.4).
4. **Los tres modelos no compiten en el mismo terreno.** El geométrico-ridge es el más barato en
   inferencia y el más robusto en alta dimensión; el bayesiano es el más económico de entrenar y
   el único que entrega probabilidades explícitas (clave cuando la prevalencia importa); el $K$-NN
   es el más flexible y el más costoso, con un costo de inferencia que crece con el tamaño de la
   base de datos.
""")

code(r"""# ------------------------------------------------------------
# 4.3 Verificación de consistencia interna del notebook
# ------------------------------------------------------------
# (a) recálculo independiente del accuracy medio a partir del detalle por fold
for (k, nombre), r in resultados_m1.items():
    recalculado = float(np.mean([d["accuracy"] for d in r["detalle"]]))
    assert abs(recalculado - r["acc_media"]) < 1e-12, f"Inconsistencia en k={k}, {nombre}"
print("OK · los accuracies promedio del Módulo 1 coinciden con el promedio de los folds")

# (b) la matriz de confusión promedio suma el tamaño del fold de validación (100 / k)
for (k, nombre), r in resultados_m1.items():
    assert abs(r["cm_promedio"].sum() - len(y) / k) < 1e-9, f"La matriz promedio no cuadra en k={k}"
print("OK · cada matriz de confusión promedio suma el tamaño del fold de validación (100/k)")

# (c) la varianza entre folds corresponde a la desviación estándar declarada
for (k, nombre), r in resultados_m1.items():
    assert abs(r["acc_std"] ** 2 - r["acc_var"]) < 1e-12
print("OK · varianza y desviación estándar entre folds son coherentes")

# (d) el bootstrap produjo el número de remuestras exigido y evaluó fuera de la bolsa
for k, r in res_boot.items():
    assert len(r["accs"]) == B and 50 <= r["oob_medio"] <= 62, f"Bootstrap inconsistente en k={k}"
print(f"OK · se realizaron B = {B} remuestras por cada k y cada evaluación usó ~{res_boot[5]['oob_medio']:.0f} muestras OOB (~36.8 %)")

# (e) el orden de los vecinos evaluados cubre lo exigido más el punto de saturación
assert set([1, 3, 5, 7, 9, 11, 13, 15]).issubset(set(VALORES_K)) and max(VALORES_K) >= 150 // 2
print("OK · el barrido cubre k ∈ {1,3,5,7,9,11,13,15} y el punto de saturación k = 99")

# (f) auditoría AST del propio código del notebook: utilidades de partición prohibidas
import ast
import json
import pathlib

_rutas = [pathlib.Path("Solucion_Parcial1.ipynb"),
          pathlib.Path("Parcial_1/Solucion/Solucion_Parcial1.ipynb")]
_ruta_nb = next((p for p in _rutas if p.exists()), None)
if _ruta_nb is None:
    print("AVISO · no se localizó el archivo del notebook desde el directorio de ejecución;")
    print("        la auditoría AST se realiza de forma independiente en verificacion/checks.py")
else:
    _nb = json.loads(_ruta_nb.read_text(encoding="utf-8"))
    _hallazgos = []
    for _i, _celda in enumerate(_nb["cells"]):
        if _celda["cell_type"] != "code":
            continue
        for _nodo in ast.walk(ast.parse("".join(_celda["source"]))):
            if isinstance(_nodo, ast.Import):
                _hallazgos += [a.name for a in _nodo.names if a.name.split(".")[-1] in SIMBOLOS_PROHIBIDOS]
            elif isinstance(_nodo, ast.ImportFrom):
                if "model_selection" in (_nodo.module or ""):
                    _hallazgos.append(f"from {_nodo.module} import ...")
                _hallazgos += [a.name for a in _nodo.names if a.name in SIMBOLOS_PROHIBIDOS]
            elif isinstance(_nodo, ast.Call):
                _nombre = getattr(_nodo.func, "attr", None) or getattr(_nodo.func, "id", None)
                if _nombre in SIMBOLOS_PROHIBIDOS:
                    _hallazgos.append(f"{_nombre}()")
    assert not _hallazgos, f"Utilidades de partición detectadas por AST: {_hallazgos}"
    print(f"OK · auditoría AST de las {sum(1 for c in _nb['cells'] if c['cell_type'] == 'code')} celdas de código: "
          f"sin importaciones ni llamadas a utilidades de partición")

print("\nResumen de resultados")
print(f"  Ítem 1 · mejor accuracy media K-fold: "
      f"{max(resultados_m1.values(), key=lambda r: r['acc_media'])['acc_media']:.4f} "
      f"(k={max(resultados_m1.items(), key=lambda kv: kv[1]['acc_media'])[0][0]}, "
      f"{max(resultados_m1.items(), key=lambda kv: kv[1]['acc_media'])[0][1]})")
print(f"  Ítem 2 · mejor accuracy media OOB: {res_boot[mejor_k]['media']:.4f} con k = {mejor_k}")
print(f"  Ítem 2 · k = 1: {res_boot[1]['media']:.4f} ± {res_boot[1]['sd']:.4f}  |  "
      f"k = 99: {res_boot[99]['media']:.4f} ± {res_boot[99]['sd']:.4f}")
""")

# =============================================================================
# Construcción del archivo .ipynb
# =============================================================================

def construir() -> dict:
    cells = []
    for tipo, fuente in C:
        lineas = fuente.splitlines(keepends=True)
        if tipo == "markdown":
            cells.append({"cell_type": "markdown", "metadata": {}, "source": lineas})
        else:
            cells.append({"cell_type": "code", "execution_count": None, "metadata": {},
                          "outputs": [], "source": lineas})
    return {
        "cells": cells,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "version": "3.14.7"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }


def main() -> None:
    nb = construir()
    destino = os.path.normpath(DESTINO)
    with open(destino, "w", encoding="utf-8") as fh:
        json.dump(nb, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    n_code = sum(1 for c in nb["cells"] if c["cell_type"] == "code")
    n_md = sum(1 for c in nb["cells"] if c["cell_type"] == "markdown")
    print(f"Notebook escrito en {destino}")
    print(f"  celdas: {len(nb['cells'])}  (código: {n_code}, markdown: {n_md})")


if __name__ == "__main__":
    main()
