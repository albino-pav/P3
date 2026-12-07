# Ideas y procedimientos para mejorar el estimador

Este documento complementa las respuestas principales del [README](README.md). Contiene hipótesis y procedimientos de evaluación; las ideas siguientes no se consideran mejoras probadas hasta medirlas en `pitch_db/train` con `pitch_evaluate`.

## Prioridad sugerida según el último resumen

El último resultado compartido presenta errores tanto de sonoridad como de frecuencia: 6,60 % de tramas sordas marcadas como sonoras, 10,06 % de tramas sonoras marcadas como sordas y 1,39 % de errores groseros entre las tramas sonoras detectadas. Conviene priorizar primero las decisiones sonora/sorda y después los saltos de F0, registrando el TOTAL y las cuatro métricas en cada ejecución.

No se deben cambiar varios componentes a la vez. Para cada experimento:

1. Guardar la salida actual como referencia.
2. Cambiar una sola técnica o parámetro.
3. Ejecutar el estimador sobre todos los audios de entrenamiento.
4. Ejecutar `pitch_evaluate` con los mismos ficheros de referencia.
5. Anotar configuración, errores, MSE y TOTAL.
6. Conservar el cambio solo si la mejora se repite y no contradice el guion básico.

## Ideas de postprocesado

### Mediana temporal de sonoridad

La mediana de tres tramas puede eliminar decisiones sonora/sorda aisladas. La implementación actual de `--median` solo filtra valores de F0 cuando la trama y sus vecinas ya son sonoras; no suaviza la máscara sonora/sorda. Una variante experimental debe tratar ambos casos —una trama sonora aislada entre sordas y una sorda aislada entre sonoras—, y comprobar que no borra transiciones reales ni segmentos breves.

El enunciado advierte que el filtro de mediana puede corregir errores groseros de múltiplos/submúltiplos, pero también aumentar el error fino cuando no existen esos errores. Por ello debe evaluarse por separado.

### Seguimiento temporal de candidatos

En lugar de decidir cada trama de forma independiente, conservar varios candidatos de retardo y seleccionar la trayectoria temporal con menor coste. El coste puede penalizar saltos abruptos de F0 y cambios de octava, además de reflejar la fuerza del pico de autocorrelación. El algoritmo RAPT presenta seguimiento de pitch con candidatos y selección mediante programación dinámica ([Talkin, “A Robust Algorithm for Pitch Tracking”](https://www.ee.columbia.edu/~dpwe/papers/Talkin95-rapt.pdf)).

La implementación es más extensa que el suavizado de mediana y debe preservar explícitamente la opción de trama sorda. No se ha implementado todavía.

## Ideas de preprocesado

### Center clipping

Anular muestras de amplitud baja puede reducir la influencia de ruido y reforzar los armónicos. El documento de la práctica plantea variantes con y sin offset, aplicables a la señal completa o a cada trama. Deben compararse por separado y medir tanto los errores de sonoridad como los errores de pitch.

### Filtrado y diezmado

El guion sugiere probar un paso alto próximo a 50 Hz y un paso bajo por encima de 2 kHz. El filtrado puede reducir ruido; el paso bajo puede permitir diezmado si se evita aliasing. El beneficio depende de la señal y no debe darse por supuesto, especialmente en audio limpio.

## Métodos alternativos

### YIN

YIN utiliza una función de diferencia y normalización acumulada para estimar el periodo, en vez de elegir directamente el máximo de autocorrelación. Se puede implementar como una segunda vía de estimación y comparar su salida con la autocorrelación en el mismo conjunto de datos ([de Cheveigné y Kawahara, 2002](https://doi.org/10.1121/1.1458024)). No está implementado ni evaluado en este proyecto.

### Cepstrum

El cepstrum real se obtiene aplicando logaritmo al módulo del espectro y transformada inversa. Su primer máximo secundario puede indicar el periodo. La práctica señala la biblioteca `FFTReal` incluida en el proyecto como apoyo para esta ampliación. Falta implementarlo y evaluarlo.

### AMDF

La función de diferencia de magnitud absoluta suma `|x[n] - x[n + k]|`; sus mínimos son candidatos de periodo. Puede reducir multiplicaciones y dar mínimos definidos, aunque hay que estudiar la decisión sonora/sorda. Falta implementarla y compararla con autocorrelación.

### Combinación con VAD

Se puede estudiar el uso del detector de actividad vocal de P2 para identificar silencio. El enunciado advierte que los errores del VAD se propagan al estimador de pitch; una trama sonora descartada por VAD no puede recuperarse después. Se debe evaluar si la combinación aporta algo sobre las métricas de `pitch_evaluate`.

## Referencias

- Antonio Bonafonte, *Práctica 3: estimación de pitch*, especialmente la sección II de mejoras (`p3_pitch.pdf`): center clipping, filtrado/diezmado, mediana, cepstrum, DTW, AMDF y combinación con VAD.
- Talkin, “A Robust Algorithm for Pitch Tracking” (RAPT): [PDF](https://www.ee.columbia.edu/~dpwe/papers/Talkin95-rapt.pdf).
- de Cheveigné y Kawahara, “YIN, a fundamental frequency estimator for speech and music”, JASA, 2002: [DOI](https://doi.org/10.1121/1.1458024).
