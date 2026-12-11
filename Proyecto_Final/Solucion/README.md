# Proyecto Final — Notebook de entrega

**Archivo principal:** `Daner_Alejandro_Salazar_Colorado_Proyecto_Final.ipynb`  
**Curso:** Sistemas Inteligentes II — Universidad de Caldas  
**Tema:** simplificación de texto en español con Qwen2.5-0.5B-Instruct, prompt vs. LoRA.

## Archivos de la carpeta

| Archivo | Para qué sirve |
|---|---|
| `Daner_Alejandro_Salazar_Colorado_Proyecto_Final.ipynb` | Notebook de entrega, mutado desde `ATENEA_LoRA_M04_V2_ejecutado.ipynb`. |
| `README.md` | Este documento: cómo ejecutar, mapa de celdas y qué falta. |
| `verificacion/validaciones_locales.txt` | Salida real de las validaciones A–L y de la revisión T4 V1–V7, con fecha. |
| `verificacion/linea_base_hashes.txt` | SHA-256 y fecha de modificación del material del docente y del notebook ATENEA original. |
| `verificacion/corrida_rtx4060/LEEME.txt` | Qué artefactos de la RTX 4060 faltan en este portátil, dónde deben copiarse y por qué no bloquean la revisión T4. |
| `verificacion/inventario_celdas.md` | Inventario de las 20 celdas de código del ATENEA: conservar / adaptar / reemplazar. |
| `resultados/`, `figuras/`, `adaptadores/` | Se crean al ejecutar el notebook en Colab. |

## Requisitos

- Google Colab con **GPU T4** (o equivalente). La corrida completa se diseñó para 16 GB de VRAM; la corrida de partida midió 14,46 GiB libres de 14,56.
- En Colab no se necesita instalar nada a mano: la primera celda de código instala las dependencias. En local, sigue la sección **Ejecutar en local (RTX 4060)**.
- El dataset se descarga de Hugging Face (`khaledmahmoud/spanish_simplification_20k`). El notebook verifica el SHA-256 y se detiene si el archivo no coincide.

## Ejecutar en Colab T4

1. Sube `Daner_Alejandro_Salazar_Colorado_Proyecto_Final.ipynb` a Colab o ábrelo desde Google Drive.
2. `Runtime → Change runtime type → T4 GPU`.
3. Verifica la GPU en una celda: `!nvidia-smi` debe mostrar **Tesla T4** y ~15 GB de VRAM; `torch.cuda.get_device_name(0)` debe devolver `Tesla T4`.
4. `Runtime → Restart and run all`.
5. La primera celda imprime `DEVICE`, `Capability`, `bf16 nativo`, `PRECISION_EFECTIVA`, `MODO` y las versiones. En una T4 (Turing, capability 7.5) la precisión efectiva debe ser **`fp32_amp`** (pesos fp32 + autocast fp16). Si imprime `bf16`, la detección está mal: no continúes. El 4-bit solo se usa si se fuerza o si hay <5 GB de VRAM. Si imprime `MODO=humo`, estás en CPU: no presentes esas cifras como resultados finales.
6. Respaldo: en Colab `MONTAR_DRIVE=True` por defecto. La celda 3 pide autorización y fija `/content/drive/MyDrive/proyecto_final_lora/`; `respaldar()` copia `resultados/`, `figuras/` y `adaptadores/` al final de las secciones 4, 5 y 6. Si Drive falla, el notebook avisa y continúa; en ese caso descarga al final, porque `/content` es efímero.
7. Puntos exactos donde conviene detenerse a revisar:
   - **Después de la sección 1:** confirma `20.387 → 20.374` (13 descartados), `MAX_LEN=768` con **18.746/20.374 (92,01 %)** y splits reales `4.000/500/1.000`; revisa `resultados/longitud_cobertura.csv` y `resultados/resumen_particiones.json`. El 7,99 % restante se declara, no se oculta.
   - **Después de la sección 2:** revisa la calibración del 0,15. En la validación local el gate no separó (`GATE_ESTABLE=False`, TPR=1,0, FPR≈0,67), así que el notebook desactiva la compuerta dura y usa `cumple_sin_solape` / `fidelidad_propia_0_2`. Es el comportamiento previsto, no un error.
   - **Después de la sección 3:** revisa la tasa de coincidencia del control de lote y que no haya salidas vacías ni divergencia absurda; se guarda en `resultados/control_batch.json`. No se exige igualdad bit a bit entre lote 1 y lote 8.
   - **Después de las secciones 4 y 5:** revisa las curvas, la mejor época y el tiempo/VRAM de cada LoRA; confirma que `configuracion.json` registra `precision_efectiva: fp32_amp` y el conteo de parámetros medido.
   - **Después de la sección 6:** descarga `resultados/rubrica_ciega.csv`, puntúa las 60 filas (0–2 en simplicidad, fidelidad y naturalidad) y guárdalo como `resultados/rubrica_puntuada.csv`. Vuelve a ejecutar la celda 6.5 para unir la clave y generar la figura de la rúbrica. No mires `rubrica_clave.csv` antes de puntuar.
   - **Al final:** descarga `resultados/` (incluye `control_batch.json`, `entorno.json`, `longitud_cobertura.csv`, `resumen_particiones.json` y `corridas_entornos.csv`), `figuras/` y `adaptadores/`, y confirma la copia en `/content/drive/MyDrive/proyecto_final_lora/`. No se usa `tmpfiles.org` ni otro servicio de terceros.
