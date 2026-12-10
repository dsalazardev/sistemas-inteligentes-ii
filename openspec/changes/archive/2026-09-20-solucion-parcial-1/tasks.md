# Tasks

## 1. Preparación y línea base

- [x] 1.1 Crear `Parcial_1/Solucion/` y `Parcial_1/Solucion/verificacion/`; verificar con `ls` que ambas existen y que no contenían archivos previos
- [x] 1.2 Registrar hash SHA-256 y fecha de modificación de los originales intocables (`Parcial_1/1 - Introducción al aprendizaje de máquina.ipynb`, `Parcial_1/2 - Clasificadores_generativos y validación.ipynb`, `Parcial_1/3 - Inferencia bayesiana.ipynb`, `Parcial_1/Parcial1.md`, `Parcial_1/Parcial1.pdf`, `1 - Introducción al aprendizaje de máquina versión estudiantes.ipynb`) en `Parcial_1/Solucion/verificacion/linea_base_hashes.txt`; verificar que el archivo contiene las seis entradas
- [x] 1.3 Confirmar el entorno de ejecución con el intérprete del `.venv` (`python -c "import sys, numpy, sklearn, matplotlib; print(sys.version, numpy.__version__, sklearn.__version__, matplotlib.__version__)"`) y verificar que reporta Python 3.14.x, numpy 2.5.2, scikit-learn 1.9.0 y matplotlib 3.11.1

## 2. Módulo 1 — Validación cruzada K-fold manual (Ítem 1)

- [x] 2.1 Escribir la celda de carga de datos: `load_iris` filtrado a versicolor(1) y virginica(2) con las 4 características; verificar que la salida imprime shape `(100, 4)` y el conteo 50/50 de clases
- [x] 2.2 Implementar la partición manual con primitivas de `numpy` (semilla 42, permutación y `array_split`) para $k \in \{2,5,10\}$; verificar con asserts que cada índice aparece en exactamente un fold de validación, que los tamaños son los esperados (50/20/10) y que el código no contiene utilidades de partición de librerías
- [x] 2.3 Implementar la estandarización por fold ($\mu,\sigma$ del subconjunto de entrenamiento, `ddof=0`) e incluir las dos pruebas anti-leakage (invariancia ante permutación de etiquetas del fold de validación y contraste contra la media global); verificar que ambos asserts se imprimen como verdaderos
- [x] 2.4 Implementar el bucle de evaluación por fold para `GaussianNB` y `RidgeClassifier(alpha=1)` con accuracy y matrices de confusión construidas a mano, y calcular accuracy promedio, matriz de confusión promedio y varianza entre folds; verificar que la salida muestra el detalle por fold y las tres métricas agregadas para cada $k$
- [x] 2.5 Añadir la celda de control externo que contrasta la implementación manual contra `sklearn.metrics.confusion_matrix` y contra una estandarización de referencia ajustada solo con el train de un fold; verificar igualdad exacta de matrices de confusión y de vectores transformados
- [x] 2.6 Añadir la tabla de sensibilidad de $\lambda \in \{10^{-2}, 10^{-1}, 1, 10, 100\}$ sobre las mismas particiones; verificar que la tabla reporta accuracy medio por $\lambda$ para los tres valores de $k$
- [x] 2.7 Redactar en Markdown el análisis del balance varianza/costo citando los valores medidos (varianza por $k$, número de entrenamientos $2k$ y tiempos por configuración); verificar que el texto referencia cifras concretas de la salida y no afirmaciones genéricas

## 3. Módulo 2 — K-NN y bootstrapping (Ítem 2)

- [x] 3.1 Preparar el conjunto completo (3 clases, `150 × 4`) e implementar la función de bootstrap con reemplazo ($N=150$, semilla 42) que devuelve el accuracy *out-of-bag* y el tamaño del OOB; verificar que una remuestra contiene índices duplicados y que el tamaño medio del OOB se aproxima al 36.8 %
- [x] 3.2 Ejecutar el barrido $k \in \{1,3,5,7,9,11,13,15\} \cup \{99\}$ con $B=1000$ iteraciones; verificar que la salida presenta las métricas agregadas (media, desviación estándar e intervalo de confianza al 95 %) y el tiempo de cómputo por cada $k$
- [x] 3.3 Generar la figura de desempeño versus $k$ con banda de dispersión, título, rótulos de ejes, leyenda y marcas explícitas de las zonas de sobreajuste y subajuste; verificar que la figura queda embebida con todos sus elementos y que el código declara cada rótulo
- [x] 3.4 Redactar la conclusión del experimento indicando qué valores de $k$ sobreajustan y cuáles subajustan con referencia a puntos concretos de la figura, y declarar el $k$ óptimo con su valor medido; verificar que cada afirmación cita un $k$ y un número observado

## 4. Módulo 3 — Comparativa de clasificadores (Ítem 3)

- [x] 4.1 Medir tiempos de entrenamiento e inferencia de los tres modelos sobre las mismas particiones y estimar el tamaño de los parámetros almacenados (coeficientes de ridge y Bayes, matriz de entrenamiento completa para $K$-NN); verificar que la salida presenta la tabla de tiempos y tamaños
- [x] 4.2 Redactar la matriz comparativa de los tres modelos frente a los tres criterios exigidos (suposiciones, requerimientos de cómputo y memoria, comportamiento con la dimensionalidad) en una tabla Markdown con notación matemática; verificar que las nueve celdas están completas y son coherentes con los resultados medidos
- [x] 4.3 Redactar los tres casos de aplicación realistas (contexto colombiano o experiencia propia), uno por clasificador, indicando dominio, papel del modelo y razón técnica de idoneidad; verificar que existen exactamente tres casos y que cada uno justifica la elección con las propiedades del modelo

## 5. Ejecución, verificación y documentación

- [x] 5.1 Escribir `Parcial_1/Solucion/verificacion/checks.py` que compruebe automáticamente: ausencia de utilidades de partición prohibidas, `execution_count` presente y creciente sin huecos, hashes de los archivos originales intactos y extracción de los valores numéricos clave del notebook para comparar ejecuciones
- [x] 5.2 Ejecutar el notebook completo con `jupyter nbconvert --to notebook --execute --inplace` usando el kernel del `.venv`; verificar que la ejecución termina sin errores y que todas las celdas de código quedan numeradas en orden
- [x] 5.3 Ejecutar por segunda vez el notebook desde cero y comparar los valores clave extraídos por `checks.py`; verificar que la segunda ejecución reproduce exactamente los mismos números (determinismo)
- [x] 5.4 Escribir `Parcial_1/Solucion/README.md` con el entorno requerido, los comandos exactos de reproducción y la advertencia de no modificar los archivos originales; verificar que los comandos documentados son ejecutables tal como están escritos
- [x] 5.5 Escribir `Parcial_1/Solucion/verificacion/reporte_verificacion.md` con el resultado de cada comprobación (hashes, patrones prohibidos, secuencia de ejecución, determinismo, recálculo de métricas); verificar que todas las filas quedan en estado OK
- [x] 5.6 Cerrar la verificación con `openspec validate --change "solucion-parcial-1"` sin errores y con todas las tareas de este archivo marcadas
