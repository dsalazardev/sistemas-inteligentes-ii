# Design

## Context

Ver `proposal.md — Why` para la motivación. Este documento fija las decisiones técnicas que las specs dejan abiertas y justifica los tradeoffs. No repite el alcance: lo aterriza en decisiones verificables.

Estado actual, verificado leyendo los archivos y la corrida de partida:

- `Proyecto_Final/` solo contiene `Proyecto_final_2026-II.pdf` (4 páginas) y un scaffold vacío de OpenSpec. No hay notebook de entrega, dataset preparado ni resultados.
- El notebook de partida `ATENEA_LoRA_M04_V2_ejecutado.ipynb` tiene 38 celdas (20 de código). Usa un bucle de entrenamiento manual, cuantización 4-bit nf4, `get_linear_schedule_with_warmup`, r=8, alpha=16, dropout 0,05, módulos `[q_proj, k_proj, v_proj, o_proj]`, lr=2e-4, 3 épocas, lote 2, `max_len=192`, 1.081.344 parámetros entrenables (0,22 %). Medido en la T4: 3 épocas × 32 muestras = 10 s; 12 textos generados = 19 s; 14,46 GiB libres de 14,56.
- El dataset `khaledmahmoud/spanish_simplification_20k` fue verificado por descarga real: Apache-2.0, `data.jsonl` de 49,8 MB, 20.387 filas, 100 % español, 12 categorías casi balanceadas (~1.700 cada una), longitudes short 6.811 / medium 6.789 / long 6.787, 80 periódicos, mediana de 95 palabras (original) y 99 (simplificado), `meaning_score` medio 99,5 (mín. 35, máx. 100) y `accessibility_delta` medio 14,1 (mín. −14, máx. +34). El dataset es **sintético**: el card lo etiqueta como generado con GPT-5.4 y deriva de `MarcOrfilaCarreras/spanish-news` (10.2K artículos de 80 periódicos). La referencia `simplified` es un **silver standard** generado por GPT-5.4, no una referencia humana.
- Hallazgo de auditoría que debe quedar visible: el filtro de calidad descarta **13 de 20.387 pares (0,06 %)**; no es un dataset masivamente ruidoso. El hallazgo relevante es que `meaning_score` y `accessibility_delta` son autoevaluaciones de GPT-5.4 sobre simplificaciones de GPT-5.4: **generador = juez**. Es un sesgo de autoevaluación y una circularidad que el experimento debe declarar y no tratar como gold standard. La definición operativa de `meaning_score` es ambigua: el card no precisa el rubric, la escala ni el proceso de anotación.
- La máquina local no puede entrenar: sin CUDA ni `nvidia-smi`; RAM total 13,9 GB con 1,2 GB libres al medir; `.venv` con Python 3.14.7 sin torch, transformers ni peft; hay wheels cp314 de torch 2.15.0 y pyarrow, pero `bitsandbytes` en Windows no es fiable.
- El cuello de botella es la generación, no el entrenamiento: 1,6 s por texto en la T4. Generar 1.000 textos × 4 condiciones costaría 1,8 h sin lotes.

Restricciones que mandan sobre el diseño:

- El material del docente (notebooks 1-10, PDFs de parciales, enunciado) es intocable.
- El notebook se escribe en local y se ejecuta en una sesión limpia de Colab con GPU T4.
- Semilla 42 y una sola corrida completa por costo computacional.
- Ninguna cifra del informe puede ser inventada: toda cifra sale de una celda ejecutada o de la auditoría del dataset.
- El proyecto debe ser viable con los recursos disponibles; se prefiere un experimento controlado y bien analizado a uno más ambicioso que no produzca evidencia.

## Goals / Non-Goals

**Goals:**

- Un notebook único, ejecutado de punta a punta, que cubra los cinco criterios del PDF y produzca las cifras del informe.
- Una comparación pareada que separe el efecto del prompt del efecto de LoRA y del rango, sobre el mismo conjunto de prueba.
- Métricas de tres familias, con referencia GPT-5.4 (silver standard) y con incertidumbre, más análisis de errores y de sobreajuste.
- Una recomendación de ingeniería derivada de los resultados, no una recomendación genérica.
- Artefactos que permitan reconstruir las particiones, recalcular las métricas y auditar cada cifra.

**Non-Goals:**

- No se hace sintonización fina completa ni se comparan modelos de mayor tamaño; el presupuesto de la T4 y el criterio de viabilidad no lo justifican.
- No se crea un dataset propio ni se etiqueta texto nuevo.
- No se despliega un servicio ni se evalúa con estudiantes reales; la rúbrica humana es una muestra controlada.
- No se ejecuta una segunda corrida completa de entrenamiento; la reproducibilidad se verifica con el modo de humo, la reconstrucción de métricas desde los CSV y la semilla.
- No se modifica el notebook ATENEA original; se copia y se muta el entregable.

## Decisions

### D1 — Tarea, dataset y subconjunto de trabajo

La tarea es simplificación de texto en español ("lectura fácil") sobre `khaledmahmoud/spanish_simplification_20k`, un dataset público sintético con licencia Apache-2.0, pares alineados original→simplificado y metadatos de calidad. Se usa el archivo `data.jsonl` y se descarga con `huggingface_hub.hf_hub_download`, no con un enlace manual. El card lo etiqueta como generado con GPT-5.4 y lo deriva de `MarcOrfilaCarreras/spanish-news` (10.2K artículos de 80 periódicos).