8. Tiempo esperado: **~2 h de GPU** en total (10–25 min de entrenamiento y el resto generación/evaluación), sujeto al límite vigente de Colab. Si se agota, conserva `resultados/`, `figuras/` y `adaptadores/` y reanuda en otra sesión; no reduzcas la muestra en silencio.

## Ejecutar en local (RTX 4060, Windows)

Entorno objetivo: RTX 4060 de 8 GB, Ryzen 7 5700X3D, 32 GB de RAM, Windows.

```powershell
uv venv --python 3.12 .venv-proyecto
.venv-proyecto\Scripts\activate
uv pip install torch transformers peft datasets pandas matplotlib huggingface_hub
```

**No instales `bitsandbytes` para la RTX 4060.** Con `PRECISION="auto"` el notebook elige **bf16** en Ada (RTX 4060, capability ≥ 8.0), **fp32_amp** en la T4 (Turing, 7.5) y **4bit** solo si se fuerza `PRECISION="4bit"` o si la GPU tiene menos de 5 GB. En CPU elige `fp32` y `MODO_HUMO`.

Para abrir el notebook usa Jupyter o VS Code con el kernel `.venv-proyecto`. En local no se monta Drive (`MONTAR_DRIVE=False`); los artefactos quedan en `resultados/`, `figuras/` y `adaptadores/`. La tabla `resultados/corridas_entornos.csv` permite añadir la corrida local y compararla con la de Colab.

## Mapa de celdas

| Sección | Contenido | Criterio del PDF | Informe |
|---|---|---|---|
| 0 | Entorno, semilla, dispositivo, ficha de 11 datos y trazabilidad | 2, 5 | §4, §5, anexo |
| 1 | Dataset: carga, auditoría, filtro, particiones, muestras y `MAX_LEN` | 1, 2 | §2, §3 |
| 2 | Métricas de fidelidad, legibilidad, cumplimiento y compuerta 0,15 | 1, 3 | §3, §7 |
| 3 | Baselines zero-shot y few-shot k=3, generación por lotes | 1, 2 | §4, §5 |
| 4 | LoRA r=8: configuración, entrenamiento, curvas y generación | 2, 3 | §5, §7 |
| 5 | LoRA r=16: solo cambia r/alpha; curvas comparadas | 2, 3 | §5, §7 |
| 6 | Evaluación 300 + referencia GPT-5.4, bootstrap, figuras, errores y rúbrica de 60 filas | 3, 4 | §6, §7, §8 |
| 7 | Costo: tiempo, VRAM, adaptador y parámetros | 4 | §9 |
| 8 | Conclusiones, recomendación y manifiesto de artefactos | 4, 5 | §9, §10 |

## Qué está validado localmente

La salida completa está en `verificacion/validaciones_locales.txt`. Resumen:

