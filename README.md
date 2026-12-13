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

   ![Señal temporal de 30 ms y autocorrelación normalizada](grafica_autocorrelacion.png)

    **Análisis de los resultados:**

    Se ha seleccionado la trama sonora 55 del archivo `prueba.wav`, de 30 ms de duración.

    En la gráfica superior se observa la periodicidad de la señal, con un período estimado de aproximadamente 3,40 ms.

    En la gráfica inferior se representa la autocorrelación normalizada, identificando el máximo secundario utilizado para estimar la frecuencia fundamental.

    A partir del retardo detectado:

    $$
    F_0 = \frac{1}{T_0} = \frac{1}{0.00340}
    \approx 294.1\ \text{Hz}
    $$

    El período de referencia es de aproximadamente 3,36 ms, por lo que la estimación obtenida es muy próxima al valor de referencia.

   * Determine el mejor candidato para el periodo de pitch localizando el primer máximo secundario de la
     autocorrelación. Inserte a continuación el código correspondiente.

    **Determinación del período de pitch**

    Se utiliza la función `std::max_element()` de C++ para localizar el máximo de autocorrelación dentro del intervalo de retardos permitido.

    ```cpp
    iRMax = max_element(iR + npitch_min, iR + npitch_max);
    unsigned int lag = iRMax - r.begin();
    ```
   * Implemente la regla de decisión sonoro o sordo e inserte el código correspondiente.


    **Regla de decisión sonoro/sordo**

    Para clasificar cada trama como sonora o sorda se utiliza el valor de la autocorrelación normalizada en el máximo secundario, `rmaxnorm`.

    El algoritmo compara este valor con un umbral configurable. Si supera el umbral, la trama se considera sonora; en caso contrario, se considera sorda.

    ```cpp
    bool PitchAnalyzer::unvoiced(float pot, float r1norm, float rmaxnorm) const {
        if (rmaxnorm > this->rmaxnorm_threshold) {
           return false;
       }
        return true;
    }
    ```

    La función devuelve `false` para tramas sonoras y `true` para tramas sordas.

    En las pruebas realizadas con `prueba.wav`, utilizando ventana rectangular y un umbral de 0.6, se obtuvo una puntuación del 91,80 %.


   * Puede serle útil seguir las instrucciones contenidas en el documento adjunto `código.pdf`.

