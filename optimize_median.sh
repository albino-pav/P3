#!/bin/bash

for longitud in 1 3 5 7 9 11; do

    echo "===== Longitud mediana = $longitud ====="

    for wav in pitch_db/train/*.wav; do
        get_pitch --cutoff 0 --rmaxnorm 0.41 --pot=-18 --median "$longitud" "$wav" "${wav%.wav}.f0" > /dev/null || exit 1
    done

    pitch_evaluate pitch_db/train/*.f0ref | tail -n 9

done