Por qué este dataset: tiene licencia clara, tamaño suficiente, 12 categorías balanceadas y pares alineados; permite una comparación controlada. Su limitación es de fondo: la referencia y los puntajes son GPT-5.4, no humanos, así que se usan como silver standard y el experimento añade métricas independientes y una rúbrica humana. Un corpus propio habría consumido el presupuesto en anotación y no habría añadido control experimental; además, no habría forma de obtener una referencia a escala con el tiempo disponible.

Se usan 5.500 pares (4.000/500/1.000) de los 18.746 elegibles tras el filtro de longitud (20.374 tras el filtro de calidad). No se usa todo el dataset porque el objetivo es una comparación controlada, no exprimir el modelo: 4.000 ejemplos bastan para ajustar un adaptador de rango bajo y mantienen la corrida dentro de una sesión de Colab. Los 13.246 pares elegibles restantes no se usan y se declaran como no utilizados.

**Alternativa descartada:** usar las 18.746 filas elegibles. Multiplicaría el tiempo de entrenamiento y de generación sin cambiar la pregunta experimental; el PDF premia una formulación realista y bien controlada.

### D2 — Auditoría, filtro mínimo y sesgo de autoevaluación

Antes de partir se audita: filas, campos, idioma, categorías, longitudes, periódicos, mediana de palabras, distribución de `meaning_score` y `accessibility_delta`, duplicados, `source_hash` y la procedencia sintética del dataset (card, GPT-5.4, `MarcOrfilaCarreras/spanish-news`, 10.2K artículos, 80 periódicos). También se documenta la ambigüedad del `meaning_score`: el card no define con precisión el rubric, la escala ni el proceso de anotación; se sabe que es una estimación generada por GPT-5.4 y se trata como silver standard. La referencia `simplified` no es humana: es la simplificación GPT-5.4 del dataset, un silver standard; el experimento no la presenta como gold.

Filtro aplicado: `meaning_score >= 90`, `accessibility_delta > 0`, sin duplicados exactos y sin campos vacíos. El resultado real es **13 pares descartados de 20.387 (0,06 %)**; quedan **20.374**. No es una limpieza masiva: es una guardia mínima. La tabla de sensibilidad 80/90/95 se reporta solo para mostrar que el resultado es estable y que el umbral no cambia la conclusión.

El hallazgo importante es otro: `meaning_score` y `accessibility_delta` fueron generados por GPT-5.4 para evaluar simplificaciones generadas por GPT-5.4. **Generador = juez.** Eso produce un sesgo de autoevaluación: los puntajes pueden estar inflados y no son un gold standard independiente. Los 13 pares descartados son la cola visible, no la magnitud del problema. Por eso el experimento no usa `meaning_score` como verdad única: lo reporta como referencia silver, mide fidelidad con una métrica propia y añade una rúbrica humana ciega que incluye la referencia GPT-5.4 como una fila más.

**Trade-off:** el filtro de 13 pares no elimina el sesgo; solo evita los peores casos. La conclusión debe apoyarse en las métricas independientes (legibilidad estándar, fidelidad propia y rúbrica humana) y declarar la circularidad GPT-5.4. La alternativa —tratar `meaning_score` como gold— inflaría la evaluación y haría que el proyecto validara al generador con su propio juez.

### D3 — Particiones estratificadas, sin fuga y con la prueba apartada

Después del filtro de longitud (D7), se construyen particiones con tamaños objetivo 4.000 / 500 / 1.000, estratificadas por `category`, semilla 42. Si `source_hash` se repite, la partición es por grupo: todas las filas de un mismo `source_hash` caen en la misma partición. Si no se repite, se usa una partición estratificada fila a fila. En ambos casos se verifica que la intersección de `source_hash` y de pares `(text, simplified)` sea vacía.

Los tamaños reales se reportan; se acepta una desviación máxima del 2 % para absorber el efecto de los grupos, sin romper la separación por `source_hash`. La proporción de cada categoría en cada partición no se desvía más de dos puntos porcentuales de la global. `particiones.csv` contiene los conteos reales usados y `resumen_particiones.json` declara `pedido`, `alcanzado`, `descartados_por_longitud` y `motivo`; si el filtro deja menos de 5.500 pares, los objetivos se ajustan proporcionalmente y se declara.

El conjunto de prueba se aparta antes de elegir el prompt, los ejemplos few-shot, el umbral de filtro y los hiperparámetros. No se usa para entrenar ni para elegir nada. Se usa en los baselines y en la evaluación comparativa; los baselines son evaluación, no selección. Los adaptadores LoRA se entrenan solo con train/val.

**Alternativa descartada:** partir fila a fila sin mirar `source_hash`. Si el dataset tiene varias simplificaciones del mismo texto fuente, la misma fuente aparecería en train y test y las métricas se inflarían por contaminación. El notebook audita primero y decide; no asume que los hashes son únicos.

### D4 — Muestras de evaluación: 300 automáticos y 12 fuentes para la rúbrica

De la partición de prueba se selecciona una muestra estratificada de 300 textos (25 por categoría, semilla 42) para las métricas automáticas. De esos 300 se seleccionan 12 textos fuente, uno por categoría, y se generan las cuatro condiciones para cada uno: 12 × 4 = 48 salidas de modelo. A esas 48 se añade la simplificación GPT-5.4 del dataset para cada fuente, como quinta fila ciega: 12 × 5 = 60 filas para la rúbrica humana. La referencia no se genera de nuevo; ya existe en el dataset.