- **A/B:** el notebook es JSON válido, `nbformat 4.5`, 29 celdas (11 markdown + 18 código), todas las celdas de código compilan.
- **C:** descarga real de `data.jsonl` (49.820.854 bytes, SHA-256 `98b59b…52fbd`); 20.387 filas y 13 campos; 12 categorías, 80 periódicos, longitudes 6.811/6.789/6.787; mediana 95 → 99 palabras.
- **Filtro:** 13 descartados de 20.387 (0,06 %), 20.374 restantes; sensibilidad 80→20.377, 90→20.374, 95→20.330. Coincide con el brief.
- **Longitud (V4):** con el tokenizer real de Qwen, `MAX_LEN=768` conserva **18.746/20.374 (92,01 %)**; ningún candidato con tope 768 alcanzó el 95 % (p95=794). Se declara el 7,99 % descartado y se guarda `longitud_cobertura.csv`.
- **Particiones (V5/V6):** se calculan después del filtro de longitud; `4.000/500/1.000` exactos, estratificados por categoría, sin intersección de `source_hash`; muestra de 300 con 25 por categoría; 12 fuentes subset; 3 ejemplos few-shot de train. `particiones.csv` y `resumen_particiones.json` coinciden.
- **D/E:** tres frases de control y dos casos de fidelidad ejecutados; las fórmulas y el contador de sílabas producen números reales. La equivalencia de las dos formas de Fernández-Huerta se verificó; Szigriszt y Fernández-Huerta son fórmulas publicadas distintas.
- **Precisión (V3/V7):** `resolver_precision()` devuelve `fp32` sin CUDA, `bf16` en 8 GB con capability 8.9, `fp32_amp` en 16 GB con capability 7.5 (T4), `bf16` en 16 GB con capability 8.6 y `4bit` en 4 GB. La decisión usa `torch.cuda.get_device_capability()` (`major >= 8`), no `is_bf16_supported()`, porque esa función devuelve verdadero por emulación en Turing. La celda 3 se ejecutó en CPU: `DEVICE=cpu`, `PRECISION_EFECTIVA=fp32`, `MODO=humo`, sin importar `bitsandbytes`.
- **F:** `BitsAndBytesConfig` y `prepare_model_for_kbit_training` aparecen solo dentro de `if PRECISION_EFECTIVA == "4bit"`. No hay `import bitsandbytes` a nivel de módulo; `import torch`/`peft` son necesarios para detectar el dispositivo y ejecutar LoRA en CPU.
- **V8:** el total de parámetros se mide con `n_tot = sum(p.numel() for p in m.parameters())`, se guarda en `PARAMS_MODELO` y `CFG["parametros_modelo"]`, y no hay constante `495114112` en el código.
- **G:** las tareas cerradas y pendientes están marcadas en `openspec/changes/proyecto-final-lora/tasks.md`: **34/70 cerradas**; las 36 restantes son `[COLAB]` y dependen de la corrida real.
- **Parche de guarda de lote (V1–V6):** 18/18 celdas compilan, `nbformat.validate` OK, los cinco casos de la guarda se comportan como se especifica, no queda `a != b` ni el mensaje antiguo, y la escritura de `resultados/control_batch.json` usa `RESULTADOS` definido en la celda 3.
- **Revisión T4 (V1–V7, 2026-12-10):** 18/18 celdas compilan; `nbformat.validate` sin errores; el resolvedor devuelve `fp32`/`bf16`/`fp32_amp`/`bf16`/`4bit` en los cinco casos; `is_bf16_supported()` ya no aparece; no hay literales `8192`, `8 GB` ni `317282176`; `MAX_LEN=768` conserva 18.746/20.374; la guarda de pérdida no finita y el margen de VRAM proporcional están en el bucle. La corrida real en T4 sigue pendiente.

## Hallazgos de la validación que debes conocer

1. **`accessibility_delta` máximo +36, no +34.** La descarga actual muestra `min = -14`, `max = +36`. El brief de diseño registraba +34. El notebook imprime el valor real; no se cambia a mano. El hash, las 20.387 filas, los 13 descartados y los 20.374 restantes sí coinciden con el brief.
2. **La compuerta 0,15 no separó en la validación local.** Con positivos = referencia GPT-5.4 y negativos = corrupciones, TPR=1,0 y FPR≈0,67. Por eso el notebook desactiva la compuerta dura y reporta `solape_contenido` continuo. Es un resultado de calibración, no un error del código.
3. **`source_hash` tiene 10.190 grupos** (10.167 de tamaño 2, 13 de tamaño 1 y 10 de tamaño 4). Para lograr 4.000/500/1.000 exactos sin partir grupos, el subconjunto de 5.500 usa grupos de tamaño 2 (y de tamaño 1 si un objetivo es impar); los grupos de tamaño 4 quedan fuera del subconjunto y se reportan. No hay fuga entre train/val/test.
4. **Longitud:** `MAX_LEN=768` conserva 18.746/20.374 (92,01 %), no el 95 %; el p95 real es 794 y el tope de 768 no lo cubre. El 7,99 % restante se declara en `resumen_particiones.json`; no se descarta en silencio.
5. **Precisión:** `PRECISION="auto"` elige `fp32_amp` en T4 (Turing, capability 7.5), `bf16` en RTX 4060 (Ada, capability ≥ 8.0), `4bit` solo si se fuerza o hay <5 GB, y `fp32` en CPU. En `fp32_amp`, `fp16` y `bf16` no se importa `bitsandbytes`; en `4bit`, sí.
6. **La corrida previa en T4 usó bf16 emulado.** La detección anterior llamaba a `is_bf16_supported()`, que con `including_emulation=True` devuelve verdadero en Turing; por eso la T4 guardó `precision_efectiva: bf16`. Esta versión decide por capacidad (`major >= 8`) y usa `fp32_amp`; la referencia de parámetros es **494.032.768**, pero el valor que se guarda es el medido al cargar el modelo, con aviso si difiere más de un 1 %.

## Qué falta y qué debes devolver

La fase de implementación **no ejecutó entrenamiento ni generación en esta máquina**. La corrida completa se hace en Colab T4 o en la RTX 4060. Queda pendiente:

