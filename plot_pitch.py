import numpy as np
import matplotlib.pyplot as plt

# Cargar ambas estimaciones de pitch
f0 = np.loadtxt("prueba.f0")
f0_ws = np.loadtxt("prueba_wavesurfer.f0", usecols=0)

# Ejes temporales
t = np.arange(len(f0)) * 0.015
t_ws = np.arange(len(f0_ws)) * 0.015 + 0.00375

# Representar ambos estimadores
plt.figure(figsize=(12, 4))
plt.plot(t, f0, '.', label="Estimador Andrés")
plt.plot(t_ws, f0_ws, '.', label="WaveSurfer")

plt.xlabel("Tiempo (s)")
plt.ylabel("Pitch (Hz)")
plt.legend()
plt.grid()
plt.tight_layout()
plt.savefig("figures/comparacion_wavesurfer.png", dpi=300)
plt.show()
