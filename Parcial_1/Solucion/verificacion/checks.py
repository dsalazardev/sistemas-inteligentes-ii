"""checks.py — Verificación automatizada del entregable del Parcial 1.

Comprueba, sobre el notebook `Parcial_1/Solucion/Solucion_Parcial1.ipynb`:

1. Integridad de los archivos originales del curso (SHA-256 contra la línea base).
2. Ausencia de utilidades de partición prohibidas (análisis con AST del código de las celdas).
3. Secuencia de ejecución lineal (todas las celdas de código ejecutadas, contadores 1..N).
4. Salidas embebidas (numéricas y figuras) en todos los módulos.
5. Recálculo independiente de las métricas del Ítem 1 y del bootstrap del Ítem 2.
6. Determinismo: dos ejecuciones consecutivas producen los mismos números.

Uso:
    python checks.py                                   # verifica el notebook final
    python checks.py --prev <notebook_anterior.ipynb>  # añade la prueba de determinismo

Salida: informe por consola y `verificacion/reporte_verificacion.md`.
"""

from __future__ import annotations

import argparse
import ast
import datetime
import hashlib
import json
import os
import re
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))
NB_DEFECTO = os.path.join(RAIZ, "Parcial_1", "Solucion", "Solucion_Parcial1.ipynb")
LINEA_BASE = os.path.join(AQUI, "linea_base_hashes.txt")
REPORTE = os.path.join(AQUI, "reporte_verificacion.md")

PROHIBIDOS = {
    "KFold", "StratifiedKFold", "GroupKFold", "ShuffleSplit", "StratifiedShuffleSplit",
    "cross_val_score", "cross_validate", "train_test_split", "LeaveOneOut", "RepeatedKFold",
}
MODULO_PROHIBIDO = "model_selection"
SEED = 42

RESULTADOS: list[tuple[str, bool, str]] = []


def registrar(nombre: str, ok: bool, detalle: str = "") -> None:
    RESULTADOS.append((nombre, ok, detalle))
    print(f"[{'OK ' if ok else 'FALLA'}] {nombre}" + (f" — {detalle}" if detalle else ""))


def celdas(nb: dict):
    return nb["cells"]


def fuentes_codigo(nb: dict):
    return ["".join(c["source"]) for c in celdas(nb) if c["cell_type"] == "code"]


def texto_salidas(nb: dict) -> str:
    """Concatena todas las salidas textuales del notebook."""
    partes = []
    for c in celdas(nb):
        for o in c.get("outputs", []) or []:
            if o.get("output_type") == "stream":
                partes.append("".join(o.get("text", [])))
            elif o.get("output_type") in ("execute_result", "display_data"):
                d = o.get("data", {})
                if "text/plain" in d:
                    v = d["text/plain"]
                    partes.append("".join(v) if isinstance(v, list) else str(v))
    return "\n".join(partes)


# --------------------------------------------------------------------------
# 1. Integridad de los originales
# --------------------------------------------------------------------------
def check_hashes() -> None:
    if not os.path.exists(LINEA_BASE):
        registrar("Línea base de hashes", False, "no se encontró linea_base_hashes.txt")
        return
    filas = [l for l in open(LINEA_BASE, encoding="utf-8").read().splitlines()
             if l.strip() and not l.startswith("#")]
    fallos = []
    for fila in filas:
        sha, tam, mtime, rel = [x.strip() for x in fila.split("|")]
        p = os.path.join(RAIZ, rel)
        if not os.path.exists(p):
            fallos.append(f"{rel}: ausente")
            continue
        h = hashlib.sha256(open(p, "rb").read()).hexdigest()
        if h != sha:
            fallos.append(f"{rel}: hash distinto")
    registrar("Integridad de los archivos originales",
              not fallos,
              f"{len(filas)} archivos verificados" + ("" if not fallos else f" · fallos: {fallos}"))


