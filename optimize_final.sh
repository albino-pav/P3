#!/bin/bash

set -e
set -o pipefail

source="src/get_pitch/pitch_analyzer.cpp"

# Comprobar el umbral original
if ! grep -qF "r1norm > 0.55F" "$source"; then
    echo "No se encuentra el umbral original"
    exit 1
fi

# Guardar una copia temporal del codigo
backup=$(mktemp)
cp "$source" "$backup"

# Restaurar el codigo al terminar
trap 'cp "$backup" "$source"; rm -f "$backup"; make release > /dev/null' EXIT

for r1norm in 0.0 0.55 0.90 0.95 0.97 0.98 0.99 0.995; do

    sed "s/r1norm > 0.55F/r1norm > ${r1norm}F/" "$backup" > "$source"

    make release > /dev/null

    for median in 1 3 5; do

        echo "===== r1norm = $r1norm | median = $median ====="

        for wav in pitch_db/train/*.wav; do

            get_pitch --cutoff 250 \
                --pot=-21 \
                --rmaxnorm 0.48 \
                --median "$median" \
                "$wav" "${wav%.wav}.f0" > /dev/null

        done

        pitch_evaluate pitch_db/train/*.f0ref | tail -n 9

    done

done
