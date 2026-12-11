# Tasks

> **Límite de la fase de implementación:** este change implementa el notebook y lo deja listo; no entrena en local ni ejecuta la corrida completa. Las tareas marcadas **[COLAB]** requieren salidas reales de la corrida en Colab: el alumno ejecuta el notebook y devuelve las salidas; el agente completa las tareas de análisis e informe una vez recibidas. El agente no entrena ni ejecuta la corrida completa. La fase de implementación termina en el handoff 7.2; las tareas [COLAB] se completan después, con las salidas del alumno.

## 1. Línea base y andamiaje

- [x] 1.1 Registrar SHA-256 y fecha de modificación de `Proyecto_Final/Proyecto_final_2026-II.pdf`, de los notebooks 1-10 del docente y de los PDFs de parciales en `Proyecto_Final/Solucion/verificacion/linea_base_hashes.txt`; verificar que hay una entrada por archivo y que cada hash se reproduce con `Get-FileHash -Algorithm SHA256` o `sha256sum`
- [x] 1.2 Crear `Proyecto_Final/Solucion/Daner_Alejandro_Salazar_Colorado_Proyecto_Final.ipynb` mutando `ATENEA_LoRA_M04_V2_ejecutado.ipynb`; verificar que el hash del original no cambia, que el entregable abre como notebook y que tiene 29 celdas (18 de código) con 0 ejecuciones; el inventario 1.4 documenta las 20 celdas de código del original
- [x] 1.3 Crear `Proyecto_Final/Solucion/resultados/`, `Proyecto_Final/Solucion/figuras/`, `Proyecto_Final/Solucion/adaptadores/` y `Proyecto_Final/Solucion/verificacion/`; verificar que existen y que no contienen resultados de una corrida anterior
- [x] 1.4 Inventariar las 20 celdas de código del notebook de partida y asignar a cada una la disposición `conservar`, `adaptar` o `reemplazar`, con su razón, en `Proyecto_Final/Solucion/verificacion/inventario_celdas.md`; verificar que ninguna celda queda sin disposición y que el inventario se cita en la introducción del notebook

## 2. Preparación del dataset

- [x] 2.1 Descargar `data.jsonl` de `khaledmahmoud/spanish_simplification_20k` con `huggingface_hub.hf_hub_download`; verificar licencia Apache-2.0, 49,8 MB, 20.387 filas, 13 campos, 100 % de filas con `language == "es"`, tag sintético/GPT-5.4, origen `MarcOrfilaCarreras/spanish-news` (10.2K artículos de 80 periódicos) y guardar el SHA-256 en `resultados/auditoria_dataset.csv`
- [x] 2.2 Auditar la composición y la calidad: 12 categorías (~1.700 cada una), longitudes short 6.811 / medium 6.789 / long 6.787, 80 periódicos, mediana de palabras 95 → 99, `meaning_score` medio 99,5 (35-100), `accessibility_delta` medio 14,1 (−14 a +34) y 13 pares descartados por el filtro; verificar que la tabla coincide con la descarga, documentar que el dataset es sintético GPT-5.4 y que `meaning_score` es ambiguo/autoevaluación, y mostrar al menos tres pares problemáticos con categoría, `meaning_score`, `accessibility_delta` y texto
- [x] 2.3 Implementar el filtro `meaning_score >= 90`, `accessibility_delta > 0`, sin duplicados exactos y sin campos vacíos; verificar el conteo inicial de 20.387, los 13 eliminados y el total final de 20.374, con el desglose por regla; reportar la sensibilidad 80/90/95 como control y concluir que es una guardia mínima, no una limpieza masiva; fijar el umbral antes de las particiones y guardar `resultados/auditoria_filtro.csv`
- [x] 2.4 Implementar la partición estratificada por `category` con semilla 42 y separación por `source_hash` cuando haya duplicados; verificar tamaños dentro del 2 % de 4.000/500/1.000, proporciones por categoría dentro de dos puntos porcentuales, intersección vacía de `source_hash` y de pares `(text, simplified)`, y que la prueba queda apartada; guardar `resultados/particiones.csv`
- [x] 2.5 Seleccionar los 3 ejemplos few-shot del entrenamiento (uno short, uno medium y uno long), la muestra automática de 300 textos (25 por categoría) y la muestra de 12 textos para la rúbrica (uno por categoría); verificar que la referencia GPT-5.4 de esos 12 está disponible, que los IDs son reproducibles con semilla 42, que los 12 están contenidos en los 300 y que ningún ejemplo few-shot viene de validación o prueba; guardar `resultados/muestras.csv`
- [ ] 2.6 Escribir la sección de dataset del notebook y del borrador del informe: fuente, licencia, naturaleza sintética GPT-5.4, origen, ambigüedad del `meaning_score`, hallazgo de los 13 pares y del sesgo de autoevaluación (generador = juez), conteos del filtro, método de partición, muestras y limitación del sesgo hacia referencias GPT-5.4; verificar que cada cifra coincide con `auditoria_dataset.csv`, `auditoria_filtro.csv`, `particiones.csv` y `muestras.csv`, y que ninguna se escribe de memoria

