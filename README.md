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

Para cada retardo l, se calcula la autocorrelación sumando los productos de las muestras de la señal original y la señal desplazada l muestras.
```cpp
for (unsigned int l = 0; l < r.size(); ++l) {
    r[l] = 0.0F;
    for (unsigned int n = 0; n < x.size()-l; ++n){
        r[l] += x[n]*x[n+l];
    }
}
```

   * Inserte una gŕafica donde, en un *subplot*, se vea con claridad la señal temporal de un segmento de
     unos 30 ms de un fonema sonoro y su periodo de pitch; y, en otro *subplot*, se vea con claridad la
	 autocorrelación de la señal y la posición del primer máximo secundario.

	 NOTA: es más que probable que tenga que usar Python, Octave/MATLAB u otro programa semejante para
	 hacerlo. Se valorará la utilización de la biblioteca matplotlib de Python.

  


  Para realizar la representación gráfica se ha utilizado Python con la biblioteca matplotlib. Se ha seleccionado un segmento sonoro de 30 ms de la señal prueba.wav, entre los instantes 1,830 s y 1,860 s.

  ![Señal temporal y autocorrelación normalizada](figures/autocorrelacion.png)

  Se observa que el periodo de la señal temporal coincide con el retardo del primer máximo secundario de la autocorrelación, siendo ambos de aproximadamente 4,05 ms. A partir de este periodo se obtiene una frecuencia fundamental de 246,91 Hz.





   * Determine el mejor candidato para el periodo de pitch localizando el primer máximo secundario de la
     autocorrelación. Inserte a continuación el código correspondiente.


Se busca el máximo de la autocorrelación dentro del intervalo de retardos definido por las frecuencias mínima y máxima de pitch. Una vez localizado el máximo, se obtiene su posición en número de muestras (lag).

```cpp
iRMax = max_element(iR+npitch_min, iR+npitch_max);
unsigned int lag = iRMax - r.begin();
```


   * Implemente la regla de decisión sonoro o sordo e inserte el código correspondiente.

Como primera aproximación, se utiliza un umbral sobre el valor de la autocorrelación normalizada en el máximo secundario (rmaxnorm). Si este valor supera el umbral, la trama se considera sonora. En caso contrario, se considera sorda.

Para la evaluación inicial se utiliza un umbral de 0,45.

```cpp
bool PitchAnalyzer::unvoiced(float pot, float r1norm, float rmaxnorm) const {
    if (rmaxnorm > this->rmaxnorm_threshold){
        return false;
    }
    return true;
}
```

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

Para analizar la decisión sonoro/sordo se ha utilizado WaveSurfer junto con los parámetros calculados mediante get_pitch para la señal `prueba.wav`. En la figura se representan la potencia de la señal, la autocorrelación normalizada para un retardo de una muestra (`r1norm`), la autocorrelación normalizada en el máximo secundario (`rmaxnorm`) y la estimación de pitch obtenida con WaveSurfer.
Se han configurado los paneles de WaveSurfer con un desplazamiento entre tramas de 15 ms, coincidiendo con el utilizado en el estimador implementado.

![Parámetros para la decisión sonoro/sordo](figures/wavesurfer_params.png)

Se observa que la potencia de la señal permite distinguir en parte los segmentos de baja energía, pero no resulta suficiente por sí sola para determinar si una trama es sonora o sorda. El parámetro `r1norm` también aporta información, aunque no separa de forma tan clara ambos casos.

El parámetro que presenta una relación más clara con la estimación de pitch es `rmaxnorm`. En los segmentos sonoros suele tomar valores altos, mientras que en los segmentos sordos toma valores claramente menores. Por este motivo, se ha utilizado inicialmente un umbral sobre `rmaxnorm` para implementar la regla de decisión sonoro/sordo. En la figura se muestra el umbral utilizado en la primera versión del sistema, fijado en `rmaxnorm = 0.45`.



      - Use el estimador de pitch implementado en el programa `wavesurfer` en una señal de prueba y compare
	    su resultado con el obtenido por la mejor versión de su propio sistema. Inserte una gráfica
		ilustrativa del resultado de ambos estimadores.

        Tenga en cuenta que `wavesurfer` usa un desplazamiento de ventana que no tiene por qué coincidir
        con el de su programa. Ajústelo convenientemente para realizar la comparación.
     
		Aunque puede usar el propio Wavesurfer para obtener la representación, se valorará
	 	el uso de alternativas de mayor calidad (particularmente Python).
  

