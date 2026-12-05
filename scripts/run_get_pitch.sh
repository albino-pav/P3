#!/bin/bash

set -euo pipefail

# Ejecutar desde la raíz de P3.
# Sin argumentos se utilizan los valores predeterminados del programa.


for wav in pitch_db/train/*.wav; do
  salida="${wav%.wav}.f0"

  echo "Procesando: $wav"
  get_pitch "$@" "$wav" "$salida"
done

pitch_evaluate pitch_db/train/*.f0ref