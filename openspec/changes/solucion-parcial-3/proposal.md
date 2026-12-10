# Proposal

## Why

El Tercer Parcial (ítems 1, 2 y 3 de `Parcial_3/Parcial3B.pdf` más 2.0 de sustentación oral) no tiene solución: la carpeta solo contiene el enunciado y los notebooks del docente. A diferencia de los parciales 1 y 2, aquí no existe ni notebook de entrega ni verificación.

El riesgo no es solo la ausencia de entrega. Al ejecutar el código del docente (`Parcial_3/7 - Selección_características.ipynb`) contra el primer dataset importado se reproducen cinco fallos: `knn_cv` lanza `ValueError` con etiquetas de texto, `sfs` lanza `KeyError` por indexación por etiqueta, los criterios 3 y 4 devuelven una selección **vacía sin lanzar excepción** por una columna de varianza cero, y los criterios 1 a 3 seleccionan las 33 características sin reducir nada. Copiar ese código sin verificarlo produce un entregable que parece funcionar y no hace nada, y la sustentación oral (40 % de la nota) se apoya en ese mismo notebook.

## What Changes

- Se crea el notebook de entrega `Parcial_3/Solucion/Daner_Alejandro_Salazar_Colorado_Parcial_3.ipynb`, ejecutado de punta a punta, con los tres módulos del enunciado y un cuarto módulo de sustentación.
- **Módulo 1 — Selección de características.** Dataset numérico (Ionosphere) con línea base K-NN sobre todas las características, SFS con criterio tipo filtro y SFS con criterio tipo envolvente, comparación de subconjuntos, desempeño, dimensionalidad y costo computacional, y conclusión sobre relevancia y redundancia.
- **Módulo 2 — Árboles.** Dataset categórico o mixto (Car Evaluation) con CART y Random Forest: estructura del árbol, reglas explícitas con pureza y cobertura, efecto de profundidad y poda, comparación bajo validación cruzada con condiciones idénticas, e importancia de variables contrastada con las reglas.
- **Módulo 3 — Clustering.** Dataset apto para aprendizaje no supervisado (Glass) con clustering jerárquico en tres criterios de enlazamiento, K-medias, espectral y DBSCAN; dendrogramas y puntos de corte; efecto de hiperparámetros; evaluación con el criterio J₄ y al menos una métrica interna adicional; comparación de compactación, separación, geometría y ruido.
- Se incorporan al proyecto los dos datasets restantes en `Parcial_3/data/`, con el mismo esquema que el ya importado (archivo original + metadatos + zip), de modo que el notebook no dependa de la red.
- Se sustituye la celda de Colab existente (que descarga el dataset por red y fue ejecutada en otro entorno) por carga local.
- Se añade `Parcial_3/Solucion/README.md` con el entorno y los comandos de reproducción, y `Parcial_3/Solucion/verificacion/linea_base_hashes.txt` con los hashes de los archivos del docente.

Fuera de alcance: los ítems 1 y 2 del Parcial 1 y del Parcial 2 no se tocan, y el material original del docente no se modifica.

## Capabilities

### New Capabilities

- `seleccion-caracteristicas-sfs`: define la evaluación de un clasificador K-NN antes y después de una selección secuencial hacia adelante, aplicada dos veces sobre el mismo dataset —una con un criterio de separabilidad de clase (filtro) y otra con el desempeño del clasificador (envolvente)—, de modo que la comparación entre ambas estrategias sea pareada y el corte del número de características se decida sin usar el conjunto de prueba.
- `arboles-cart-random-forest`: define el entrenamiento, la interpretación y la comparación de un árbol CART y un bosque aleatorio sobre un mismo conjunto de datos categórico o mixto, cubriendo extracción de reglas con su pureza y cobertura, efecto de la profundidad y de la poda sobre el desempeño, y contraste entre la importancia de variables y las reglas del árbol.
- `clustering-comparado`: define la aplicación y comparación de cuatro métodos de agrupamiento (jerárquico, K-medias, espectral y DBSCAN) sobre un mismo conjunto de datos no etiquetado, con evaluación mediante el criterio J₄ y una métrica interna adicional, y con análisis explícito de compactación, separación, geometría y presencia de ruido.

### Modified Capabilities

- `entregables-reproducibles`: el requisito de aislamiento hoy obliga a que todo artefacto nuevo resida en `Parcial_1/Solucion/`, lo que deja sin contrato a los parciales posteriores. Se generaliza para que cada parcial publique dentro de su propia carpeta `Parcial_<N>/Solucion/` y para que el conjunto de archivos originales intocables se declare por parcial. Los requisitos de reproducibilidad con semilla fija, de ejecución completa con salidas embebidas y de instrucciones de reproducción no cambian.

## Impact

- **Archivos nuevos:** `Parcial_3/Solucion/` (notebook, `README.md`, `verificacion/linea_base_hashes.txt`) y `Parcial_3/data/` (los dos datasets restantes con sus metadatos).
- **Archivos reemplazados:** la celda única de `Parcial_3/Solucion/Daner_Alejandro_Salazar_Colorado_Parcial_3.ipynb`, que hoy es el snippet autogenerado de UCI ejecutado en un entorno ajeno al proyecto.
- **Archivos intocables:** `Parcial_3/7 - Selección_características.ipynb`, `Parcial_3/8 - Decision_Trees.ipynb`, `Parcial_3/10 - Clustering.ipynb`, `Parcial_3/Parcial3B.pdf` y `Parcial_3/data/ionosphere/ionosphere.data` con sus metadatos.
- **Dependencias:** ninguna nueva. `numpy`, `pandas`, `scikit-learn`, `scipy` y `matplotlib` ya están fijadas en `pyproject.toml` y `uv.lock`.
- **Especificaciones:** cuatro capacidades con delta (tres nuevas, una modificada).
- **Supuesto registrado:** se adoptan Ionosphere (id 52), Car Evaluation (id 19) y Glass Identification (id 42) como datasets de los ítems 1, 2 y 3 respectivamente, según la comparación de candidatos ya realizada. Ionosphere está importado; los otros dos se importan en esta implementación. Si el docente exige una única base para los tres ítems, el alcance se reduce sin cambiar las capacidades, solo los datasets del diseño.
