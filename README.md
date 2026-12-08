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

    ```cpp
      void PitchAnalyzer::autocorrelation(const vector<float> &x, vector<float> &r) const {
        if (x.empty() || r.empty())
          return;
        for (unsigned int l = 0; l < r.size(); ++l) {
          r[l] = 0.0F;
          for (unsigned int n = l; n < x.size(); n++) {
            r[l] += x[n] * x[n - l];
          }
          r[l] /= x.size();
        }
        // To avoid log() and division by zero
        if (r[0] == 0.0F)
          r[0] = 1e-10F;
      }
    ```

    ```cpp
  void PitchAnalyzer::set_window(Window win_type) {

    if (frameLen == 0)
      return;
    window.resize(frameLen);

    switch (win_type) {
      case HAMMING:
        // \DONE Implement the Hamming window
        if (frameLen == 1) {
          window[0] = 1.0F;
          break;
        }
        for (unsigned int i = 0; i < frameLen; i++) {
          window[i] = 0.53836F - 0.46164F * cos(2.0F * M_PI * i / (frameLen - 1));
        }
        break;
      case RECT:
      default:
        window.assign(frameLen, 1);
    }
  }
    ```

   * Inserte una gŕafica donde, en un *subplot*, se vea con claridad la señal temporal de un segmento de
     unos 30 ms de un fonema sonoro y su periodo de pitch; y, en otro *subplot*, se vea con claridad la
	 autocorrelación de la señal y la posición del primer máximo secundario.

NOTA: es más que probable que tenga que usar Python, Octave/MATLAB u otro programa semejante para hacerlo. Se valorará la utilización de la biblioteca matplotlib de Python.

Usando wavesurfer, hemos accedido al archivo *prueba.wav* y hemos encontrado un fragmento con señal periódica, en t=0,75 s.
En el archivo de pyhton *grafica_autocorrelacion.py* hemos puesto el código necesario para crear una gráfica que muestre tanto la señal temporal como la autocorrelación de un segmento de 30 ms.

```cpp
>> python3 grafica_autocorrelacion.py
Periodo de pitch: 3.40 ms
Frecuencia fundamental: 294.12 Hz
```

![Segment sonor de 30 ms i autocorrelació](graficas/autocorrelacion.png)


   * Determine el mejor candidato para el periodo de pitch localizando el primer máximo secundario de la
     autocorrelación. Inserte a continuación el código correspondiente.  

El primer máximo secundario se encuentra en t = 3.40 ms. Para determinarlo, en *grafica_autocorrelacio.py* hemos añadido:
```cpp
# Buscar maximos secundarios
picos, _ = find_peaks(r)

lag_min = int(fs / 500)
lag_max = min(int(fs / 50), len(r) - 1)

candidatos = picos[
    (picos >= lag_min) &
    (picos <= lag_max) &
    (r[picos] > 0)
]

if len(candidatos) == 0:
    raise ValueError("Selecciona otro segmento sonoro")

lag = candidatos[0]

periodo = lag / fs * 1000
f0 = fs / lag
```

   * Implemente la regla de decisión sonoro o sordo e inserte el código correspondiente.

```cpp
bool PitchAnalyzer::unvoiced(
      float pot,
      float r1norm,
      float rmaxnorm) const {
    if (pot < llindar_pot ||
        r1norm < llindar_r1norm ||
        rmaxnorm < llindar_rmaxnorm)
      return true;
    else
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

    ![Segment sonor de 30 ms i autocorrelació](graficas/grafica_completa_sonoritat.png)

      - Use el estimador de pitch implementado en el programa `wavesurfer` en una señal de prueba y compare
	    su resultado con el obtenido por la mejor versión de su propio sistema. Inserte una gráfica
		ilustrativa del resultado de ambos estimadores.

        Tenga en cuenta que `wavesurfer` usa un desplazamiento de ventana que no tiene por qué coincidir
        con el de su programa. Ajústelo convenientemente para realizar la comparación.
     
		Aunque puede usar el propio Wavesurfer para obtener la representación, se valorará
	 	el uso de alternativas de mayor calidad (particularmente Python).

    ![Segment sonor de 30 ms i autocorrelació](graficas/grafica_comparativa_pitch.png)
  
  * Optimice los parámetros de su sistema de estimación de pitch e inserte una tabla con las tasas de error
    y el *score* TOTAL proporcionados por `pitch_evaluate` en la evaluación de la base de datos 
	`pitch_db/train`..

   | Configuració | Unvoiced as voiced | Voiced as unvoiced | Gross errors (+20%) | MSE errors fins | **TOTAL SCORE** |
  | :--- | :---: | :---: | :---: | :---: | :---: |
  | Base + ZCR (`autocorr`, `--zcr 0.20`) | 4.40 % | 9.94 % | 2.24 % | 2.08 % | **90.68 %** |
  | `autocorr` + `--lpf 3` / `5` / `7` / `9` | 5.58 / 6.02 / 5.92 / 5.83 % | 7.68 / 6.74 / 6.50 / 6.23 % | 2.48 / 2.58 / 2.70 / 2.62 % | 2.15 / 2.20 / 2.20 / 2.22 % | 90.73 / 90.76 / 90.89 / **91.05 %** |
  | `autocorr` + `--median 3` / `5` / `7` | 4.12 / 3.92 / 4.33 % | 9.15 / 9.58 / 10.59 % | 1.85 / 1.60 / 1.45 % | 2.60 / 2.96 / 3.59 % | **90.77** / 90.43 / 89.21 % |
  | `autocorr` + `--lpf 9 --clip 0.3` (normalitzat) | 4.32 % | 8.33 % | 0.92 % | 2.36 % | **91.37 %** |
  | `cepstrum` (`-m cepstrum`) | 2.56 % | 15.28 % | 0.97 % | 2.42 % | **89.58 %** |
  | **Final (`-m amdf -p -50 -1 0.25 -M 0.33 -z 0.12 --clip 0.3 --lpf 9 --median 3`)** | **231/7045 (3.28 %)** | **300/4155 (7.22 %)** | **81/3855 (2.10 %)** | **2.82 %** | **91.83 %** |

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
   

Evaluación *ciega* del estimador
-------------------------------

Antes de realizar el *pull request* debe asegurarse de que su repositorio contiene los ficheros necesarios
para compilar los programas correctamente ejecutando `make release`.

Con los ejecutables construidos de esta manera, los profesores de la asignatura procederán a evaluar el
estimador con la parte de test de la base de datos (desconocida para los alumnos). Una parte importante de
la nota de la práctica recaerá en el resultado de esta evaluación.
