# entregables-reproducibles Specification

## Purpose

Define las condiciones de entrega del trabajo: entregables aislados en su propia carpeta, resultados reproducibles con semillas fijas y un notebook ejecutado de principio a fin cuyas salidas puedan ser verificadas, sin alterar el material original del curso.

## Requirements

### Requirement: Aislamiento de los entregables

Todo artefacto nuevo de la solución SHALL residir dentro de `Parcial_1/Solucion/`. Los notebooks del docente, el enunciado del parcial y los archivos de la raíz del proyecto SHALL permanecer sin modificaciones.

#### Scenario: Alcance de escritura respetado
- **WHEN** se comparan los archivos creados o modificados por la implementación contra el material original
- **THEN** únicamente aparecen archivos nuevos dentro de `Parcial_1/Solucion/` (además del root de OpenSpec) y los archivos originales conservan su contenido y su fecha de modificación

### Requirement: Reproducibilidad con semillas fijas

Todos los procesos aleatorios de la solución (barajado de folds, remuestreo bootstrap y cualquier inicialización de modelos) SHALL usar una semilla fija declarada explícitamente, de modo que dos ejecuciones consecutivas produzcan resultados numéricos idénticos.

#### Scenario: Determinismo entre ejecuciones
- **WHEN** se ejecuta el notebook completo dos veces desde un kernel limpio
- **THEN** los valores numéricos reportados (accuracies, varianzas, medias bootstrap) son idénticos en ambas ejecuciones

### Requirement: Ejecución completa con salidas embebidas

El notebook entregado SHALL almacenarse habiendo sido ejecutado de principio a fin con un kernel limpio, de modo que todas las salidas numéricas, tablas y gráficos queden embebidos y los contadores de ejecución evidencien un orden secuencial sin celdas pendientes.

#### Scenario: Verificación del orden de ejecución
- **WHEN** se inspecciona el archivo del notebook
- **THEN** todas las celdas de código tienen salida o contador de ejecución y los contadores forman una secuencia creciente sin huecos

#### Scenario: Salidas presentes sin re-ejecución
- **WHEN** se abre el notebook con sus salidas almacenadas, sin volver a ejecutarlo
- **THEN** se ven los resultados numéricos, tablas y figuras de los tres módulos

### Requirement: Instrucciones de reproducción

La carpeta de solución SHALL incluir un documento de reproducción con el entorno requerido, los comandos exactos para ejecutar el notebook y la advertencia de no modificar los archivos originales.

#### Scenario: Reproducción por un tercero
- **WHEN** otra persona sigue las instrucciones del documento desde el proyecto
- **THEN** puede ejecutar el notebook y obtener los mismos resultados sin pasos adicionales no documentados
