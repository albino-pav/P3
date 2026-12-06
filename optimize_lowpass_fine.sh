#!/bin/bash

set -e
set -o pipefail

for cutoff in 200 250 300 350 400 450 500 550 600 650 700 1100 1150 1200 1250 1300 1350 1400; do

    echo "===== Cutoff = $cutoff Hz ====="

    for wav in pitch_db/train/*.wav; do
        get_pitch --cutoff "$cutoff" --rmaxnorm 0.41 --pot=-18 --median 3 "$wav" "${wav%.wav}.f0" > /dev/null
    done

    pitch_evaluate pitch_db/train/*.f0ref | tail -n 9

done
