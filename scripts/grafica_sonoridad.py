import numpy as np
import matplotlib.pyplot as plt
import soundfile as sf

# Leer el archivo de audio de la práctica
x, fs = sf.read("prueba.wav")

# Parámetros utilizados por nuestro estimador C++
N = int(0.030 * fs)       # Tramas de 30 ms
salto = int(0.015 * fs)   # Desplazamiento de 15 ms

# Límites de búsqueda del pitch: 50-500 Hz
k_min = max(2, int(fs / 500))
k_max = min(1 + int(fs / 50), N // 2)

# Vectores para guardar las características
tiempos = []
potencias = []
r1norm_valores = []
rmaxnorm_valores = []

# Procesar cada trama del audio
for inicio in range(0, len(x) - N, salto):

    trama = x[inicio:inicio + N]

    # Autocorrelación, sin normalización previa
    r = np.correlate(trama, trama, mode="full")[N - 1:]

    # Evitar divisiones por cero
    if r[0] == 0:
        pot = 0.0
        r1norm = 0.0
        rmaxnorm = 0.0
    else:
        pot = r[0]

        # Autocorrelación normalizada en retardo 1
        r1norm = r[1] / r[0]

        # Máximo de autocorrelación en el rango permitido
        lag = k_min + np.argmax(r[k_min:k_max])
        rmaxnorm = r[lag] / r[0]

    # Tiempo correspondiente al centro de la trama
    tiempos.append((inicio + N / 2) / fs)
    potencias.append(pot)
    r1norm_valores.append(r1norm)
    rmaxnorm_valores.append(rmaxnorm)

# Leer el pitch exportado por WaveSurfer
datos_ws = np.loadtxt("pitch_wavesurfer.f0")
pitch_ws = datos_ws[:, 0]

# WaveSurfer se configuró con intervalos de 15 ms.
# La alineación temporal exacta aún debe verificarse.
# Instantes nominales de las estimaciones de WaveSurfer
# Se supone un intervalo de 15 ms y origen temporal en 0
tiempos_ws = np.arange(len(pitch_ws)) * 0.015

# Crear las cuatro gráficas
fig, ax = plt.subplots(4, 1, figsize=(12, 10), sharex=True)

ax[0].plot(tiempos_ws, pitch_ws, ".", markersize=4)
ax[0].set_ylabel("Pitch (Hz)")
ax[0].set_title("Pitch estimado por WaveSurfer")
ax[0].grid(True)

ax[1].plot(tiempos, potencias)
ax[1].set_ylabel("r[0]")
ax[1].set_title("Energía de la señal")
ax[1].grid(True)

ax[2].plot(tiempos, r1norm_valores)
ax[2].set_ylabel("r[1] / r[0]")
ax[2].set_title("Autocorrelación normalizada en retardo 1")
ax[2].grid(True)

ax[3].plot(tiempos, rmaxnorm_valores)
ax[3].axhline(0.6, color="red", linestyle="--",
              label="Umbral = 0.6")
ax[3].set_ylabel("rmaxnorm")
ax[3].set_xlabel("Tiempo (s)")
ax[3].set_title("Autocorrelación normalizada en el máximo secundario")
ax[3].legend()
ax[3].grid(True)

plt.tight_layout()
plt.savefig("grafica_sonoridad.png", dpi=300)
plt.show()
