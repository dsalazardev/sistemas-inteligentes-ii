# Tasks

## 1. Preparación y línea base

- [x] 1.1 Registrar SHA-256 y fecha de modificación de los cinco archivos intocables (`Parcial_3/7 - Selección_características.ipynb`, `Parcial_3/8 - Decision_Trees.ipynb`, `Parcial_3/10 - Clustering.ipynb`, `Parcial_3/Parcial3B.pdf`, `Parcial_3/data/ionosphere/ionosphere.data`) en `Parcial_3/Solucion/verificacion/linea_base_hashes.txt`; verificar que el archivo tiene cinco entradas y que cada hash coincide con `sha256sum`
- [x] 1.2 Importar Car Evaluation (UCI id 19) a `Parcial_3/data/` con el mismo esquema que Ionosphere (archivo de datos, metadatos y zip); verificar que el cargador lee 1728 filas y 7 columnas y que las cuatro clases esperadas aparecen con sus conteos 1210/384/69/65
- [x] 1.3 Importar Glass Identification (UCI id 42) a `Parcial_3/data/` con el mismo esquema; verificar que el cargador lee 214 filas y 11 columnas y que las etiquetas leídas son exactamente {1, 2, 3, 5, 6, 7}
- [x] 1.4 Implementar la carga local de los tres conjuntos sin acceso a red; verificar que cada uno devuelve la forma esperada y que, si el archivo falta, el error nombra la ruta y el origen del dato
- [x] 1.5 Reemplazar la celda única del notebook por encabezado, marco teórico mínimo y declaración de semilla; verificar por búsqueda de texto que el notebook ya no contiene `!pip`, `ucimlrepo` ni rutas `/usr/local/`
- [x] 1.6 Escribir `Parcial_3/Solucion/README.md` con entorno, comandos exactos y advertencia de no modificar el material original; verificar ejecutando el comando documentado tal como está escrito

## 2. Módulo 1 — Selección de características (Ionosphere)

- [x] 2.1 Cargar y describir el conjunto: 351 muestras, 34 características, clases g=225 y b=126, 0 nulos; verificar que la salida imprime las dos cuentas y declara que `Attribute2` tiene desviación estándar cero
- [x] 2.2 Codificar las etiquetas a índices y excluir `Attribute2` antes de cualquier criterio; verificar que el clasificador de 1 vecino rinde 0.8575 y el de 5 vecinos 0.8404, y que ningún criterio produce valores no numéricos después de la exclusión
- [x] 2.3 Implementar la partición barajada y estratificada con semilla fija; verificar el escenario de invariancia permutando el archivo y comprobando que la métrica agregada difiere en menos de 0.02
- [x] 2.4 Reportar la línea base con las 33 características, con su dispersión entre pliegues; verificar que la salida incluye accuracy, desviación y número de características
- [x] 2.5 Ejecutar la selección hacia adelante con el criterio de separabilidad J₄ conservando el orden completo de incorporación; verificar que el orden tiene 33 elementos y que ningún valor del criterio es `NaN` ni infinito
- [x] 2.6 Ejecutar la selección hacia adelante con el criterio de desempeño del clasificador, con la misma partición y la misma semilla; verificar que el orden tiene 33 elementos y registrar el tiempo total medido
- [x] 2.7 Construir la curva de desempeño contra número de características para ambas estrategias; verificar que la figura existe, tiene ejes rotulados y muestra un máximo interior con decrecimiento posterior
- [x] 2.8 Apartar el conjunto de prueba antes de cualquier decisión, elegir el tamaño con validación cruzada sobre el entrenamiento y evaluar el tamaño elegido una sola vez; verificar en el orden de ejecución que el conjunto de prueba se consulta una única vez y al final
- [x] 2.9 Redactar la tabla comparativa con subconjunto retenido, número de características, accuracy con dispersión, tiempo de cómputo e intersección entre ambos subconjuntos; verificar que las cinco columnas están presentes para las dos estrategias
- [x] 2.10 Redactar la conclusión sobre relevancia y redundancia; verificar que cada afirmación cita una característica concreta y un valor medido del propio módulo
- [x] 2.11 Documentar la discrepancia entre el 92.1 % del archivo de metadatos y el desempeño con partición estratificada, reproduciendo el corte del artículo original; verificar que ambas cifras aparecen medidas y que el texto explica el desbalance del conjunto de prueba de ese corte

## 3. Módulo 2 — CART y Random Forest (Car Evaluation)

