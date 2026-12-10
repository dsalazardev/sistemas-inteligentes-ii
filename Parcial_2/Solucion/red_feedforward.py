"""Red neuronal feedforward artesanal (numpy puro) — compatible con scikit-learn.

Implementa el perceptrón multicapa del curso (6 - ANN.ipynb) generalizado a:
  * cualquier número de capas ocultas y neuronas por capa
  * cualquier función de activación oculta (tanh, relu, logistic)
  * K clases con softmax + entropía cruzada en la salida

Backpropagation: Eq. 1 y Eq. 2 del material, generalizadas a L capas:

    delta_salida = s - y                      (softmax + entropía cruzada)
    delta_l      = (delta_{l+1} @ W_l^T) * f'(Z_l)
    gradW_l      = A_{l-1}^T @ delta_l / N
    gradb_l      = mean(delta_l)

Para tanh, f'(Z) = 1 - a^2, que es exactamente el factor (1 - s_k^2) de la Eq. 1.
"""

import numpy as np
from sklearn.base import BaseEstimator, ClassifierMixin


class RedFeedforward(BaseEstimator, ClassifierMixin):
    def __init__(self, capas_ocultas=(100,), activacion="tanh", alpha=0.05,
                 momentum=0.9, epocas=500, early_stopping=True,
                 validation_fraction=0.1, n_iter_no_change=30, seed=42):
        self.capas_ocultas = capas_ocultas
        self.activacion = activacion
        self.alpha = alpha
        self.momentum = momentum
        self.epocas = epocas
        self.early_stopping = early_stopping
        self.validation_fraction = validation_fraction
        self.n_iter_no_change = n_iter_no_change
        self.seed = seed

    # ------------------------------------------------------------------ math
    @staticmethod
    def _f(z, nombre):
        if nombre == "tanh":
            return np.tanh(z)
        if nombre == "relu":
            return np.maximum(0.0, z)
        if nombre == "logistic":
            return 1.0 / (1.0 + np.exp(-np.clip(z, -500, 500)))
        raise ValueError(f"activación no soportada: {nombre}")

    @staticmethod
    def _df(z, a, nombre):
        if nombre == "tanh":
            return 1.0 - a ** 2
        if nombre == "relu":
            return (z > 0).astype(float)
        if nombre == "logistic":
            return a * (1.0 - a)
        raise ValueError(f"activación no soportada: {nombre}")

    @staticmethod
    def _softmax(z):
        z = z - z.max(axis=1, keepdims=True)
        e = np.exp(z)
        return e / e.sum(axis=1, keepdims=True)

    def _forward(self, X):
        A, Z = [X], []
        for l in range(self.n_capas_):
            z = A[-1] @ self.W_[l] + self.b_[l]
            Z.append(z)
            A.append(self._softmax(z) if l == self.n_capas_ - 1 else self._f(z, self.activacion))
        return A, Z

    # ------------------------------------------------------------------- fit
    def fit(self, X, y):
        X = np.asarray(X, dtype=float)
        rng = np.random.default_rng(self.seed)
        self.classes_, y_idx = np.unique(y, return_inverse=True)
        n_clases = len(self.classes_)
        Y = np.eye(n_clases)[y_idx]

        if self.early_stopping:
            idx_val = []
            for c in range(n_clases):
                idx_c = np.flatnonzero(y_idx == c)
                rng.shuffle(idx_c)
                k = max(1, int(round(len(idx_c) * self.validation_fraction)))
                idx_val.extend(idx_c[:k])
            idx_val = np.array(sorted(idx_val))
            m = np.ones(len(X), dtype=bool)
            m[idx_val] = False
            X_tr, Y_tr, y_tr = X[m], Y[m], y_idx[m]
            X_va, y_va = X[idx_val], y_idx[idx_val]
        else:
            X_tr, Y_tr, y_tr = X, Y, y_idx
            X_va = y_va = None

        capas = [X.shape[1]] + list(self.capas_ocultas) + [n_clases]
        self.n_capas_ = len(capas) - 1
        self.W_, self.b_ = [], []
        for fan_in, fan_out in zip(capas[:-1], capas[1:]):
            escala = np.sqrt(2.0 / fan_in) if self.activacion == "relu" else np.sqrt(1.0 / fan_in)
            self.W_.append(rng.normal(0.0, escala, size=(fan_in, fan_out)))
            self.b_.append(np.zeros(fan_out))

        vW = [np.zeros_like(w) for w in self.W_]
        vb = [np.zeros_like(b) for b in self.b_]

        self.loss_curve_, self.val_curve_ = [], []
        mejor, mejor_puntaje, sin_mejora = (None, None, 0), -np.inf, 0
        n = len(X_tr)

        for _ in range(self.epocas):
            A, Z = self._forward(X_tr)

            delta = (A[-1] - Y_tr) / n          # Eq. 1 generalizada (softmax + CE)
            for l in range(self.n_capas_ - 1, -1, -1):
                gW = A[l].T @ delta
                gb = delta.sum(axis=0)
                if l > 0:                        # Eq. 2 generalizada
                    delta = (delta @ self.W_[l].T) * self._df(Z[l - 1], A[l], self.activacion)
                vW[l] = self.momentum * vW[l] - self.alpha * gW
                vb[l] = self.momentum * vb[l] - self.alpha * gb
                self.W_[l] += vW[l]
                self.b_[l] += vb[l]

            self.loss_curve_.append(
                float(-np.mean(np.log(np.clip(A[-1][np.arange(n), y_tr], 1e-12, 1.0)))))

            if self.early_stopping:
                acierto = float((self.predict(X_va) == self.classes_[y_va]).mean())
                self.val_curve_.append(acierto)
                if acierto > mejor_puntaje + 1e-5:
                    mejor_puntaje, sin_mejora = acierto, 0
                    mejor = ([w.copy() for w in self.W_], [b.copy() for b in self.b_], len(self.loss_curve_))
                else:
                    sin_mejora += 1
                    if sin_mejora >= self.n_iter_no_change:
                        break

        if mejor[0] is not None:
            self.W_, self.b_ = mejor[0], mejor[1]
            self.best_epoch_, self.best_score_ = mejor[2], mejor_puntaje
        else:
            self.best_epoch_, self.best_score_ = len(self.loss_curve_), float("nan")
        self.n_iter_ = len(self.loss_curve_)
        return self

    # --------------------------------------------------------------- predict
    def predict_proba(self, X):
        return self._forward(np.asarray(X, dtype=float))[0][-1]

    def predict(self, X):
        return self.classes_[self.predict_proba(X).argmax(axis=1)]