Por qué no evaluar los 1.000: a 1,6 s por texto, 1.000 × 4 = 1,8 h sin lotes; con lotes baja, pero sigue siendo el componente más caro y no mejora la precisión de una comparación pareada de forma proporcional. Con 300 textos, el error estándar de una proporción cercana a 0,5 es ~2,9 puntos; para diferencias pareadas es menor. La muestra de 12 fuentes para la rúbrica es exploratoria: se reporta con intervalos amplios y se declara que no pretende ser representativa de toda la población.

La muestra de 300 y la de 12 se guardan como listas de IDs; la de 12 es subconjunto de la de 300, de modo que no se genera texto adicional para la rúbrica. Los 1.000 textos de prueba restantes quedan como reserva documentada; no se usan para elegir nada.

**Alternativa descartada:** generar los 1.000 y evaluar todo. El presupuesto de la sesión y el criterio de viabilidad del PDF favorecen una muestra fija y bien controlada.

### D5 — Cuatro condiciones y la lógica de los contrastes

| Condición | Qué es | Qué cambia frente a zero-shot |
|---|---|---|
| C0 zero-shot | Modelo base + prompt de sistema | Nada; es la referencia |
| C1 few-shot k=3 | Modelo base + prompt + 3 ejemplos de train | Se añaden 3 pares usuario/asistente |
| C2 LoRA r=8 | Modelo base + adaptador r=8, evaluado con prompt zero-shot | Se añade el adaptador |
| C3 LoRA r=16 | Modelo base + adaptador r=16, evaluado con prompt zero-shot | Se añade el adaptador con más rango |

Contrastes:

- **C1 − C0:** efecto del prompt few-shot.
- **C2 − C0:** efecto del ajuste LoRA r=8.
- **C2 − C1:** ¿el ajuste supera a la mejor instrucción?
- **C3 − C2:** efecto de aumentar el rango.

Los tres ejemplos few-shot se eligen del conjunto de entrenamiento, uno por longitud (`short`, `medium`, `long`), con semilla 42, y se fijan antes de evaluar. Se prefiere cubrir longitudes a cubrir categorías porque la longitud es la variable que más afecta la simplificación y el costo de generación. Los IDs quedan en la configuración y no se cambian después de ver resultados.

El prompt de sistema es genérico, en español, sin la institución ficticia del notebook ATENEA: pide frases cortas, una idea por frase, palabras comunes, explicación de términos técnicos, conservación de cifras/fechas/nombres y prohibición de añadir información. Es idéntico en las cuatro condiciones; few-shot solo añade los tres pares.

**Por qué LoRA se evalúa zero-shot:** el adaptador se entrenó con el prompt zero-shot; evaluarlo con few-shot confundiría el efecto del ajuste con el de los ejemplos. Así, C2 − C0 mide el ajuste y C2 − C1 mide si el ajuste supera a la instrucción.

### D6 — Comparación LoRA controlada: solo cambia el rango

| Parámetro | r=8 | r=16 |
|---|---|---|
| `r` | 8 | 16 |
| `alpha` | 16 | 32 |
| `alpha/r` | 2 | 2 |
| `dropout` | 0,05 | 0,05 |
| `target_modules` | q, k, v, o | q, k, v, o |
| `lr` | 2e-4 | 2e-4 |
| Épocas | 3 | 3 |
| Lote efectivo | 8 | 8 |
| `max_len` | calculado (D7) | el mismo |
| Semilla | 42 | 42 |

`alpha` se escala con `r` para mantener `alpha/r = 2`; así el único cambio es la capacidad del adaptador, no el factor de escala. Si se dejara `alpha=16` con `r=16`, cambiarían dos cosas y no se podría atribuir la diferencia al rango.

Se reportan los parámetros entrenables medidos de cada configuración; no se estiman de memoria. El adaptador se guarda tras cada condición.

**Alternativa descartada:** comparar r=4 contra r=16. Añade una tercera configuración LoRA y tiempo de sesión, y no responde mejor la pregunta; r=8 es la configuración probada y r=16 prueba si más capacidad ayuda.

### D7 — Longitud de entrada: cobertura declarada antes de partir

El `max_len=192` del notebook ATENEA se eligió para textos ficticios cortos. La corrida real mostró que `MAX_LEN` heredado y aplicado después del split descartaba 1.128/4.000 pares de train (28,2 %): el experimento corría sobre la cola corta y `particiones.csv` registraba 4.000/500/1.000 aunque la corrida usaba 2.872/357. La corrección es calcular la longitud **antes de partir** y no mutilar el corpus en silencio.

Procedimiento:

1. Tokenizar los 20.374 pares filtrados como prompt (chat template) + respuesta + EOS. La longitud del texto no es una etiqueta; usarla para fijar el recorte no introduce fuga.
2. Reportar p50, p90, p95, p99, máximo y una tabla de cobertura para `MAX_LEN` candidatos `{256, 320, 384, 448, 512, 576, 640, 768}`.
3. Elegir el menor candidato que conserve al menos 95 %, con tope 768. Si ninguno lo alcanza, elegir 768 y declarar el porcentaje real y la razón. En la descarga real: p95=794, `MAX_LEN=768`, **18.746/20.374 (92,01 %)**; el 7,99 % restante se declara.
4. Guardar `longitud_cobertura.csv`; permitir `MAX_LEN_FORZADO` y `POLITICA_LONGITUD="subir_max_len" | "descartar"`. `"descartar"` reproduce el comportamiento anterior.
5. Construir las particiones **después** del filtro, con `particiones.csv` y `resumen_particiones.json` como única fuente de verdad. Para generación, fijar `MAX_NEW_TOKENS = min(320, max(128, ceil(p95_respuesta / 16) * 16))`; el prompt few-shot se limita a 1.536 tokens de entrada.