Para realizar la comparación entre ambos estimadores se ha utilizado la señal `prueba.wav`. Se ha configurado WaveSurfer con un desplazamiento entre tramas de 15 ms, coincidiendo con el utilizado en el estimador implementado.

Mediante Python y la biblioteca matplotlib se han representado las estimaciones de frecuencia fundamental obtenidas por ambos programas.

![Comparación de estimadores de pitch](figures/comparacion_wavesurfer.png)

Se observa que las estimaciones de pitch son muy similares en la mayor parte de los segmentos sonoros. También existe una buena coincidencia en la clasificación de los segmentos sordos.

Al inicio de la señal aparece una estimación de 500 Hz en una trama que WaveSurfer clasifica como sorda. También se observan pequeñas diferencias en las transiciones entre segmentos sonoros y sordos.

Con las mejoras incorporadas al estimador se ha conseguido eliminar el error de octava que aparecía alrededor del instante 0.62 s en una versión anterior. 


  * Optimice los parámetros de su sistema de estimación de pitch e inserte una tabla con las tasas de error
    y el *score* TOTAL proporcionados por `pitch_evaluate` en la evaluación de la base de datos 
	`pitch_db/train`..


Se ha realizado un estudio del umbral aplicado al parámetro `rmaxnorm`, utilizado en la decisión sonoro/sordo. Para ello se han evaluado distintas configuraciones del umbral sobre la base de datos `pitch_db/train`, utilizando como criterio de comparación las tasas de error y el `score TOTAL` proporcionados por `pitch_evaluate`.

| Umbral `rmaxnorm` | Sordo → Sonoro (%) | Sonoro → Sordo (%) | Error grueso (%) | MSE errores finos (%) | Score TOTAL (%) |
|-------------------|--------------------|--------------------|------------------|------------------------|-----------------|
| 0.30 | 24.09 | 3.97 | 2.46 | 2.77 | 80.35 |
| 0.35 | 16.56 | 6.09 | 2.15 | 2.60 | 84.23 |
| 0.40 | 11.20 | 8.86 | 1.53 | 2.44 | 86.65 |
| 0.43 | 9.04 | 10.78 | 1.32 | 2.29 | 87.38 |
| 0.44 | 8.36 | 11.58 | 1.17 | 2.28 | 87.53 |
| 0.45 | 7.91 | 12.35 | 1.10 | 2.22 | 87.56 |
| 0.46 | 7.35 | 13.16 | 1.08 | 2.16 | 87.62 |
| 0.47 | 6.78 | 14.06 | 0.95 | 2.14 | 87.65 |
| 0.48 | 6.37 | 14.87 | 0.88 | 2.11 | 87.61 |
| 0.50 | 5.71 | 17.04 | 0.75 | 2.03 | 87.21 |
| 0.55 | 3.93 | 21.83 | 0.68 | 1.89 | 86.41 |

![Optimización del umbral rmaxnorm](figures/optimizacion_rmaxnorm.png)

Se observa que, al aumentar el umbral, disminuye el porcentaje de tramas sordas clasificadas como sonoras, pero aumenta el porcentaje de tramas sonoras clasificadas como sordas. Por tanto, existe un compromiso entre ambos tipos de error.

El mejor resultado de los valores probados se obtiene para `rmaxnorm = 0.47`, con un `score TOTAL` de `87.65 %`. No obstante, la mejora respecto al valor inicial `0.45` es pequeña, lo que indica que la optimización de este único parámetro tiene un efecto limitado.


