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

    > Para calcular la autocorrelación de cada trama x[n] de longitud N, se ha implementado el siguiente bucle en el método `PitchAnalyzer::autocorrelation` (`src/get_pitch/pitch_analyzer.cpp`):
    >
    > ```cpp
    > void PitchAnalyzer::autocorrelation(const vector<float> &x, vector<float> &r) const {
    >   for (unsigned int l = 0; l < r.size(); ++l) {
    >     r[l] = 0.0F;
    >     for (unsigned int n = 0; n < x.size() - l; ++n) {
    >       r[l] += x[n] * x[n + l];
    >     }
    >   }
    >
    >   if (r[0] == 0.0F) // to avoid log() and divide zero
    >     r[0] = 1e-10;
    > }
    > ```
    > Hemos usado la función (r[l] = sum_{n=0}^{N-1-l} x[n]·x[n+l]) porque garantiza que la función de autocorrelación sea definida positiva y evita inestabilidades numéricas en los retardos altos, donde el número de muestras solapadas es menor. Además, hemos incluido la protección `if (r[0] == 0.0F) r[0] = 1e-10;` para evitar divisiones por cero al normalizar (`r[l]/r[0]`) o errores al calcular la potencia logarítmica en tramas de silencio. 
  
   * Inserte una gŕafica donde, en un *subplot*, se vea con claridad la señal temporal de un segmento de
     unos 30 ms de un fonema sonoro y su periodo de pitch; y, en otro *subplot*, se vea con claridad la
	 autocorrelación de la señal y la posición del primer máximo secundario.

	 NOTA: es más que probable que tenga que usar Python, Octave/MATLAB u otro programa semejante para
	 hacerlo. Se valorará la utilización de la biblioteca matplotlib de Python.

    > En la siguiente gráfica, generada en Python mediante `matplotlib`, analizamos un segmento de 30 ms extraído de un fonema sonoro del fichero `rl012.wav` (fs = 20 kHz):
    > * **Subplot superior (dominio temporal):**  Vemos claramente la estructura periódica propia de la vibración de las cuerdas vocales, con un periodo fundamental T0 = 7.20 ms (f0 ≈ 138.9 Hz).
    > * **Subplot inferior (autocorrelación normalizada):** Hemos representado r[l]/r[0] en función del retardo, destacando claramente el primer máximo secundario en el retardo lag = 144 muestras (7.20 ms), que coincide con el periodo de pitch de la señal.
    >
    > ![Señal temporal y autocorrelación de un segmento sonoro](grafica_pitch_30ms.png)

   * Determine el mejor candidato para el periodo de pitch localizando el primer máximo secundario de la
     autocorrelación. Inserte a continuación el código correspondiente.
    > En el método `PitchAnalyzer::compute_pitch` (`src/get_pitch/pitch_analyzer.cpp`), se ha implementado mediante el algoritmo estándar `std::max_element`, la búsqueda del primer máximo secundario:
    >
    > ```cpp
    > iRMax = max_element(iR + npitch_min, iR + npitch_max);
    > unsigned int lag = iRMax - r.begin();
    >
    > // Interpolación parabólica alrededor del pico para precisión sub-muestra
    > float exact_lag = (float) lag;
    > if (lag > npitch_min && lag < npitch_max - 1) {
    >   float y1 = r[lag - 1];
    >   float y2 = r[lag];
    >   float y3 = r[lag + 1];
    >   float denom = 2.0F * (y1 - 2.0F * y2 + y3);
    >   if (denom != 0.0F) {
    >     float delta = (y1 - y3) / denom;
    >     if (delta > -1.0F && delta < 1.0F)
    >       exact_lag += delta;
    >   }
    > }
    >
    > return (float) samplingFreq / exact_lag;
    > ```
    >
    > Sabemos que la autocorrelación tiene siempre su máximo absoluto en el origen (l = 0). Para evitar seleccionar este lóbulo principal, acotamos la búsqueda al intervalo [npitch_min, npitch_max]. Además, como la frecuencia de muestreo es discreta, en voces agudas (lag pequeño) un error de ±1 muestra introduce saltos notables en Hz; la interpolación parabólica usando r[lag-1], r[lag] y r[lag+1] afina el máximo continuo y reduce directamente el `MSE of fine errors`.

  * Implemente la regla de decisión sonoro o sordo e inserte el código correspondiente.

  > En el método `PitchAnalyzer::unvoiced` (`src/get_pitch/pitch_analyzer.cpp`), se ha implementado una regla combinada que evalúa conjuntamente la potencia de la trama (`pot`), la autocorrelación normalizada a retardo 1 (`r1norm`) y el máximo secundario normalizado (`rmaxnorm`):
      >
      > ```cpp
      > bool PitchAnalyzer::unvoiced(float pot, float r1norm, float rmaxnorm) const {
      >   // 1. Silencio o ruido de fondo de baja potencia
      >   if (pot < -34.0F)
      >     return true;
      >
      >   // 2. Pic d'autocorrelació clarament periòdic
      >   if (rmaxnorm > this->rmaxnorm_threshold)
      >     return false;
      >
      >   // 3. Recuperació de trames sonores de veu greu amb alta correlació i energia significativa
      >   if (rmaxnorm > (this->rmaxnorm_threshold - 0.08F) && r1norm > 0.88F && pot > -24.0F)
      >     return false;
      >
      >   return true;
      > }
      > ```
      >
      > Con un único umbral sobre `rmaxnorm` (versión inicial, que daba un 84.09 % global), los silencios con ruido espurio generaban falsos positivos y las transiciones vocales débiles se perdían. Con esta regla de tres pasos descartamos directamente cualquier trama por debajo de -34 dB, aceptamos las tramas claramente periódicas (`rmaxnorm > 0.49`) y rescatamos las tramas sonoras de transición que, aun estando ligeramente por debajo del umbral principal, mantienen una energía elevada (>-24 dB) y una fuerte correlación entre muestras consecutivas (`r1norm > 0.88`).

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

    > Al visualizar en `wavesurfer` (con desplazamiento de ventana ajustado a 15 ms) las distintas características acústicas junto al contorno de pitch de referencia, se observa claramente cómo se comportan en cada tipo de segmento:
    > * **Tramos sonoros (vocales y consonantes sonoras):** La potencia (`pot`) se mantiene alta (generalmente por encima de -30 dB), `r1norm` toma valores elevados (cercanos a 0.85 - 0.98, reflejando el predominio de baja frecuencia) y `rmaxnorm` presenta picos estables por encima de 0.45 - 0.50.
    > * **Tramos sordos (fricativas como /s/, /f/) y silencios:** En los silencios `pot` cae por debajo de -35 dB. En las fricativas sordas la potencia puede ser moderada, pero tanto `r1norm` como `rmaxnorm` caen bruscamente por la ausencia de periodicidad (y la tasa de cruces por cero es muy alta, aunque combinar `pot`, `r1norm` y `rmaxnorm` ya resulta suficiente para discriminarlas sin necesidad de añadir ZCR).
    >
    > ![Análisis en WaveSurfer de potencia, r1norm y rmaxnorm](wavesurfer_features.png)

      - Use el estimador de pitch implementado en el programa `wavesurfer` en una señal de prueba y compare
	    su resultado con el obtenido por la mejor versión de su propio sistema. Inserte una gráfica
		ilustrativa del resultado de ambos estimadores.

        Tenga en cuenta que `wavesurfer` usa un desplazamiento de ventana que no tiene por qué coincidir
        con el de su programa. Ajústelo convenientemente para realizar la comparación.
     
		Aunque puede usar el propio Wavesurfer para obtener la representación, se valorará
	 	el uso de alternativas de mayor calidad (particularmente Python).

    > En la siguiente gráfica comparamos el contorno de pitch estimado por nuestro programa `get_pitch` (con `--rmaxnorm 0.49` y postprocesado) frente al contorno extraído por el estimador de `wavesurfer` (configurado igualmente con desplazamiento de trama de 15 ms) y la referencia *ground truth* (`.f0ref`):
    > * Ambos estimadores siguen con gran precisión la evolución melódica de los segmentos sonoros y coinciden en la segmentación sonoro/sordo.
    > * Gracias a la interpolación parabólica y al filtro de mediana adaptativo, el contorno de `get_pitch` evita saltos de octava puntuales y mantiene una trayectoria suave muy próxima a la referencia.
    >
    > ![Comparación entre el estimador de WaveSurfer y get_pitch](comparacion_wavesurfer.png)
  
  * Optimice los parámetros de su sistema de estimación de pitch e inserte una tabla con las tasas de error
    y el *score* TOTAL proporcionados por `pitch_evaluate` en la evaluación de la base de datos 
	`pitch_db/train`..

    > Tras optimizar las reglas de sonoridad, el preprocesado y el postprocesado, se realizó un barrido del umbral principal `--rmaxnorm` sobre los 50 ficheros de `pitch_db/train` (11.200 tramas: 7.045 sordas y 4.155 sonoras). El mejor compromiso global se alcanzó con **`--rmaxnorm 0.49`**, obteniendo un **90.80 %** de puntuación total (frente al 84.09 % inicial):
    >
    > | Métrica de evaluación (`pitch_evaluate`) | Versión inicial (`th=0.40`) | Versión final optimizada (`th=0.49`) |
    > | :--- | :---: | :---: |
    > | **Unvoiced frames as voiced** | ~10.8 % | `288 / 7045` (**4.09 %**) |
    > | **Voiced frames as unvoiced** | ~15.4 % | `386 / 4155` (**9.29 %**) |
    > | **Gross voiced errors (+20.00 %)** | ~2.9 % | `69 / 3769` (**1.83 %**) |
    > | **MSE of fine errors** | ~3.2 % | **2.54 %** |
    > | **Puntuación TOTAL** | **84.09 %** | **90.80 %** |

