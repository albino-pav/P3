PAV - P3: estimación de pitch
=============================

Esta práctica se distribuye a través del repositorio GitHub [Práctica 3](https://github.com/albino-pav/P3).
Siga las instrucciones de la [Práctica 2](https://github.com/albino-pav/P2) para realizar un `fork` de la
misma y distribuir copias locales (*clones*) del mismo a los distintos integrantes del grupo de prácticas.

Ejercicios básicos
------------------

- Complete el código de los ficheros necesarios para realizar la estimación de pitch usando el programa `get_pitch`.

   * Complete el cálculo de la autocorrelación e inserte a continuación el código correspondiente.


    > Para calcular la autocorrelación de cada trama $x[n]$ de longitud $N$, se ha implementado el siguiente bucle en el método `PitchAnalyzer::autocorrelation` (`src/get_pitch/pitch_analyzer.cpp`):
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
    >
    > Se utiliza la expresión $r[l] = \sum_{n=0}^{N-1-l} x[n]\cdot x[n+l]$, sin dividir por el número de parejas de muestras solapadas. Por tanto, corresponde a una estimación sesgada de la autocorrelación en la que el número de productos disminuye a medida que aumenta el retardo, lo que preserva el decaimiento natural de la amplitud de los picos y evita falsos máximos secundarios en los extremos de la ventana. Además, se incluye la protección if (r[0] == 0.0F) r[0] = 1e-10; para evitar divisiones por cero al normalizar (r[l]/r[0]) o indeterminaciones al calcular la potencia logarítmica en tramas de silencio absoluto. 
  
   * Inserte una gŕafica donde, en un *subplot*, se vea con claridad la señal temporal de un segmento de
     unos 30 ms de un fonema sonoro y su periodo de pitch; y, en otro *subplot*, se vea con claridad la
	 autocorrelación de la señal y la posición del primer máximo secundario.

	 NOTA: es más que probable que tenga que usar Python, Octave/MATLAB u otro programa semejante para
	 hacerlo. Se valorará la utilización de la biblioteca matplotlib de Python.

    > En la siguiente gráfica, generada en Python mediante matplotlib, se analiza un segmento de 30 ms extraído de un fonema sonoro del fichero `rl012.wav` ($f_s = 20\text{ kHz}$):
    > * **Subplot superior (dominio temporal):** Se observa claramente la estructura periódica propia de la vibración de las cuerdas vocales, con un periodo fundamental $T_0 = 7.20\text{ ms}$ ($f_0 \approx 138.9\text{ Hz}$).
    > * **Subplot inferior (autocorrelación normalizada):** Se representa $r[l]/r[0]$ en función del retardo, destacando el máximo secundario en el retardo $\text{lag} = 144\text{ muestras}$ ($7.20\text{ ms}$), coincidente con el periodo de pitch de la señal.
    >
    >
    > ![Señal temporal y autocorrelación de un segmento sonoro](img/grafica_pitch_30ms.png)

   * Determine el mejor candidato para el periodo de pitch localizando el primer máximo secundario de la autocorrelación. Inserte a continuación el código correspondiente.


    > En el método PitchAnalyzer::compute_pitch (src/get_pitch/pitch_analyzer.cpp), se ha implementado mediante std::max_element la búsqueda del máximo secundario dentro del intervalo de frecuencias permitido (50–350 Hz, acotado por [npitch_min, npitch_max]):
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
    > Dado que la autocorrelación alcanza siempre su máximo absoluto en el origen ($l = 0$), acotamos la búsqueda al intervalo [npitch_min, npitch_max] correspondiente al rango $50\text{--}350\text{ Hz}$. Asimismo, al trabajar con tiempo discreto, un error de $\pm 1$ muestra en voces agudas introduce desviaciones significativas en frecuencia; mediante la interpolación parabólica con $r[\text{lag}-1]$, $r[\text{lag}]$ y $r[\text{lag}+1]$ se estima la posición continua del pico y se reduce directamente el error fino (MSE of fine errors).

  * Implemente la regla de decisión sonoro o sordo e inserte el código correspondiente.

    > En el método PitchAnalyzer::unvoiced (src/get_pitch/pitch_analyzer.cpp), se ha implementado una regla combinada que evalúa conjuntamente la potencia de la trama (pot), la autocorrelación normalizada a retardo 1 (r1norm) y el máximo secundario normalizado (rmaxnorn):
    >
    > ```cpp
    > bool PitchAnalyzer::unvoiced(float pot, float r1norm, float rmaxnorm) const {
    >   // 1. Silencio o ruido de fondo de baja potencia (tras normalización RMS)
    >   if (pot < -19.0F)
    >     return true;
    >
    >   // 2. Pico de autocorrelación claramente periódico
    >   if (rmaxnorm > this->rmaxnorm_threshold)
    >     return false;
    >
    >   // 3. Recuperación de tramas sonoras de voz grave con alta correlación y energía significativa
    >   if (rmaxnorm > (this->rmaxnorm_threshold - 0.08F) && r1norm > 0.88F && pot > -24.0F)
    >     return false;
    >
    >   return true;
    > }
    > ```
    >
    > Con un único umbral sobre rmaxnorm (que alcanzaba un 84.09 % global), los silencios con ruido espurio generaban falsos positivos y las transiciones vocales débiles se perdían. Con esta regla de tres pasos descartamos directamente cualquier trama con potencia inferior a $-19\text{ dB}$, aceptamos las tramas claramente periódicas (rmaxnorm > 0.46) y rescatamos las tramas sonoras de transición que, aun estando ligeramente por debajo del umbral principal, mantienen una energía elevada ($>-24\text{ dB}$) y una fuerte correlación entre muestras consecutivas (r1norm > 0.88).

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

	    Recuerde configurar los paneles de datos para que el desplazamiento de ventana sea el adecuado, que en esta práctica es de 15 ms.

    > Al visualizar en `wavesurfer` (con desplazamiento de ventana ajustado a 15 ms) las distintas características acústicas junto al contorno de pitch de referencia, se observa claramente cómo se comportan en cada tipo de segmento:
    > * **Tramos sonoros (vocales y consonantes sonoras):** La potencia (pot) se mantiene alta, r1norm toma valores elevados (cercanos a $0.85\text{--}0.98$, reflejando el predominio de baja frecuencia) y rmaxnorm presenta picos estables por encima de $0.45\text{--}0.50$.
    > * **Tramos sordos (fricativas como /s/, /f/) y silencios:** En los silencios pot cae por debajo de $-35\text{ dB}$. En las fricativas sordas la potencia puede ser moderada, pero tanto r1norm como rmaxnorm caen bruscamente por la ausencia de periodicidad (y la tasa de cruces por cero es muy alta, aunque combinar pot, r1norm y rmaxnorm resulta suficiente para discriminarlas sin necesidad de añadir ZCR).
    >
    > ![Análisis en WaveSurfer de potencia, r1norm y rmaxnorm](img/wavesurfer_features.png)

      - Use el estimador de pitch implementado en el programa `wavesurfer` en una señal de prueba y compare
	    su resultado con el obtenido por la mejor versión de su propio sistema. Inserte una gráfica
		ilustrativa del resultado de ambos estimadores.

        Tenga en cuenta que `wavesurfer` usa un desplazamiento de ventana que no tiene por qué coincidir
        con el de su programa. Ajústelo convenientemente para realizar la comparación.
     
		Aunque puede usar el propio Wavesurfer para obtener la representación, se valorará
	 	el uso de alternativas de mayor calidad (particularmente Python).

    > En la siguiente gráfica se compara el contorno de pitch estimado por la versión final de nuestro programa get_pitch (`--rmaxnorm 0.46`, rango $50\text{--}350\text{ Hz}$, normalización RMS y corrección de octava sin filtro de mediana) frente al contorno extraído por el estimador de `wavesurfer` (configurado igualmente con desplazamiento de trama de 15 ms) y la referencia *ground truth* (`.f0ref`):
    >
    > ![Comparación entre el estimador de WaveSurfer y get_pitch](img/comparacion_wavesurfer.png)
    >
    > Se observa una gran precisión respecto a .f0ref en casi todos los segmentos sonoros, salvo un salto de octava puntual al final del tercer tramo ($t \approx 0.77\text{ s}$, ~240 Hz frente a 120 Hz), un error grueso poco frecuente (1.26 % global) al prescindir del filtro de mediana final.
  

  * Optimice los parámetros de su sistema de estimación de pitch e inserte una tabla con las tasas de error
    y el *score* TOTAL proporcionados por `pitch_evaluate` en la evaluación de la base de datos 
	`pitch_db/train`..

    > Tras optimizar las reglas de sonoridad, el preprocesado (eliminación de DC y normalización RMS global), el rango de búsqueda ($50\text{--}350\text{ Hz}$) y el postprocesado sobre los 50 ficheros de `pitch_db/train` (11.200 tramas: 7.045 sordas y 4.155 sonoras), se alcanzó una puntuación total del **91.62 %** con **`--rmaxnorm 0.46`** (frente al 84.09 % de la versión inicial):
    >
    > | Métrica de evaluación (`pitch_evaluate`) | Versión inicial (`th=0.40`) | Versión final (`th=0.46`) |
    > | :--- | :---: | :---: |
    > | **Unvoiced frames as voiced** | ~10.8 % | `253 / 7045` (**3.59 %**) |
    > | **Voiced frames as unvoiced** | ~15.4 % | `351 / 4155` (**8.45 %**) |
    > | **Gross voiced errors (+20.00 %)** | ~2.9 % | `48 / 3804` (**1.26 %**) |
    > | **MSE of fine errors** | ~3.2 % | **2.47 %** |
    > | **Puntuación TOTAL** | **84.09 %** | **91.62 %** |

Ejercicios de ampliación
------------------------

- Usando la librería `docopt_cpp`, modifique el fichero `get_pitch.cpp` para incorporar los parámetros del
  estimador a los argumentos de la línea de comandos.
  
  Esta técnica le resultará especialmente útil para optimizar los parámetros del estimador. Recuerde que
  una parte importante de la evaluación recaerá en el resultado obtenido en la estimación de pitch en la
  base de datos.

    > Se ha modificado la cadena `USAGE` y la lectura de argumentos en `src/get_pitch/get_pitch.cpp` para incorporar la opción `-m, --rmaxnorm FLOAT` con valor por defecto `0.46`:
    >
    > ```cpp
    > Options:
    >     -m, --rmaxnorm FLOAT   Llindar per a decisió/sord [default: 0.46]
    >     -h, --help  Show this screen
    >     --version   Show the version of the project
    > ```
    >
    > ```cpp
    > float rmaxnorm_threshold = stof(args["--rmaxnorm"].asString());
    > PitchAnalyzer analyzer(n_len, rate, PitchAnalyzer::RECT, 50, 350, rmaxnorm_threshold);
    > ```

    * Inserte un *pantallazo* en el que se vea el mensaje de ayuda del programa y un ejemplo de utilización
      con los argumentos añadidos.

    > En la siguiente captura se muestra la salida de `get_pitch --help` junto con una ejecución de ejemplo especificando el umbral mediante `-m` / `--rmaxnorm`:
    >
    > ![Ayuda y ejemplo de ejecución de get_pitch con docopt](img/pantallazo_docopt.png)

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

    > ### 1. Técnicas incorporadas en el estimador final
    >
    > Además de la **interpolación parabólica**, el ajuste del **rango de búsqueda a $50\text{--}350\text{ Hz}$** (que evita candidatos subarmónicos en voces graves) y la **regla combinada sonoro/sordo** (pot < -19 dB, rmaxnorm > 0.46 y rescate con r1norm > 0.88), se han incorporado mejoras específicas en el preprocesado y el postprocesado de src/get_pitch/get_pitch.cpp:
    >
    > #### A. Preprocesado: Eliminación de componente continua (DC) y normalización RMS global
    > Antes de segmentar la señal en tramas, se sustrae el valor medio (DC) y se normaliza el nivel RMS global del fichero a 0.027 ($\approx -31.4\text{ dBFS}$). De este modo, el umbral energético por trama (pot < -19 dB) es invariante frente a variaciones de ganancia o volumen de grabación, evitando amplificar silencios puros (rms <= 0.0001) y acotando la ganancia máxima a 20.0:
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
    >
    > if (!x.empty()) {
    >   double en = 0.0;
    >   for (float sample : x) en += double(sample) * sample;
    >   double rms = sqrt(en / x.size());
    >   const double target_rms = 0.027;
    >   if (rms > 0.0001) {
    >     double gain = std::min(20.0, target_rms / rms);
    >     for (float &sample : x) sample = float(sample * gain);
    >   }
    > }
    > ```
    >
    > #### B. Postprocesado: Eliminación de picos aislados, micro-cortes y corrección de octava
    > Sobre el contorno estimado `f0` se aplica un postprocesado en dos fases:
    > 1. **Limpieza de transiciones espurias de 1 trama:** Se suprimen tramas sonoras aisladas rodeadas de silencio y se interpolan linealmente los micro-cortes sordos de una sola trama entre dos tramas sonoras continuas.
    > 2. **Corrección local de saltos de octava:** Si una trama sonora presenta una frecuencia aproximadamente doble ($>1.75\times$) o mitad ($<0.58\times$) respecto a sus tramas vecinas estables, se corrige multiplicando o dividiendo por $2$.
    >
    > Tras realizar ensayos comparativos, se optó por **no aplicar un filtro de mediana final** (de 3 o 5 tramas), ya que suavizaba variaciones rápidas reales de entonación e incrementaba el error fino (MSE of fine errors pasaba de `2.47 %` a `2.62 %`).
    >
    > ---
    >
    > ### 2. Estudio experimental de parámetros y validación
    >
    > Para justificar cada decisión de diseño, se evaluaron sistemáticamente distintas técnicas y combinaciones de parámetros sobre los 50 ficheros de `pitch_db/train` (11.200 tramas):
    >
    > | Configuración evaluada | Unvoiced as voiced | Voiced as unvoiced | Gross voiced errors | MSE fine | **TOTAL** |
    > | :--- | :---: | :---: | :---: | :---: | :---: |
    > | Preprocesado con *center clipping* (`th=0.42`) | 1.63 % | 36.99 % | 0.80 % | 2.62 % | **80.13 %** |
    > | Preprocesado con filtro paso bajo IIR (`th=0.50`) | 7.95 % | 5.15 % | 2.59 % | 2.61 % | **89.79 %** |
    > | Autocorrelación no sesgada $N/(N-l)$ (`th=0.55`) | 5.37 % | 6.33 % | 5.16 % | 2.74 % | **90.35 %** |
    > | Base inicial ($50\text{--}500\text{ Hz}$, `pot < -34 dB`, `th=0.49`, con mediana) | 4.09 % | 9.29 % | 1.83 % | 2.54 % | **90.80 %** |
    > | Rango $50\text{--}350\text{ Hz}$, `pot < -19 dB`, `th=0.46`, con RMS y mediana | 3.59 % | 8.45 % | 1.24 % | 2.62 % | **91.49 %** |
    > | **Configuración final ($50\text{--}350\text{ Hz}$, `pot < -19 dB`, `th=0.46`, con RMS, sin mediana)** | **3.59 %** | **8.45 %** | **1.26 %** | **2.47 %** | **91.62 %** |
    >
    > #### Robustez frente a variaciones de amplitud (volumen)
    > Para verificar que el umbral energético `pot < -19 dB` no degrada el rendimiento ante grabaciones con distinto nivel de entrada en el test ciego, se reescalaron los audios de entrenamiento al 25 %, 50 %, 100 % y 150 % de su amplitud original:
    >
    > | Amplitud de entrada | Estimador sin normalización RMS | **Estimador final con normalización RMS (`0.027`)** |
    > | :--- | :---: | :---: |
    > | **25 %** | 85.36 % | **91.62 %** |
    > | **50 %** | 91.15 % | **91.62 %** |
    > | **100 %** | 91.53 % | **91.62 %** |
    > | **150 %** | 91.41 % | **91.62 %** |
    >
    > Gracias a la normalización RMS previa, el estimador mantiene exactamente el **91.62 %** en todo el rango de amplitudes evaluado.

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