Posteriormente, se ha ampliado la regla de decisión sonoro/sordo incorporando los parámetros `pot` y `r1norm`. El estudio y la optimización de estos parámetros se detallan en el apartado de ejercicios de ampliación.

Los resultados obtenidos tras la optimización de la decisión sonoro/sordo, antes de incorporar las técnicas de preprocesado y postprocesado, son los siguientes:

| Parámetro | Umbral seleccionado |
|---|---:|
| rmaxnorm | 0.41 |
| pot | -18 dB |
| r1norm | 0.55 |

| Configuración | Sordo → Sonoro (%) | Sonoro → Sordo (%) | Error grueso (%) | MSE errores finos (%) | Score TOTAL (%) |
|---|---:|---:|---:|---:|---:|
| Estimador inicial | 7.91 | 12.35 | 1.10 | 2.22 | 87.56 |
| Estimador optimizado | 3.99 | 10.16 | 1.42 | 2.34 | 90.77 |

Se consigue una mejora de 3.21 puntos porcentuales en el score TOTAL, reduciendo ambos tipos de error de clasificación sonoro/sordo, aunque los errores de estimación de la frecuencia fundamental aumentan ligeramente.

Ejercicios de ampliación
------------------------

- Usando la librería `docopt_cpp`, modifique el fichero `get_pitch.cpp` para incorporar los parámetros del
  estimador a los argumentos de la línea de comandos.
  
  Esta técnica le resultará especialmente útil para optimizar los parámetros del estimador. Recuerde que
  una parte importante de la evaluación recaerá en el resultado obtenido en la estimación de pitch en la
  base de datos.

  * Inserte un *pantallazo* en el que se vea el mensaje de ayuda del programa y un ejemplo de utilización
    con los argumentos añadidos.

  Mediante la librería docopt_cpp se han incorporado cuatro parámetros como argumentos de entrada al programa get_pitch:

  - `--rmaxnorm`: umbral de autocorrelación normalizada.
  - `--pot`: umbral de potencia.
  - `--median`: longitud del filtro de mediana.
  - `--cutoff`: frecuencia de corte del filtro paso bajo.

  Esto permite modificar estos parámetros sin necesidad de recompilar el programa, facilitando el estudio y la optimización del estimador.

  ![Argumentos del programa get_pitch](figures/get_pitch_help.png)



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
   


### Mejora de la decisión sonoro/sordo

#### Incorporación de la potencia

A partir del análisis realizado con WaveSurfer en los ejercicios básicos, se ha decidido incorporar un segundo umbral sobre la potencia de la señal (`pot`). El objetivo es evitar que segmentos de baja energía sean clasificados como sonoros, aunque presenten cierta periodicidad.

Inicialmente se ha fijado un umbral de potencia de -30 dB y se ha repetido el estudio del umbral de `rmaxnorm`.

![Comparación con y sin umbral de potencia](figures/comparacion_pot.png)

Se observa una mejora del score TOTAL para todos los valores de `rmaxnorm` evaluados, especialmente para los umbrales más bajos.

#### Optimización conjunta de rmaxnorm y pot

Para determinar los valores más adecuados de ambos umbrales se ha utilizado un script Bash (`optimize_parameters.sh`), que ejecuta el estimador y evalúa los resultados mediante `pitch_evaluate` para distintas combinaciones de parámetros.

En un primer barrido se han evaluado 48 combinaciones distintas.

![Optimización conjunta de parámetros](figures/optimizacion_conjunta.png)

El mejor resultado obtenido en este primer barrido es de 90.59 %, para un umbral de `rmaxnorm = 0.41` y un umbral de potencia de -20 dB.

A continuación, se ha realizado un segundo barrido de 42 combinaciones, reduciendo el intervalo de búsqueda alrededor de los mejores resultados anteriores.

![Optimización fina de parámetros](figures/optimizacion_fina.png)