- Una vez completados los puntos anteriores, dispondrá de una primera versión del estimador de pitch. El 
  resto del trabajo consiste, básicamente, en obtener las mejores prestaciones posibles con él.

  * Utilice el programa `wavesurfer` para analizar las condiciones apropiadas para determinar si un
    segmento es sonoro o sordo. 
	
	  - Inserte una gráfica con la estimación de pitch incorporada a `wavesurfer` y, junto a ella, los 
	    principales candidatos para determinar la sonoridad de la voz: el nivel de potencia de la señal
		(r[0]), la autocorrelación normalizada de uno (r1norm = r[1] / r[0]) y el valor de la
		autocorrelación en su máximo secundario (rmaxnorm = r[lag] / r[0]).


    **Análisis de las características de sonoridad**

    Se ha analizado la señal `prueba.wav` utilizando tramas de 30 ms y un desplazamiento de 15 ms.

    ![Comparación del pitch de WaveSurfer con las características de sonoridad](grafica_sonoridad.png)

    Se han representado la estimación de pitch de WaveSurfer y las siguientes características:

    - **r[0]:** energía de la señal, que aumenta en regiones de mayor amplitud.
    - **r1norm:** autocorrelación normalizada en el retardo 1, que presenta variaciones entre los distintos segmentos.
    - **rmaxnorm:** autocorrelación normalizada en el máximo secundario, que muestra una correspondencia visual clara con las regiones sonoras.

    Se observa que los valores elevados de `rmaxnorm` coinciden generalmente con las zonas donde WaveSurfer detecta una frecuencia fundamental. Por este motivo, se utiliza un umbral de 0.6 para la decisión sonoro/sordo.

    El intervalo entre estimaciones de WaveSurfer se ha configurado a 15 ms. La representación utiliza un origen temporal nominal de 0 s, por lo que la alineación temporal exacta entre ambos análisis no está verificada.


		Puede considerar, también, la conveniencia de usar la tasa de cruces por cero.

	    Recuerde configurar los paneles de datos para que el desplazamiento de ventana sea el adecuado, que
		en esta práctica es de 15 ms.

      - Use el estimador de pitch implementado en el programa `wavesurfer` en una señal de prueba y compare
	    su resultado con el obtenido por la mejor versión de su propio sistema. Inserte una gráfica ilustrativa del resultado de ambos estimadores.

        Tenga en cuenta que `wavesurfer` usa un desplazamiento de ventana que no tiene por qué coincidir
        con el de su programa. Ajústelo convenientemente para realizar la comparación.
     
		Aunque puede usar el propio Wavesurfer para obtener la representación, se valorará
	 	el uso de alternativas de mayor calidad (particularmente Python).


    **Comparación entre nuestro estimador y WaveSurfer**

    Se ha comparado la estimación de frecuencia fundamental obtenida mediante nuestro programa `get_pitch` con la proporcionada por WaveSurfer, utilizando la misma señal `prueba.wav`.

    ![Comparación de los estimadores de pitch](comparacion_pitch.png)

    Se observa que ambos estimadores presentan resultados muy similares en gran parte de las regiones sonoras, con frecuencias fundamentales que prácticamente coinciden.

    Las principales diferencias aparecen en los límites de los segmentos sonoros, donde los dos algoritmos pueden tomar decisiones diferentes sobre la presencia de periodicidad.

    También se observa una detección aislada de 500 Hz al comienzo del audio en nuestro estimador.

    En general, los resultados muestran que nuestro sistema proporciona estimaciones de frecuencia fundamental próximas a las de WaveSurfer cuando ambos consideran que la trama es sonora.

    Ambos métodos se han representado con un intervalo nominal de 15 ms entre estimaciones. La alineación temporal exacta no se ha verificado, por lo que la comparación es visual y no constituye una medida cuantitativa del error entre ambos sistemas.

  
  * Optimice los parámetros de su sistema de estimación de pitch e inserte una tabla con las tasas de error
    y el *score* TOTAL proporcionados por `pitch_evaluate` en la evaluación de la base de datos 
	`pitch_db/train`..


    **Optimización del umbral de sonoridad**

    Se ha evaluado el estimador sobre la base de datos `pitch_db/train`, formada por 11.200 tramas (7.045 sordas y 4.155 sonoras).

    Se han probado diferentes valores del umbral `rmaxnorm`, manteniendo una ventana rectangular (`RECT`) y un intervalo de búsqueda de frecuencia fundamental de 50 a 500 Hz.

    | Umbral | TOTAL |
    |---|---:|
    | 0.40 | 86.65 % |
    | 0.45 | 87.56 % |
    | 0.46 | 87.62 % |
    | **0.47** | **87.65 %** |
    | 0.48 | 87.61 % |
    | 0.50 | 87.21 % |
    | 0.55 | 86.41 % |
    | 0.60 | 84.09 % |

    **Resultados de la mejor configuración (umbral 0.47)**

    | Métrica | Resultado |
    |---|---:|
    | Tramas sordas detectadas como sonoras | 6.78 % |
    | Tramas sonoras detectadas como sordas | 14.06 % |
    | Errores gruesos de pitch | 0.95 % |
    | MSE de errores finos | 2.14 % |
    | **TOTAL** | **87.65 %** |

    El mejor resultado de los valores evaluados se obtiene con un umbral de 0.47. Al disminuir el umbral se detectan más tramas sonoras, pero también aumentan las falsas detecciones de sonoridad.

    Por tanto, se selecciona 0.47 como umbral final, al ofrecer el mejor equilibrio según la puntuación TOTAL obtenida en la base de entrenamiento.


Ejercicios de ampliación
------------------------

- Usando la librería `docopt_cpp`, modifique el fichero `get_pitch.cpp` para incorporar los parámetros del
  estimador a los argumentos de la línea de comandos.
  
  Esta técnica le resultará especialmente útil para optimizar los parámetros del estimador. Recuerde que
  una parte importante de la evaluación recaerá en el resultado obtenido en la estimación de pitch en la
  base de datos.


  **Incorporación de parámetros mediante docopt_cpp**

  Se ha añadido el argumento `-m, --rmaxnorm FLOAT` al programa `get_pitch`, que permite modificar desde la línea de comandos el umbral utilizado para la decisión sonoro/sordo.

  El valor predeterminado es 0.47. Tras evaluar diferentes umbrales sobre `pitch_db/train`, se ha seleccionado 0.47 como mejor valor de los probados.

  Ejemplo de ejecución:

  ```bash
  ../bin/get_pitch --rmaxnorm=0.47 prueba.wav prueba.f0
    ../bin/pitch_evaluate prueba.f0ref
  ```

  Con esta configuración se obtiene una puntuación del 90.89 % sobre `prueba.wav` y del 87.65 % sobre `pitch_db/train`.


  * Inserte un *pantallazo* en el que se vea el mensaje de ayuda del programa y un ejemplo de utilización
    con los argumentos añadidos.

    ![Mensaje de ayuda y ejemplo de ejecución de get_pitch](ampliacion_docopt.png)



  **Parámetros adicionales del estimador**

  Se han incorporado dos opciones adicionales mediante `docopt_cpp`:

  - `--window`: permite seleccionar la ventana rectangular (`rect`) o la ventana de Hamming (`hamming`). Por defecto se utiliza `rect`.
  - `--median`: permite activar o desactivar el filtro de mediana. Se admite `0` (desactivado) y `3` (filtro de tres tramas). Por defecto se utiliza `0`.

  Estos parámetros permiten comparar diferentes configuraciones del estimador sin modificar ni recompilar el código fuente.

  La mejor configuración obtenida en `pitch_db/train` ha sido:

  ```bash
  ../bin/get_pitch --window=rect --rmaxnorm=0.47 --median=0 prueba.wav prueba.f0
  ```

  Esta configuración obtuvo una puntuación TOTAL del 87.65 % sobre las 11.200 tramas de entrenamiento.


