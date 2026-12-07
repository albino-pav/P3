from pathlib import Path

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from scipy.io import wavfile


# Rutas relativas a la carpeta del proyecto.
PROYECTO = Path(__file__).resolve().parent.parent
FIGURAS = PROYECTO / "figuras"
FIGURAS.mkdir(exist_ok=True)

PASO = 0.015
OFFSET_WAVESURFER = 0.0

# Leer audio.
fs, audio = wavfile.read(PROYECTO / "prueba.wav")
audio = audio.astype(float)

if audio.ndim == 2:
    audio = audio.mean(axis=1)

pico = np.max(np.abs(audio))
if pico > 0:
    audio /= pico

tiempo_audio = np.arange(len(audio)) / fs

# Nuestro programa guarda una frecuencia por línea.
pitch_propio = np.loadtxt(PROYECTO / "prueba.f0").reshape(-1)

# Wavesurfer exporta varias columnas: la primera contiene F0.
datos_ws = np.loadtxt(
    PROYECTO / "prueba_wavesurfer.f0",
    ndmin=2,
)
pitch_ws = datos_ws[:, 0]

# Mantener el número de tramas y el paso de cada contorno.
tiempo_propio = np.arange(len(pitch_propio)) * PASO
tiempo_ws = OFFSET_WAVESURFER + np.arange(len(pitch_ws)) * PASO

# Los ceros indican tramas sordas: dejarlas como huecos.
propio_visible = np.where(pitch_propio > 0, pitch_propio, np.nan)
ws_visible = np.where(pitch_ws > 0, pitch_ws, np.nan)

fig, ejes = plt.subplots(
    2,
    1,
    figsize=(12, 6),
    sharex=True,
    constrained_layout=True,
)

ejes[0].plot(
    tiempo_audio,
    audio,
    color="#444444",
    linewidth=0.6,
)
ejes[0].set_title("Señal temporal — prueba.wav")
ejes[0].set_ylabel("Amplitud normalizada")
ejes[0].grid(alpha=0.2)

ejes[1].plot(
    tiempo_propio,
    propio_visible,
    ".-",
    color="#0072B2",
    linewidth=1,
    markersize=3,
    label="Nuestro estimador (umbral 0,42)",
)

ejes[1].plot(
    tiempo_ws,
    ws_visible,
    ".-",
    color="#D55E00",
    linewidth=1,
    markersize=3,
    label="WaveSurfer (ESPS)",
)

ejes[1].set_title("Comparación de F0 — paso de 15 ms")
ejes[1].set_xlabel("Tiempo (s)")
ejes[1].set_ylabel("Frecuencia fundamental (Hz)")
ejes[1].set_ylim(50, 500)
ejes[1].set_xlim(0, len(audio) / fs)
ejes[1].grid(alpha=0.25)
ejes[1].legend(loc="upper right")

for extension in ("png", "pdf"):
    destino = FIGURAS / f"comparacion_pitch.{extension}"
    fig.savefig(destino, dpi=200)
    print(f"Guardado: {destino}")

plt.close(fig)

print(f"Tramas propias: {len(pitch_propio)}")
print(f"Tramas WaveSurfer: {len(pitch_ws)}")
print("Los huecos representan tramas clasificadas como sordas.")