En este segundo barrido se obtiene un score TOTAL de 90.70 % para `rmaxnorm = 0.41` y `pot = -18 dB`.

Se observa que los resultados alrededor de estos valores son muy similares, por lo que no se considera necesario realizar un barrido más preciso.

#### Incorporación de r1norm

Finalmente, se ha estudiado la incorporación de un tercer umbral sobre el parámetro `r1norm`, manteniendo fijos los umbrales de potencia y `rmaxnorm` obtenidos anteriormente.

| Umbral r1norm | Score TOTAL (%) |
|---:|---:|
| Sin umbral | 90.70 |
| 0.50 | 90.76 |
| 0.55 | 90.77 |
| 0.60 | 90.75 |
| 0.90 | 89.67 |

Se observa que un umbral demasiado elevado de `r1norm` aumenta el número de tramas sonoras clasificadas como sordas. El mejor resultado de los valores probados se obtiene para un umbral de 0.55, aunque la mejora obtenida con este parámetro es pequeña.

#### Regla de decisión sonoro/sordo optimizada

La regla de decisión resultante utiliza simultáneamente los tres parámetros estudiados. Para considerar una trama sonora, los tres parámetros deben superar sus respectivos umbrales.

```cpp
bool PitchAnalyzer::unvoiced(float pot, float r1norm, float rmaxnorm) const {
    if (rmaxnorm > this->rmaxnorm_threshold &&
        pot > this->pot_threshold &&
        r1norm > 0.55F){
        return false;
    }
    return true;
}
```

#### Resultados de las mejoras

| Configuración | Sordo → Sonoro (%) | Sonoro → Sordo (%) | Error grueso (%) | MSE (%) | Score TOTAL (%) |
|---|---:|---:|---:|---:|---:|
| Estimador inicial | 7.91 | 12.35 | 1.10 | 2.22 | 87.56 |
| Optimización de rmaxnorm | 6.78 | 14.06 | 0.95 | 2.14 | 87.65 |
| Incorporación de potencia | 3.70 | 14.06 | 0.95 | 2.14 | 89.61 |
| Optimización conjunta | 4.56 | 9.63 | 1.44 | 2.36 | 90.59 |
| Barrido fino | 4.22 | 9.94 | 1.42 | 2.35 | 90.70 |
| Incorporación de r1norm | 3.99 | 10.16 | 1.42 | 2.34 | 90.77 |

La optimización de la decisión sonoro/sordo ha permitido mejorar el score TOTAL de 87.56 % a 90.77 % sobre la base de datos de entrenamiento.

La incorporación de la potencia ha sido la modificación que ha proporcionado una mayor mejora, mientras que la incorporación de `r1norm` ha tenido un efecto más reducido.

### Filtrado de mediana

Como técnica de postprocesado se ha implementado un filtro de mediana sobre el vector de estimaciones de pitch. El objetivo es corregir errores aislados en la estimación de la frecuencia fundamental y en la clasificación sonoro/sordo.

El filtro sustituye el valor de cada trama por la mediana de las estimaciones de su entorno. Para ello, se ordenan los valores de pitch dentro de una ventana de longitud impar y se selecciona el valor central.

Se ha implementado el siguiente código en `get_pitch.cpp`:

```cpp
int half = median_length / 2;

vector<float> f0_filtered = f0;

for (int i = half; i < (int)f0.size() - half; ++i) {
    vector<float> values;

    for (int j = -half; j <= half; ++j) {
        values.push_back(f0[i+j]);
    }

    sort(values.begin(), values.end());
    f0_filtered[i] = values[half];
}

f0 = f0_filtered;
```
Para evitar que el filtro sea recursivo, se utiliza un vector auxiliar (`f0_filtered`) en el que se almacenan las estimaciones filtradas. De esta manera, todas las medianas se calculan utilizando los valores originales de `f0`, evitando que los valores ya filtrados intervengan en los cálculos posteriores.

Se ha incorporado el argumento `--median` mediante la librería `docopt_cpp`, permitiendo modificar la longitud del filtro sin necesidad de recompilar el programa.

