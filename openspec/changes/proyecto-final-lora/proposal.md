# Proposal

## Why

El Proyecto Final de Sistemas Inteligentes II exige formular, implementar y analizar un experimento de aprendizaje por transferencia o sintonización fina sobre un modelo preentrenado, comparar al menos dos configuraciones y producir evidencia verificable para cinco criterios: diseño, desarrollo, análisis, juicio de ingeniería y comunicación. Hoy `Proyecto_Final/` solo contiene el enunciado: no hay notebook de entrega, ni dataset preparado, ni resultados.

El notebook de partida `ATENEA_LoRA_M04_V2_ejecutado.ipynb` ya demuestra que un pipeline LoRA con Qwen2.5-0.5B-Instruct funciona de punta a punta en una T4, pero se ejecutó sobre 32 ejemplos ficticios. No compara prompt contra ajuste fino a escala, no tiene un baseline few-shot sistemático, no usa un dataset público con licencia y no reporta las métricas de legibilidad y fidelidad que el enunciado pide para una tarea generativa. Copiarlo sin adaptarlo produciría una demo que funciona pero que no responde la pregunta experimental.

La oportunidad es convertir ese notebook probado en un experimento controlado y realista: un dataset público de simplificación en español, cuatro condiciones comparables, tres familias de métricas y un análisis que separe el efecto de la instrucción del efecto del ajuste. El costo de no hacerlo es presentar resultados sin evidencia sobre la pregunta central y arriesgar los cinco criterios de evaluación.

El dataset elegido es sintético: sus simplificaciones de referencia fueron generadas por GPT-5.4 y sus puntajes de calidad son autoevaluaciones del mismo modelo. Es un **silver standard**, no un gold humano; **generador = juez**. Esa circularidad no invalida el experimento, pero obliga a declararla, a no apoyar las conclusiones solo en `meaning_score` y a contrastar con métricas independientes y una rúbrica humana que incluye la referencia GPT-5.4 como una fila ciega más.

## Hipótesis

**Pregunta experimental:** ¿cuánto de la mejora en la simplificación de texto en español proviene de la instrucción (prompt) y cuánto del ajuste fino con LoRA, cuando el modelo base ya es competente en español?

**Hipótesis de trabajo:** si el modelo base ya comprende español y la tarea se explica bien en el prompt, una parte sustancial de la mejora observable se obtendrá con prompting (zero-shot y few-shot) y el ajuste LoRA aportará una mejora adicional menor en legibilidad, a costa de un costo de entrenamiento y despliegue que debe justificarse. La hipótesis se contrasta con cuatro condiciones sobre el mismo conjunto de prueba; no se asume cierta. Un resultado nulo o contradictorio también es un hallazgo válido y se reportará como tal.

**Evidencia preliminar (no transferible):** en la corrida de 32 ejemplos del notebook de partida, el prompt aportó +41,7 puntos y el ajuste +16,7, y la rúbrica humana no confirmó la mejora del ajuste. Esa contradicción motiva el experimento, pero no se usa como resultado del proyecto porque el dataset era ficticio y la muestra minúscula.

## What Changes