- Pérdidas de entrenamiento y validación, mejor época, tiempo y VRAM de r8 y r16.
- Generación de las cuatro condiciones y métricas automáticas.
- Figuras y análisis de errores.
- Rúbrica humana de 60 filas diligenciada.
- Tabla de costo, recomendación y limitaciones con cifras reales.
- Informe final y PDF.

Devuelve: `resultados/` (CSV/JSON), `figuras/` (PNG), `adaptadores/` y `rubrica_puntuada.csv`. Con esas salidas se completa el informe y se cierran las tareas `[COLAB]`.

## Tiempo estimado (presupuesto de diseño, no resultado)

- Entrenamiento: 2 configuraciones × 3 épocas × 4.000 ejemplos; a lote efectivo 8, 1.500 pasos por configuración. La estimación de diseño es 10–25 min en total; se mide y se reporta.
- Generación: 300 textos × 4 condiciones; 1.200 salidas. A 1,6 s/texto sin lotes serían ~32 min; con lotes se espera menos. Se mide.
- Total objetivo: ≤ 2 h de GPU, sujeto al límite vigente de Colab. Si se agota, guarda `resultados/` y `adaptadores/` y reanuda en otra sesión; no reduzcas la muestra en silencio.

## Solución de problemas

- **OOM en entrenamiento:** el notebook calibra 8/4/2 y acumula para mantener el lote efectivo 8. Si aun así falla, baja `MAX_LEN` solo si es imprescindible y reporta el cambio; no cambies r/épocas en silencio.
- **OOM en generación:** reduce `BATCH_GEN` de 8 a 4 o 2 en la celda 3.1 y vuelve a ejecutar la condición.
- **La T4 imprime `bf16` o `precision_efectiva: bf16`:** no continúes. Esta versión debe imprimir `Capability: 7.5 | bf16 nativo: False` y `precision_efectiva: fp32_amp`. Si no lo hace, revisa que estés ejecutando este notebook y no una copia anterior; la decisión debe usar `_capability()` / `_bf16_nativo()`, nunca `is_bf16_supported()`.
- **`perdida no finita en paso ...`:** la guarda detuvo la corrida porque apareció `inf`/`nan` en la pérdida. No la desactives: revisa la precisión efectiva, vuelve a calibrar el micro-lote y reinicia desde la última condición guardada. El mensaje indica el paso y la precisión.
- **`RuntimeError: La generacion por lotes no es equivalente a la individual...` en 3.1:** era la guarda antigua, que exigía igualdad bit a bit entre lote 1 y lote 8. Con padding y cuantización 4-bit la divergencia numérica es esperada y un empate en greedy puede cambiar la continuación. La guarda nueva **no** compara bit a bit: reporta `resultados/control_batch.json` y solo bloquea si hay salidas vacías o una diferencia media de más de 25 palabras. No reduzcas el lote ni cambies `do_sample` para “hacer que coincidan”; el arreglo ya está en la celda 13.
- **Pérdida de pares por longitud:** con `MAX_LEN=768` se conserva el 92,01 % (18.746/20.374), no el 95 %; el p95 real es 794 tokens y el tope de 768 no lo cubre. El 7,99 % restante queda declarado en `resultados/resumen_particiones.json`. No cambies `MAX_LEN` a mano sin documentarlo y recalcular las particiones.
- **`particiones.csv` no coincide con lo impreso:** ejecuta de nuevo las celdas 1.3 y 1.4; la única fuente de verdad es `resumen_particiones.json` + `particiones.csv`, no una edición manual.
- **`bitsandbytes` o 4-bit en la RTX 4060:** no instales `bitsandbytes`; deja `PRECISION="auto"` para que elija bf16 en Ada. El 4-bit solo se usa si `PRECISION="4bit"` o si la GPU tiene <5 GB.
- **El total de parámetros no es 495 M:** usa el valor medido `PARAMS_MODELO` que imprime `cargar_base` y queda en `configuracion.json`. La referencia de cordura es **494.032.768**; si el valor medido difiere más de un 1 %, el notebook avisa. El número no se escribe a mano en los resultados.
- **Hash del dataset distinto:** el notebook se detiene. No mezcles versiones; registra el hash real y decide con el docente.
- **No aparece `rubrica_puntuada.csv`:** la celda 6.5 imprime `[PENDIENTE]` y continúa; el resto del notebook no se bloquea.
- **`MODO_HUMO`:** es una verificación de flujo con 32/8/12 ejemplos y 1 época; no produces resultados finales.

## Advertencia

No modifiques el material del docente: notebooks 1–10, `Parcial3B.pdf`, `Proyecto_final_2026-II.pdf` ni el notebook ATENEA original. Los hashes de la línea base están en `verificacion/linea_base_hashes.txt`.
