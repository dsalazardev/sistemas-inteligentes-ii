# Spec Delta

## Purpose

Define el notebook de entrega, su estructura trazable a los cinco criterios del proyecto, la ejecución completa en Colab, la cuantización condicional, la semilla y los artefactos que respaldan el informe.

## ADDED Requirements

### Requirement: Ubicación y origen del entregable

El entregable SHALL ser `Proyecto_Final/Solucion/Daner_Alejandro_Salazar_Colorado_Proyecto_Final.ipynb`, derivado del notebook ATENEA probado, y SHALL dejar intactos el enunciado y el material del docente.

#### Scenario: Archivo en la ruta exacta

- **WHEN** se revisa la carpeta de solución
- **THEN** el notebook existe en `Proyecto_Final/Solucion/Daner_Alejandro_Salazar_Colorado_Proyecto_Final.ipynb` y abre como un notebook válido

#### Scenario: Origen documentado

- **WHEN** se lee la introducción del notebook
- **THEN** declara qué celdas del notebook ATENEA se conservaron, cuáles se adaptaron y cuáles se reemplazaron, y por qué

#### Scenario: Material intocable

- **WHEN** se comparan los hashes del enunciado y de los notebooks 1-10 con la línea base
- **THEN** todos coinciden y ninguna fecha de modificación cambió

### Requirement: Ejecución completa en una sesión limpia

El notebook SHALL ejecutarse de principio a fin en una sesión limpia de Colab, sin celdas manuales ni rutas locales, y SHALL dejar todas las salidas y contadores de ejecución secuenciales.

#### Scenario: Restart and run all

- **WHEN** se ejecuta "Restart and run all" en una sesión nueva de Colab
- **THEN** la ejecución termina sin errores, todas las celdas de código tienen salida y los contadores forman la secuencia 1..N sin huecos

#### Scenario: Sin rutas locales

- **WHEN** se inspeccionan las celdas
- **THEN** ninguna lee una ruta de Windows; el dataset y el modelo se obtienen de Hugging Face o de una URL declarada

#### Scenario: Instalación declarada

- **WHEN** se revisa la primera celda de código
- **THEN** instala las dependencias exactas y luego imprime las versiones de torch, transformers, peft y bitsandbytes

### Requirement: Cuantización condicional y modo CPU

El notebook SHALL detectar el dispositivo y SHALL activar la cuantización 4-bit solo en CUDA; en CPU SHALL cargar el modelo sin cuantizar y ofrecer un modo de humo acotado, sin importar ni ejecutar `bitsandbytes`.

#### Scenario: GPU disponible

- **WHEN** `torch.cuda.is_available()` es verdadero
- **THEN** el modelo se carga en 4-bit nf4 con doble cuantización, se prepara para entrenamiento k-bit y el banner declara `DEVICE=cuda` y `MODO_COMPLETO`

#### Scenario: CPU sin GPU

- **WHEN** no hay CUDA
- **THEN** el notebook no importa `bitsandbytes`, no configura 4-bit y ejecuta un modo de humo con un subconjunto pequeño, o detiene con un mensaje que explica que la corrida completa requiere GPU

#### Scenario: Modo declarado y no confundido

- **WHEN** se presentan resultados
- **THEN** el notebook imprime si está en modo completo o de humo y no presenta las métricas del modo de humo como resultados del experimento

### Requirement: Semilla, determinismo y entorno

El notebook SHALL fijar semilla 42 en Python, NumPy, PyTorch y CUDA, SHALL usar decodificación greedy y SHALL registrar versiones de librerías, hardware y VRAM.

#### Scenario: Semilla fijada

- **WHEN** se ejecuta el notebook
- **THEN** la semilla se fija antes de partir los datos, antes de entrenar y antes de muestrear la evaluación, y se imprime en la ficha técnica

#### Scenario: Decodificación greedy

- **WHEN** se generan textos
- **THEN** se usa `do_sample=False` con un `max_new_tokens` fijo, y la configuración de generación se guarda

#### Scenario: Entorno registrado