- Implemente las técnicas que considere oportunas para optimizar las prestaciones del sistema de estimación
  de pitch.

  **Comparación entre ventanas rectangular y Hamming**

  Se ha implementado la ventana de Hamming mediante la expresión:

  w[n] = 0.54 - 0.46 cos(2πn/(N-1))

  Se ha comparado su rendimiento con el de la ventana rectangular utilizando la base de datos `pitch_db/train`, formada por 11.200 tramas.

  En ambas pruebas se ha utilizado el mismo umbral de sonoridad (`rmaxnorm = 0.47`) y un rango de búsqueda de frecuencia fundamental de 50 a 500 Hz.

  | Métrica | RECT | HAMMING |
  |---|---:|---:|
  | Sordas detectadas como sonoras | 6.78 % | 9.37 % |
  | Sonoras detectadas como sordas | 14.06 % | 18.53 % |
  | Errores gruesos de pitch | 0.95 % | 1.39 % |
  | MSE de errores finos | 2.14 % | 1.91 % |
  | **TOTAL** | **87.65 %** | **84.28 %** |

  La ventana de Hamming reduce ligeramente el error fino de estimación, pero aumenta los errores de clasificación sonoro/sordo y los errores gruesos de pitch.

  Por tanto, se selecciona la ventana rectangular como configuración predeterminada, ya que proporciona una puntuación TOTAL superior con el umbral evaluado.

  Se ha incorporado también la opción `--window` mediante `docopt_cpp`, que permite seleccionar `rect` o `hamming` desde la línea de comandos sin modificar el código fuente.


  Entre las posibles mejoras, puede escoger una o más de las siguientes:

  * Técnicas de preprocesado: filtrado paso bajo, diezmado, *center clipping*, etc.


  **Evaluación del preprocesado mediante central clipping**

  Se ha implementado y probado la técnica de `central clipping` como método de preprocesado para mejorar la detección del período fundamental.

  El procedimiento consiste en calcular la amplitud máxima de la señal y establecer un umbral equivalente al 30 % de dicha amplitud.

  Las muestras cuya amplitud absoluta no supera el umbral se sustituyen por cero. En las muestras restantes se reduce su amplitud en el valor del umbral, conservando el signo.

  Se compararon los resultados sobre `prueba.wav` utilizando una ventana rectangular y un umbral de sonoridad `rmaxnorm = 0.6`.

  | Configuración | TOTAL |
  |---|---:|
  | Sin central clipping | 91.80 % |
  | Con central clipping (30 %) | 60.36 % |

  Los resultados muestran que esta técnica, con la configuración evaluada, empeora considerablemente la detección de sonoridad.

  Por este motivo, se ha decidido mantener el código implementado, pero comentado, para evitar que afecte al funcionamiento del estimador final.

  Esta comparación corresponde únicamente a `prueba.wav`. No se ha evaluado el efecto del central clipping sobre toda la base de entrenamiento.


  * Técnicas de postprocesado: filtro de mediana, *dynamic time warping*, etc.


  **Evaluación del filtro de mediana**

  Se ha implementado un filtro de mediana de longitud 3 sobre las estimaciones de frecuencia fundamental.

  El filtro se aplica únicamente cuando las tres tramas consecutivas presentan valores de pitch distintos de cero, evitando modificar directamente las decisiones sonoro/sordo.

  Se ha evaluado sobre `pitch_db/train`, utilizando una ventana rectangular y un umbral de sonoridad de 0.47.

  | Configuración | TOTAL |
  |---|---:|
  | Sin filtro de mediana | 87.65 % |
  | Filtro de mediana de 3 tramas | 87.59 % |

  El filtro no modifica las tasas de clasificación sonoro/sordo ni los errores gruesos. Sin embargo, el MSE de los errores finos aumenta del 2.14 % al 2.22 %.

  Por tanto, con la configuración evaluada, el filtro de mediana no mejora las prestaciones globales del estimador.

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
   

Evaluación *ciega* del estimador
-------------------------------

Antes de realizar el *pull request* debe asegurarse de que su repositorio contiene los ficheros necesarios
para compilar los programas correctamente ejecutando `make release`.

Con los ejecutables construidos de esta manera, los profesores de la asignatura procederán a evaluar el
estimador con la parte de test de la base de datos (desconocida para los alumnos). Una parte importante de
la nota de la práctica recaerá en el resultado de esta evaluación.