**Trade-off:** 768 no alcanza el 95 % porque el p95 real es 794; subir a 832/864 cubriría más, pero el tope de 768 se mantiene por VRAM/tiempo y la pérdida del 7,99 % se declara. No se trunca la respuesta ni se descarta en silencio.

**Alternativa descartada:** mantener 192 o 448 y truncar. Truncar la respuesta cambia el objetivo de aprendizaje; descartar y reportar la cobertura es más honesto, pero el sesgo sistemático por longitud sigue siendo una limitación que el informe debe declarar.

### D8 — Calibración de lote y presupuesto de tiempo

El notebook calibra el lote de entrenamiento con candidatos 2, 4 y 8: prueba un lote por candidato y elige el mayor que termina sin OOM y deja el margen de VRAM configurado (10 % del total, mínimo 1 GiB). El lote efectivo se mantiene en 8: si el micro-lote es 4, se usa acumulación 2; si es 2, acumulación 4. Las dos configuraciones LoRA usan el mismo micro-lote, la misma acumulación y el mismo lote efectivo.

Presupuesto objetivo, a medir y reportar:

- Entrenamiento: 4.000 ejemplos / 8 = 500 pasos por época; 3 épocas = 1.500 pasos por configuración. A 0,2–0,5 s por paso, 5–12 min por configuración; dos configuraciones, 10–25 min. Es una estimación de diseño, no un resultado.
- Generación: 1.200 salidas (300 × 4) por lotes de 8–16; a 1,6 s por texto sin lotes serían ~32 min; con lotes se espera bastante menos. Se mide y se reporta.
- Total objetivo: ≤ 2 h de GPU, dentro de una sesión gratuita de T4 sujeta al límite vigente de Colab. Si se excede, se guardan los artefactos y se reanuda en otra sesión; no se reduce la muestra en silencio.

La generación por lotes usa padding izquierdo, `attention_mask` y decodificación solo de los tokens nuevos. La verificación de lote **no exige igualdad bit a bit**: con padding y precisión reducida (4-bit, fp16 o bf16) la divergencia numérica es esperada y un empate en greedy puede cambiar la continuación. Se exige ausencia de degeneración (salidas vacías o divergencia media de más de 25 palabras) y se reporta la tasa de coincidencia en `resultados/control_batch.json`. Las cuatro condiciones usan el mismo `BATCH_GEN`, de modo que la comparación entre ellas es consistente; la invariancia al tamaño de lote no se asume.

El micro-lote se calibra por entorno (T4 fp32_amp, RTX 4060 bf16, 4-bit si se fuerza) y la tabla `resultados/corridas_entornos.csv` registra corrida, GPU, VRAM, precisión, train/val usados, segundos por época y estado. Si se corre en dos máquinas, se añaden filas y se conserva la comparación; no se mezclan cifras de entornos distintos sin declararlo.

### D9 — Precisión por entorno y modo de humo en CPU

`DEVICE = "cuda" if torch.cuda.is_available() else "cpu"`. La precisión se resuelve con `PRECISION="auto"`:

- **CPU:** `fp32`, sin `bitsandbytes`, sin `prepare_model_for_kbit_training`; `MODO_HUMO` acotado (32 train / 8 val / 12 test, 1 época, lote 1, `max_len=128`, `max_new_tokens=64`). Si el modelo no cabe en RAM, se captura el error y se explica que la corrida completa requiere GPU.
- **GPU con <5 GB:** `4bit` con `BitsAndBytesConfig` nf4 y `prepare_model_for_kbit_training`; `bitsandbytes` solo se importa en esta rama.
- **GPU Ampere o superior (RTX 4060, Ada, capability ≥ 8.0):** `bf16`, sin `bitsandbytes`, sin `prepare_model_for_kbit_training`.
- **GPU Turing (T4, capability 7.5):** `fp32_amp`: pesos fp32 + autocast fp16 + `GradScaler`. Sin `bitsandbytes`, sin `prepare_model_for_kbit_training`.

La decisión usa `torch.cuda.get_device_capability()`: `_bf16_nativo()` exige `major >= 8`. **No se usa `torch.cuda.is_bf16_supported()`** porque su valor por defecto incluye emulación (`including_emulation=True`) y devuelve `True` en Turing. Esa fue la causa de que una corrida previa en T4 guardara `precision_efectiva: bf16` y trabajara con bf16 emulado, que no es nativo y es más lento. La T4 es 7.5 y, por tanto, cae en `fp32_amp`.

`USAR_4BIT = PRECISION_EFECTIVA == "4bit"` se conserva para las celdas que lo consultan. La celda 3 escribe `entorno.json` con plataforma, GPU, VRAM, `capability` como `"major.minor"`, `bf16_nativo`, precisión efectiva y si se usó `bitsandbytes`. `cargar_base` mide el número real de parámetros (`PARAMS_MODELO`) y lo escribe en `configuracion.json`; no se usa una constante como medición. La referencia de cordura es **494.032.768** y se avisa si el valor medido difiere más de un 1 %, pero lo que se guarda es siempre el medido.