# --------------------------------------------------------------------------
# 2. Utilidades de partición prohibidas (análisis con AST)
# --------------------------------------------------------------------------
def check_prohibidos(nb: dict) -> None:
    hallazgos = []
    for i, codigo in enumerate(fuentes_codigo(nb)):
        try:
            arbol = ast.parse(codigo)
        except SyntaxError as e:  # no debería ocurrir
            hallazgos.append(f"celda {i}: sintaxis inválida ({e})")
            continue
        for nodo in ast.walk(arbol):
            if isinstance(nodo, ast.Import):
                for a in nodo.names:
                    if MODULO_PROHIBIDO in a.name or a.name.split(".")[-1] in PROHIBIDOS:
                        hallazgos.append(f"celda {i}: import {a.name}")
            elif isinstance(nodo, ast.ImportFrom):
                mod = nodo.module or ""
                if MODULO_PROHIBIDO in mod:
                    hallazgos.append(f"celda {i}: from {mod} import ...")
                for a in nodo.names:
                    if a.name in PROHIBIDOS:
                        hallazgos.append(f"celda {i}: from {mod} import {a.name}")
            elif isinstance(nodo, ast.Call):
                f = nodo.func
                nombre = getattr(f, "attr", None) or getattr(f, "id", None)
                if nombre in PROHIBIDOS:
                    hallazgos.append(f"celda {i}: llamada a {nombre}()")
    registrar("Sin utilidades de partición de librerías",
              not hallazgos,
              "análisis AST de las celdas de código" + ("" if not hallazgos else f" · {hallazgos}"))


# --------------------------------------------------------------------------
# 3. Secuencia de ejecución y 4. salidas embebidas
# --------------------------------------------------------------------------
def check_ejecucion(nb: dict) -> None:
    contadores = [c.get("execution_count") for c in celdas(nb) if c["cell_type"] == "code"]
    sin_ejecutar = [i for i, c in enumerate(contadores) if c is None]
    esperado = list(range(1, len(contadores) + 1))
    registrar("Todas las celdas de código ejecutadas",
              not sin_ejecutar,
              f"{len(contadores)} celdas de código")
    registrar("Secuencia de ejecución lineal (1..N)",
              contadores == esperado,
              f"contadores: {contadores[:6]}...{contadores[-3:]}" if contadores else "sin celdas")

    codigo_con_salida = [i for i, c in enumerate(celdas(nb))
                         if c["cell_type"] == "code" and c.get("outputs")]
    codigo_total = [i for i, c in enumerate(celdas(nb)) if c["cell_type"] == "code"]
    registrar("Salidas embebidas en todas las celdas de código",
              len(codigo_con_salida) == len(codigo_total),
              f"{len(codigo_con_salida)}/{len(codigo_total)} celdas con salida")

    imagenes = sum(1 for c in celdas(nb) for o in (c.get("outputs") or [])
                   if "image/png" in (o.get("data") or {}))
    registrar("Figuras embebidas", imagenes >= 1, f"{imagenes} figura(s) image/png")

    salida = texto_salidas(nb)
    for esperado_txt in ("OK prueba A", "OK prueba B", "OK prueba C", "OK prueba D",
                         "OK control 1", "OK control 2", "OK control 3"):
        if esperado_txt not in salida:
            registrar("Aserciones internas del notebook", False, f"falta '{esperado_txt}'")
            return
    registrar("Aserciones internas del notebook", True,
              "pruebas anti-leakage A-D y controles 1-3 presentes en las salidas")


# --------------------------------------------------------------------------
# 5. Recálculo independiente
# --------------------------------------------------------------------------
def extraer_m1(nb: dict) -> dict:
    """Lee la tabla resumen de la sección 1.4b: k | modelo | acc | varianza | desv."""
    salida = texto_salidas(nb)
    filas = {}
    patron = re.compile(r"^\s*(\d+)\s*\|\s*(.+?)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|", re.M)
    for m in patron.finditer(salida):
        k = int(m.group(1))
        modelo = m.group(2).strip()
        if "GaussianNB" in modelo or "RidgeClassifier" in modelo:
            filas[(k, modelo)] = (float(m.group(3)), float(m.group(4)), float(m.group(5)))
    return filas


def extraer_m2(nb: dict) -> dict:
    """Lee la tabla del barrido bootstrap (sección 2.2).

    Columnas: k | acc. remuestra | acc. OOB | brecha | error OOB | desv. est. | IC 95 % | tiempo.
    El patrón se ancla en la columna del intervalo de confianza para no confundirse con la
    tabla de resumen de la figura (que comparte las primeras columnas).
    """
    salida = texto_salidas(nb)
    filas = {}
    patron = re.compile(
        r"^\s*(\d+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*\[[\d.,\s]+\]",
        re.M)
    for m in patron.finditer(salida):
        k = int(m.group(1))
        if k in (1, 3, 5, 7, 9, 11, 13, 15, 99):
            filas[k] = (float(m.group(3)), float(m.group(6)), float(m.group(5)))   # media OOB, sd, error
    return filas