Una limitación del filtro de mediana es que, además de corregir estimaciones erróneas, puede modificar estimaciones que inicialmente eran correctas. Esto se refleja en el aumento del MSE de los errores finos al incrementar la longitud del filtro.

#### Optimización de la longitud del filtro

Mediante el script `optimize_median.sh` se han evaluado distintas longitudes del filtro de mediana sobre la base de datos `pitch_db/train`, manteniendo fijos los umbrales de la decisión sonoro/sordo.

| Longitud | Sordo → Sonoro (%) | Sonoro → Sordo (%) | Error grueso (%) | MSE (%) | Score TOTAL (%) |
|---:|---:|---:|---:|---:|---:|
| 1 (sin filtro) | 3.99 | 10.16 | 1.42 | 2.34 | 90.77 |
| 3 | 3.55 | 9.10 | 1.30 | 2.64 | 91.22 |
| 5 | 3.53 | 9.63 | 1.44 | 2.89 | 90.76 |
| 7 | 3.95 | 11.36 | 1.38 | 3.40 | 89.33 |
| 9 | 4.41 | 12.66 | 1.52 | 4.01 | 87.92 |
| 11 | 5.34 | 15.72 | 1.71 | 4.47 | 85.65 |

![Optimización de la longitud del filtro de mediana](figures/optimizacion_mediana.png)

El mejor resultado se obtiene para una longitud de 3 tramas, con un score TOTAL de 91.22 %. Se observa una reducción de ambos errores de clasificación sonoro/sordo y del porcentaje de errores gruesos, aunque aumenta ligeramente el MSE de los errores finos.

Para longitudes mayores, el rendimiento empeora progresivamente. Esto puede deberse a que el filtro elimina segmentos sonoros o sordos de corta duración y suaviza excesivamente las variaciones de pitch.

Por tanto, se ha seleccionado una longitud de 3 tramas como valor por defecto, obteniendo una mejora de 0.45 puntos porcentuales respecto al estimador sin filtro de mediana.


### Center clipping

Como técnica de preprocesado se ha estudiado el center clipping, cuyo objetivo es reducir la influencia de los formantes de la señal de voz y facilitar la detección del periodo de pitch mediante la autocorrelación.

Esta técnica consiste en eliminar las muestras cuya amplitud absoluta es inferior a un determinado umbral y reducir la amplitud del resto de muestras.

Para independizar el umbral de la amplitud de la señal, se ha calculado como una proporción de la amplitud máxima de cada trama. De esta manera, se obtiene un efecto equivalente al de normalizar previamente cada trama y aplicar un umbral fijo, en lo que respecta a la búsqueda del máximo de autocorrelación.

Se han estudiado dos implementaciones distintas:

- Implementación 1: se utiliza la autocorrelación de la señal recortada para determinar el retardo de pitch. Los parámetros de sonoridad se calculan sobre la autocorrelación original, utilizando el nuevo retardo para calcular rmaxnorm.
- Implementación 2: se mantiene la decisión sonoro/sordo completamente independiente del center clipping. La señal recortada se utiliza únicamente para determinar el periodo de pitch.

#### Optimización del umbral de clipping

Se han evaluado ocho valores del ratio de clipping para cada implementación, manteniendo fijos los parámetros optimizados anteriormente.

| Ratio de clipping | Score implementación 1 (%) | Score implementación 2 (%) |
|---:|---:|---:|
| 0.0 (sin clipping) | 91.22 | 91.22 |
| 0.1 | 91.17 | 91.20 |
| 0.2 | 90.99 | 91.18 |
| 0.3 | 90.88 | 91.10 |
| 0.4 | 90.78 | 91.00 |
| 0.5 | 90.39 | 90.86 |
| 0.6 | 89.71 | 90.63 |
| 0.7 | 88.35 | 90.16 |

![Optimización del center clipping](figures/optimizacion_clipping.png)