Política de AMP: `usar_amp = DEVICE == "cuda" and PRECISION_EFECTIVA in ("fp32_amp", "fp16", "bf16")`; `usar_scaler = usar_amp and PRECISION_EFECTIVA != "bf16"`. `4bit` y `fp32` no usan autocast; `bf16` usa autocast sin scaler; `fp32_amp` y `fp16` usan autocast fp16 con scaler. Después de `scaler.scale(loss).backward()` se comprueba `torch.isfinite(loss)` y se detiene con `RuntimeError` si no es finita. La calibración de VRAM usa `margen_gb = max(1.0, 0.10 * total_gb)`.

Por qué: para Qwen2.5-0.5B, fp32 ocupa ~2 GB y cabe en la T4; el autocast fp16 reduce el costo de las operaciones sin mantener pesos fp16, que en Turing son más inestables. La cuantización 4-bit deja de ser la vía principal y pasa a ser una opción explícita para VRAM muy baja. `bitsandbytes` en Windows es problemático, así que la ruta bf16 de Ada lo evita.

**Trade-off:** `fp32_amp` usa más VRAM que fp16/bf16 puros, pero conserva la estabilidad de los pesos fp32 en Turing; bf16 es la ruta nativa de Ada. El 4-bit se reserva para <5 GB o para una comparación explícita. La corrida que cuenta se hace en la GPU; CPU solo verifica el flujo.

### D10 — Bucle de entrenamiento: conservar lo probado y añadir control

Se conserva el bucle manual del notebook ATENEA (AdamW, `get_linear_schedule_with_warmup`, recorte de gradiente, AMP en CUDA, máscara de pérdida solo en la respuesta). Se añaden cuatro cosas controladas:

1. **Mejor checkpoint por pérdida de validación.** Al final de cada época se mide la validación; si mejora, se guarda el estado LoRA con `get_peft_model_state_dict`. Antes de generar se restaura el mejor estado y se reporta la época elegida. Esto evita evaluar un modelo sobreajustado solo porque la última época fue la que quedó.
2. **Registro de tiempo y VRAM.** Por configuración: segundos de entrenamiento, VRAM máxima, pérdida inicial/final de validación y mejor época.
3. **Curvas comparables.** Entrenamiento por paso y validación por época para r=8 y r=16, en la misma escala.
4. **Configuración en JSON.** Todos los hiperparámetros y el entorno, para que la ficha técnica no dependa de mirar celdas.

No se añade `Trainer` ni se reescribe el bucle: el bucle manual ya funcionó y es material de sustentación. Tampoco se activa `gradient_checkpointing` por defecto; si la calibración muestra presión de VRAM, se activa y se reporta, porque cambia el tiempo.

### D11 — Métricas: tres familias, una referencia GPT-5.4 (silver) y ninguna cifra inventada

**Fidelidad.** El `meaning_score` del dataset califica el par original→simplificación GPT-5.4; no es una métrica que se pueda calcular sobre las salidas del modelo sin el proveedor. Se reporta como referencia silver y se usa para el filtro. **No es un gold standard:** el dataset es sintético, la simplificación fue generada por GPT-5.4 y `meaning_score`/`accessibility_delta` son autoevaluaciones del mismo modelo (**generador = juez**), con una definición operativa ambigua. La fidelidad de las salidas se mide con:

- `conserva_datos`: todas las cifras y fechas del original aparecen en la salida.
- `agrega_datos`: la salida introduce cifras o fechas que no están en el original.
- `ratio_longitud`: palabras de la salida / palabras del original.
- `solape_contenido`: proporción de palabras de contenido del original (prefijo de 5 caracteres, longitud ≥ 5) que reaparecen en la salida.
- `mantiene_contenido`: `solape_contenido >= 0,15` y `0,4 <= ratio_longitud <= 1,6`, **sujeto a la compuerta de calibración**.
- `fidelidad_propia_0_3`: suma de `conserva_datos`, `no agrega_datos` y `mantiene_contenido`; es transparente y no usa pesos arbitrarios. Si la compuerta no pasa, se reportan los criterios duros por separado y no se presenta el compuesto como si estuviera completo.
- `conserva_nombres`: heurística de nombres propios (capitalizadas no iniciales de frase) reportada aparte, no incluida en el compuesto para no castigar falsos positivos.

**Compuerta de calibración del 0,15.** Antes de usar 0,15 como criterio duro, se calibra en la partición de validación con semilla 42, con pares de referencia GPT-5.4 como positivos y corrupciones controladas como negativos (barajar palabras, truncar al 40 %, emparejar con un texto de otra categoría). Se reporta la distribución de `solape_contenido`, el umbral que mejor separa (Youden/F1), la tasa de verdaderos positivos, la de falsos positivos y su intervalo por bootstrap. Si 0,15 separa de forma estable, se usa; si las distribuciones se solapan o el intervalo es inestable, 0,15 no se usa como compuerta dura: `solape_contenido` se reporta continuo, `mantiene_contenido` sale del compuesto y la fidelidad semántica se apoya en la rúbrica humana. La prueba no se toca y la rúbrica humana se usa como control externo, no para ajustar el umbral.

**Legibilidad.** Szigriszt-Pazos: `206,835 − 62,3 × (sílabas/palabras) − (palabras/frases)`. Fernández-Huerta: `206,84 − 60 × (sílabas/palabras) − 1,02 × (palabras/frases)`. Además: palabras por frase y porcentaje de frases con más de 15 palabras. Se usa el mismo contador de sílabas y el mismo separador de frases para las cuatro condiciones, el original y la referencia GPT-5.4. El contador es una aproximación (diptongos, hiatos y siglas no son perfectos) y se declara.