- Se crea el notebook de entrega `Proyecto_Final/Solucion/Daner_Alejandro_Salazar_Colorado_Proyecto_Final.ipynb` **mutando** el notebook `ATENEA_LoRA_M04_V2_ejecutado.ipynb`, no escribiéndolo desde cero. Cada celda que se conserve es una celda que ya se sabe que funciona.
- Se adopta el dataset público sintético `khaledmahmoud/spanish_simplification_20k` (Apache-2.0, `data.jsonl`, 49,8 MB, 20.387 filas, 13 campos, español), derivado de `MarcOrfilaCarreras/spanish-news` (10.2K artículos de 80 periódicos) y generado con GPT-5.4. La auditoría documenta que `meaning_score` y `accessibility_delta` son autoevaluaciones de GPT-5.4 (**generador = juez**) y que la definición de `meaning_score` es ambigua; se tratan como **silver standard**. El filtro descarta **13 de 20.387 pares (0,06 %)** y deja **20.374**; no es una limpieza masiva, sino una guardia mínima.
- Se fija `MAX_LEN` por cobertura sobre los 20.374 pares filtrados: con el tokenizer real, 768 conserva 18.746 (92,01 %); ningún candidato con tope 768 alcanza el 95 % y el 7,99 % restante se declara. El filtro de longitud ocurre antes de partir.
- Se construyen particiones estratificadas por `category` de 4.000 / 500 / 1.000 ejemplos (entrenamiento / validación / prueba), con semilla 42 y separación por `source_hash` cuando haya duplicados. `particiones.csv` y `resumen_particiones.json` contienen los conteos reales. El conjunto de prueba se consulta una sola vez.
- Se comparan cuatro condiciones sobre el mismo conjunto de prueba: **baseline zero-shot** (solo prompt), **baseline few-shot k=3**, **LoRA r=8** y **LoRA r=16**. Las dos configuraciones LoRA cambian únicamente el rango y su `alpha` proporcional; todo lo demás queda fijo.
- Se evalúa con tres familias de métricas: fidelidad (el `meaning_score` de la referencia GPT-5.4 como silver standard y una métrica propia de conservación de contenido), legibilidad (Szigriszt-Pazos, Fernández-Huerta, palabras por frase y porcentaje de frases largas) y cumplimiento (criterio heurístico de reescritura más rúbrica humana 0-2). El umbral 0,15 de solapamiento se usa solo si pasa una compuerta de calibración; si no separa, se reporta como diagnóstico continuo.
- Se mitiga el cuello de botella de generación, ya medido en 1,6 s por texto en la T4: generación por lotes de 8 a 16, evaluación automática sobre ~300 textos de prueba y rúbrica humana sobre 12 textos fuente × 5 filas (cuatro condiciones + referencia GPT-5.4) = **60 filas ciegas**, en lugar de generar 1.000 textos por condición.
- La precisión es **automática y portable**: bf16 en una RTX 4060 (Ada, capability ≥ 8.0), fp32_amp en una T4 (Turing, 7.5; pesos fp32 + autocast fp16), 4bit solo si se fuerza o hay menos de 5 GB de VRAM, y fp32 en CPU. La decisión usa `torch.cuda.get_device_capability()`, no `is_bf16_supported()`, porque esa función devuelve verdadero por emulación en Turing. `bitsandbytes` solo se usa en la rama 4bit; en fp32_amp/fp16/bf16 no se importa. En CPU se ofrece un modo de humo acotado; la corrida completa se hace en la T4 o en la RTX 4060.
- Se produce un informe escrito con la estructura que exige el enunciado, una ficha técnica con los 11 datos mínimos, figuras y tablas referenciadas, y un paquete de artefactos (CSV, figuras, configuración, adaptadores) que permite auditar cada cifra.
- No se modifica el material del docente (notebooks 1-10, PDFs de parciales ni el enunciado del proyecto).

## Alcance y no-objetivos

### Alcance

- Un notebook funcional, ejecutado de punta a punta en una sesión limpia de Google Colab con GPU T4, que incluye carga y preparación de datos, configuración del modelo, entrenamiento o adaptación, evaluación, generación de resultados y discusión.
- Un informe escrito en español con introducción y pregunta experimental, dataset, metodología, configuraciones comparadas, resultados, análisis e interpretación, recomendaciones, conclusiones y referencias.
- Los artefactos que respaldan el informe: auditoría del dataset, particiones, configuración, métricas por texto, resumen por condición, curvas de entrenamiento, rúbrica humana de 60 filas, ejemplos de error, figuras y adaptadores LoRA.
- Una recomendación de ingeniería derivada de los resultados, que compare desempeño contra costo computacional, memoria, tiempo, tamaño del modelo y facilidad de despliegue.

### No-objetivos

- No se entrena en la máquina local: no hay CUDA, la RAM libre es insuficiente y el `.venv` (Python 3.14.7) no tiene torch, transformers ni peft. El notebook se escribe en local y se ejecuta en Colab.
- No se ejecuta el entrenamiento durante la fase de implementación: el notebook se entrega listo y el alumno lo corre en Colab y devuelve las salidas; el informe se completa solo con esas salidas reales.
- No se hace sintonización fina completa del modelo base; solo LoRA sobre un modelo de 0,5 mil millones de parámetros.
- No se crea un dataset propio ni se etiqueta texto nuevo; se usa un dataset público sintético con licencia y se documenta su auditoría.
- No se despliega un servicio en producción ni se evalúa con estudiantes reales; la rúbrica humana es una evaluación controlada de una muestra.
- No se comparan modelos de mayor tamaño ni más de cuatro condiciones; el presupuesto de GPU y el criterio de viabilidad del enunciado no lo justifican.
- No se inventa ninguna cifra. Toda cifra del informe debe provenir de una salida real del notebook ejecutado o de la auditoría registrada del dataset; lo que no se haya medido se declara pendiente.

## Criterios de aceptación