En la primera implementación se observa una reducción del porcentaje de errores gruesos para determinados valores de clipping. Sin embargo, también aumenta el número de tramas sonoras clasificadas como sordas, empeorando el resultado global.

En la segunda implementación se consigue mantener constantes los errores de clasificación sonoro/sordo. No obstante, el aumento de los errores finos y, para umbrales elevados, de los errores gruesos provoca una disminución del score TOTAL.

Ninguna de las configuraciones estudiadas consigue superar el resultado obtenido sin center clipping. Por este motivo, se ha decidido no incorporar esta técnica al estimador definitivo y mantener la configuración anterior, con un score TOTAL de 91.22 %.




### Filtrado paso bajo

Se ha implementado un filtro Butterworth de segundo orden sobre la señal de entrada, antes de dividirla en tramas. Se ha añadido el argumento `--cutoff` para poder modificar la frecuencia de corte y desactivar el filtro poniendo este parámetro a 0.

Primero se han probado distintas frecuencias de corte manteniendo los umbrales anteriores.

![Optimización frecuencia de corte](figures/optimizacion_lowpass.png)

Los mejores resultados se obtienen a 300 y 400 Hz (91.62 %). También se observa que el error grueso disminuye considerablemente para frecuencias de corte bajas.

Como el filtrado modifica la energía y la autocorrelación de la señal, se han vuelto a optimizar los umbrales `pot` y `rmaxnorm` conjuntamente con la frecuencia de corte.

![Optimización conjunta](figures/optimizacion_lowpass_joint.png)

![Optimización conjunta fina](figures/optimizacion_lowpass_joint_fino.png)

El mejor resultado obtenido es de 91.95 %, con una frecuencia de corte de 250 Hz.

También se han vuelto a probar distintos valores de `r1norm` y de longitud del filtro de mediana, pero no se ha conseguido mejorar el resultado. Se mantienen, por tanto, los valores anteriores (0.55 y 3 respectivamente).

### Ventana de Hamming

Se ha implementado y probado también la ventana de Hamming, obteniendo un score TOTAL de 89.61 %, frente al 91.95 % de la ventana rectangular. Por este motivo, se mantiene la ventana rectangular.


### Resultados finales

Los parámetros finales del estimador son:

| Parámetro | Valor |
|---|---:|
| rmaxnorm | 0.48 |
| pot | -21 dB |
| r1norm | 0.55 |
| median | 3 |
| cutoff | 250 Hz |

| | Estimador inicial | Estimador final |
|---|---:|---:|
| Sordo a sonoro (%) | 7.91 | 4.29 |
| Sonoro a sordo (%) | 12.35 | 6.43 |
| Error grueso (%) | 1.10 | 0.80 |
| MSE (%) | 2.22 | 2.59 |
| Score TOTAL (%) | 87.56 | 91.95 |

Se ha conseguido mejorar el resultado inicial en 4.39 puntos porcentuales sobre la base de entrenamiento.

Hay que tener en cuenta que todos los archivos de entrenamiento tienen una frecuencia de muestreo de 20 kHz. Para otras frecuencias de muestreo habría que revisar los umbrales, especialmente `pot` y `r1norm`, ya que dependen del número de muestras por trama y de la separación temporal entre muestras, respectivamente.

### Lectura de archivos WAV

Durante las pruebas se han producido errores intermitentes en la lectura de algunos archivos WAV. Se ha inicializado a cero la estructura `SF_INFO` en `wavfile_mono.cpp` y desde entonces no se han vuelto a producir estos errores.


Evaluación *ciega* del estimador
-------------------------------
Antes de realizar el *pull request* debe asegurarse de que su repositorio contiene los ficheros necesarios
para compilar los programas correctamente ejecutando `make release`.

Con los ejecutables construidos de esta manera, los profesores de la asignatura procederán a evaluar el
estimador con la parte de test de la base de datos (desconocida para los alumnos). Una parte importante de
la nota de la práctica recaerá en el resultado de esta evaluación.
