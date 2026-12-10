PAV - P3: estimación de pitch
=============================

## Beatriz Riera i Falgars Pegueroles

Esta práctica se distribuye a través del repositorio GitHub [Práctica 3](https://github.com/albino-pav/P3).
Siga las instrucciones de la [Práctica 2](https://github.com/albino-pav/P2) para realizar un `fork` de la
misma y distribuir copias locales (*clones*) del mismo a los distintos integrantes del grupo de prácticas.

Recuerde realizar el *pull request* al repositorio original una vez completada la práctica.

Ejercicios básicos
------------------

- Complete el código de los ficheros necesarios para realizar la estimación de pitch usando el programa
  `get_pitch`.

   * Complete el cálculo de la autocorrelación e inserte a continuación el código correspondiente.

     Hem completat `PitchAnalyzer::autocorrelation` a [`src/get_pitch/pitch_analyzer.cpp`](src/get_pitch/pitch_analyzer.cpp) normalitzant pel nombre de mostres $N$ de la trama perquè $r[0]$ representi la potència mitjana lineal i es pugui convertir directament a dB:

     ```cpp
     void PitchAnalyzer::autocorrelation(const vector<float> &x, vector<float> &r) const {
       const unsigned int N = x.size();
       for (unsigned int l = 0; l < r.size(); ++l) {
         r[l] = 0.0F;
         for (unsigned int n = 0; n < N - l; ++n) {
           r[l] += x[n] * x[n + l];
         }
         r[l] /= static_cast<float>(N);
       }

       if (r[0] == 0.0F) // to avoid log() and divide by zero
         r[0] = 1e-10F;
     }
     ```

     També hem implementat la finestra de Hamming a `PitchAnalyzer::set_window`:

     ```cpp
     case HAMMING:
       if (frameLen == 1) {
         window[0] = 1.0F;
       } else {
         for (unsigned int n = 0; n < frameLen; ++n) {
           window[n] = 0.54F - 0.46F * cosf(2.0F * static_cast<float>(M_PI) * n / (frameLen - 1));
         }
       }
       break;
     ```

   * Inserte una gŕafica donde, en un *subplot*, se vea con claridad la señal temporal de un segmento de
     unos 30 ms de un fonema sonoro y su periodo de pitch; y, en otro *subplot*, se vea con claridad la
	 autocorrelación de la señal y la posición del primer máximo secundario.

	 NOTA: es más que probable que tenga que usar Python, Octave/MATLAB u otro programa semejante para
	 hacerlo. Se valorará la utilización de la biblioteca matplotlib de Python.

     Hem generat la gràfica mitjançant Python (`matplotlib`) amb [`scripts/generate_plots.py`](scripts/generate_plots.py) sobre un segment sonor de 30 ms de `prueba.wav` (a $t = 0.773\text{ s}$). Al primer *subplot* hi marquem els períodes de pitch ($T_0 = 3.40\text{ ms}$, $F_0 = 294.1\text{ Hz}$) i al segon l'autocorrelació normalitzada amb el primer màxim secundari a `lag = 68` mostres:

     ![Segment sonor de 30 ms i autocorrelació](img/grafica_pitch.png)

   * Determine el mejor candidato para el periodo de pitch localizando el primer máximo secundario de la
     autocorrelación. Inserte a continuación el código correspondiente.

     Iniciem la cerca a partir del màxim entre `npitch_min` ($500\text{ Hz}$) i el primer pas per negatiu de l'autocorrelació, fins a `npitch_max` ($50\text{ Hz}$, sense superar `frameLen / 2`):

     ```cpp
     unsigned int start_lag = npitch_min;
     for (unsigned int i = 1; i < npitch_max; ++i) {
       if (r_lag[i] < 0.0F) {
         if (i > start_lag)
           start_lag = i;
         break;
       }
     }
     if (start_lag >= npitch_max)
       start_lag = npitch_min;

     vector<float>::const_iterator iRMax = max_element(r_lag.begin() + start_lag, r_lag.begin() + npitch_max);
     lag = static_cast<unsigned int>(iRMax - r_lag.begin());
     ```

   * Implemente la regla de decisión sonoro o sordo e inserte el código correspondiente.

     Hem implementat `PitchAnalyzer::unvoiced` combinant potència (`pot`), autocorrelació a retard 1 (`r1norm`), màxim secundari normalitzat (`rmaxnorm`) i taxa de creuaments per zero (`zcr`):

     ```cpp
     bool PitchAnalyzer::unvoiced(float pot, float r1norm, float rmaxnorm, float zcr) const {
       if (pot < pot_threshold)
         return true;
       if (r1norm < r1norm_threshold || rmaxnorm < rmaxnorm_threshold)
         return true;
       if (zcr > zcr_threshold)
         return true;
       return false;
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

        Hem representat a continuació la referència de `wavesurfer` (`prueba.f0ref`) juntament amb l'evolució temporal (desplaçament de 15 ms) de `pot`, `r1norm`, `rmaxnorm` i `ZCR` sobre `prueba.wav`, indicant els llindars òptims:

        ![Estimació de pitch i criteris de sonoritat](img/grafica_completa_sonoritat.png)

        Observem que en silencis la potència cau per sota de $-60\text{ dB}$ (descartada amb `pot < -50 dB`), en segments sonors `rmaxnorm` supera àmpliament el llindar de $0.33$, i en fricatives sordes la `ZCR` fa pics per sobre de $0.25\text{–}0.50$ que queden filtrats pel llindar `zcr > 0.12`.

      - Use el estimador de pitch implementado en el programa `wavesurfer` en una señal de prueba y compare
	    su resultado con el obtenido por la mejor versión de su propio sistema. Inserte una gráfica
		ilustrativa del resultado de ambos estimadores.

        Tenga en cuenta que `wavesurfer` usa un desplazamiento de ventana que no tiene por qué coincidir
        con el de su programa. Ajústelo convenientemente para realizar la comparación.
     
		Aunque puede usar el propio Wavesurfer para obtener la representación, se valorará
	 	el uso de alternativas de mayor calidad (particularmente Python).

        Hem generat amb `matplotlib` la comparativa directa entre la referència de `wavesurfer` (`prueba.f0ref`) i la nostra millor versió de `get_pitch` sobre `prueba.wav` (amb desplaçament de 15 ms en tots dos casos), on apreciem un seguiment molt fidel del contorn de $F_0$ sense *gross errors*:

        ![Comparativa d'estimadors de pitch](img/grafica_comparativa_pitch.png)
  
  * Optimice los parámetros de su sistema de estimación de pitch e inserte una tabla con las tasas de error
    y el *score* TOTAL proporcionados por `pitch_evaluate` en la evaluación de la base de datos 
	`pitch_db/train`..

    Partint de la configuració bàsica inicial (finestra rectangular i només `rmaxnorm = 0.45`), hem incorporat la finestra de Hamming i hem optimitzat els llindars de decisió sonor/sord (`pot = -50 dB`, `r1norm = 0.30`, `rmaxnorm = 0.35`) sobre les **11.200 trames** (7.045 unvoiced + 4.155 voiced) de `pitch_db/train`:

    | Configuració | Unvoiced as voiced | Voiced as unvoiced | Gross errors (+20%) | MSE errors fins | **TOTAL SCORE** |
    | :--- | :---: | :---: | :---: | :---: | :---: |
    | Bàsic inicial (`rect`, només `rmaxnorm=0.45`) | 391/7045 (5.55 %) | 513/4155 (12.35 %) | 40/3642 (1.10 %) | 2.22 % | **89.04 %** |
    | Bàsic optimitzat (`hamming`, `pot=-50`, `r1=0.30`, `rmax=0.35`) | 425/7045 (6.03 %) | 353/4155 (8.50 %) | 86/3802 (2.26 %) | 2.13 % | **90.17 %** |

Ejercicios de ampliación
------------------------

- Usando la librería `docopt_cpp`, modifique el fichero `get_pitch.cpp` para incorporar los parámetros del
  estimador a los argumentos de la línea de comandos.
  
  Esta técnica le resultará especialmente útil para optimizar los parámetros del estimador. Recuerde que
  una parte importante de la evaluación recaerá en el resultado obtenido en la estimación de pitch en la
  base de datos.

  Hem modificat [`src/get_pitch/get_pitch.cpp`](src/get_pitch/get_pitch.cpp) per incorporar tots els paràmetres via `docopt_cpp` (`-p/--pot`, `-1/--r1norm`, `-M/--rmaxnorm`, `-z/--zcr`, `-w/--window`, `-m/--method`, `--clip`, `--lpf`, `--median`, `--dump-features`) i hem actualitzat [`scripts/run_get_pitch.sh`](scripts/run_get_pitch.sh) perquè reenviï `"$@"` a `get_pitch`.

  * Inserte un *pantallazo* en el que se vea el mensaje de ayuda del programa y un ejemplo de utilización
    con los argumentos añadidos.

    ![Captura de docopt i exemple d'execució](img/Docopt.png)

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

  ### Tècniques incorporades i estudi de paràmetres

  #### 1. Taxa de creuaments per zero (`ZCR`)
  Hem afegit la comprovació `zcr > zcr_threshold` sobre la trama sense enfinestrar per descartar fricatives sordes i soroll d'alta freqüència. Afegir `--zcr 0.20` sobre la configuració bàsica redueix els falsos positius (*unvoiced as voiced*) del 6.03 % al **4.40 %** i fa pujar el *score* de **90.17 %** a **90.68 %**.

  #### 2. Preprocessat amb filtre pas baix (`--lpf`)
  Apliquem un filtre pas baix de mitjana mòbil sobre el senyal complet abans de dividir-lo en trames per atenuar components d'alta freqüència i facilitar la detecció de la periodicitat fonamental:

  ```cpp
  if (lpf_len > 1 && x.size() > static_cast<size_t>(lpf_len)) {
    vector<float> x_filtered = x;
    for (size_t i = lpf_len - 1; i < x.size(); ++i) {
      float sum = 0.0F;
      for (int j = 0; j < lpf_len; ++j) {
        sum += x[i - j];
      }
      x_filtered[i] = sum / static_cast<float>(lpf_len);
    }
    x = x_filtered;
  }
  ```

  #### 3. Postprocessat amb filtre de mediana no recursiu (`--median`)
  Apliquem un filtre de mediana de longitud senar **no recursiu** (llegint de `f0` i escrivint en un vector separat `f0_filtered`) per suprimir errors puntuals (*spikes* o salts d'octava aïllats) sense propagar errors:

  ```cpp
  if (median_len >= 3 && (median_len % 2 == 1) && f0.size() >= static_cast<size_t>(median_len)) {
    int half = median_len / 2;
    vector<float> f0_filtered = f0;
    for (size_t i = half; i + half < f0.size(); ++i) {
      vector<float> win_vals(f0.begin() + i - half, f0.begin() + i + half + 1);
      sort(win_vals.begin(), win_vals.end());
      f0_filtered[i] = win_vals[half];
    }
    f0 = f0_filtered;
  }
  ```

  #### 4. *Center clipping* normalitzat per trama (`--clip`)
  El *center clipping* és una no-linealitat que accentua els pics periòdics (apropant la forma d'ona a trens de deltes) per facilitar la detecció del pitch. Per evitar destruir l'energia de les trames sonores petites i no afectar la decisió sonor/sord, l'hem aplicat **normalitzat pel màxim absolut de cada finestra** i **únicament** sobre la còpia `x_lag` usada per trobar el `lag`:

  ```cpp
  vector<float> x_lag = x;
  if (clip_factor > 0.0F) {
    float max_abs = 0.0F;
    for (unsigned int i = 0; i < x_lag.size(); ++i) {
      float a = fabsf(x_lag[i]);
      if (a > max_abs) max_abs = a;
    }
    if (max_abs > 0.0F) {
      for (unsigned int i = 0; i < x_lag.size(); ++i) {
        float xn = x_lag[i] / max_abs;
        if (xn > clip_factor)      x_lag[i] = xn - clip_factor;
        else if (xn < -clip_factor) x_lag[i] = xn + clip_factor;
        else                        x_lag[i] = 0.0F;
      }
    }
  }
  ```
  Sobre l'autocorrelació (`--lpf 9 --clip 0.3`), aquesta tècnica redueix els *gross errors* del **2.84 %** al **0.92 %** i assoleix **91.37 %**.

  #### 5. Estimador híbrid AMDF + Autocorrelació (`-m amdf`) i Cepstrum (`-m cepstrum`)
  * **AMDF híbrid (`-m amdf`):** calcula $\text{AMDF}[l] = \frac{1}{N-l} \sum_{n=0}^{N-1-l} |x[n] - x[n+l]|$ i en cerca el mínim dins `[npitch_min, npitch_max)` per obtenir el candidat a període `lag`. Com que l'AMDF no proporciona per si sola un criteri fiable de sonoritat, **la decisió sonor/sord s'avalua mitjançant l'autocorrelació** (`pot`, `r1norm`, `rmaxnorm` al voltant del `lag` trobat i `zcr`).
  * **Cepstrum real (`-m cepstrum`):** calcula `IFFT(log(|FFT(x)| + eps))` amb `FFTReal` després d'un filtre de pre-èmfasi $1 - 0.97 z^{-1}$ (**89.58 %**).

  #### 6. Estudi comparatiu i resultats finals a `pitch_db/train`

  ![Estudi de paràmetres](img/grafica_estudi_parametres.png)

  | Configuració | Unvoiced as voiced | Voiced as unvoiced | Gross errors (+20%) | MSE errors fins | **TOTAL SCORE** |
  | :--- | :---: | :---: | :---: | :---: | :---: |
  | Base + ZCR (`autocorr`, `--zcr 0.20`) | 4.40 % | 9.94 % | 2.24 % | 2.08 % | **90.68 %** |
  | `autocorr` + `--lpf 3` / `5` / `7` / `9` | 5.58 / 6.02 / 5.92 / 5.83 % | 7.68 / 6.74 / 6.50 / 6.23 % | 2.48 / 2.58 / 2.70 / 2.62 % | 2.15 / 2.20 / 2.20 / 2.22 % | 90.73 / 90.76 / 90.89 / **91.05 %** |
  | `autocorr` + `--median 3` / `5` / `7` | 4.12 / 3.92 / 4.33 % | 9.15 / 9.58 / 10.59 % | 1.85 / 1.60 / 1.45 % | 2.60 / 2.96 / 3.59 % | **90.77** / 90.43 / 89.21 % |
  | `autocorr` + `--lpf 9 --clip 0.3` (normalitzat) | 4.32 % | 8.33 % | 0.92 % | 2.36 % | **91.37 %** |
  | `cepstrum` (`-m cepstrum`) | 2.56 % | 15.28 % | 0.97 % | 2.42 % | **89.58 %** |
  | **Final (`-m amdf -p -50 -1 0.25 -M 0.33 -z 0.12 --clip 0.3 --lpf 9 --median 3`)** | **231/7045 (3.28 %)** | **300/4155 (7.22 %)** | **81/3855 (2.10 %)** | **2.82 %** | **91.83 %** |

  **Conclusions:** la combinació de l'AMDF per localitzar el `lag` amb l'autocorrelació + ZCR per a la decisió sonor/sord, juntament amb el *center clipping* normalitzat per trama (`0.3`), el filtre pas baix previ (`9` mostres) i el filtre de mediana no recursiu (`3` trames), ens ha permès assolir un **91.83 %** sobre `pitch_db/train` (enfront del **89.04 %** inicial). Aquesta configuració òptima la deixem fixada per defecte a `get_pitch.cpp`.

Evaluación *ciega* del estimador
-------------------------------

Antes de realizar el *pull request* debe asegurarse de que su repositorio contiene los ficheros necesarios
para compilar los programas correctamente ejecutando `make release`.

Con los ejecutables construidos de esta manera, los profesores de la asignatura procederán a evaluar el
estimador con la parte de test de la base de datos (desconocida para los alumnos). Una parte importante de
la nota de la práctica recaerá en el resultado de esta evaluación.