**Cumplimiento.** `cumple = palabras_por_frase <= 15 AND jerga == 0 AND conserva_datos AND NOT agrega_datos AND mantiene_contenido`. La lista de jerga es la del notebook de partida, ampliada solo con términos que aparezcan en la auditoría; se declara. Se reporta el porcentaje y el número absoluto por condición y por la referencia GPT-5.4. Si la compuerta no pasa, se reporta la versión reducida sin `mantiene_contenido` y se marca como tal.

**Agregación.** Media, mediana y desviación estándar por condición y por la referencia GPT-5.4. Intervalos de confianza pareados al 95 % para las diferencias contra zero-shot, con bootstrap de 1.000 remuestras y semilla 42. Para la rúbrica humana, bootstrap por fuente (12) sobre las cinco filas y se reporta como exploratorio. No se usa un p-valor como única evidencia; se reportan tamaños de efecto e intervalos.

La referencia GPT-5.4 no es una condición experimental: entra como quinta fila ciega de la rúbrica (D12) para comparar su calidad con la de las cuatro condiciones y contrastar su `meaning_score` con el juicio humano.

**Alternativas descartadas:** BLEU/ROUGE como métrica principal (la simplificación admite múltiples salidas válidas y el solapamiento léxico castiga reescrituras correctas); un juez LLM (costo, circularidad y menor reproducibilidad); usar el `meaning_score` como si midiera las salidas del modelo o como gold standard (no es aplicable: es un silver GPT-5.4 con generador = juez).

### D12 — Rúbrica humana ciega y equilibrada

Se construyen 60 filas: 12 fuentes (una por categoría) × 5 filas (las cuatro condiciones y la referencia GPT-5.4). Se barajan con semilla 42 y se exporta una hoja ciega con `rating_id`, `source_id`, `original`, `output`, `simplicidad_0_2`, `fidelidad_0_2`, `naturalidad_0_2` y `observaciones`. No hay columna de condición ni de referencia; la clave `rating_id → fila` (incluida `referencia_gpt54`) se guarda aparte y se une después de puntuar.

Anclajes:

- **Simplicidad:** 0 = igual o más difícil que el original; 1 = algo más fácil, todavía con frases largas o jerga; 2 = claramente más fácil, frases cortas y palabras comunes.
- **Fidelidad:** 0 = pierde o cambia información relevante; 1 = conserva lo principal con omisiones o adiciones menores; 2 = conserva toda la información relevante sin añadir nada.
- **Naturalidad:** 0 = ininteligible o con artefactos graves; 1 = comprensible con errores; 2 = español natural.

La referencia GPT-5.4 no se muestra como contexto ni como respuesta correcta: entra como una fila ciega más. El evaluador juzga fidelidad contra el original, no contra la referencia. Si hay más de un evaluador, cada uno puntúa la hoja completa y se reporta acuerdo (kappa ponderado o ICC); si hay uno solo, se declara como limitación. La hoja cruda se guarda tal como se llenó.

La calificación humana de la fila GPT-5.4 se contrasta con su `meaning_score`: si no coinciden, se reporta como evidencia de que el silver standard no está calibrado con el juicio humano y se refuerza la advertencia de circularidad.

**Trade-off:** 12 fuentes dan intervalos amplios y no permiten generalizar; es el precio de que la rúbrica sea factible (60 juicios) y de que cubra las 12 categorías. La comparación con la fila GPT-5.4 es exploratoria y no la convierte en gold standard. La evaluación automática de 300 textos es la que sostiene las conclusiones principales.

### D13 — Mitigación del cuello de botella de generación

Medido: 1,6 s por texto en la T4; 1.000 × 4 = 1,8 h sin lotes. Medidas:

1. Generación por lotes de 8–16 con padding izquierdo; se mide el tiempo real y se reporta.
2. Evaluación automática en 300 textos, no en 1.000.
3. Rúbrica humana sobre 12 fuentes × 5 = 60 filas: 48 salidas de modelo (que ya forman parte de las 1.200 generaciones) + 12 referencias GPT-5.4 del dataset; no se genera texto extra para las referencias.
4. Checkpoint después de cada condición (adaptador + métricas + configuración) para no repetir trabajo si Colab se desconecta.
5. Si la sesión se agota, la segunda configuración LoRA se reanuda en otra sesión con los mismos datos y la misma semilla; no se cambia el diseño.

La generación de las 48 salidas de modelo para la rúbrica se hace con el mismo lote y la misma configuración que las 300; las 12 referencias GPT-5.4 se leen del dataset y no pasan por el modelo.

### D14 — Estructura del notebook y trazabilidad a los criterios

El notebook se organiza en **9 secciones** (0–8), la estructura obligatoria de esta fase. La sección 0 contiene la tabla de trazabilidad; cada sección declara el criterio que atiende.

| Sección | Contenido | Criterio | Informe |
|---|---|---|---|
| 0 | Portada, pregunta, hipótesis, entorno, semilla, dispositivo, ficha de 11 datos y mapa de trazabilidad | 1, 2, 5 | §1, §4, §5, anexo |
| 1 | Dataset: carga, auditoría, filtro, particiones, muestras y `MAX_LEN` | 1, 2 | §2, §3 |
| 2 | Métricas: fidelidad, legibilidad, cumplimiento y compuerta 0,15 | 1, 3 | §3, §7 |
| 3 | Baselines zero-shot y few-shot k=3; generación por lotes | 1, 2 | §4, §5 |
| 4 | LoRA r=8: configuración, entrenamiento y curvas | 2, 3 | §5, §7 |
| 5 | LoRA r=16: solo cambia r/alpha; curvas comparadas | 2, 3 | §5, §7 |
| 6 | Evaluación: 300 automáticos + referencia GPT-5.4, 60 filas ciegas, bootstrap, figuras, errores y rúbrica | 3, 4 | §6, §7, §8 |
| 7 | Costo: tiempo, VRAM, tamaño del adaptador y parámetros | 4 | §9 |
| 8 | Conclusiones, recomendación derivada, limitaciones y manifiesto de artefactos | 4, 5 | §9, §10 |