## 3. Métricas de fidelidad, legibilidad y cumplimiento

- [x] 3.1 Implementar la extracción de cifras y fechas y los indicadores `conserva_datos` y `agrega_datos`; verificar con tres casos sintéticos (conserva, omite y añade) y con un par real, y comprobar que no producen `NaN` ni excepciones con texto vacío
- [x] 3.2 Implementar `conserva_nombres`, `ratio_longitud`, `solape_contenido`, `mantiene_contenido` y `fidelidad_propia_0_3`; verificar que el compuesto suma exactamente sus tres componentes, que el umbral 0,4-1,6 se aplica y que 0,15 pasa la compuerta de calibración (positivos GPT-5.4 frente a corrupciones, con sensibilidad 0,10/0,15/0,20; si no separa, se desactiva el gate duro y se reporta `solape_contenido` continuo), y que `meaning_score` se reporta solo para la referencia GPT-5.4, no para las salidas del modelo
- [x] 3.3 Implementar Szigriszt-Pazos y Fernández-Huerta con el mismo contador de sílabas, palabras por frase y porcentaje de frases de más de 15 palabras; verificar con una frase calculada a mano, con una versión de frases más cortas (ambos índices suben) y con una de más sílabas por palabra (ambos bajan), y comprobar que la misma entrada produce el mismo resultado
- [x] 3.4 Implementar `cumple` con la lista de jerga declarada; verificar que un texto falla si falla cualquiera de los cinco criterios y que solo pasa si cumple todos, y reportar el porcentaje y el número absoluto por condición
- [x] 3.5 Implementar el bootstrap pareado al 95 % con 1.000 remuestras y semilla 42, y la tabla de media, mediana y desviación estándar; verificar que dos ejecuciones dan el mismo intervalo, que una diferencia nula produce un intervalo que contiene cero y que el remuestreo se hace por identificador de texto
- [ ] 3.6 Escribir las definiciones de métricas en el notebook y en el borrador del informe: fórmulas, umbrales, unidad, tratamiento de salidas vacías o truncadas y limitaciones (contador de sílabas aproximado, fidelidad superficial, `meaning_score` no aplicable a las salidas, circularidad generador = juez); verificar que el texto coincide con el código y que la referencia GPT-5.4 aparece en una fila separada y se declara silver
- [ ] 3.7 Construir `resultados/metricas_por_texto.csv` y `resultados/resumen_condiciones.csv` con las cuatro condiciones y la referencia GPT-5.4; verificar 5 × 300 filas, columnas completas, ausencia de `NaN` y que las métricas se pueden recalcular desde el CSV
- [x] 3.8 Corregir la guarda de equivalencia de generación por lotes en la celda 13: reemplazar la igualdad bit a bit por una verificación de no degeneración (salidas vacías y diferencia media > 25 palabras), reportar `resultados/control_batch.json`, conservar el traceback en `verificacion/evidencia_error_celda13.txt` y vaciar solo las salidas de la celda 13; verificar V1–V6 en `verificacion/validaciones_locales.txt`

## 4. Notebook reproducible, entorno y modo de humo

