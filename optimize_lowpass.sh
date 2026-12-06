#!/bin/bash

set -e
set -o pipefail

for cutoff in 0 500 750 1000 1250 1500 2000 2500 3000 4000; do

    echo "===== Cutoff = $cutoff Hz ====="

    for wav in pitch_db/train/*.wav; do
        get_pitch --cutoff "$cutoff" --rmaxnorm 0.41 --pot=-18 --median 3 "$wav" "${wav%.wav}.f0" > /dev/null
    done

    pitch_evaluate pitch_db/train/*.f0ref | tail -n 9

done
