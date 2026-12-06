#!/bin/bash

set -e
set -o pipefail

for cutoff in 300 400 1250; do

    for pot in -24 -21 -18 -15 -12; do

        for umbral in 0.35 0.41 0.45 0.50 0.55 0.60; do

            echo "===== Cutoff = $cutoff | pot = $pot | rmaxnorm = $umbral ====="

            for wav in pitch_db/train/*.wav; do

                get_pitch --cutoff "$cutoff" \
                    --pot="$pot" \
                    --rmaxnorm "$umbral" \
                    --median 3 \
                    "$wav" "${wav%.wav}.f0" > /dev/null

            done

            pitch_evaluate pitch_db/train/*.f0ref | tail -n 9

        done

    done

done