- [ ] 4.1 Escribir la celda de instalación con las dependencias exactas y la impresión de versiones de torch, transformers, peft y bitsandbytes; verificar que no hay rutas locales ni instalaciones implícitas y que la celda corre en una sesión limpia de Colab
- [x] 4.2 Implementar `DEVICE = "cuda" if torch.cuda.is_available() else "cpu"` y `USAR_4BIT = DEVICE == "cuda"`; verificar que en GPU se usa nf4 con doble cuantización y `prepare_model_for_kbit_training`, que en CPU no se importa ni se ejecuta `bitsandbytes`, y que el banner imprime `MODO_COMPLETO` o `MODO_HUMO`; la rama CUDA se verificó por inspección/grep y la ejecución real se valida en 10.1
- [x] 4.3 Fijar la semilla 42 en Python, NumPy, PyTorch y CUDA antes de partir, entrenar y muestrear; verificar que se imprime y que `resultados/configuracion.json` contiene los 11 datos mínimos con valor medido o la marca `por medir`
- [ ] 4.4 [COLAB] Implementar `MODO_HUMO` con 32 ejemplos de train, 8 de validación, 12 de prueba, 1 época, lote 1, `max_len=128` y `max_new_tokens=64`; ejecutarlo en Colab con `CUDA_VISIBLE_DEVICES=""` y verificar que termina o falla con un mensaje claro de RAM, que guarda artefactos y que no presenta sus métricas como resultados finales
- [x] 4.5 Ordenar el notebook: dataset → métricas → baselines → LoRA r=8 → LoRA r=16 → generación → resultados → rúbrica → informe; verificar que el conjunto de prueba no se usa para entrenar ni para elegir prompt, few-shot, umbral o hiperparámetros, que se usa en baselines y evaluación, que los LoRA se entrenan solo con train/val y que cada sección declara el criterio que atiende
- [x] 4.6 Añadir en la sección 0 la tabla de trazabilidad de los cinco criterios del PDF a las secciones del notebook y del informe; verificar que las cinco filas existen, que cada sección del notebook aparece al menos una vez y que la tabla se mantiene actualizada al final
- [x] 4.7 Escribir `Proyecto_Final/Solucion/README.md` con entorno, comandos de Colab, rango de tiempo esperado, ubicación de artefactos y advertencia de no modificar el enunciado ni los notebooks del docente; verificar que un tercero puede seguir los pasos tal como están escritos y que los comandos son ejecutables

## 5. Prompt y baselines

- [x] 5.1 Escribir el prompt de sistema genérico en español; verificar que es idéntico en las cuatro condiciones, que no menciona la institución ficticia del notebook ATENEA y que incluye las cinco reglas: frases cortas, una idea por frase, palabras comunes, explicar términos técnicos y conservar cifras/fechas/nombres sin añadir información
- [x] 5.2 Fijar los tres ejemplos few-shot de entrenamiento (short, medium y long) en `configuracion.json`; verificar que son de train, que no se cambian después de ver resultados de prueba y que el prompt few-shot no excede 1.536 tokens o que el truncamiento se reporta
- [ ] 5.3 [COLAB] Implementar la generación por lotes con padding izquierdo, `attention_mask` y decodificación solo de tokens nuevos; verificar que 8 textos de control producen la misma salida con lote 1 y lote 8 y que el padding no aparece en el texto final
- [ ] 5.4 [COLAB] Generar zero-shot y few-shot sobre los 300 textos; verificar 600 filas, ausencia de salidas vacías y registro de tiempo y VRAM por condición; guardar `resultados/generaciones_baseline.csv`
- [ ] 5.5 [COLAB] Medir el costo de las dos baselines y compararlo con la referencia de 1,6 s por texto; verificar que el tiempo por texto y el efecto de los lotes quedan documentados, y que no se atribuye la diferencia de tiempo a una condición sin medirla

## 6. LoRA r=8

- [x] 6.1 Configurar r=8, alpha=16, dropout 0,05, módulos q/k/v/o, lr 2e-4, 3 épocas, lote efectivo 8 y semilla 42; verificar por inspección que el JSON y el código del adaptador tienen los campos, y que los parámetros entrenables medidos y el guardado del adaptador se verifican en 6.3 [COLAB]
- [ ] 6.2 Implementar la selección del mejor checkpoint por pérdida de validación con `get_peft_model_state_dict` y `set_peft_model_state_dict`; verificar que se guarda y restaura el mejor estado, que se reporta la época elegida y que la curva tiene pérdida de entrenamiento y de validación
- [ ] 6.3 [COLAB] Entrenar r=8; verificar 3 épocas sin OOM, tiempo total, VRAM máxima y pérdida de validación por época; guardar el adaptador y `resultados/curvas_entrenamiento.csv`
- [ ] 6.4 [COLAB] Evaluar r=8 sobre los 300 textos; verificar 300 filas, ausencia de salidas vacías, métricas de las tres familias calculadas y guardado en `resultados/generaciones_lora_r8.csv`
- [ ] 6.5 [COLAB] Documentar r=8 en el notebook y en el borrador del informe: configuración, curvas, mejor época y costo; verificar que los 11 datos de esta condición están completos o marcados `por medir`, y que la sección cita la celda o el artefacto que produce cada cifra