- `openspec validate --type change --strict` pasa sin errores.
- `tasks.md` cubre los cinco criterios del PDF y los 11 datos mínimos del criterio 2.
- Cada sección del notebook está trazada a un criterio del PDF y a una sección del informe.
- El diseño contempla explícitamente el cuello de botella de generación y su mitigación (lotes, ~300 textos automáticos, 60 filas de rúbrica: 48 de modelo + 12 GPT-5.4).
- El diseño contempla la precisión por entorno (bf16 en RTX 4060, fp32_amp en T4, 4bit solo si se fuerza o hay <5 GB, fp32 en CPU) y un modo CPU que no importa `bitsandbytes`.
- El diseño fija `MAX_LEN` por cobertura y declara el porcentaje conservado (768; 92,01 %); las particiones se calculan después y coinciden con `particiones.csv` y `resumen_particiones.json`.
- El diseño declara la circularidad generador = juez del dataset y no usa `meaning_score` como gold standard; la rúbrica incluye la referencia GPT-5.4 como quinta fila ciega.
- El diseño calibra el umbral 0,15 antes de usarlo como compuerta o lo desactiva si no separa.
- El notebook corre completo en una sesión limpia de Colab, guarda sus CSV y figuras, y es reproducible con semilla 42.
- La fase de implementación no ejecuta entrenamiento: entrega el notebook listo y las cifras del informe provienen de la corrida real del alumno en Colab.
- El informe tiene la estructura exigida, incluye la ficha técnica con los 11 datos y referencia cada figura y tabla desde el texto.

## Capabilities

### New Capabilities

- `preparacion-dataset-simplificacion`: define la descarga, auditoría, filtro mínimo, particiones estratificadas y muestras de evaluación del dataset público sintético de simplificación, documentando su procedencia GPT-5.4, la ambigüedad de sus puntajes y el sesgo de autoevaluación, con trazabilidad de conteos y ausencia de fuga entre entrenamiento, validación y prueba.
- `metricas-legibilidad-fidelidad`: define las tres familias de métricas (fidelidad, legibilidad y cumplimiento), sus fórmulas, la referencia GPT-5.4 (silver standard), la compuerta de calibración del umbral 0,15, la rúbrica humana 0-2 con la referencia como quinta fila ciega y la estimación de incertidumbre que permite comparar condiciones.
- `comparacion-prompt-vs-lora`: define las cuatro condiciones experimentales, las variables controladas, el protocolo de entrenamiento y generación, el análisis de resultados y la recomendación de ingeniería derivada de la evidencia.
- `notebook-reproducible-colab`: define el notebook de entrega, su estructura trazable a los criterios, la ejecución completa en Colab, la cuantización condicional, la semilla, los artefactos y el informe reproducible.

### Modified Capabilities

Ninguna. La capacidad existente `entregables-reproducibles` regula los entregables de los parciales; este change crea una capacidad propia para el Proyecto Final y no cambia requisitos de especificaciones existentes.

## Impact

- **Archivos nuevos:** `Proyecto_Final/Solucion/Daner_Alejandro_Salazar_Colorado_Proyecto_Final.ipynb`, `Proyecto_Final/Solucion/Informe_Proyecto_Final.md` (y su exportación a PDF), `Proyecto_Final/Solucion/README.md` y `Proyecto_Final/Solucion/resultados/` con CSV, figuras, configuración y adaptadores.
- **Archivos de partida:** `C:\Users\USUARIO\OneDrive\Escritorio\Modelos de lenguaje e IA generativa\Módulo 04 - Hazlo tuyo ajuste fino con LoRA en una GPU gratuita\03 - Actividades\Entrega en el aula\Entrega_Mision_04\ATENEA_LoRA_M04_V2_ejecutado.ipynb` se lee y se copia como base; el original no se modifica.
- **Archivos intocables:** `Proyecto_Final/Proyecto_final_2026-II.pdf`, los notebooks 1-10 del docente y los PDFs de parciales. Se registran sus hashes antes de empezar.
- **Dependencias:** `transformers`, `peft`, `accelerate`, `pandas`, `numpy`, `matplotlib`, `scikit-learn` y `huggingface_hub`; `bitsandbytes` solo si `PRECISION_EFECTIVA == "4bit"`. En la RTX 4060 se usa bf16 sin `bitsandbytes`; en la T4, fp32_amp (pesos fp32 + autocast fp16).
- **Hardware:** Google Colab con GPU T4 (16 GB) o PC con RTX 4060 (8 GB, Ada, bf16); CPU solo para el modo de humo y la revisión del código.
- **Riesgos:** sesgo de autoevaluación del dataset (generador = juez), ambigüedad del `meaning_score`, pérdida del 7,99 % de pares por el tope de 768, diferencias de precisión/tiempo entre T4 y RTX 4060, desconexiones de Colab, subjetividad de la rúbrica humana y no determinismo numérico. Cada riesgo tiene una mitigación en `design.md`.
- **Supuestos registrados:** se adopta el dataset público externo y la licencia Apache-2.0; la fecha de entrega, el número de integrantes y la aceptación del dataset por parte del docente quedan como follow-ups, no como hechos.
