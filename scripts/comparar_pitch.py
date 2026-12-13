
import numpy as np
import matplotlib.pyplot as plt

# Leer las estimaciones de nuestro programa
pitch_nuestro = np.loadtxt("prueba.f0")

# Leer las estimaciones de WaveSurfer
# La primera columna contiene la frecuencia fundamental
datos_ws = np.loadtxt("pitch_wavesurfer.f0")
pitch_ws = datos_ws[:, 0]

# Desplazamiento entre tramas: 15 ms
salto = 0.015

# Nuestro programa añade un cero al inicio y otro al final.
# Las estimaciones reales corresponden a los centros de las tramas.
pitch_nuestro = pitch_nuestro[1:-1]
tiempos_nuestro = (np.arange(len(pitch_nuestro)) + 1) * salto

# Instantes nominales de WaveSurfer.
# Se utiliza provisionalmente el mismo instante inicial.
# La alineación exacta aún no se ha verificado.
tiempos_ws = (np.arange(len(pitch_ws)) + 1) * salto

# Crear gráfica comparativa
plt.figure(figsize=(12, 5))

plt.plot(
    tiempos_nuestro,
    pitch_nuestro,
    "b.",
    markersize=5,
    label="Nuestro estimador"
)

plt.plot(
    tiempos_ws,
    pitch_ws,
    "r.",
    markersize=4,
    alpha=0.65,
    label="WaveSurfer"
)

plt.title("Comparación de estimaciones de pitch")
plt.xlabel("Tiempo nominal (s)")
plt.ylabel("Frecuencia fundamental F₀ (Hz)")
plt.ylim(0, 550)
plt.grid(True)
plt.legend()

plt.tight_layout()
plt.savefig("comparacion_pitch.png", dpi=300)
plt.show()