## 7. LoRA r=16 y costo de generación

- [x] 7.1 Configurar r=16 y alpha=32; verificar con un diff que solo cambian `r` y `alpha` frente a r=8 y que el lote efectivo y la semilla son los mismos; los parámetros entrenables medidos se verifican en 7.3 [COLAB]
- [x] 7.2 Handoff: congelar el notebook y el README implementados, verificar que no quedan celdas de implementación con placeholders (las secciones de resultados pueden quedar marcadas como pendientes de la corrida) y entregar al alumno las instrucciones para ejecutar en Colab y devolver las salidas; verificar que el notebook abre y que las tareas [COLAB] quedan pendientes
- [ ] 7.3 [COLAB] Entrenar y evaluar r=16; verificar 3 épocas sin OOM, mejor checkpoint, 300 filas de evaluación, adaptador en `adaptadores/lora_r16/` y curvas guardadas
- [ ] 7.4 [COLAB] Comparar las curvas de r=8 y r=16 en la misma escala; verificar que la figura existe, que el texto reporta mejor época y brecha entrenamiento-validación para ambas y que la comparación no se apoya solo en la última época
- [ ] 7.5 [COLAB] Medir el costo de generación de las cuatro condiciones; verificar segundos por texto, tiempo total, VRAM y que la mitigación (lotes de 8-16 y 300 textos) reduce el tiempo frente al cálculo sin lotes de 1,8 h; guardar `resultados/costo_generacion.csv`

## 8. Resultados, figuras, errores y rúbrica humana

- [ ] 8.1 [COLAB] Construir la tabla principal con las cuatro condiciones y las tres familias de métricas, más la referencia GPT-5.4 separada; verificar que todas las métricas tienen unidad, que no hay `NaN` y que la tabla se guarda en `resultados/resumen_condiciones.csv`
- [ ] 8.2 [COLAB] Calcular las diferencias pareadas contra zero-shot con su intervalo al 95 %; verificar que la tabla incluye efecto, límite inferior, límite superior y número de pares, y guardar `resultados/bootstrap.csv`
- [ ] 8.3 [COLAB] Generar al menos cinco figuras: barras de legibilidad contra la referencia GPT-5.4, dispersión fidelidad-legibilidad, curvas de entrenamiento r=8 vs r=16, diferencias pareadas con intervalo y mapa de calor de la rúbrica humana (5 filas); verificar que cada PNG tiene ejes rotulados, título y se cita desde el informe
- [ ] 8.4 [COLAB] Clasificar los errores en la taxonomía declarada (omisión, adición, cambio de sentido, copia sin simplificar, español roto, truncamiento y rechazo), contar por condición y presentar al menos tres ejemplos con original, referencia GPT-5.4 y salidas; verificar que al menos un ejemplo muestra a LoRA perdiendo frente al baseline y que el CSV `resultados/errores_ejemplos.csv` coincide con el texto
- [ ] 8.5 [COLAB] Generar la hoja ciega de 60 filas (12 fuentes × 5 filas: cuatro condiciones + referencia GPT-5.4) y su clave separada; verificar 60 filas, ausencia de la columna de condición y de referencia, una fuente por categoría, las 12 referencias GPT-5.4 incluidas como filas ciegas y orden barajado con semilla 42; completar la rúbrica, unirla con la clave, reportar medias por condición, por fila GPT-5.4 y por dimensión, y contrastar la calificación humana de la referencia con su `meaning_score`; guardar `rubrica_ciega.csv`, `rubrica_clave.csv` y `rubrica_puntuada.csv`
- [ ] 8.6 [COLAB] Diagnosticar sobreajuste o subajuste en ambas configuraciones LoRA: mejor época, última época, brecha entrenamiento-validación y efecto del rango; verificar que el texto cita las curvas y que no concluye solo con la pérdida final
- [ ] 8.7 [COLAB] Escribir las secciones de resultados y análisis del informe; verificar que cada afirmación sobre una condición ganadora o perdedora cita una tabla, una figura o un ejemplo, y que ninguna cifra aparece sin artefacto o celda de origen

