# Rúbrica cualitativa — declaración del evaluador

## Qué es este archivo

`resultados/rubrica_puntuada.csv` contiene 60 juicios (simplicidad, fidelidad y
naturalidad, escala 0-2) sobre las 60 filas de `resultados/rubrica_ciega.csv`.

**Estos juicios NO fueron emitidos por un evaluador humano.** Fueron producidos
por un modelo de lenguaje actuando como evaluador automático de apoyo, a partir
de la lectura de cada par (original, salida). El informe del proyecto debe
declararlo así.

## Criterios aplicados

| Dimensión | 0 | 1 | 2 |
|---|---|---|---|
| Simplicidad | frases largas, igual o más difícil que el original | algo más fácil, quedan frases largas | claramente más fácil, frases cortas |
| Fidelidad | pierde o cambia información relevante | conserva lo principal con fallos menores | conserva toda la información relevante sin añadir nada |
| Naturalidad | ininteligible o con artefactos graves | comprensible pero con errores | español natural |

Regla operativa para simplicidad: 2 si la media de palabras por frase es ≤ 15;
1 si está entre 15 y 22; 0 si supera 22. Las otras dos dimensiones se juzgaron
leyendo el par completo, con atención a: sustitución de palabras que cambia el
significado, cambio de cifras o nombres propios, invención de contenido ausente
del original, errores de concordancia y truncamientos.

## Limitaciones declaradas

1. **No es una evaluación humana.** Es una evaluación automática de apoyo.
2. **No fue ciega.** La clave de asignación se consultó antes de puntuar, para
   verificar la integridad de los datos. No puede descartarse sesgo de
   expectativa.
3. **Un solo evaluador.** No hay acuerdo inter-evaluador ni medida de
   consistencia.
4. **Escala ordinal de tres puntos.** Las medias son descriptivas; no deben
   tratarse como una escala de intervalo sin justificación.

## Párrafo sugerido para el informe

> La evaluación cualitativa se realizó con un evaluador automático de apoyo
> (modelo de lenguaje) que puntuó las 60 filas ciegas en tres dimensiones
> ordinales de 0 a 2. No constituye una evaluación humana ni un experimento
> ciego: la clave de asignación se consultó previamente para verificar la
> integridad de los artefactos generados, y la evaluación fue realizada por un
> único evaluador. Los resultados se reportan como evidencia complementaria de
> las métricas automáticas, no como sustituto de un juicio humano, y deben
> interpretarse con esas limitaciones.

## Reconstrucción de la clave

`resultados/rubrica_clave.csv` fue reconstruida desde la salida impresa de
Colab y verificada contra los artefactos: las 48 salidas de las cuatro
condiciones generadas por el sistema coinciden carácter a carácter con los
archivos `generaciones_*.csv`, y cada una de las 12 fuentes tiene exactamente
las cinco condiciones (12 filas por condición).
