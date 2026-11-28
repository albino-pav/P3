PAV - P3: estimación de pitch
=============================

Esta práctica se distribuye a través del repositorio GitHub [Práctica 3](https://github.com/albino-pav/P3).
Siga las instrucciones de la [Práctica 2](https://github.com/albino-pav/P2) para realizar un `fork` de la
misma y distribuir copias locales (*clones*) del mismo a los distintos integrantes del grupo de prácticas.

Recuerde realizar el *pull request* al repositorio original una vez completada la práctica.

Ejercicios básicos
------------------

- Complete el código de los ficheros necesarios para realizar la estimación de pitch usando el programa
  `get_pitch`.

   * Complete el cálculo de la autocorrelación e inserte a continuación el código correspondiente.

   * Inserte una gŕafica donde, en un *subplot*, se vea con claridad la señal temporal de un segmento de
     unos 30 ms de un fonema sonoro y su periodo de pitch; y, en otro *subplot*, se vea con claridad la
	 autocorrelación de la señal y la posición del primer máximo secundario.

	 NOTA: es más que probable que tenga que usar Python, Octave/MATLAB u otro programa semejante para
	 hacerlo. Se valorará la utilización de la biblioteca matplotlib de Python.

   * Determine el mejor candidato para el periodo de pitch localizando el primer máximo secundario de la
     autocorrelación. Inserte a continuación el código correspondiente.

   * Implemente la regla de decisión sonoro o sordo e inserte el código correspondiente.

   * Puede serle útil seguir las instrucciones contenidas en el documento adjunto `código.pdf`.

- Una vez completados los puntos anteriores, dispondrá de una primera versión del estimador de pitch. El 
  resto del trabajo consiste, básicamente, en obtener las mejores prestaciones posibles con él.

  * Utilice el programa `wavesurfer` para analizar las condiciones apropiadas para determinar si un
    segmento es sonoro o sordo. 
	
	  - Inserte una gráfica con la estimación de pitch incorporada a `wavesurfer` y, junto a ella, los 
	    principales candidatos para determinar la sonoridad de la voz: el nivel de potencia de la señal
		(r[0]), la autocorrelación normalizada de uno (r1norm = r[1] / r[0]) y el valor de la
		autocorrelación en su máximo secundario (rmaxnorm = r[lag] / r[0]).

		Puede considerar, también, la conveniencia de usar la tasa de cruces por cero.

	    Recuerde configurar los paneles de datos para que el desplazamiento de ventana sea el adecuado, que
		en esta práctica es de 15 ms.

      - Use el estimador de pitch implementado en el programa `wavesurfer` en una señal de prueba y compare
	    su resultado con el obtenido por la mejor versión de su propio sistema. Inserte una gráfica
		ilustrativa del resultado de ambos estimadores.

        Tenga en cuenta que `wavesurfer` usa un desplazamiento de ventana que no tiene por qué coincidir
        con el de su programa. Ajústelo convenientemente para realizar la comparación.
     
		Aunque puede usar el propio Wavesurfer para obtener la representación, se valorará
	 	el uso de alternativas de mayor calidad (particularmente Python).
  
  * Optimice los parámetros de su sistema de estimación de pitch e inserte una tabla con las tasas de error
    y el *score* TOTAL proporcionados por `pitch_evaluate` en la evaluación de la base de datos 
	`pitch_db/train`..

Ejercicios de ampliación
------------------------

- Usando la librería `docopt_cpp`, modifique el fichero `get_pitch.cpp` para incorporar los parámetros del
  estimador a los argumentos de la línea de comandos.
  
  Esta técnica le resultará especialmente útil para optimizar los parámetros del estimador. Recuerde que
  una parte importante de la evaluación recaerá en el resultado obtenido en la estimación de pitch en la
  base de datos.

  * Inserte un *pantallazo* en el que se vea el mensaje de ayuda del programa y un ejemplo de utilización
    con los argumentos añadidos.

- Implemente las técnicas que considere oportunas para optimizar las prestaciones del sistema de estimación
  de pitch.

  Entre las posibles mejoras, puede escoger una o más de las siguientes:

  * Técnicas de preprocesado: filtrado paso bajo, diezmado, *center clipping*, etc.
  * Técnicas de postprocesado: filtro de mediana, *dynamic time warping*, etc.
  * Métodos alternativos a la autocorrelación: procesado cepstral, *average magnitude difference function*
    (AMDF), etc.
  * Optimización **demostrable** de los parámetros que gobiernan el estimador, en concreto, de los que
    gobiernan la decisión sonoro/sordo.
  * Cualquier otra técnica que se le pueda ocurrir o encuentre en la literatura.

  Encontrará más información acerca de estas técnicas en las [Transparencias del Curso](https://atenea.upc.edu/pluginfile.php/2908770/mod_resource/content/3/2b_PS%20Techniques.pdf)
  y en [Spoken Language Processing](https://discovery.upc.edu/iii/encore/record/C__Rb1233593?lang=cat).
  También encontrará más información en los anexos del enunciado de esta práctica.

  Incluya, a continuación, una explicación de las técnicas incorporadas al estimador. Se valorará la
  inclusión de gráficas, tablas, código o cualquier otra cosa que ayude a comprender el trabajo realizado.

  También se valorará la realización de un estudio de los parámetros involucrados. Por ejemplo, si se opta
  por implementar el filtro de mediana, se valorará el análisis de los resultados obtenidos en función de
  la longitud del filtro.
   

Respuestas y memoria de la práctica
-----------------------------------

### Ejercicios básicos

#### Autocorrelación y estimación del periodo

El estimador procesa tramas de 30 ms con un desplazamiento de 15 ms. Para cada trama calcula la autocorrelación y busca el máximo secundario dentro del intervalo de retardos correspondiente a 50–500 Hz. Convierte el retardo a frecuencia mediante `F0 = frecuencia_de_muestreo / retardo`.

Se incorporó una interpolación parabólica alrededor del máximo para obtener un retardo fraccionario y reducir la cuantización por retardos enteros. El resultado debe valorarse con `pitch_evaluate`; no se atribuye a esta técnica una mejora aislada porque las últimas ejecuciones no se hicieron como una comparación controlada de un solo cambio.

**Pendiente de ajustar al guion:** el código busca el mayor valor del intervalo de retardos, mientras que el enunciado pide localizar el primer máximo secundario. Hay que resolver esta diferencia y medirla de forma aislada.

La figura muestra una trama sonora de `prueba.wav` de 30 ms y su autocorrelación. En esta trama, el primer máximo secundario está en el retardo 78, equivalente a 256,41 Hz, que coincide con la referencia FDA de la trama. En este ejemplo coinciden el primer máximo y el máximo global del intervalo; no se presupone que ocurra en todas las tramas.

![Señal de 30 ms, periodo y autocorrelación normalizada con el primer máximo secundario marcado](figuras/autocorrelacion_prueba.svg)

#### Decisión sonora/sorda

Una trama se clasifica como sorda si falla cualquiera de los criterios actuales:

| Medida | Umbral actual |
|---|---:|
| Potencia `10 log10(r[0])` | -40 dB |
| Autocorrelación normalizada en lag 1 (`r1norm`) | 0,30 |
| Máximo secundario normalizado (`rmaxnorm`) | 0,42 |

#### Análisis con WaveSurfer

**Pendiente de evidencia.** Se debe incluir una captura de WaveSurfer con el pitch y, si están disponibles, la señal, potencia `r[0]`, `r1norm` y `rmaxnorm`, usando un desplazamiento de 15 ms. También debe identificarse un segmento sonoro para analizar la decisión de sonoridad.

#### Comparación con WaveSurfer

**Pendiente de evidencia.** Se compararán los contornos de WaveSurfer y `get_pitch` sobre la misma señal y con desplazamiento de 15 ms. El audio de prueba incluido es `prueba.wav`.

#### Optimización y evaluación

El último resumen de `pitch_evaluate` compartido para `pitch_db/train` es:

| Métrica | Resultado |
|---|---:|
| Tramas | 11 200: 7 045 sordas y 4 155 sonoras |
| Sordas clasificadas como sonoras | 465/7 045 (6,60 %) |
| Sonoras clasificadas como sordas | 418/4 155 (10,06 %) |
| Errores groseros de F0 (>20 %) | 52/3 737 (1,39 %) |
| MSE de errores finos | 2,29 % |
| **TOTAL** | **89,19 %** |

La captura anterior mostraba un TOTAL de 89,01 %. La diferencia observada es de 0,18 puntos porcentuales; no se atribuye a un cambio concreto porque las condiciones entre ejecuciones no están registradas como una comparación controlada. En el último resumen, las sonoras clasificadas como sordas son más frecuentes que las sordas clasificadas como sonoras. Esto orienta el siguiente análisis, pero no demuestra por sí solo qué ajuste será mejor.

El código usa actualmente los umbrales fijos indicados arriba. Aunque `--rmaxnorm` aparece en la ayuda y en el script de ejecución, la versión actual de `get_pitch.cpp` no lee ese argumento. Por tanto, el valor indicado en el comando no cambia el umbral activo de 0,42. Esta discrepancia debe resolverse antes de presentar una optimización de ese parámetro.

### Ejercicios de ampliación

#### Opciones de línea de comandos

El programa muestra opciones mediante `docopt_cpp`. **Pendiente de evidencia y revisión:** incluir una captura del mensaje de ayuda y un ejemplo que termine correctamente; comprobar también que cada parámetro anunciado afecta al cálculo correspondiente.

#### Técnicas adicionales

La interpolación parabólica del máximo de autocorrelación está incorporada. Otras posibilidades para evaluar —sin considerarlas implementadas ni como resultados medidos— se desarrollan en [IDEAS_MEJORA.md](IDEAS_MEJORA.md). Cualquier resultado nuevo se añadirá aquí únicamente después de ejecutar `pitch_evaluate` sobre la misma base de entrenamiento.

### Evidencias pendientes para completar la entrega

1. Captura de WaveSurfer con `prueba.wav`, el pitch, los paneles de potencia/autocorrelación que estén disponibles, eje temporal visible y desplazamiento de 15 ms. Si no caben todos los paneles, sirven varias capturas.
2. Exportación del contorno F0 de WaveSurfer —o captura legible— para `prueba.wav`, junto con el `prueba.f0` generado por la compilación actual, para preparar la comparación.
3. Captura de terminal donde se vea `get_pitch --help` y un ejemplo de utilización válido.
4. Estudio controlado de parámetros con tabla de errores y TOTAL, verificando que los argumentos probados sí afectan al estimador.
5. `make release` sin errores antes de entregar y comprobar que los ejecutables y scripts instalados corresponden al código final.

Evaluación *ciega* del estimador
-------------------------------

Antes de realizar el *pull request* debe asegurarse de que su repositorio contiene los ficheros necesarios
para compilar los programas correctamente ejecutando `make release`.

Con los ejecutables construidos de esta manera, los profesores de la asignatura procederán a evaluar el
estimador con la parte de test de la base de datos (desconocida para los alumnos). Una parte importante de
la nota de la práctica recaerá en el resultado de esta evaluación.
