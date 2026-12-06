#!/bin/bash

set -e
set -o pipefail

for cutoff in 250 300 350; do

    for pot in -23 -22 -21 -20 -19; do

        for umbral in 0.47 0.48 0.49 0.50 0.51 0.52; do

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
