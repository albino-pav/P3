# PAV - P3: estimación de pitch

Esta práctica se distribuye a través del repositorio GitHub
[Práctica 3](https://github.com/albino-pav/P3).

Siga las instrucciones de la
[Práctica 2](https://github.com/albino-pav/P2) para realizar un
*fork* de la misma y distribuir copias locales (*clones*) del mismo
a los distintos integrantes del grupo de prácticas.

Recuerde realizar el *pull request* al repositorio original una vez
completada la práctica.

## Ejercicios básicos

- Complete el código de los ficheros necesarios para realizar la
  estimación de pitch usando el programa `get_pitch`.

  - Complete el cálculo de la autocorrelación e inserte a continuación
    el código correspondiente.

  - Inserte una gráfica donde, en un *subplot*, se vea con claridad
    la señal temporal de un segmento de unos 30 ms de un fonema
    sonoro y su periodo de pitch; y, en otro *subplot*, se vea con
    claridad la autocorrelación de la señal y la posición del primer
    máximo secundario.

    NOTA: es más que probable que tenga que usar Python,
    Octave/MATLAB u otro programa semejante para hacerlo.
    Se valorará la utilización de la biblioteca matplotlib de Python.

  - Determine el mejor candidato para el periodo de pitch localizando
    el primer máximo secundario de la autocorrelación. Inserte a
    continuación el código correspondiente.

  - Implemente la regla de decisión sonoro o sordo e inserte el
    código correspondiente.

  - Puede serle útil seguir las instrucciones contenidas en el
    documento adjunto `código.pdf`.

- Una vez completados los puntos anteriores, dispondrá de una
  primera versión del estimador de pitch. El resto del trabajo
  consiste, básicamente, en obtener las mejores prestaciones
  posibles con él.

  - Utilice el programa `wavesurfer` para analizar las condiciones
    apropiadas para determinar si un segmento es sonoro o sordo.

    - Inserte una gráfica con la estimación de pitch incorporada
      a `wavesurfer` y, junto a ella, los principales candidatos
      para determinar la sonoridad de la voz: el nivel de potencia
      de la señal (`r[0]`), la autocorrelación normalizada de uno
      (`r1norm = r[1] / r[0]`) y el valor de la autocorrelación en su
      máximo secundario (`rmaxnorm = r[lag] / r[0]`).

      Puede considerar, también, la conveniencia de usar la tasa
      de cruces por cero.

      Recuerde configurar los paneles de datos para que el
      desplazamiento de ventana sea el adecuado, que en esta
      práctica es de 15 ms.

    - Use el estimador de pitch implementado en el programa
      `wavesurfer` en una señal de prueba y compare su resultado
      con el obtenido por la mejor versión de su propio sistema.
      Inserte una gráfica ilustrativa del resultado de ambos
      estimadores.

      Tenga en cuenta que `wavesurfer` usa un desplazamiento de
      ventana que no tiene por qué coincidir con el de su programa.
      Ajústelo convenientemente para realizar la comparación.

      Aunque puede usar el propio Wavesurfer para obtener la
      representación, se valorará el uso de alternativas de mayor
      calidad, particularmente Python.

  - Optimice los parámetros de su sistema de estimación de pitch
    e inserte una tabla con las tasas de error y el *score* TOTAL
    proporcionados por `pitch_evaluate` en la evaluación de la
    base de datos `pitch_db/train`.

## Ejercicios de ampliación

- Usando la librería `docopt_cpp`, modifique el fichero
  `get_pitch.cpp` para incorporar los parámetros del estimador
  a los argumentos de la línea de comandos.

  Esta técnica le resultará especialmente útil para optimizar
  los parámetros del estimador. Recuerde que una parte importante
  de la evaluación recaerá en el resultado obtenido en la
  estimación de pitch en la base de datos.

  - Inserte un *pantallazo* en el que se vea el mensaje de ayuda
    del programa y un ejemplo de utilización con los argumentos
    añadidos.

- Implemente las técnicas que considere oportunas para optimizar
  las prestaciones del sistema de estimación de pitch.

  Entre las posibles mejoras, puede escoger una o más de las
  siguientes:

  - Técnicas de preprocesado: filtrado paso bajo, diezmado,
    *center clipping*, etc.
  - Técnicas de postprocesado: filtro de mediana,
    *dynamic time warping*, etc.
  - Métodos alternativos a la autocorrelación: procesado cepstral,
    *average magnitude difference function* (AMDF), etc.
  - Optimización **demostrable** de los parámetros que gobiernan
    el estimador, en concreto, de los que gobiernan la decisión
    sonoro/sordo.
  - Cualquier otra técnica que se le pueda ocurrir o encuentre
    en la literatura.

  Encontrará más información acerca de estas técnicas en las
  [Transparencias del Curso](https://atenea.upc.edu/pluginfile.php/2908770/mod_resource/content/3/2b_PS%20Techniques.pdf)
  y en
  [Spoken Language Processing](https://discovery.upc.edu/iii/encore/record/C__Rb1233593?lang=cat).
  También encontrará más información en los anexos del enunciado
  de esta práctica.

  Incluya, a continuación, una explicación de las técnicas
  incorporadas al estimador. Se valorará la inclusión de gráficas,
  tablas, código o cualquier otra cosa que ayude a comprender
  el trabajo realizado.

  También se valorará la realización de un estudio de los
  parámetros involucrados. Por ejemplo, si se opta por implementar
  el filtro de mediana, se valorará el análisis de los resultados
  obtenidos en función de la longitud del filtro.

---

# Respuestas y memoria de la práctica

**Autores:** Álex de Jesús y Sergi Gelabert.

## 1. Compilación y ejecución

Desde la carpeta del proyecto:

```bash
make release
export PATH="$HOME/PAV/bin:$PATH"
```

Ejemplo de estimación:

```bash
get_pitch --rmaxnorm=0.42 prueba.wav prueba.f0
```

Evaluación del audio de prueba:

```bash
pitch_evaluate prueba.f0ref
```

Para procesar y evaluar toda la base de entrenamiento:

```bash
bash scripts/run_get_pitch.sh --rmaxnorm=0.42
```

Este script genera los archivos `.f0` junto a los audios de
`pitch_db/train` y pasa todas las referencias al evaluador para
obtener el resumen TOTAL.

El archivo de salida contiene una frecuencia por línea. El valor
cero indica una trama clasificada como sorda. El programa añade
también un cero al principio y otro al final del contorno.

## 2. Funcionamiento del estimador

Se utilizan tramas de 30 ms y un desplazamiento de 15 ms.

El procesamiento es:

1. Aplicar la ventana seleccionada.
2. Calcular la autocorrelación.
3. Seleccionar un candidato a período.
4. Calcular las características de sonoridad.
5. Clasificar la trama como sonora o sorda.
6. Si es sonora, interpolar el retardo y convertirlo a frecuencia.

La configuración seleccionada utiliza ventana rectangular,
umbral `rmaxnorm = 0.42` e interpolación parabólica, sin eliminación
de continua ni filtro de mediana.

### 2.1. Autocorrelación

Para una trama de N muestras se calcula:

$$
r[l] = \sum_{n=0}^{N-l-1} x[n]x[n+l].
$$

Se implementa como una suma, sin dividir por N ni por N−l:

```cpp
for (unsigned int l = 0; l < r.size(); ++l) {
  r[l] = 0.0F;

  for (unsigned int n = 0; n + l < x.size(); ++n)
    r[l] += x[n] * x[n + l];
}
```

La condición `n + l < x.size()` evita acceder fuera del vector.

El valor `r[0]` es la suma de cuadrados de las muestras de la
trama. Para evitar logaritmos de cero y divisiones entre cero,
cuando vale exactamente cero se sustituye por `1e-10`.

### 2.2. Señal temporal y período

La siguiente figura muestra una trama sonora de unos 30 ms
de `prueba.wav`, su período y su autocorrelación.

![Trama sonora y autocorrelación](figuras/autocorrelacion_prueba.svg)

En el ejemplo representado se señala un retardo de 78 muestras.
Con una frecuencia de muestreo de 20 kHz:

$$
T_0 = \frac{78}{20000} = 3.9\ \text{ms},
\qquad
F_0 = \frac{20000}{78} \approx 256.41\ \text{Hz}.
$$

Este cálculo corresponde al retardo entero, antes de la
interpolación parabólica.

### 2.3. Selección del máximo secundario

Se han implementado y comparado dos criterios.

#### Primer pico positivo después del lóbulo central

Se busca el primer valor no positivo de la autocorrelación para
salir del lóbulo central. Desde ese punto, respetando el retardo
mínimo permitido, se selecciona el primer máximo local positivo.

```cpp
unsigned int start = 1;

while (start < r.size() && r[start] > 0.0F)
  ++start;

if (start < npitch_min)
  start = npitch_min;

candidate_found = false;

for (unsigned int l = start; l + 1 < r.size(); ++l) {
  if (r[l] > 0.0F &&
      r[l] > r[l - 1] &&
      r[l] >= r[l + 1]) {

    lag = l;
    candidate_found = true;
    break;
  }
}
```

Si no se encuentra un candidato, la trama se clasifica como sorda.

El detector necesita vecinos a ambos lados para reconocer el
máximo, por lo que no acepta como pico el último retardo almacenado.

Este criterio se activa con:

```bash
PITCH_FIRST_PEAK=1 get_pitch --rmaxnorm=0.42 prueba.wav prueba.f0
```

#### Máximo del intervalo permitido

El método predeterminado selecciona el mayor valor de
autocorrelación dentro del intervalo de retardos:

```cpp
unsigned int lag = npitch_min;

for (unsigned int l = npitch_min + 1; l < r.size(); ++l) {
  if (r[l] > r[lag])
    lag = l;
}
```

Este criterio no equivale necesariamente al primer máximo local.
Se conserva como método final porque obtiene un resultado
claramente mejor en la comparación controlada de entrenamiento.

El rango nominal configurado es de 50–500 Hz. Sin embargo, el
código limita el retardo máximo a aproximadamente media trama
para disponer de al menos dos períodos. Con tramas de 30 ms,
esto restringe el límite inferior efectivo a aproximadamente
67 Hz.

Por tanto, el rango nominal no implica que puedan estimarse
realmente frecuencias de 50 Hz con esta longitud de trama.

### 2.4. Interpolación parabólica

Para reducir la cuantización debida al uso de retardos enteros,
se ajusta una parábola alrededor del máximo seleccionado:

$$
\delta =
\frac{1}{2}
\frac{r[l-1]-r[l+1]}
{r[l-1]-2r[l]+r[l+1]}.
$$

Se limita el desplazamiento a ±0,5 muestras:

$$
\widehat{T}_0 = \frac{l+\delta}{f_s},
\qquad
\widehat{F}_0 = \frac{f_s}{l+\delta}.
$$

La interpolación se aplica cuando existen los dos vecinos y
el denominador no es prácticamente cero. En los demás casos
se conserva el retardo entero.

Está activa en todas las pruebas de umbrales y métodos de
selección presentadas en esta memoria. Estas pruebas no miden
su contribución de forma aislada.

## 3. Decisión sonoro/sordo

Se utilizan tres características:

| Característica | Expresión | Umbral |
|---|---|---:|
| Nivel de energía en dB | `10 * log10(r[0])` | −40 |
| Correlación normalizada en retardo 1 | `r[1] / r[0]` | 0,30 |
| Correlación normalizada del candidato | `r[lag] / r[0]` | 0,42 |

Una trama se considera sonora solo si supera o iguala los tres
umbrales:

```cpp
bool PitchAnalyzer::unvoiced(
    float pot,
    float r1norm,
    float rmaxnorm) const {

  const float minPot = -40.0F;
  const float minR1 = 0.30F;

  return pot < minPot ||
         r1norm < minR1 ||
         rmaxnorm < minRmax;
}
```

`minRmax` es un miembro del analizador configurable desde la
línea de comandos.

Aunque el código denomina `pot` a la medida en dB, `r[0]` es
energía de trama, no potencia media ni una medida calibrada
de presión sonora. Su escala depende de la amplitud de las
muestras y de la longitud de la trama.

### 3.1. Exportación de características

Para exportar las características sin modificar la estimación:

```bash
mkdir -p datos

PITCH_FEATURES=1 get_pitch --rmaxnorm=0.42 \
  prueba.wav prueba.f0 > datos/caracteristicas_prueba.tsv
```

El archivo contiene cuatro columnas:

1. `r[0]`.
2. `10 * log10(r[0])`.
3. `r1norm`.
4. `rmaxnorm`.

En `prueba.wav` se obtienen 198 filas de características y
200 valores de pitch. La diferencia se debe a los dos ceros
de frontera añadidos por el programa.

Las características se representan en el centro de cada
trama: la primera en 0,015 s, y las siguientes separadas
0,015 s.

Al reconstruir la regla de decisión a partir de las
características exportadas se obtuvieron **0 discrepancias**
con la clasificación del programa en este audio.

### 3.2. Análisis de las características

![Características y decisión de sonoridad](figuras/sonoridad_prueba.png)

El fondo verde indica las tramas clasificadas como sonoras
por nuestro estimador; no representa las etiquetas de referencia.

Se observa que:

- La energía permite rechazar gran parte del silencio, pero
  no basta para decidir la sonoridad. Alrededor de 1,25–1,40 s
  hay energía por encima del umbral y, aun así, el sistema
  clasifica las tramas como sordas por los otros criterios.
- `r1norm` puede superar 0,30 incluso durante el silencio
  inicial. Por tanto, tampoco resulta suficiente por sí sola.
- `rmaxnorm` aporta información sobre la periodicidad. Sus
  valores suelen aumentar en segmentos con un contorno de
  pitch estable.
- La combinación de las tres características evita aceptar
  una trama únicamente por tener energía o por presentar
  similitud entre muestras consecutivas.

También aparece una detección sonora breve en el inicio del
audio, coincidiendo con un transitorio. Es una limitación
que debe contrastarse con la referencia, no una prueba
de voz real.

## 4. Análisis con WaveSurfer

Se utilizó WaveSurfer con la configuración Speech analysis
y el método ESPS.

Para la exportación comparada se configuraron:

| Parámetro | Valor |
|---|---:|
| Ventana de análisis | 0,030 s |
| Desplazamiento | 0,015 s |
| Frecuencia mínima nominal | 50 Hz |
| Frecuencia máxima nominal | 500 Hz |

Además del pitch y el espectrograma, se cargaron las
características de nuestro programa en paneles Data Plot.

Los archivos utilizados se obtienen con:

```bash
awk '{print $3 "\t" $4}' datos/caracteristicas_prueba.tsv \
  > datos/correlaciones_prueba.tsv

awk '{print $1}' datos/caracteristicas_prueba.tsv \
  > datos/energia_prueba.txt
```

Los paneles de características utilizan un paso fijo de
0,015 s y un desplazamiento inicial de 0,015 s.

![Análisis de sonoridad en WaveSurfer](figuras/wavesurfer_sonoridad.png)

De arriba abajo aparecen la señal, `r[0]`, las correlaciones,
el espectrograma con formantes y el contorno de pitch.

En el panel de correlaciones:

- Negro: `r1norm`.
- Rojo: `rmaxnorm`.

Las líneas de colores superpuestas al espectrograma
corresponden a formantes y no deben confundirse con las
características de sonoridad.

## 5. Comparación con el estimador de WaveSurfer

Se exportó el pitch de WaveSurfer a `prueba_wavesurfer.f0`.
La primera columna contiene F0.

El archivo contiene 196 filas, mientras que nuestro programa
genera 200 valores. En la representación se conserva el
paso de 15 ms de cada serie, sin estirar los contornos ni
igualar artificialmente sus longitudes.

Para WaveSurfer se utiliza un origen gráfico de 0 s,
correspondiente al valor mostrado en Start time offset.
Esto no demuestra que ambos algoritmos compartan exactamente
la misma convención interna de centrado y tratamiento de
los extremos de las tramas.

![Comparación de los estimadores de pitch](figuras/comparacion_pitch.png)

En los segmentos sonoros estables, los dos contornos
presentan una coincidencia elevada.

Cerca de 0,62 s, nuestro programa estima aproximadamente
130 Hz, frente a unos 260 Hz de WaveSurfer. Es una
discrepancia compatible con un error de octava del estimador
propio, al seleccionar un período aproximadamente doble.
Para determinar cuál es correcto debe consultarse la
referencia.

Otras diferencias se concentran en los comienzos y finales
de segmentos sonoros. Pueden intervenir tanto las
decisiones de sonoridad como las diferencias temporales
entre los algoritmos.

WaveSurfer se utiliza como comparación, no como verdad
de referencia.

## 6. Optimización y evaluación

Se evaluaron los 50 audios de `pitch_db/train`, que contienen:

- 11 200 tramas.
- 7 045 tramas sordas.
- 4 155 tramas sonoras.

Los scores de las tablas son los valores **TOTAL**
calculados por `pitch_evaluate` al recibir todas las
referencias conjuntamente. No son medias aritméticas
de los scores individuales.

### 6.1. Estudio del umbral de periodicidad

Se mantuvieron constantes:

- Ventana rectangular de 30 ms.
- Desplazamiento de 15 ms.
- Selección del máximo del intervalo.
- Interpolación parabólica.
- Umbral de energía de −40 dB.
- Umbral `r1norm` de 0,30.
- Sin eliminación de continua ni mediana.

Solo se modificó `--rmaxnorm`.

| Umbral | Sordas → sonoras | Sonoras → sordas | Errores grandes | Error fino¹ | TOTAL |
|---|---:|---:|---:|---:|---:|
| 0,35 | 10,39 % | 6,14 % | 2,15 % | 2,57 % | 88,00 % |
| 0,40 | 7,42 % | 8,88 % | 1,53 % | 2,42 % | 89,01 % |
| **0,42** | **6,60 %** | **10,06 %** | **1,39 %** | **2,29 %** | **89,19 %** |
| 0,45 | 5,68 % | 12,35 % | 1,10 % | 2,20 % | 88,98 % |
| 0,50 | 4,30 % | 17,04 % | 0,75 % | 2,01 % | 88,13 % |

Los registros completos están en
[resultados/estudio_umbral](resultados/estudio_umbral).

Al aumentar el umbral se reducen las falsas detecciones
de sonoridad, pero se rechazan más tramas realmente sonoras.

El umbral 0,42 obtiene el mejor score entre los valores
probados. La mejora frente a 0,40 es de 0,18 puntos
porcentuales.

### 6.2. Comparación de criterios de selección del pico

Se compararon los dos métodos con umbral 0,42,
manteniendo iguales los demás parámetros.

| Método | Sordas → sonoras | Sonoras → sordas | Errores grandes | Error fino¹ | TOTAL |
|---|---:|---:|---:|---:|---:|
| **Máximo del intervalo** | **6,60 %** | **10,06 %** | **1,39 %** | **2,29 %** | **89,19 %** |
| Primer pico positivo tras el lóbulo central | 3,75 % | 57,21 % | 19,35 % | 2,95 % | 64,49 % |

Registros completos:

- [Máximo del intervalo](resultados/estudio_picos/maximo.txt).
- [Primer pico](resultados/estudio_picos/primer_pico.txt).

El primer pico reduce las falsas detecciones de sonoridad,
pero rechaza 2 377 de las 4 155 tramas sonoras y produce
344 errores grandes entre las 1 778 tramas sonoras aceptadas.

Una explicación compatible con estos resultados es que
el primer máximo local no siempre representa el período
fundamental: puede ser un pico de menor amplitud asociado
a la estructura interna de la señal.

Si ese pico no supera el umbral, la trama se rechaza;
si lo supera con un retardo incorrecto, puede producir
un error de frecuencia. El resumen agregado no permite
atribuir todos los fallos a una única causa.

La diferencia de score es de 24,70 puntos porcentuales
a favor del máximo del intervalo. Por ello se mantiene
este último como predeterminado y se conserva la
alternativa para reproducir el ejercicio y la comparación.

Esta prueba compara ambos criterios con el mismo umbral;
no constituye una optimización independiente del umbral
para el método del primer pico.

Para reproducir el método alternativo sobre toda la base:

```bash
PITCH_FIRST_PEAK=1 bash scripts/run_get_pitch.sh --rmaxnorm=0.42
```

Para volver a generar los resultados del método seleccionado:

```bash
PITCH_FIRST_PEAK=0 bash scripts/run_get_pitch.sh --rmaxnorm=0.42
```

### 6.3. Resultado de la configuración seleccionada

| Métrica | Resultado |
|---|---:|
| Sordas clasificadas como sonoras | 465/7 045 (6,60 %) |
| Sonoras clasificadas como sordas | 418/4 155 (10,06 %) |
| Errores grandes de F0 | 52/3 737 (1,39 %) |
| Error fino¹ | 2,29 % |
| **Score TOTAL** | **89,19 %** |

¹ El evaluador etiqueta esta medida como
`MSE of fine errors`, pero su implementación calcula la
raíz de la media del error relativo cuadrático en las
tramas sonoras aceptadas sin error grande. En el resumen
TOTAL promedia esa medida entre los archivos.

Los errores grandes son los que superan un error
relativo del 20 %.

Estos resultados corresponden a entrenamiento. No
garantizan el mismo rendimiento en la base de test
de la evaluación ciega.

## 7. Opciones y ampliaciones

### 7.1. Parámetros de línea de comandos

Se utiliza `docopt_cpp` para interpretar las opciones:

| Opción | Función |
|---|---|
| `--rmaxnorm=<umbral>` o `-m` | Configura el umbral de periodicidad |
| `--hamming` | Aplica una ventana de Hamming |
| `--dc` | Resta la media del audio completo |
| `--median` | Activa el filtro de mediana |
| `--help` | Muestra la ayuda |

Se corrigió la conexión de `--rmaxnorm` con el analizador:
el argumento se lee, se valida y se transmite mediante
`set_rmaxnorm()`.

Solo se aceptan valores numéricos entre 0 y 1.
Se comprobó que `--rmaxnorm=0.42` se ejecuta correctamente
y que `--rmaxnorm=1.5` se rechaza.

![Ayuda y ejemplo de ejecución](figuras/ayuda_get_pitch.png)

También se incorporaron dos variables de entorno
para las pruebas:

| Variable | Función |
|---|---|
| `PITCH_FEATURES=1` | Exporta las cuatro características por la salida estándar |
| `PITCH_FIRST_PEAK=1` | Activa el primer pico positivo tras el lóbulo central |

Cuando estas variables no están activadas, no se
exportan características y se utiliza el máximo
del intervalo.

### 7.2. Ventana de Hamming

La ventana opcional es:

$$
w[n] = 0.54 - 0.46\cos\left(\frac{2\pi n}{N-1}\right).
$$

Reduce el peso de los extremos de la trama. No se
presupone que mejore la estimación en todos los audios.

### 7.3. Eliminación de continua

La opción `--dc` resta a todas las muestras la media
del audio completo. No equivale a restar una media
independiente por trama.

### 7.4. Filtro de mediana

La opción `--median` aplica una mediana de tres valores
de F0 solamente cuando las tres tramas consecutivas
son sonoras.

Se trabaja sobre una copia para que cada resultado
dependa del contorno original y no de valores ya
filtrados.

No se modifican las decisiones sordo/sonoro ni los
valores de los extremos. No se ha realizado un estudio
de distintas longitudes: la longitud implementada
es tres.

### 7.5. Pruebas iniciales de ventana y mediana

Antes de incorporar la interpolación parabólica se
compararon estas configuraciones con umbral 0,45:

| Ventana | Mediana | Score TOTAL |
|---|---|---:|
| Rectangular | No | 88,96 % |
| Rectangular | Sí | 88,90 % |
| Hamming | No | 87,67 % |
| Hamming | Sí | 87,60 % |

En aquella versión, las opciones no mejoraron el
score global, aunque algunas mejoraban el resultado
de `prueba.wav`.

Estas pruebas iniciales no deben confundirse con una
evaluación de todas las combinaciones en la versión
final. La configuración seleccionada mantiene la
ventana rectangular y la mediana desactivada.

## 8. Reproducción de las gráficas

Las gráficas se generan con Python, NumPy, SciPy
y Matplotlib.

En Ubuntu se pueden instalar las dependencias con:

```bash
sudo apt install python3-numpy python3-scipy python3-matplotlib
```

Desde la raíz del proyecto:

```bash
mkdir -p datos

PITCH_FIRST_PEAK=0 PITCH_FEATURES=1 \
  get_pitch --rmaxnorm=0.42 prueba.wav prueba.f0 \
  > datos/caracteristicas_prueba.tsv

python3 scripts/comparar_pitch.py
python3 scripts/graficar_sonoridad.py
```

La comparación requiere la exportación
`prueba_wavesurfer.f0`, realizada con paso de 15 ms.

Los scripts generan:

- `figuras/comparacion_pitch.png` y `.pdf`.
- `figuras/sonoridad_prueba.png` y `.pdf`.

La figura de autocorrelación y las capturas de
WaveSurfer se incluyen también en `figuras/`.

## 9. Conclusiones

El estimador por autocorrelación alcanza un score
TOTAL de 89,19 % en los 50 audios de entrenamiento
con la configuración seleccionada.

La combinación de energía y correlaciones permite
distinguir mejor las tramas que cualquiera de estas
medidas por separado.

El estudio de umbrales muestra un compromiso entre
falsas detecciones de sonoridad y pérdida de tramas
sonoras. Entre los valores probados, 0,42 obtiene
el mejor resultado.

La selección literal del primer pico positivo
resulta claramente peor que elegir el máximo del
intervalo con los parámetros evaluados.

La comparación con WaveSurfer muestra contornos
similares en segmentos estables y discrepancias
en algunas transiciones y candidatos de período.
Por ello es necesario evaluar sobre toda la base
y no elegir parámetros solo a partir de un audio.

---

## Evaluación *ciega* del estimador

Antes de realizar el *pull request* debe asegurarse de que su
repositorio contiene los ficheros necesarios para compilar
los programas correctamente ejecutando `make release`.

Con los ejecutables construidos de esta manera, los profesores
de la asignatura procederán a evaluar el estimador con la parte
de test de la base de datos, desconocida para los alumnos.
Una parte importante de la nota de la práctica recaerá en el
resultado de esta evaluación.