def recalcular_m1() -> dict:
    from sklearn.datasets import load_iris
    from sklearn.linear_model import RidgeClassifier
    from sklearn.naive_bayes import GaussianNB

    iris = load_iris()
    m = iris.target != 0
    X, y = iris.data[m].astype(float), iris.target[m]

    def particion(n, k, seed=SEED):
        rng = np.random.RandomState(seed)
        return [np.asarray(f) for f in np.array_split(rng.permutation(n), k)]

    def evaluar(k, fabrica):
        folds = particion(len(y), k)
        accs = []
        for i, val in enumerate(folds):
            tr = np.concatenate([folds[j] for j in range(k) if j != i])
            mu = X[tr].mean(axis=0)
            sd = X[tr].std(axis=0, ddof=0)
            Ztr, Zva = (X[tr] - mu) / sd, (X[val] - mu) / sd
            clf = fabrica().fit(Ztr, y[tr])
            accs.append(float(np.mean(clf.predict(Zva) == y[val])))
        accs = np.array(accs)
        return float(accs.mean()), float(accs.var(ddof=0)), float(accs.std(ddof=0))

    salida = {}
    for k in (2, 5, 10):
        salida[(k, "GaussianNB (bayesiano)")] = evaluar(k, GaussianNB)
        salida[(k, "RidgeClassifier (geométrico, λ=1)")] = evaluar(k, lambda: RidgeClassifier(alpha=1.0))
    return salida


def recalcular_m2(ks=(1, 15)) -> dict:
    """Recalcula el bootstrap OOB de forma independiente para los k indicados."""
    from sklearn.datasets import load_iris
    from sklearn.neighbors import KNeighborsClassifier

    iris = load_iris()
    X, y = iris.data.astype(float), iris.target
    salida = {}
    for k in ks:
        rng = np.random.RandomState(SEED)
        accs = []
        for _ in range(1000):
            idx = rng.randint(0, len(y), size=len(y))
            sel = np.zeros(len(y), dtype=bool)
            sel[idx] = True
            clf = KNeighborsClassifier(n_neighbors=k).fit(X[idx], y[idx])
            accs.append(float(np.mean(clf.predict(X[~sel]) == y[~sel])))
        accs = np.array(accs)
        salida[k] = (float(accs.mean()), float(accs.std(ddof=0)), float(1 - accs.mean()))
    return salida


def check_recalculo(nb: dict) -> None:
    # Los valores se leen de las salidas impresas con 4 decimales, por lo que la comparación
    # usa una tolerancia coherente con esa precisión de impresión (0.5·10⁻⁴ = 5·10⁻⁵).
    TOL = 5e-5
    m1_nb = extraer_m1(nb)
    m2_nb = extraer_m2(nb)
    m1_calc = recalcular_m1()
    m2_calc = recalcular_m2()

    fallos = []
    for clave, (acc, var, sd) in m1_calc.items():
        if clave not in m1_nb:
            fallos.append(f"no se encontró {clave} en las salidas")
            continue
        acc_nb, var_nb, sd_nb = m1_nb[clave]
        if abs(acc_nb - acc) > TOL or abs(var_nb - var) > TOL:
            fallos.append(f"{clave}: notebook ({acc_nb:.6f}, {var_nb:.6f}) ≠ recálculo ({acc:.6f}, {var:.6f})")
    registrar("Recálculo independiente del Ítem 1", not fallos,
              f"{len(m1_calc)} configuraciones (k × modelo) verificadas con tolerancia 5e-05"
              + ("" if not fallos else f" · {fallos}"))

    fallos2 = []
    for k, (media, sd, err) in m2_calc.items():
        if k not in m2_nb:
            fallos2.append(f"no se encontró k={k} en las salidas")
            continue
        media_nb, sd_nb, err_nb = m2_nb[k]
        if abs(media_nb - media) > TOL or abs(sd_nb - sd) > TOL:
            fallos2.append(f"k={k}: notebook ({media_nb:.6f}, {sd_nb:.6f}) ≠ recálculo ({media:.6f}, {sd:.6f})")
    registrar("Recálculo independiente del Ítem 2 (bootstrap OOB)", not fallos2,
              f"k ∈ {{{', '.join(str(k) for k in m2_calc)}}} recalculados con B=1000 y tolerancia 5e-05"
              + ("" if not fallos2 else f" · {fallos2}"))


