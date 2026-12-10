# Inventario de las celdas del notebook ATENEA

Fuente: `ATENEA_LoRA_M04_V2_ejecutado.ipynb` (38 celdas: 18 markdown + 20 código).
Hash de la fuente: `D05649580496AF32DDF5556C58756C6C21ACEC289F2721E5F67A4861CD4AC4F5`.

La regla de esta fase es mutar, no reescribir desde cero. Cada celda de código del original tiene una disposición explícita:

| Celda | Tipo | Disposición | Razón |
|---:|---|---|---|
| 3 | código | adaptar | La instalación se hace con `subprocess` para que la celda sea Python válido y para fijar versiones; se conserva la idea de instalar dependencias al inicio. |
| 4 | código | adaptar | Se conservan imports, semilla, `liberar` y banner de entorno; se añade detección CPU/GPU y la configuración del experimento. |
| 6 | código | reemplazar | `EJEMPLOS` era un corpus ficticio de 32 filas; se reemplaza por la carga y auditoría del dataset real. |
| 8 | código | adaptar | Se conservan el contador de sílabas, las funciones de frases/palabras y Szigriszt; se añade Fernández-Huerta y la fidelidad propia. |
| 10 | código | reemplazar | La auditoría de contaminación se rehace sobre el split real con `source_hash` y n-gramas, no sobre el corpus ficticio. |
| 12 | código | adaptar | Se conserva la estructura sistema/mensajes; el prompt se hace genérico y sin la institución ficticia. |
| 13 | código | adaptar | Se conserva la generación con `apply_chat_template`; se reemplaza el bucle texto por texto por generación por lotes con padding izquierdo. |
| 15 | código | adaptar | Se conserva la configuración LoRA; se convierte en la configuración r=8/alpha=16 del experimento. |
| 17 | código | conservar | El tokenizador con máscara de pérdida solo en la respuesta se conserva; solo cambian los nombres de columna (`text`/`simplified`). |
| 19 | código | conservar | El bucle manual de entrenamiento se conserva; se añade mejor checkpoint, tiempo y VRAM. |
| 21 | código | conservar | Las curvas de pérdida y el diagnóstico se conservan y se generalizan para dos configuraciones. |
| 23 | código | reemplazar | Las tres condiciones del corpus ficticio se reemplazan por las cuatro condiciones del experimento real. |
| 24 | código | reemplazar | La tabla comparativa se rehace con las métricas de las tres familias y la referencia GPT-5.4. |
| 26 | código | adaptar | El puntaje heurístico se conserva como base de `cumple`; se amplía con la compuerta 0,15 y la fidelidad propia. |
| 28 | código | adaptar | La rúbrica de una sola condición se convierte en la hoja ciega de 60 filas (4 condiciones + referencia GPT-5.4). |
| 30 | código | reemplazar | La variante r=4 se reemplaza por la comparación controlada r=8 vs r=16. |
| 32 | código | conservar | La medición de VRAM/QLoRA se conserva y se integra en la sección de costo. |
| 34 | código | adaptar | La ficha del adaptador se rehace con la configuración, el dataset y los artefactos del proyecto. |
| 36 | código | adaptar | La exportación de CSV se conserva; se amplía a los artefactos del proyecto y se elimina la dependencia de nombres ATENEA. |
| 37 | código | reemplazar | La subida a `tmpfiles.org` se elimina; los artefactos se guardan en Colab/Drive y se descargan desde ahí. |

Resumen: **4 conservadas, 10 adaptadas, 6 reemplazadas**. Las celdas 1, 2, 5, 7, 9, 11, 14, 16, 18, 20, 22, 25, 27, 29, 31, 33, 35 y 38 son markdown y se reemplazan por la narrativa del nuevo experimento; no contienen código ejecutable.

Esta tabla se cita en la sección 0 del notebook de entrega.