Ejercicios de ampliación
------------------------

- Usando la librería `docopt_cpp`, modifique el fichero `get_pitch.cpp` para incorporar los parámetros del
  estimador a los argumentos de la línea de comandos.
  
  Esta técnica le resultará especialmente útil para optimizar los parámetros del estimador. Recuerde que
  una parte importante de la evaluación recaerá en el resultado obtenido en la estimación de pitch en la
  base de datos.

  > Se ha modificado la cadena `USAGE` y la lectura de argumentos en `src/get_pitch/get_pitch.cpp` para incorporar la opción `-m, --rmaxnorm FLOAT` con valor por defecto `0.49`:
    >
    > ```cpp
    > Options:
    >     -m, --rmaxnorm FLOAT   Llindar per a decisió/sord [default: 0.49]
    >     -h, --help  Show this screen
    >     --version   Show the version of the project
    > ```
    >
    > ```cpp
    > float rmaxnorm_threshold = stof(args["--rmaxnorm"].asString());
    > PitchAnalyzer analyzer(n_len, rate, PitchAnalyzer::RECT, 50, 500, rmaxnorm_threshold);
    > ```

  * Inserte un *pantallazo* en el que se vea el mensaje de ayuda del programa y un ejemplo de utilización
    con los argumentos añadidos.

    > En la siguiente captura se muestra la salida de `get_pitch --help` junto con una ejecución de ejemplo especificando el umbral mediante `-m` / `--rmaxnorm`:
    >
    > ![Ayuda y ejemplo de ejecución de get_pitch con docopt](pantallazo_docopt.png)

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

  > ### 1. Técnicas incorporadas en el estimador
    >
    > Además de la **interpolación parabólica** y la **regla combinada sonoro/sordo** explicadas en los ejercicios básicos, se han implementado mejoras tanto en el preprocesado como en el postprocesado de `src/get_pitch/get_pitch.cpp`:
    >
    > #### A. Preprocesado: Eliminación de componente continua (DC)
    > Antes de segmentar el audio en tramas, se calcula y resta el valor medio global de la señal para eliminar cualquier *offset* de continua que pudiera sesgar la energía r[0] y la autocorrelación:
    >
    > ```cpp
    > float mean = 0.0F;
    > for (size_t i = 0; i < x.size(); ++i)
    >   mean += x[i];
    > if (!x.empty()) {
    >   mean /= x.size();
    >   for (size_t i = 0; i < x.size(); ++i)
    >     x[i] -= mean;
    > }
    > ```
    >
    > *(También se evaluaron un recortado central —center clipping— al 15 % del máximo global y un filtro paso bajo IIR de primer orden. El center clipping global se descartó porque en ficheros con algún pico impulsivo fuerte atenuaba demasiado las vocales débiles —subiendo los errores de sonoro a sordo al 36.99 % y bajando el TOTAL al 80.13 %—; por su parte, el filtro paso bajo IIR suavizaba demasiado las fricativas sordas, disparando los falsos positivos al 9–12 %). Por ello se conservó únicamente la eliminación de DC.*
    >
    > #### B. Postprocesado en 3 etapas (limpieza de impulsos, corrección de octava y mediana adaptativa)
    > Un filtro de mediana estándar aplicado directamente sobre todo el vector f0 (incluyendo los ceros) tiende a recortar el inicio y el final de cada tramo sonoro. Para evitarlo, hemos diseñado un postprocesado en tres fases que respeta exactamente las fronteras sonoro/sordo:
    >
    > 1. **Eliminación de picos aislados y relleno de micro-cortes de 1 trama:** Se eliminan las tramas sonoras aisladas entre dos silencios (`0, f0, 0 -> 0`) y se interpolan los huecos de una sola trama sorda en medio de un tramo sonoro (`f0_1, 0, f0_2 -> (f0_1 + f0_2)/2`).
    > 2. **Corrección de errores de octava (2f0 o f0/2):** Si una trama activa salta por encima de 1.75x o cae por debajo de 0.60\times respecto a sus tramas vecinas activas, se corrige multiplicando por 0.5 o 2.0 respectivamente, reduciendo los errores gruesos al **1.83 %**.
    > 3. **Filtro de mediana adaptativo (longitud 5 en interior, 3 en bordes):** Se aplica mediana de 5 muestras cuando las 5 tramas consecutivas son sonoras, y de 3 muestras en los extremos de segmento sonoro, suavizando el contorno sin erosionar las transiciones:
    >
    > ```cpp
    > if (f0.size() >= 5) {
    >   // 1. Eliminar picos sonoros aislados de 1 trama y micro-cortes de 1 trama
    >   vector<float> f0_clean = f0;
    >   for (size_t i = 1; i + 1 < f0.size(); ++i) {
    >     if (f0[i] > 0.0F && f0[i - 1] == 0.0F && f0[i + 1] == 0.0F) {
    >       f0_clean[i] = 0.0F;
    >     } else if (f0[i] == 0.0F && f0[i - 1] > 0.0F && f0[i + 1] > 0.0F) {
    >       f0_clean[i] = 0.5F * (f0[i - 1] + f0[i + 1]);
    >     }
    >   }
    >   f0 = f0_clean;
    >
    >   // 2. Corrección de saltos de octava (2*f0 o f0/2) al inicio, centro y final de segmentos sonoros
    >   for (size_t i = 1; i + 1 < f0.size(); ++i) {
    >     if (f0[i] > 0.0F) {
    >       float ref = 0.0F;
    >       if (f0[i - 1] > 0.0F && f0[i + 1] > 0.0F)
    >         ref = 0.5F * (f0[i - 1] + f0[i + 1]);
    >       else if (f0[i - 1] > 0.0F)
    >         ref = f0[i - 1];
    >       else if (f0[i + 1] > 0.0F)
    >         ref = f0[i + 1];
    >
    >       if (ref > 0.0F) {
    >         if (f0[i] > 1.75F * ref)
    >           f0[i] *= 0.5F;
    >         else if (f0[i] < 0.60F * ref)
    >           f0[i] *= 2.0F;
    >       }
    >     }
    >   }
    >
    >   // 3. Filtro de mediana adaptativo (5 muestras en el centro, 3 en los bordes de segmento sonor)
    >   vector<float> f0_filt = f0;
    >   for (size_t i = 2; i + 2 < f0.size(); ++i) {
    >     if (f0[i] > 0.0F && f0[i - 2] > 0.0F && f0[i - 1] > 0.0F && f0[i + 1] > 0.0F && f0[i + 2] > 0.0F) {
    >       float w[5] = {f0[i - 2], f0[i - 1], f0[i], f0[i + 1], f0[i + 2]};
    >       std::sort(w, w + 5);
    >       f0_filt[i] = w[2];
    >     } else if (f0[i] > 0.0F && f0[i - 1] > 0.0F && f0[i + 1] > 0.0F) {
    >       float w[3] = {f0[i - 1], f0[i], f0[i + 1]};
    >       std::sort(w, w + 3);
    >       f0_filt[i] = w[1];
    >     }
    >   }
    >   f0 = f0_filt;
    > }
    > ```
    >
    > ---
    >
    > ### 2. Estudio experimental de parámetros
    >
    > Para justificar la elección final de los parámetros del estimador, se evaluó sistemáticamente sobre toda la base de datos `pitch_db/train` (11.200 tramas) el impacto de distintas configuraciones y valores del umbral `--rmaxnorm`:
    >
    > | Configuración / Umbral `--rmaxnorm` | Unvoiced as voiced | Voiced as unvoiced | Gross voiced errors | MSE fine | **TOTAL** |
    > | :--- | :---: | :---: | :---: | :---: | :---: |
    > | Preprocesado con *center clipping* (`0.42`) | 1.63 % | 36.99 % | 0.80 % | 2.62 % | **80.13 %** |
    > | Preprocesado con filtro paso bajo IIR (`0.50`) | 7.95 % | 5.15 % | 2.59 % | 2.61 % | **89.79 %** |
    > | Autocorrelación no sesgada N/(N-l) (`0.55`) | 5.37 % | 6.33 % | 5.16 % | 2.74 % | **90.35 %** |
    > | **Sistema final (`RECT` + DC + Mediana 5/3) con `th = 0.45`** | 5.31 % | 7.05 % | 2.30 % | 2.72 % | **90.66 %** |
    > | **Sistema final (`RECT` + DC + Mediana 5/3) con `th = 0.47`** | 4.68 % | 8.13 % | 2.07 % | 2.63 % | **90.74 %** |
    > | **Sistema final (`RECT` + DC + Mediana 5/3) con `th = 0.49`** | **4.09 %** | **9.29 %** | **1.83 %** | **2.54 %** | **90.80 %** |
    >
    > Como se aprecia en la tabla, a medida que subimos `--rmaxnorm` de `0.45` a `0.49` se reducen los falsos positivos (`Unvoiced as voiced` baja del 5.31 % al 4.09 %) y los errores gruesos (del 2.30 % al 1.83 %), alcanzando el máximo global del **90.80 %** en `--rmaxnorm 0.49`.

  Encontrará más información acerca de estas técnicas en las [Transparencias del Curso](https://atenea.upc.edu/pluginfile.php/2908770/mod_resource/content/3/2b_PS%20Techniques.pdf)
  y en [Spoken Language Processing](https://discovery.upc.edu/iii/encore/record/C__Rb1233593?lang=cat).
  También encontrará más información en los anexos del enunciado de esta práctica.

  Incluya, a continuación, una explicación de las técnicas incorporadas al estimador. Se valorará la
  inclusión de gráficas, tablas, código o cualquier otra cosa que ayude a comprender el trabajo realizado.

  También se valorará la realización de un estudio de los parámetros involucrados. Por ejemplo, si se opta
  por implementar el filtro de mediana, se valorará el análisis de los resultados obtenidos en función de
  la longitud del filtro.
   

## Optimizació adicional de l'estimador — 07/12/2026

> **Versió anterior conservada a l'historial:** el 90,80 % documentat més amunt correspon a la configuració de partida (`RECT`, rang 50–500 Hz, llindar d'autocorrelació `0.49`, llindar de potència `−34 dB`). Aquesta secció registra una **nova configuració**; no s'han d'atribuir els resultats antics al codi nou.

### Motivació i canvis

S'ha fet una cerca iterativa de configuracions sobre els 50 enregistraments d'entrenament (11.200 trames), compilant el programa C++ i executant el `pitch_evaluate` original després de cada variant. La puntuació real depèn també de la ponderació dels errors grossos i de l'error fi, de manera que no és suficient minimitzar un únic indicador.

S'han provat canvis en la finestra (RECT/Hamming), autocorrelació normalitzada, elecció del primer pic local, límits de freqüència, llindars de decisió sonor/sord, marge del criteri secundari, correcció d'octava i tractament de l'energia. La finestra de Hamming, la normalització de l'autocorrelació i el primer pic local no han millorat el resultat de partida quan s'han provat individualment.

La configuració proposada manté l'algorisme original i modifica només tres valors:

1. Rang de cerca del pitch: **50–350 Hz**, anteriorment 50–500 Hz. Redueix candidats harmònics incorrectes i errors grossos en els audios coneguts, però **pot perjudicar veus amb F0 real superior a 350 Hz**.
2. Llindar d'autocorrelació principal `--rmaxnorm`: **0.46** per defecte, anteriorment `0.49`. Recupera trames sonores amb periodicitat més feble, amb el compromís d'acceptar algun soroll addicional.
3. Llindar mínim de potència: **−19 dB**, anteriorment `−34 dB`. Redueix falses deteccions sonores de baixa energia. El valor és dependent de l'escala del senyal i no garanteix el mateix rendiment en enregistraments de nivells diferents.

### Resultats del mateix avaluador

| Configuració | Sordes → sonores | Sonores → sordes | Errors grossos F0 | Error fi RMS | **TOTAL** |
|---|---:|---:|---:|---:|---:|
| Original | 4,09 % | 9,29 % | 1,83 % | 2,54 % | **90,80 %** |
| Rang 50–350 Hz; llindar 0.46; potència −27 dB | 4,26 % | 7,89 % | 1,25 % | 2,68 % | **91,22 %** |
| Rang 50–350 Hz; llindar 0.46; potència −18 dB | 3,48 % | 8,57 % | 1,24 % | 2,61 % | **91,52 %** |
| **Seleccionada:** rang 50–350 Hz; llindar 0.46; potència −19 dB | **vegeu informe de validació** | | | | **91,53 %** |

La configuració seleccionada ha incrementat el score en **0,73 punts percentuals** respecte de la versió original al conjunt de 50 arxius coneguts. La millora és modesta i no s'ha de confondre amb una garantia sobre el test cec.

### Revisió de robustesa de volum (important per al test cec)

La configuració amb `pot < −19 dB` sense normalització obtenia un 91,53 % sobre els audios coneguts, però era sensible al nivell d'enregistrament. Per avaluar-ho s'han reescalat els mateixos WAV originals, sense modificar-ne les etiquetes de referència (`.f0ref`). El resultat és un **test de robustesa a l'amplitud**, no una validació en enregistraments independents:

| Amplitud dels WAV | Estimador de partida | Optimitzat sense normalització | **Proposta robusta (RMS = 0,027)** |
|---|---:|---:|---:|
| 100 % | 90,80 % | 91,53 % | **91,49 %** |
| 50 % | 90,99 % | 91,15 % | **91,49 %** |
| 25 % | 91,03 % | 85,36 % | **91,49 %** |

**Decisió de disseny:** incorporar una normalització del RMS global de cada fitxer a `0.027`, després d'eliminar el valor DC i abans de segmentar la senyal. S'evita amplificar fitxers pràcticament silenciosos (`RMS < 0.0001`) i es limita el factor de guany a 20 per motius de seguretat numèrica. La normalització no modifica la periodicitat acústica; les condicions energètiques per trama queden referides a un nivell normalitzat.

En aquesta etapa es va seleccionar la **versió robusta amb normalització RMS (91,49 %)** com a base per continuar els experiments. La diferència de 0,04 punts respecte al millor valor aparent no normalitzat es compensava amb una robustesa molt millor davant canvis de volum. **Aquesta no és la versió definitiva del lliurament:** més endavant es va eliminar el filtre final de mediana i es va arribar al **91,62 %**, que és la configuració final recomanada i inclosa en aquest repositori (vegeu les seccions «Segona ronda» i «Experiment final»). Encara poden existir diferències en el test ocult (timbre, veu molt aguda, soroll de fons o condicions d'enregistrament) que no hem pogut verificar.

### Validesa dels resultats

Els paràmetres s'han escollit explorant el conjunt `train`, de manera que **les puntuacions sobre aquest conjunt són optimistes** i no constitueixen una validació externa independent. Les comparacions per gravació, per grups `rl/sb` o per subconjunts interns serveixen com a comprovacions de robustesa, però no eliminen el biaix derivat d'haver seleccionat les variants sobre els mateixos fitxers. La prova definitiva és l'avaluació cega de l'assignatura.

En aquesta etapa es mantenien les trames de 30 ms, el desplaçament de 15 ms, l'eliminació de DC i el postprocessament anterior; es modificaven el rang de cerca, els llindars i la normalització RMS. Posteriorment, la versió definitiva va eliminar també el filtre de mediana, tal com es documenta més avall. S'ha de comprovar `make release` a l'entorn de desenvolupament/entrega abans del `pull request`.

---

Evaluación *ciega* del estimador
-------------------------------

Antes de realizar el *pull request* debe asegurarse de que su repositorio contiene los ficheros necesarios
para compilar los programas correctamente ejecutando `make release`.

Con los ejecutables construidos de esta manera, los profesores de la asignatura procederán a evaluar el
estimador con la parte de test de la base de datos (desconocida para los alumnos). Una parte importante de
la nota de la práctica recaerá en el resultado de esta evaluación.

## Experiment addicional: suprimir la mediana (versió 2)

Després d'obtenir un 91,49 % amb normalització RMS, hem comparat canvis senzills i compatibles amb la teoria de l'assignatura: límits de cerca de F0, umbrals, finestres, normalització de l'autocorrelació, selecció de màxims locals i postprocessament. Diverses alternatives no van superar el sistema de referència de manera consistent.

La modificació incorporada en aquesta versió és **prescindir del filtre final de mediana (3/5 trames)**, però conservar el tractament dels pics aïllats, l'emplenament de microtalls i la correcció dels salts d'octava. La mediana podia substituir valors correctes del pitch per una freqüència veïna i incrementar l'error fi.

| Mètrica | Base robusta | Sense mediana (v2) |
|---|---:|---:|
| Score total (50 WAV) | **91,49 %** | **91,62 %** |
| Sordes classificades com a sonores | 253 / 7045 (3,59 %) | 253 / 7045 (3,59 %) |
| Sonores classificades com a sordes | 351 / 4155 (8,45 %) | 351 / 4155 (8,45 %) |
| Errors grossos de pitch | 47 / 3804 (1,24 %) | 48 / 3804 (1,26 %) |
| Error fi RMS | 2,62 % | 2,47 % |
| Score `rl` | 90,39 % | 90,58 % |
| Score `sb` | 92,38 % | 92,45 % |

S'ha fet una comprovació amb fitxers separats en un grup d'ajust i un altre de comprovació, mantenint-hi enregistraments dels dos grups de veu. La puntuació aproximada passa de 91,47 % a 91,61 % en ajust i de 91,47 % a 91,55 % en comprovació. **Això no és una validació independent de debò:** la selecció inicial dels paràmetres ja s'havia realitzat explorant el conjunt de 50 fitxers. S'ha de considerar una comprovació interna, no una estimació fiable del rendiment en el test ocult.

La puntuació de la v2 es manté en 91,62 % quan la mateixa base d'àudio es reescala al 25 %, 50 % i 150 % de l'amplitud original, gràcies a la normalització RMS prèvia. Aquest assaig no verifica generalització davant altres parlants, soroll o enregistraments.

**Decisió:** s'incorpora la versió sense mediana per la reducció de l'error fi i la petita millora consistent en `rl` i `sb`. Com que la diferència total és de només 0,13 punts percentuals, és recomanable conservar també la base robusta per poder tornar-hi si el rendiment amb dades independents empitjora.


## Experiment final: continuïtat sonor/sord (versió de lliurament)

S'ha dut a terme una darrera ronda de **41 variants** de postprocessament, sense introduir mètodes fora del contingut de processament de veu treballat a classe. Les proves han estudiat l'ompliment de buits de dues trames, l'eliminació de segments sonors curts, l'extensió de fronteres sonores, la correcció local de salts d'octava i el suavitzat selectiu del pitch.

| Variant | Score als 50 WAV coneguts |
|---|---:|
| **V2, sense mediana (seleccionada)** | **91,62 %** |
| Omplir dos fotogrames sords entre trames sonores semblants | 91,67 % |
| Eliminar parelles sonores aïllades | 91,31 % |
| Estendre l'inici de segments sonors | 89,49–89,81 % |
| Estendre el final de segments sonors | 90,26–90,52 % |
| Suavitzat selectiu del pitch | 91,60–91,61 % |

Tot i que l'ompliment de buits de dues trames arriba al 91,67 %, en el subconjunt intern de comprovació baixa del **91,55 % (V2)** al **91,34 % (variant)**; per tant, s'ha descartat. Aquest subconjunt **no és un test independent**: els fitxers provenen del mateix conjunt utilitzat per optimitzar versions prèvies. La prova només ens ajuda a detectar regles massa adaptades a certes gravacions, no permet predir el rendiment de la prova cega.

**Decisió final:** es manté el codi funcional de la V2, amb normalització RMS global, cerca de F0 entre 50 i 350 Hz, llindar 0,46, tractament de pics i buits d'una trama i correcció de salts d'octava, **sense filtre de mediana**. Aquesta combinació és simple, reproduïble i ha estat més estable que les regles addicionals provades. No es pot garantir la puntuació sobre enregistraments desconeguts; en particular, cal tenir present la limitació de F0 màxima de 350 Hz per a veus molt agudes.

La versió final no requereix canvis addicionals d'algorisme. Abans del lliurament cal verificar `make release` a la màquina configurada per a la pràctica, comprovar l'executable amb un WAV de prova i assegurar que el repositori conté només els fitxers necessaris.
