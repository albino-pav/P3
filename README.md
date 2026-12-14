PAV - P3: estimación de pitch
=============================

Jordi Albareda Fortuny i Víctor López

Esta práctica se distribuye a través del repositorio GitHub [Práctica 3](https://github.com/albino-pav/P3).
Siga las instrucciones de la [Práctica 2](https://github.com/albino-pav/P2) para realizar un `fork` de la
misma y distribuir copias locales (*clones*) del mismo a los distintos integrantes del grupo de prácticas.

Recuerde realizar el *pull request* al repositorio original una vez completada la práctica.

Les primeres proves són a [CLASSE.md](CLASSE.md) i la matriu i les idees a [IDEES.md](IDEES.md).

Ejercicios básicos
------------------

- Complete el código de los ficheros necesarios para realizar la estimación de pitch usando el programa
  `get_pitch`.

   * Complete el cálculo de la autocorrelación e inserte a continuación el código correspondiente.

     **Resposta.** La versió directa fa aquesta suma. A la final fem servir la FFT amb zeros fins a, com a mínim, el doble del bloc, per obtenir la mateixa correlació sense l'efecte circular.

     ```cpp
     for (unsigned int lag=0; lag<r.size(); ++lag) {
       r[lag]=0;
       for (unsigned int n=0; n<x.size()-lag; ++n)
         r[lag] += x[n]*x[n+lag];
     }
     ```

   * Inserte una gŕafica donde, en un *subplot*, se vea con claridad la señal temporal de un segmento de
     unos 30 ms de un fonema sonoro y su periodo de pitch; y, en otro *subplot*, se vea con claridad la
	 autocorrelación de la señal y la posición del primer máximo secundario.

	 NOTA: es más que probable que tenga que usar Python, Octave/MATLAB u otro programa semejante para
	 hacerlo. Se valorará la utilización de la biblioteca matplotlib de Python.

     **Resposta.** Aquest és un bloc sonor de 30 ms de `prueba.wav`. La distància entre repeticions coincideix amb el màxim secundari de la correlació.

     ![Període i autocorrelació](img/periode.png)

   * Determine el mejor candidato para el periodo de pitch localizando el primer máximo secundario de la
     autocorrelación. Inserte a continuación el código correspondiente.

     **Resposta.** Ignorem l'origen i busquem el màxim dins del rang de retards. El límit superior també es restringeix a mig bloc. Després podem interpolar el pic i afinar-lo amb correlació normalitzada al voltant del candidat.

     ```cpp
     f.lag = max_element(score.begin()+npitch_min, score.end())-score.begin();
     f.f0 = float(samplingFreq)/period;
     ```

   * Implemente la regla de decisión sonoro o sordo e inserte el código correspondiente.

     **Resposta.** A la regla senzilla, els llindars es passen per opcions:

     ```cpp
     return f.lag==0 || f.pot<power_threshold || f.r1<r1_threshold ||
            f.rmax<=rmaxnorm_threshold_ || f.zcr>zcr_threshold;
     ```

     A la final decidim amb una regressió logística entrenada amb aquests indicadors, NCCF i indicadors abans del filtre. Mira dos blocs a cada costat. Només decideix sonor/sord: el pitch es calcula amb l'autocorrelació. Els pesos es poden tornar a calcular amb `scripts/entrena_sonoritat.py`; l'executable no llegeix referències.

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

        **Resposta.** El pitch és el de Snack/ESPS que fa servir WaveSurfer. Els altres panells són els nostres indicadors amb salt de 15 ms. La potència és `10 log10(sum x²)`, sense dividir per la mida del bloc.

        ![Pitch de WaveSurfer i indicadors](img/indicadors.png)

      - Use el estimador de pitch implementado en el programa `wavesurfer` en una señal de prueba y compare
	    su resultado con el obtenido por la mejor versión de su propio sistema. Inserte una gráfica
		ilustrativa del resultado de ambos estimadores.

        Tenga en cuenta que `wavesurfer` usa un desplazamiento de ventana que no tiene por qué coincidir
        con el de su programa. Ajústelo convenientemente para realizar la comparación.
     
		Aunque puede usar el propio Wavesurfer para obtener la representación, se valorará
	 	el uso de alternativas de mayor calidad (particularmente Python).

        **Resposta.** Tots dos segueixen força bé les zones sonores, amb diferències als extrems i en algun salt. No són exactament iguals. L'exportació és del mateix Snack/ESPS de WaveSurfer, amb salt de 15 ms i finestra de 7,5 ms. El primer punt es dibuixa a 3,75 ms, com al seu panell. La referència `.f0ref` surt a part, en gris.

        ![Estimador final i WaveSurfer](img/comparacio.png)
  
  * Optimice los parámetros de su sistema de estimación de pitch e inserte una tabla con las tasas de error
    y el *score* TOTAL proporcionados por `pitch_evaluate` en la evaluación de la base de datos 
	`pitch_db/train`..

    **Resposta.** Sobre les 50 gravacions de train:

    | Versió | Sord → sonor | Sonor → sord | Errors grossos | Error fi | TOTAL |
    |---|---:|---:|---:|---:|---:|
    | Base, llindar 0,4 | 11,20 % | 8,86 % | 1,53 % | 2,44 % | 86,65 % |
    | Base, llindar 0,5 | 5,71 % | 17,04 % | 0,75 % | 2,03 % | 87,21 % |
    | Regla amb filtres | 3,63 % | 6,67 % | 0,93 % | 2,43 % | 92,41 % |
    | Final | 2,34 % | 4,12 % | 0,80 % | 2,29 % | **94,41 %** |

    Els resums del programa original són a [regla.txt](resultats/regla.txt) i [final.txt](resultats/final.txt). Separant WAVs per validar el classificador obtenim 94,18 %. També hem usat aquesta validació per triar opcions; és orientativa i no substitueix el test cec. A `prueba.wav`, que no entra a l’entrenament, obtenim 94,59 %. El detall de les proves és a IDEES.

Ejercicios de ampliación
------------------------

- Usando la librería `docopt_cpp`, modifique el fichero `get_pitch.cpp` para incorporar los parámetros del
  estimador a los argumentos de la línea de comandos.
  
  Esta técnica le resultará especialmente útil para optimizar los parámetros del estimador. Recuerde que
  una parte importante de la evaluación recaerá en el resultado obtenido en la estimación de pitch en la
  base de datos.

  * Inserte un *pantallazo* en el que se vea el mensaje de ayuda del programa y un ejemplo de utilización
    con los argumentos añadidos.

    **Resposta.** Sense opcions executem la versió final. `--preset=base` recupera la primera versió i `--voicing=rule` permet provar els llindars manuals.

    ```sh
    make release
    get_pitch prueba.wav prueba.f0
    get_pitch --preset=base --rmaxnorm=.5 prueba.wav /tmp/prova.f0
    run_get_pitch
    ```

    ![Sortida de l'ajuda i exemple](img/ajuda.png)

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

  **Resposta.** Hem provat DC, nivell, passa-baixos, clipping, finestres, delmat, paràbola, afinament local, medianes, octaves, buits, AMDF i cepstrum. La matriu té 512 combinacions, més les proves de mètodes i paràmetres, a [IDEES.md](IDEES.md).

  A la final fem servir rectangular, FIR simètric de 81 coeficients a 20 kHz (tall nominal 175 Hz), clipping relatiu 0,2875, FFT i afinament local de 10 ms. El classificador fa servir potència relativa al nivell de la gravació. No activem mediana: ajuda la regla senzilla però empitjora el classificador. AMDF i cepstrum queden com a opcions.

  Les gràfiques es refan amb `python scripts/dibuixa_resultats.py` (NumPy, matplotlib i soundfile). `scripts/exporta_wavesurfer.py` exporta ESPS amb WaveSurfer instal·lat al Mac. Les cerques redueixen el pas al voltant dels valors que funcionen millor.
   

Evaluación *ciega* del estimador
-------------------------------

Antes de realizar el *pull request* debe asegurarse de que su repositorio contiene los ficheros necesarios
para compilar los programas correctamente ejecutando `make release`.

Con los ejecutables construidos de esta manera, los profesores de la asignatura procederán a evaluar el
estimador con la parte de test de la base de datos (desconocida para los alumnos). Una parte importante de
la nota de la práctica recaerá en el resultado de esta evaluación.