## 9. Recomendación, informe y comunicación

- [ ] 9.1 [COLAB] Construir la tabla de costo por condición: tiempo de entrenamiento, segundos por texto, VRAM, tamaño del adaptador, parámetros entrenables y complejidad de despliegue; verificar que todos los valores son medidos y que las unidades son explícitas
- [ ] 9.2 [COLAB] Redactar la recomendación de ingeniería; verificar que nombra una de las cuatro condiciones, cita al menos dos valores medidos, explica el costo y declara en qué condiciones otra configuración sería preferible y qué resultado haría cambiar la recomendación
- [ ] 9.3 [COLAB] Redactar las limitaciones: una sola ejecución, un solo evaluador humano (salvo que haya más), métricas heurísticas, `meaning_score` GPT-5.4 (silver, generador = juez, definición ambigua), compuerta 0,15, cuantización 4-bit, tamaño del modelo y sesgo del dataset; verificar que cada limitación indica su efecto sobre las conclusiones
- [ ] 9.4 [COLAB] Escribir el informe en español con las nueve secciones del PDF: introducción y pregunta experimental, dataset, metodología, configuraciones comparadas, resultados, análisis e interpretación, recomendaciones, conclusiones y referencias; verificar el orden y que cada sección existe con contenido propio
- [ ] 9.5 [COLAB] Completar la ficha técnica con los 11 datos mínimos; verificar que modelo, dataset (sintético GPT-5.4, 20.387 iniciales / 20.374 filtrados), particiones, tamaño de entrada, épocas, optimizador y lr, lote, técnica, hardware, tiempo de entrenamiento y semilla aparecen con su valor y su fuente
- [ ] 9.6 [COLAB] Numerar y titular las figuras y tablas del informe; verificar que cada una tiene título, número, fuente y una referencia explícita desde el texto, y que las imágenes son legibles
- [ ] 9.7 [COLAB] Escribir conclusiones y referencias; verificar que se citan Qwen2.5, LoRA, QLoRA, el dataset, Szigriszt-Pazos, Fernández-Huerta y las librerías transformers/peft, y que no se inventan DOI, URLs ni años
- [ ] 9.8 [COLAB] Exportar el informe a PDF; verificar que abre, que las figuras se ven y que el texto no depende de enlaces locales para entenderse

## 10. Integración, reproducibilidad y validación

- [ ] 10.1 [COLAB] Ejecutar el notebook completo con "Restart and run all" en una sesión limpia de Colab; verificar que termina sin errores, que todas las celdas de código tienen salida y que los contadores forman la secuencia 1..N sin huecos
- [ ] 10.2 [COLAB] Construir el manifiesto de artefactos; verificar que existen todos los CSV, PNG, JSON, adaptadores y el PDF, que los conteos de filas coinciden con los reportados y que no se depende de `tmpfiles.org` ni de otro servicio de terceros
- [ ] 10.3 [COLAB] Recalcular las métricas desde `metricas_por_texto.csv` y compararlas con el resumen del notebook; verificar que coinciden, y repetir el modo de humo para comprobar que el pipeline sigue arrancando desde cero
- [ ] 10.4 [COLAB] Reconstruir las particiones con la semilla 42 y la ficha del dataset; verificar que se obtienen los mismos IDs y que las intersecciones de `source_hash` y de pares siguen vacías
- [ ] 10.5 [COLAB] Comparar los hashes del enunciado, los notebooks del docente, los PDFs de parciales y el notebook ATENEA original contra la línea base; verificar que todos coinciden y que ninguna fecha de modificación cambió
- [x] 10.6 Cerrar con `openspec validate "proyecto-final-lora" --type change --strict`; verificar que reporta el cambio como válido sin errores ni advertencias
- [x] 10.7 Revisar la matriz de cobertura de este archivo: los cinco criterios del PDF y los 11 datos del criterio 2; verificar que cada fila tiene al menos una tarea y un artefacto de evidencia
- [ ] 10.8 [COLAB] Rastrear cada cifra del informe hasta su celda o artefacto; verificar que no queda ninguna cifra sin fuente y que las que no se midieron están marcadas como pendientes, no inventadas
- [x] 10.9 Verificar que la fecha de entrega, el número de integrantes y la aceptación del dataset externo aparecen como follow-ups y no como hechos; si el docente ya respondió, actualizar el informe y retirar el follow-up correspondiente

