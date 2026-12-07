from pathlib import Path

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from scipy.io import wavfile


PROYECTO = Path(__file__).resolve().parent.parent
FIGURAS = PROYECTO / "figuras"
FIGURAS.mkdir(exist_ok=True)

PASO = 0.015
UMBRAL_POT = -40.0
UMBRAL_R1 = 0.30
UMBRAL_RMAX = 0.42

# Leer audio y normalizar únicamente para su representación.
fs, audio = wavfile.read(PROYECTO / "prueba.wav")
audio = audio.astype(float)

if audio.ndim == 2:
    audio = audio.mean(axis=1)

pico = np.max(np.abs(audio))
if pico > 0:
    audio /= pico

tiempo_audio = np.arange(len(audio)) / fs

# Características exportadas por el estimador.
datos = np.loadtxt(
    PROYECTO / "datos" / "caracteristicas_prueba.tsv",
    ndmin=2,
)

if datos.shape[1] != 4:
    raise ValueError("Se esperaban cuatro columnas de características.")

r0, potencia, r1norm, rmaxnorm = datos.T

# F0 contiene dos ceros de frontera adicionales.
f0 = np.loadtxt(PROYECTO / "prueba.f0").reshape(-1)

if len(f0) != len(datos) + 2:
    raise ValueError(
        "El pitch y las características no corresponden "
        "al mismo número de tramas."
    )

tiempo_f0 = np.arange(len(f0)) * PASO
tiempo_caracteristicas = (np.arange(len(datos)) + 1) * PASO

# Comprobar la regla de decisión usando los datos exportados.
# La impresión del C++ redondea valores, por lo que cerca de
# un umbral puede haber pequeñas diferencias numéricas.
sonora_regla = (
    (potencia >= UMBRAL_POT)
    & (r1norm >= UMBRAL_R1)
    & (rmaxnorm >= UMBRAL_RMAX)
)
sonora_programa = f0[1:-1] > 0

diferencias = np.count_nonzero(sonora_regla != sonora_programa)
print(f"Discrepancias de clasificación al releer los datos: {diferencias}")

fig, ejes = plt.subplots(
    6,
    1,
    figsize=(13, 12),
    sharex=True,
    constrained_layout=True,
)

fig.suptitle(
    "Análisis de sonoridad — prueba.wav\n"
    "Ventana rectangular de 30 ms y desplazamiento de 15 ms",
    fontsize=14,
)

# 1. Audio.
ejes[0].plot(
    tiempo_audio, audio,
    color="#444444", linewidth=0.6,
)
ejes[0].set_ylabel("Amplitud\nnormalizada")

# 2. Pitch: los ceros se dejan como huecos.
f0_visible = np.where(f0 > 0, f0, np.nan)

ejes[1].plot(
    tiempo_f0, f0_visible,
    ".-", color="#0072B2", markersize=3, linewidth=1,
    label="Nuestro estimador",
)

# Añadir WaveSurfer si su exportación está disponible.
archivo_ws = PROYECTO / "prueba_wavesurfer.f0"

if archivo_ws.exists():
    datos_ws = np.loadtxt(archivo_ws, ndmin=2)
    f0_ws = datos_ws[:, 0]
    tiempo_ws = np.arange(len(f0_ws)) * PASO

    ejes[1].plot(
        tiempo_ws,
        np.where(f0_ws > 0, f0_ws, np.nan),
        ".-",
        color="#D55E00",
        markersize=3,
        linewidth=1,
        label="WaveSurfer ESPS (origen gráfico 0 s)",
    )

ejes[1].set_ylabel("F0 (Hz)")
ejes[1].set_ylim(50, 500)
ejes[1].legend(loc="upper right", fontsize=8)

# 3. Energía r[0], en escala logarítmica para ver valores pequeños.
ejes[2].semilogy(
    tiempo_caracteristicas, r0,
    color="#009E73", linewidth=1,
)
ejes[2].axhline(
    10 ** (UMBRAL_POT / 10),
    color="#CC3311",
    linestyle="--",
    label="Umbral equivalente: 0,0001",
)
ejes[2].set_ylabel("r[0]\n(escala log)")
ejes[2].legend(loc="upper right", fontsize=8)

# 4. Energía en dB, tal como se usa en el código.
ejes[3].plot(
    tiempo_caracteristicas, potencia,
    color="#009E73", linewidth=1,
)
ejes[3].axhline(
    UMBRAL_POT,
    color="#CC3311",
    linestyle="--",
    label="Umbral: −40 dB",
)
ejes[3].set_ylabel("10 log₁₀(r[0])\n(dB)")
ejes[3].legend(loc="upper right", fontsize=8)

# 5. Autocorrelación normalizada en retardo 1.
ejes[4].plot(
    tiempo_caracteristicas, r1norm,
    color="#0072B2", linewidth=1,
)
ejes[4].axhline(
    UMBRAL_R1,
    color="#CC3311",
    linestyle="--",
    label="Umbral: 0,30",
)
ejes[4].set_ylabel("r1norm")
ejes[4].set_ylim(-1.05, 1.05)
ejes[4].legend(loc="upper right", fontsize=8)

# 6. Autocorrelación normalizada en el retardo seleccionado.
ejes[5].plot(
    tiempo_caracteristicas, rmaxnorm,
    color="#AA4499", linewidth=1,
)
ejes[5].axhline(
    UMBRAL_RMAX,
    color="#CC3311",
    linestyle="--",
    label="Umbral: 0,42",
)
ejes[5].set_ylabel("rmaxnorm")
ejes[5].set_ylim(-1.05, 1.05)
ejes[5].legend(loc="upper right", fontsize=8)

# Sombrear las tramas clasificadas como sonoras por nuestro programa.
# Es la decisión del estimador, no una etiqueta de referencia.
for eje in ejes[2:]:
    for instante, sonora in zip(
        tiempo_caracteristicas, sonora_programa
    ):
        if sonora:
            eje.axvspan(
                instante - PASO / 2,
                instante + PASO / 2,
                color="#009E73",
                alpha=0.10,
                linewidth=0,
            )

for eje in ejes:
    eje.grid(alpha=0.2)
    eje.set_xlim(0, len(audio) / fs)

ejes[-1].set_xlabel(
    "Tiempo (s) — fondo verde: trama clasificada como sonora "
    "por nuestro estimador"
)

for extension in ("png", "pdf"):
    destino = FIGURAS / f"sonoridad_prueba.{extension}"
    fig.savefig(destino, dpi=200)
    print(f"Guardado: {destino}")

plt.close(fig)