# Solución del Tercer Parcial — Sistemas Inteligentes II

Carpeta de entregables del **Parcial 3** (Sistemas Inteligentes II, Universidad de Caldas).
Resuelve los ítems **1, 2 y 3** del enunciado (`Parcial_3/Parcial3B.pdf`). El ítem **4** es una
sustentación presencial en clase: el notebook solo lo encuadra en una celda, sin respuestas escritas.

## Contenido de la carpeta

| Archivo | Descripción |
|---|---|
| `Daner_Alejandro_Salazar_Colorado_Parcial_3.ipynb` | **Entregable principal.** Notebook con los tres módulos del enunciado y el módulo de sustentación, ejecutado de punta a punta con todas las salidas y figuras embebidas |
| `README.md` | Este documento: entorno, reproducción y origen de los datos |
| `verificacion/linea_base_hashes.txt` | SHA-256, tamaño y fecha de los archivos originales del curso |

## Conjuntos de datos

Los tres se cargan desde archivos locales en `Parcial_3/data/`. El notebook **no descarga nada** en
tiempo de ejecución: si falta un archivo, se detiene nombrando la ruta y el origen oficial del dato.

| Ítem | Conjunto | UCI id | Ubicación local | Origen |
|---|---|---|---|---|
| 1 | Ionosphere | 52 | `data/ionosphere/ionosphere.data` | `https://archive.ics.uci.edu/static/public/52/ionosphere.zip` |
| 2 | Car Evaluation | 19 | `data/car+evaluation/car.data` | `https://archive.ics.uci.edu/static/public/19/car+evaluation.zip` |
| 3 | Glass Identification | 42 | `data/glass+identification/glass.data` | `https://archive.ics.uci.edu/static/public/42/glass+identification.zip` |

`ionosphere.data` es idéntico al CSV oficial de la UCI (`sha256 46d52186b84e20be52918adb93e8fb9926b34795ff7504c24350ae0616a04bbd`, misma forma y mismo orden de etiquetas).
Los otros dos se importaron desde sus zips oficiales; los zips quedan junto a los archivos extraídos.

## Entorno requerido

- Python **3.14.7** gestionado con **uv** (`.venv` del proyecto, ver `pyproject.toml` / `uv.lock`).
- Dependencias: `numpy 2.5.2`, `pandas 3.0.5`, `scikit-learn 1.9.0`, `scipy 1.18.1`, `matplotlib 3.11.1`, `jupyterlab` (ninguna dependencia nueva respecto a lo ya fijado).

## Reproducción

Desde la raíz del proyecto (`MACHINE_LEARNING`):

```bash
# 1) ejecutar el notebook completo y guardar las salidas
.venv/Scripts/python.exe -m jupyter nbconvert --to notebook --execute --inplace \
    "Parcial_3/Solucion/Daner_Alejandro_Salazar_Colorado_Parcial_3.ipynb"

# 2) (opcional) abrirlo de forma interactiva
.venv/Scripts/python.exe -m jupyter lab \
    "Parcial_3/Solucion/Daner_Alejandro_Salazar_Colorado_Parcial_3.ipynb"
```

En Linux o macOS, sustituir `.venv/Scripts/python.exe` por `.venv/bin/python`.
Con `uv` también funciona: `uv run jupyter nbconvert --to notebook --execute --inplace "Parcial_3/Solucion/Daner_Alejandro_Salazar_Colorado_Parcial_3.ipynb"`.

**Reproducibilidad.** Todos los procesos aleatorios usan `SEED = 42`. Dos ejecuciones consecutivas
producen exactamente las mismas métricas; se verificó comparando las 21 cifras clave extraídas de
las salidas de dos corridas completas (huella `c61973dad098727feed2af239559de6b774488f14ba4464d35ce9d97069f31e3` en ambas).

## Advertencia

No modificar los archivos originales del curso:

- `Parcial_3/7 - Selección_características.ipynb`
- `Parcial_3/8 - Decision_Trees.ipynb`
- `Parcial_3/10 - Clustering.ipynb`
- `Parcial_3/Parcial3B.pdf`
- `Parcial_3/data/ionosphere/ionosphere.data`

Sus hashes están registrados en `verificacion/linea_base_hashes.txt`. Cualquier cambio en ellos
invalida la afirmación de que la solución no alteró el material del docente.

## Notas sobre el código del material

El notebook del docente `Parcial_3/7` no se ejecuta tal cual sobre Ionosphere. Los defectos se
documentan dentro del notebook, en la sección 1.5 y en el módulo 4:

1. `knn_cv` lanza `ValueError` con etiquetas de texto (el array de predicciones es numérico).
2. `sfs` lanza `KeyError` porque indexa por etiqueta de clase.
3. Con una característica de varianza nula, los criterios 3 y 4 devuelven una selección **vacía sin lanzar excepción**.
4. Los criterios 1 a 3 no reducen dimensionalidad: incorporan todas las características.
5. El criterio de parada por meseta impide usar el resultado como familia anidada.

La solución conserva la lógica del material y corrige esos cinco puntos, dejando el diagnóstico por escrito.