- **WHEN** termina la configuración inicial
- **THEN** un JSON o una tabla reporta las versiones de torch, transformers, peft y bitsandbytes, el nombre de la GPU, la VRAM total y la VRAM libre

#### Scenario: Límite de determinismo declarado

- **WHEN** se discute la reproducibilidad
- **THEN** se declara que el entrenamiento en 4-bit puede no ser determinista bit a bit y que se realizó una sola ejecución completa por costo computacional

### Requirement: Artefactos y ficha técnica

El notebook SHALL guardar CSV de auditoría, particiones, métricas por texto, resumen, curvas, rúbrica de 60 filas y errores; figuras PNG; configuración JSON; adaptadores; y una ficha con los 11 datos mínimos.

#### Scenario: Manifiesto de artefactos

- **WHEN** termina la ejecución
- **THEN** un manifiesto lista cada artefacto, su ruta y su número de filas o tamaño, y todos los archivos existen

#### Scenario: Los 11 datos mínimos

- **WHEN** se revisa la ficha técnica
- **THEN** incluye modelo, dataset, particiones, tamaño de entrada, épocas, optimizador y tasa de aprendizaje, tamaño de lote, técnica de transferencia, hardware, tiempo de entrenamiento y semilla

#### Scenario: Descarga sin servicios externos

- **WHEN** el usuario quiere recuperar los artefactos
- **THEN** puede descargarlos desde Colab o desde Google Drive, y el notebook no depende de `tmpfiles.org` ni de otro servicio de carga de terceros

### Requirement: Trazabilidad a los criterios y al informe

Cada sección del notebook SHALL declarar el criterio del PDF que atiende y SHALL corresponder a una sección del informe; las figuras y tablas del informe SHALL citar la celda o el artefacto que las produjo.

#### Scenario: Mapa de trazabilidad

- **WHEN** se revisa la primera sección del notebook
- **THEN** existe una tabla que mapea los cinco criterios del PDF a las secciones del notebook y a las secciones del informe

#### Scenario: Cifras trazables

- **WHEN** se revisa una cifra del informe
- **THEN** se puede localizar la celda o el artefacto que la produjo; una cifra sin fuente se elimina o se marca como pendiente

#### Scenario: Figuras y tablas referenciadas

- **WHEN** se lee el informe
- **THEN** cada figura y tabla tiene número, título y una referencia explícita desde el texto

### Requirement: Reanudación y manejo de fallos

El notebook SHALL guardar el adaptador y los resultados de cada condición al terminarla, de modo que una desconexión de Colab no obligue a repetir lo ya hecho, y SHALL fallar con un mensaje explícito si falta un artefacto.

#### Scenario: Checkpoint por condición

- **WHEN** termina una condición LoRA
- **THEN** el adaptador, las métricas y la configuración quedan guardados, y una ruta de reanudación los carga si existen

#### Scenario: Fallo explícito

- **WHEN** falta el dataset, el modelo o un adaptador
- **THEN** el notebook muestra un error que nombra la ruta y la acción necesaria, y no sustituye el artefacto por uno vacío o ficticio

#### Scenario: Resultados no inventados

- **WHEN** una condición falla o no se ejecuta
- **THEN** el informe la marca como fallida o pendiente y no rellena sus métricas con valores estimados

### Requirement: README de reproducción

La carpeta de solución SHALL incluir un README con el entorno, los comandos para ejecutar en Colab, el tiempo esperado, la ubicación de los artefactos y la advertencia de no modificar el material original.

#### Scenario: Un tercero reproduce

- **WHEN** otra persona sigue el README desde una sesión limpia de Colab
- **THEN** ejecuta el notebook y obtiene los mismos artefactos y las mismas cifras, sin pasos no documentados

#### Scenario: Tiempo y requisitos

- **WHEN** se lee el README
- **THEN** declara que se requiere GPU T4 o equivalente, el rango de tiempo esperado y las limitaciones de la capa gratuita de Colab

#### Scenario: Advertencia de archivos intocables

- **WHEN** se lee el README
- **THEN** nombra el enunciado y los notebooks del docente como archivos que no deben modificarse
