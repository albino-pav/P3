#!/bin/bash

# Barrido de los umbrales de potencia y autocorrelación normalizada
# Script utilizado durante la optimización inicial.
# Los resultados corresponden a una versión anterior del estimador,
# sin r1norm ni técnicas de preprocesado y postprocesado.


for pot in -24 -22 -21 -20 -19 -18 -16; do
    for umbral in 0.38 0.39 0.40 0.41 0.42 0.43; do

        echo "===== pot = $pot | rmaxnorm = $umbral ====="

        # Estimación del pitch de los audios de entrenamiento
        for wav in pitch_db/train/*.wav; do
            get_pitch --rmaxnorm "$umbral" --pot="$pot" "$wav" "${wav%.wav}.f0" > /dev/null || exit 1
        done

        # Evaluación de los resultados
        pitch_evaluate pitch_db/train/*.f0ref | tail -n 9

    done
done