## 11. Corrección de longitud, precisión y trazabilidad (2026-12-10)

- [x] 11.1 Calcular la cobertura real de `MAX_LEN` sobre los 20.374 pares filtrados con el tokenizer de Qwen: p95=794; 768 conserva 18.746 (92,01 %); guardar `resultados/longitud_cobertura.csv` y declarar que no se alcanza el 95 % por el tope 768; V4
- [x] 11.2 Construir las particiones después del filtro de longitud: 4.000/500/1.000 reales, sin intersección de `source_hash`; guardar `particiones.csv` y `resumen_particiones.json` con pedido, alcanzado, descartados y motivo; V5/V6
- [x] 11.3 Implementar `PRECISION="auto"` y `entorno.json`: fp32 en CPU, bf16 en RTX 4060 (capability ≥ 8.0), `fp32_amp` en T4 (Turing, 7.5), 4bit solo si <5 GB o se fuerza; verificar los casos y que la celda 3 corre en CPU con `MODO_HUMO` sin bitsandbytes; V3/V7
- [x] 11.4 Medir el total de parámetros con `n_tot = sum(p.numel() for p in m.parameters())`, guardarlo en `PARAMS_MODELO` y escribirlo en `configuracion.json`; eliminar la constante 495114112 del código; V8
- [x] 11.5 Añadir `respaldar()` opcional y la tabla `resultados/corridas_entornos.csv` con entorno, GPU, VRAM, precisión, train/val usados y segundos por época
- [x] 11.6 Actualizar README (Colab y RTX 4060), markdown de las secciones 1 y 8, design D3/D7/D8/D9/D15/D16 y validaciones V1–V8; verificar que las 18 celdas compilan y `nbformat.validate` pasa

## 12. Revisión T4: capacidad, fp32_amp y guardas (2026-12-10)

- [x] 12.1 Sustituir la detección de bf16 por capacidad (`_capability()` / `_bf16_nativo()`, `major >= 8`); eliminar `is_bf16_supported()` de todo el notebook y devolver `fp32_amp` en Turing; V3/V4
- [x] 12.2 Cargar pesos fp32 para `fp32_amp`, aplicar autocast fp16 con `GradScaler` y desactivar AMP en 4bit/fp32; añadir la guarda de pérdida no finita después del backward; V7
- [x] 12.3 Cambiar el margen fijo de 1 GiB por `max(1.0, 0.10 * total_gb)` en la calibración de micro-lote; V7
- [x] 12.4 Activar `MONTAR_DRIVE` por defecto en Colab y hacer que `respaldar()` copie `resultados/`, `figuras/` y `adaptadores/` sin romper la corrida
- [x] 12.5 Añadir `capability` (`major.minor`) y `bf16_nativo` al banner, `entorno.json` y `configuracion.json`; mantener el conteo de parámetros medido y la referencia 494.032.768 con aviso >1 %
- [x] 12.6 Crear `verificacion/corrida_rtx4060/LEEME.txt` con los artefactos que faltan y la nota de que la corrida se detuvo al 67 % de r=8 por VRAM; no bloquear la revisión T4
- [x] 12.7 Documentar en README, design D9 y markdown de la sección 8 el criterio de capacidad, el bf16 emulado de la corrida previa y el `fp32_amp`; registrar V1–V7 en `validaciones_locales.txt`
- [ ] 12.8 [COLAB] Ejecutar en T4 y confirmar en la salida real `Capability: 7.5`, `bf16 nativo: False`, `precision_efectiva: fp32_amp`, calibración sin OOM y respaldo en Drive

## Matriz de cobertura de los cinco criterios

