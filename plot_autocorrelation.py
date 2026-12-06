import numpy as np
import matplotlib.pyplot as plt
from scipy.io import wavfile

# Cargar señal
fs, x = wavfile.read("prueba.wav")

# Seleccionar segmento de 30 ms
inicio = int(1.830 * fs)
N = int(0.030 * fs)
x = x[inicio:inicio+N].astype(float)

# Calcular autocorrelación normalizada
r = np.correlate(x, x, mode="full")[N-1:]
r = r / r[0]

# Eje temporal en milisegundos
t = np.arange(N) / fs * 1000

# Representar señal temporal
plt.subplot(2, 1, 1)
plt.plot(t, x)
plt.xlabel("Tiempo (ms)")
plt.ylabel("Amplitud")
plt.grid()

# Representar autocorrelación
plt.subplot(2, 1, 2)
plt.plot(t, r)
plt.xlabel("Retardo (ms)")
plt.ylabel("Autocorrelación normalizada")
plt.grid()

plt.tight_layout()
plt.savefig("autocorrelation.png", dpi=300)
plt.show()