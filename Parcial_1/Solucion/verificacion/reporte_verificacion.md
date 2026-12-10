# Reporte de verificación — Solución del Parcial 1

- **Fecha:** 2026-09-20T14:55:15
- **Notebook verificado:** `Parcial_1\Solucion\Solucion_Parcial1.ipynb`
- **Notebook de comparación (determinismo):** `Parcial_1\Solucion\verificacion\evidencia_runA.ipynb`
- **Resultado global:** TODO OK

| # | Comprobación | Resultado | Detalle |
|---|---|---|---|
| 1 | Integridad de los archivos originales | OK | 7 archivos verificados |
| 2 | Sin utilidades de partición de librerías | OK | análisis AST de las celdas de código |
| 3 | Todas las celdas de código ejecutadas | OK | 13 celdas de código |
| 4 | Secuencia de ejecución lineal (1..N) | OK | contadores: [1, 2, 3, 4, 5, 6]...[11, 12, 13] |
| 5 | Salidas embebidas en todas las celdas de código | OK | 13/13 celdas con salida |
| 6 | Figuras embebidas | OK | 1 figura(s) image/png |
| 7 | Aserciones internas del notebook | OK | pruebas anti-leakage A-D y controles 1-3 presentes en las salidas |
| 8 | Recálculo independiente del Ítem 1 | OK | 6 configuraciones (k × modelo) verificadas con tolerancia 5e-05 |
| 9 | Recálculo independiente del Ítem 2 (bootstrap OOB) | OK | k ∈ {1, 15} recalculados con B=1000 y tolerancia 5e-05 |
| 10 | Determinismo entre ejecuciones | OK | 6 métricas del Ítem 1 y 9 del Ítem 2 comparadas entre dos corridas |

## Alcance de la verificación

- Integridad de los 7 archivos originales del curso por SHA-256 contra la línea base.
- Ausencia de utilidades de partición mediante análisis AST del código de cada celda.
- Ejecución completa y lineal (contadores 1..N) con salidas y figuras embebidas.
- Recálculo independiente de las métricas de los ítems 1 y 2 con el mismo algoritmo y semilla.
- Determinismo: comparación de las métricas extraídas de dos ejecuciones consecutivas.

Los tiempos de cómputo impresos en el notebook **no** se comparan entre ejecuciones: son
mediciones de rendimiento del equipo y varían entre corridas por diseño.
