# Spec Delta

## MODIFIED Requirements

### Requirement: Aislamiento de los entregables

Todo artefacto nuevo de la solución SHALL residir dentro de la carpeta `Parcial_<N>/Solucion/` del parcial que lo origina. Los notebooks del docente, los enunciados y los archivos de la raíz del proyecto SHALL permanecer sin modificaciones.

#### Scenario: Alcance de escritura respetado

- **WHEN** se comparan los archivos creados o modificados por la implementación contra el material original del parcial
- **THEN** únicamente aparecen archivos nuevos dentro de `Parcial_<N>/Solucion/` (además del root de OpenSpec) y los archivos originales conservan su contenido y su fecha de modificación

#### Scenario: Aislamiento entre parciales

- **WHEN** se implementa la solución de un parcial
- **THEN** ningún archivo de la solución de otro parcial se modifica ni se elimina