| Criterio del PDF | Tareas | Evidencia |
|---|---|---|
| 1. Diseño del experimento | 1.4, 2.2-2.5, 3.6, 5.1-5.2, 4.6 | Pregunta e hipótesis, auditoría, filtro, particiones, matriz de condiciones y prompt fijo |
| 2. Desarrollo del experimento | 2.1-2.5, 4.1-4.5, 5.3-5.4, 6.1-6.4, 7.1-7.3, 9.5 | Pipeline ejecutado, configuración JSON, ficha de 11 datos, adaptadores y curvas |
| 3. Análisis e interpretación | 3.1-3.7, 8.1-8.6 | Tabla de métricas, bootstrap, figuras, curvas, errores y rúbrica humana |
| 4. Juicio de ingeniería | 7.5, 8.6, 9.1-9.2, 10.3 | Tabla de costo, diagnóstico de sobreajuste y recomendación derivada |
| 5. Comunicación | 4.6-4.7, 8.3, 9.3-9.8, 10.1-10.2 | Notebook ejecutado, informe con estructura, figuras referenciadas, README y manifiesto |

## Matriz de cobertura de los 11 datos del criterio 2

| Dato | Tarea | Artefacto o sección |
|---|---|---|
| Modelo utilizado | 6.1, 9.5 | `configuracion.json`, ficha técnica |
| Descripción del dataset | 2.1-2.2, 9.5 | `auditoria_dataset.csv`, informe §2 |
| Particiones train/val/test | 2.4, 9.5 | `particiones.csv`, informe §3 |
| Tamaño de entrada | 4.3, 9.5 | `configuracion.json` (`max_len`, `max_new_tokens`) |
| Número de épocas | 6.1, 9.5 | `configuracion.json`, curvas |
| Optimizador y tasa de aprendizaje | 6.1, 9.5 | `configuracion.json` |
| Tamaño de lote | 6.1, 9.5 | `configuracion.json` (micro-lote y lote efectivo) |
| Técnica de transferencia | 4.2, 6.1, 9.5 | Notebook §1/§5, ficha técnica |
| Hardware | 4.1-4.2, 9.5 | Banner de entorno, ficha técnica |
| Tiempo de entrenamiento | 6.3, 7.3, 9.5 | `curvas_entrenamiento.csv`, ficha técnica |
| Semilla aleatoria | 4.3, 9.5 | `configuracion.json`, ficha técnica |

## Cobertura de los requisitos especiales del change

| Requisito | Tareas | Verificación |
|---|---|---|
| Cuello de botella de generación | 5.3-5.5, 7.5, 10.1 | Tiempo por texto, lotes, 300 automáticos y 60 filas de rúbrica (48 modelo + 12 GPT-5.4) |
| Cuantización condicional | 4.2, 4.4 | GPU nf4; CPU sin `bitsandbytes`; modo de humo |
| Trazabilidad criterio → notebook → informe | 4.6, 10.7 | Tabla de trazabilidad y matrices de este archivo |
| Ninguna cifra inventada | 2.6, 3.6, 8.7, 9.5, 10.8 | Cada cifra con artefacto o celda de origen |

## Estado de la fase 2 (2026-12-10)

- La implementación local termina en el handoff `7.2`. No se ejecutó entrenamiento ni generación.
- El entregable se **mutó**; no es una copia literal del ATENEA: tiene 29 celdas (18 de código) y 0 ejecuciones. Las 20 celdas de código del original están inventariadas en `verificacion/inventario_celdas.md`.
- Cerradas en esta fase: línea base, dataset/filtro/particiones/muestras, métricas y controles, calibración 0,15, configuración/estructura, prompt/few-shot, README y handoff.
- Pendientes `[COLAB]`: ejecución completa, entrenamiento, generación, métricas sobre salidas, figuras finales, rúbrica humana, costo real, informe y PDF.
- Hallazgos: `accessibility_delta` máximo real **+36** (el brief decía +34); el gate 0,15 no separó en validación (TPR=1,0, FPR≈0,67) y se desactiva como compuerta dura; el split exacto usa solo grupos de tamaño 2.
- El conjunto de prueba se usa en baselines y evaluación, no para entrenar ni para elegir; esta aclaración actualiza la formulación original de 4.5.

## Workflow follow-up

- Confirmar con el docente la fecha de entrega: no aparece en el PDF.
- Confirmar el número de integrantes del grupo (el PDF permite hasta tres) y si habrá uno o varios evaluadores de la rúbrica.
- Confirmar si el docente acepta un dataset público externo en lugar de uno propio; si no, sustituir el dataset sin cambiar las capacidades.
- Presentar el informe y el notebook, realizar la sustentación y archivar el change cuando la entrega esté cerrada.