El informe sigue el orden del PDF: introducción y pregunta experimental; dataset; metodología; configuraciones comparadas; resultados; análisis e interpretación; recomendaciones; conclusiones; referencias. Las figuras y tablas se numeran y se citan desde el texto.

Mapa directo criterio → sección del notebook → sección del informe:

| Criterio del PDF | Secciones del notebook | Secciones del informe |
|---|---|---|
| 1. Diseño del experimento | 0, 1, 2, 3 | §1, §2, §3, §4 |
| 2. Desarrollo del experimento | 0, 1, 2, 3, 4, 5, 6, 7 | §3, §4, §5, §6 |
| 3. Análisis e interpretación | 2, 6 | §7, §8 |
| 4. Juicio de ingeniería | 6, 7, 8 | §8, §9 |
| 5. Comunicación | 0–8, README e informe | Informe completo y anexos |

### D15 — Ficha técnica con los 11 datos mínimos

| Dato | Cómo se obtiene | Dónde se reporta |
|---|---|---|
| Modelo | `Qwen/Qwen2.5-0.5B-Instruct`; total medido en `PARAMS_MODELO`, no constante | Notebook §0/§3, informe §4 |
| Dataset | id, licencia, sintético GPT-5.4, 20.387 iniciales / 20.374 filtrados, silver | Notebook §1, informe §2 |
| Particiones | 4.000/500/1.000 reales después del filtro de longitud, por categoría | Notebook §1, informe §3 |
| Tamaño de entrada | `MAX_LEN=768` (92,01 % de cobertura) y `MAX_NEW_TOKENS` | Notebook §1/§3, informe §4 |
| Épocas | 3 (1 en humo) | Notebook §4/§5, informe §4 |
| Optimizador y lr | AdamW, 2e-4, warmup 10 %, clip 1,0 | Notebook §4, informe §4 |
| Tamaño de lote | micro-lote calibrado por entorno y lote efectivo 8 | Notebook §4, informe §4 |
| Técnica | LoRA bf16 en RTX 4060, fp32_amp en T4 (pesos fp32 + autocast fp16), 4bit solo si se fuerza o <5 GB; fp32 en CPU | Notebook §0/§4, informe §4 |
| Hardware | Colab T4 16 GB o RTX 4060 8 GB; CPU para humo | Notebook §0, informe §4 |
| Tiempo de entrenamiento | medido por configuración y entorno | Notebook §4/§5, informe §4 |
| Semilla | 42 | Notebook §0, informe §4 |

Los valores que aún no se han medido se escriben como "por medir" en la ficha y se completan solo con la salida real; ninguna celda los rellena con una estimación.

### D16 — Artefactos, reanudación y reproducibilidad

Se guardan en `Proyecto_Final/Solucion/resultados/` (o en Drive, si se monta):

- `auditoria_dataset.csv`, `longitud_cobertura.csv`, `resumen_particiones.json`, `particiones.csv` (conteos reales), `muestras.csv`.
- `entorno.json` con plataforma, GPU, VRAM, `capability` (`"major.minor"`), `bf16_nativo`, precisión efectiva y uso de bitsandbytes.
- `configuracion.json` con los 11 datos, el entorno, `PARAMS_MODELO`, la longitud y las rutas.
- `metricas_por_texto.csv` (300 × 5 filas: cuatro condiciones + referencia GPT-5.4), `resumen_condiciones.csv`, `bootstrap.csv`.
- `curvas_entrenamiento.csv` y figuras `fig_*.png`.
- `rubrica_ciega.csv` (60 filas), `rubrica_clave.csv`, `rubrica_puntuada.csv`.
- `control_batch.json`, `corridas_entornos.csv` y `errores_ejemplos.csv`.
- `adaptadores/lora_r8/` y `adaptadores/lora_r16/`.
- `requirements_colab.txt` (pip freeze) y `manifiesto_artefactos.csv`.

La reproducibilidad se verifica así: el modo de humo se repite desde cero; las particiones se reconstruyen con la semilla y la ficha; las métricas se recalculan desde `metricas_por_texto.csv` y deben coincidir; la corrida completa se hace una vez y se documenta como limitación. No se sube nada a `tmpfiles.org` ni a otro servicio de terceros: los artefactos se descargan de Colab o de Drive.

### D17 — Alternativas de mayor alcance descartadas

- **Sintonización fina completa:** 495 M de parámetros actualizables, estados de optimizador y memoria muy superiores a la T4; no es necesaria para la pregunta y el PDF recomienda LoRA/QLoRA.
- **Modelo de 1,5 B o 3 B:** más calidad potencial, pero más VRAM, más tiempo y más riesgo de no terminar; el proyecto debe ser viable.
- **r=4 y r=32:** añaden condiciones y tiempo; r=8 y r=16 ya permiten ver si la capacidad importa.
- **Evaluar 1.000 textos:** el cuello de botella medido lo desaconseja; 300 dan precisión suficiente para comparaciones pareadas.
- **Dataset propio:** consume el presupuesto en anotación y no mejora el control experimental; un dataset público con auditoría es más reproducible.
- **Juez LLM:** añade costo, dependencia y circularidad; la rúbrica humana permite incluir la referencia GPT-5.4 como fila ciega sin convertirla en juez, y es más transparente para 60 filas.

