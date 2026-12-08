
import numpy as np
import matplotlib.pyplot as plt
from scipy.io import wavfile
from scipy.signal import find_peaks

# Leer el audio
fs, x = wavfile.read("prueba.wav")

x = x.astype(float)
x /= np.max(np.abs(x))

# Seleccionar un segmento sonoro de 30 ms
inicio = 0.750
duracion = 0.030

n0 = int(inicio * fs)
N = int(duracion * fs)

segmento = x[n0:n0 + N]

# Eje temporal en milisegundos
t = np.arange(len(segmento)) / fs * 1000

# Calcular autocorrelacion
r = np.correlate(segmento, segmento, mode="full")
r = r[len(segmento) - 1:]
r = r / r[0]

# Buscar maximos secundarios
picos, _ = find_peaks(r)

lag_min = int(fs / 500)
lag_max = min(int(fs / 50), len(r) - 1)

candidatos = picos[
    (picos >= lag_min) &
    (picos <= lag_max) &
    (r[picos] > 0)
]

if len(candidatos) == 0:
    raise ValueError("Selecciona otro segmento sonoro")

lag = candidatos[0]

periodo = lag / fs * 1000
f0 = fs / lag

# Eje de retardos
retardos = np.arange(len(r)) / fs * 1000

# Crear los dos subplots
fig, ax = plt.subplots(2, 1, figsize=(12, 7))

# Señal temporal
ax[0].plot(t, segmento, color="blue")
ax[0].axvline(0, color="red", linestyle="--")
ax[0].axvline(periodo, color="red", linestyle="--")
ax[0].set_title(f"Periodo = Señal temporal - T0 = {periodo:.2f} ms")
ax[0].set_xlabel("Tiempo (ms)")
ax[0].set_ylabel("Amplitud")
ax[0].grid(True)

# Autocorrelacion
ax[1].plot(retardos, r, color="blue")
ax[1].scatter(periodo, r[lag], color="red")
ax[1].axvline(periodo, color="red", linestyle="--")
ax[1].set_title(f"Freq fundamental = Autocorrelación - F0 = {f0:.2f} Hz")
ax[1].set_xlabel("Retardo (ms)")
ax[1].set_ylabel("Autocorrelación normalizada")
ax[1].grid(True)

plt.tight_layout()

plt.savefig(
    "graficas/autocorrelacion.png",
    dpi=300
)

print(f"Periodo de pitch: {periodo:.2f} ms")
print(f"Frecuencia fundamental: {f0:.2f} Hz")

plt.show()