- [x] 3.1 Cargar y describir el conjunto: 1728 muestras, 6 variables categóricas, 0 nulos, y declarar que la clase mayoritaria es el 70.02 %; verificar que la salida imprime el conteo de las cuatro clases y la proporción de la mayoritaria
- [x] 3.2 Codificar las variables preservando su jerarquía; verificar que los valores codificados son crecientes en el mismo orden que la jerarquía declarada y que el texto justifica no usar one-hot
- [x] 3.3 Reportar la estructura del árbol CART: profundidad efectiva, número de nodos y hojas y criterio de impureza; verificar que la salida incluye los tres valores y una representación legible de los dos primeros niveles
- [x] 3.4 Extraer las reglas más relevantes con clase predicha, pureza y cobertura; verificar que cada regla presentada trae las tres métricas y una valoración de interpretabilidad
- [x] 3.5 Barrer al menos cinco valores de profundidad máxima y graficar desempeño estimado y desempeño en entrenamiento; verificar que la curva muestra el régimen de sobreajuste con entrenamiento por encima del estimado en los valores altos
- [x] 3.6 Barrer la poda por complejidad y reportar hojas resultantes contra desempeño estimado; verificar que la tabla incluye el número de hojas para cada valor de poda
- [x] 3.7 Comparar CART y bosque aleatorio con las mismas particiones y la misma semilla; verificar que ambos reportan accuracy y F1 macro con dispersión y que las particiones coinciden
- [x] 3.8 Reportar accuracy, F1 macro, matriz de confusión y línea base trivial del módulo; verificar que el accuracy de la línea base trivial coincide con la proporción de la clase mayoritaria declarada en 3.1
- [x] 3.9 Reportar la importancia de variables del bosque y contrastarla con las variables usadas por las reglas; verificar que el contraste identifica explícitamente al menos una variable relevante para el bosque que no aparece en las reglas, o la situación inversa
- [x] 3.10 Redactar la conclusión sobre generalización, complejidad e interpretabilidad con al menos una limitación concreta; verificar que cada afirmación remite a un valor medido en el módulo

## 4. Módulo 3 — Cuatro métodos de agrupamiento (Glass)

- [x] 4.1 Cargar y describir el conjunto: 214 muestras, 9 características, seis clases con conteos 76/70/29/17/13/9; verificar que la salida imprime los seis conteos y que la columna de identificación se excluye antes de calcular distancias
- [x] 4.2 Recodificar las etiquetas a índices contiguos; verificar que las seis clases pasan a 0..5 y que el cálculo de J₄ no falla al indexar por clase
- [x] 4.3 Declarar y aplicar un único escalamiento a los cuatro métodos; verificar que los cuatro reciben la misma matriz comprobando la forma y la media por columna antes de cada llamada
- [x] 4.4 Construir los dendrogramas con enlazamiento simple, completo y promedio sobre la misma matriz de distancias; verificar que existen tres figuras y que cada una declara su criterio
- [x] 4.5 Analizar al menos dos puntos de corte por dendrograma; verificar que cada corte reporta el número de grupos que produce
- [x] 4.6 Barrer el hiperparámetro principal de cada método (número de grupos del jerárquico, de K-medias y del espectral; radio y mínimo de muestras de DBSCAN) y justificar el valor adoptado; verificar que existe un barrido por método y que la elección cita una medida del módulo
- [x] 4.7 Calcular J₄ y una métrica interna adicional para cada agrupamiento, excluyendo los puntos no asignados; verificar que ningún valor de calidad es `NaN` y que el porcentaje de ruido se reporta por separado
- [x] 4.8 Presentar la tabla de calidad con J₄, su número de grupos y la métrica adicional, advirtiendo que J₄ crece con la cardinalidad; verificar que cada valor de J₄ aparece junto a su número de grupos y que las celdas no aplicables están declaradas
- [x] 4.9 Comparar compactación, separación, geometría y presencia de ruido con apoyo en las métricas y en una figura; verificar que los cuatro aspectos se tratan de forma explícita
- [x] 4.10 Redactar la conclusión con el método recomendado, al menos dos medidas que lo respalden y las condiciones en que dejaría de valer; verificar que la recomendación cita dos valores del módulo

## 5. Módulo 4 — Sustentación

- [x] 5.1 Dejar el módulo 4 reducido a una sola celda de encuadre que declare que el ítem se resuelve en clase y que no hay respuestas escritas; verificar por inspección del notebook que no existen secciones 4.1 a 4.4 ni predicciones de preguntas
- [x] 5.2 Verificar que lo que se sustenta queda accesible en los módulos 1 a 3 —resultados, métricas y justificación por celda—; comprobar que las tablas de las secciones 1.10, 2.4 y 3.8 siguen presentes con sus cifras tras retirar el módulo

## 6. Ejecución y verificación de integración

- [x] 6.1 Ejecutar el notebook completo con `jupyter nbconvert --to notebook --execute --inplace` usando el intérprete del `.venv`; verificar que la ejecución termina sin errores y que los contadores de ejecución forman la secuencia 1..N sin huecos
- [x] 6.2 Verificar que todas las celdas de código tienen salida y que las figuras están embebidas; verificar que el archivo contiene al menos una imagen por módulo de los ítems 1, 2 y 3
- [x] 6.3 Ejecutar una segunda vez desde cero y comparar las métricas clave de los tres módulos; verificar que los valores numéricos coinciden entre ambas corridas
- [x] 6.4 Comparar los hashes de los cinco archivos intocables contra la línea base registrada en 1.1; verificar que los cinco coinciden y que ninguna fecha de modificación cambió
- [x] 6.5 Cerrar con `openspec validate solucion-parcial-3 --type change --strict`; verificar que reporta el cambio como válido sin errores ni advertencias

## Workflow follow-up

- Confirmar con el docente si se admiten tres bases de datos distintas o si exige una sola para los tres ítems; la respuesta solo cambia los conjuntos del diseño, no las capacidades.
- Archivar el cambio cuando la entrega esté presentada y la sustentación realizada.