## Risks / Trade-offs

- **El docente no acepta un dataset público externo** → Se deja como follow-up; si lo rechaza, se sustituye el dataset y se conservan las capacidades, el pipeline y las métricas. El diseño no depende de un corpus propio.
- **El sesgo de autoevaluación del dataset (generador = juez) infla `meaning_score` y `accessibility_delta`** → Se declara; se usan como silver, no como gold; la fidelidad se mide con la métrica propia y la rúbrica humana ciega, que incluye la referencia GPT-5.4 como una fila más.
- **El conjunto de prueba queda sesgado hacia referencias GPT-5.4 de calidad alta** → Se declara; la auditoría muestra los 13 pares excluidos y el informe discute el efecto del sesgo de autoevaluación sobre la conclusión.
- **`source_hash` repetido impide los tamaños exactos** → Se parte por grupo y se reportan los tamaños reales con una tolerancia del 2 %; nunca se rompe la separación por grupo para cuadrar el número.
- **La T4 se queda sin VRAM al aumentar `MAX_LEN` o el lote** → Calibración de lote con margen del 10 % (mínimo 1 GiB), `MAX_LEN=768` como tope del experimento, reducción de micro-lote con acumulación para mantener el lote efectivo 8, y `gradient_checkpointing` solo si hace falta.
- **Colab se desconecta a mitad de la corrida** → Checkpoint por condición, guardado en Drive/local, reanudación sin repetir lo hecho; la segunda configuración puede correr en otra sesión.
- **La generación tarda más de lo presupuestado** → Lotes de 8–16, 300 textos, 60 filas de rúbrica (48 de modelo + 12 GPT-5.4); se mide y se reporta; no se reduce la muestra en silencio.
- **El entrenamiento no es determinista bit a bit (4-bit, fp16, fp32_amp o bf16)** → Se usa semilla 42 y decodificación greedy; se declara una sola corrida y se evita afirmar determinismo exacto.
- **El tope de 768 deja fuera el 7,99 % de los pares** → Se declara en `resumen_particiones.json` y en el informe; no se sube el tope sin medir VRAM/tiempo ni se oculta el porcentaje.
- **T4 y RTX 4060 usan precisiones distintas (fp32_amp vs bf16)** → La comparación de entornos se registra en `corridas_entornos.csv`; no se mezclan tiempos/VRAM sin declarar la precisión.
- **La rúbrica humana es subjetiva y de un solo evaluador** → Hoja ciega, anclajes, 60 filas, 12 categorías; se reporta como exploratoria y se declara la limitación; si hay varios evaluadores, se reporta acuerdo.
- **El umbral 0,15 no separa los pares de referencia de las corrupciones** → Se calibra antes del test; si no separa de forma estable, no se usa como compuerta dura y se reporta `solape_contenido` continuo.
- **El contador de sílabas y la métrica de fidelidad son heurísticos** → Se declaran sus límites y se triangula con la rúbrica humana y con la referencia GPT-5.4; no se presentan como estándares.
- **El prompt elegido favorece a una condición** → El mismo prompt se usa en las cuatro; los ejemplos few-shot son de train y se fijan antes; el prompt no se ajusta con el test; se declara como posible sesgo.
- **La máquina local no puede cargar el modelo ni en modo de humo** → El notebook captura el error y muestra instrucciones para Colab; el modo de humo es una verificación, no un requisito de la corrida completa.
- **Un resultado nulo o contradictorio** → Se reporta como tal; la hipótesis no se asume cierta y la recomendación se ajusta a la evidencia.

## Open Questions

- Fecha de entrega: no aparece en el PDF; se confirma con el docente.
- Número de integrantes del grupo: el PDF permite hasta 3; determina si la rúbrica humana tendrá uno o varios evaluadores.
- Aceptación del dataset público externo: se confirma con el docente; si no, se sustituye sin cambiar las capacidades.
- Formato final del informe: se entrega Markdown y PDF; se confirma si el docente prefiere un documento aparte o el notebook como informe.
- Disponibilidad de una segunda persona para evaluar la rúbrica: si existe, se reporta acuerdo; si no, se declara la limitación.

Ninguna de estas preguntas cambia las specs, el enfoque ni el desglose de tareas; se resuelven antes de la entrega o se declaran como limitación.

## Plan de implementación

1. Congelar la línea base: hashes del enunciado y de los notebooks del docente; copiar el notebook ATENEA a la ruta de entrega.
2. Implementar y verificar la preparación del dataset: descarga, auditoría, filtro, particiones y muestras.
3. Implementar y probar las métricas con casos sintéticos, la compuerta de calibración del 0,15 y la referencia GPT-5.4.
4. Mutar el notebook: entorno, prompt, baselines, LoRA r=8 y r=16, generación por lotes, artefactos.
5. Congelar la versión implementada y hacer el handoff: el alumno ejecuta el notebook en Colab y devuelve las salidas; el agente no entrena ni ejecuta la corrida completa.
6. Con las salidas reales y la rúbrica diligenciada por el alumno, completar el análisis, el informe y la validación; cerrar con `openspec validate --type change --strict`.

Los detalles verificables de cada paso están en `tasks.md`.