# --------------------------------------------------------------------------
# 6. Determinismo
# --------------------------------------------------------------------------
def check_determinismo(nb: dict, prev_path: str) -> None:
    if not prev_path or not os.path.exists(prev_path):
        registrar("Determinismo entre ejecuciones", False, "no se entregó notebook previo (--prev)")
        return
    prev = json.load(open(prev_path, encoding="utf-8"))
    a1, a2 = extraer_m1(nb), extraer_m1(prev)
    b1, b2 = extraer_m2(nb), extraer_m2(prev)
    iguales = a1 == a2 and b1 == b2 and a1 and b1
    registrar("Determinismo entre ejecuciones", iguales,
              f"{len(a1)} métricas del Ítem 1 y {len(b1)} del Ítem 2 comparadas entre dos corridas")


# --------------------------------------------------------------------------
# Informe
# --------------------------------------------------------------------------
def _ruta_legible(p: str | None) -> str:
    """Ruta relativa a la raíz del proyecto si es posible; absoluta si queda fuera."""
    if not p or not os.path.exists(p):
        return "no aplica"
    try:
        rel = os.path.relpath(p, RAIZ)
        if not rel.startswith(".."):
            return rel
    except ValueError:
        pass
    return os.path.abspath(p)


def escribir_reporte(nb_path: str, prev: str | None) -> None:
    ok_total = all(ok for _, ok, _ in RESULTADOS)
    lineas = [
        "# Reporte de verificación — Solución del Parcial 1",
        "",
        f"- **Fecha:** {datetime.datetime.now().isoformat(timespec='seconds')}",
        f"- **Notebook verificado:** `{_ruta_legible(nb_path)}`",
        f"- **Notebook de comparación (determinismo):** `{_ruta_legible(prev)}`",
        f"- **Resultado global:** {'TODO OK' if ok_total else 'CON FALLAS'}",
        "",
        "| # | Comprobación | Resultado | Detalle |",
        "|---|---|---|---|",
    ]
    for i, (nombre, ok, detalle) in enumerate(RESULTADOS, 1):
        lineas.append(f"| {i} | {nombre} | {'OK' if ok else 'FALLA'} | {detalle} |")
    lineas += [
        "",
        "## Alcance de la verificación",
        "",
        "- Integridad de los 7 archivos originales del curso por SHA-256 contra la línea base.",
        "- Ausencia de utilidades de partición mediante análisis AST del código de cada celda.",
        "- Ejecución completa y lineal (contadores 1..N) con salidas y figuras embebidas.",
        "- Recálculo independiente de las métricas de los ítems 1 y 2 con el mismo algoritmo y semilla.",
        "- Determinismo: comparación de las métricas extraídas de dos ejecuciones consecutivas.",
        "",
        "Los tiempos de cómputo impresos en el notebook **no** se comparan entre ejecuciones: son",
        "mediciones de rendimiento del equipo y varían entre corridas por diseño.",
    ]
    open(REPORTE, "w", encoding="utf-8").write("\n".join(lineas) + "\n")
    print(f"\nInforme escrito en {REPORTE}")
    print(f"RESULTADO GLOBAL: {'TODO OK' if ok_total else 'CON FALLAS'}")


def main() -> int:
    ap = argparse.ArgumentParser(description="Verificación del entregable del Parcial 1")
    ap.add_argument("--nb", default=NB_DEFECTO, help="notebook a verificar")
    ap.add_argument("--prev", default=None, help="notebook de una ejecución anterior (determinismo)")
    args = ap.parse_args()

    nb = json.load(open(args.nb, encoding="utf-8"))
    print(f"Verificando {args.nb}\n")
    check_hashes()
    check_prohibidos(nb)
    check_ejecucion(nb)
    check_recalculo(nb)
    check_determinismo(nb, args.prev)
    escribir_reporte(args.nb, args.prev)
    return 0 if all(ok for _, ok, _ in RESULTADOS) else 1


if __name__ == "__main__":
    sys.exit(main())
