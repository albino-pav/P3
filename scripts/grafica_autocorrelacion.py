import numpy as np
import matplotlib.pyplot as plt
import soundfile as sf

# Leer el audio real de la práctica
x, fs = sf.read("prueba.wav")

# Seleccionar automáticamente una trama sonora de 30 ms
f0_ref = np.loadtxt("prueba.f0ref")
N = int(0.030 * fs)
salto = int(0.015 * fs)

indices = np.where(f0_ref > 0)[0]
print("Tramas sonoras:", indices[:20])

if len(indices) == 0:
    raise ValueError("No hay tramas sonoras en la referencia.")

# Buscar una trama sonora situada dentro del audio
inicio = None
f0 = None

# Seleccionar la trama sonora 55
i = 55
inicio = i * salto
f0 = f0_ref[i]

if inicio + N > len(x):
    raise ValueError("La trama seleccionada supera la duración del audio.")

if inicio is None:
    raise ValueError("No se encontró una trama sonora completa.")

trama = x[inicio:inicio + N]
tiempo = np.arange(N) / fs * 1000

# Calcular la autocorrelación
r = np.correlate(trama, trama, mode="full")
r = r[N - 1:]
r = r / r[0]

retardos = np.arange(len(r)) / fs * 1000

# Periodo fundamental de referencia
T0 = 1000 / f0

# Buscar el máximo de autocorrelación en el rango permitido
k_min = max(1, int(fs / 500))
k_max = min(len(r), int(fs / 50) + 1)

k_maximo = k_min + np.argmax(r[k_min:k_max])
T_estimado = 1000 * k_maximo / fs
# Buscar un máximo local cerca del período de referencia
k_ref = int(round(fs / f0))

# Buscar en un margen del 20 % alrededor del período esperado
k_inicio = max(1, int(k_ref * 0.8))
k_final = min(len(r), int(k_ref * 1.2) + 1)

k_fundamental = k_inicio + np.argmax(r[k_inicio:k_final])
T_fundamental = 1000 * k_fundamental / fs
# Localizar máximos locales dentro del rango de pitch permitido
maximos_locales = []

for k in range(k_min, k_max - 1):
    if r[k] > r[k - 1] and r[k] >= r[k + 1]:
        maximos_locales.append(k)

if maximos_locales:
    k_primer_maximo = maximos_locales[0]
    T_primer_maximo = 1000 * k_primer_maximo / fs
    print(f"Primer máximo local: {T_primer_maximo:.2f} ms")
else:
    print("No se encontraron máximos locales en el intervalo.")

# Crear las dos gráficas
fig, ax = plt.subplots(2, 1, figsize=(10, 7))

ax[0].plot(tiempo, trama)
# Señalar un intervalo de duración T0 sobre la señal temporal
t_inicio = 3.4
t_final = t_inicio + T_fundamental

ax[0].axvline(t_inicio, color="purple", linestyle=":")
ax[0].axvline(t_final, color="purple", linestyle=":")

ax[0].annotate(
    "",
    xy=(t_final, 0.13),
    xytext=(t_inicio, 0.13),
    arrowprops=dict(arrowstyle="<->", color="purple", lw=2)
)

ax[0].text(
    (t_inicio + t_final) / 2,
    0.135,
    f"T₀ ≈ {T_fundamental:.2f} ms",
    ha="center",
    color="purple"
)
ax[0].axvline(T0, color="red", linestyle="--",
              label=f"T₀ referencia = {T0:.2f} ms")
ax[0].set_title("Señal temporal de una trama sonora (30 ms)")
ax[0].set_xlabel("Tiempo (ms)")
ax[0].set_ylabel("Amplitud")
ax[0].legend()
ax[0].grid(True)

# Representar la autocorrelación normalizada
ax[1].plot(retardos, r, color="steelblue")

# Marcar el primer máximo secundario dentro del rango de búsqueda
ax[1].plot(
    T_primer_maximo,
    r[k_primer_maximo],
    "ro",
    markersize=9,
    label=f"Primer máximo secundario = {T_primer_maximo:.2f} ms"
)

# Línea vertical indicando el período detectado
ax[1].axvline(
    T_primer_maximo,
    color="red",
    linestyle="--",
    alpha=0.8
)

ax[1].set_title("Autocorrelación normalizada de una trama sonora")
ax[1].set_xlabel("Retardo (ms)")
ax[1].set_ylabel("Autocorrelación normalizada")
ax[1].set_xlim(0, 15)
ax[1].legend()
ax[1].grid(True)

plt.tight_layout()
plt.savefig("grafica_autocorrelacion.png", dpi=300)
plt.show()