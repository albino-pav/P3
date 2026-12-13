import numpy as np
import matplotlib.pyplot as plt
from scipy.io import wavfile

# Lectura de la señal de audio
fs, signal = wavfile.read('/home/berta/PAV/P3/pitch_db/train/rl012.wav')
signal = signal.astype(np.float32)

# Segmento de 30 ms de un fonema sonoro
t_start = 0.50
duracion = 0.030

idx_start = int(t_start * fs)
N = int(duracion * fs)
frame = signal[idx_start : idx_start + N]
t_ms = np.arange(N) / fs * 1000.0

# Cálculo de la autocorrelación normalizada
r = np.correlate(frame, frame, mode='full')
r = r[len(r)//2:]
r_norm = r / r[0]

# Búsqueda del primer máximo secundario (50 Hz - 500 Hz)
npitch_min = int(fs / 500.0)
npitch_max = min(int(fs / 50.0), N // 2)

lag_max = npitch_min + np.argmax(r_norm[npitch_min:npitch_max])
T0_ms = (lag_max / fs) * 1000.0
f0_hz = fs / lag_max

# Representación gráfica
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9, 6))

# Subplot 1: Señal en el dominio del tiempo
ax1.plot(t_ms, frame)
idx_pic = np.argmax(frame[:lag_max])
t_pic1 = t_ms[idx_pic]
t_pic2 = t_pic1 + T0_ms

ax1.axvline(t_pic1, color='r', linestyle='--', label=f'Periodo T0 = {T0_ms:.2f} ms (f0 = {f0_hz:.1f} Hz)')
ax1.axvline(t_pic2, color='r', linestyle='--')
ax1.set_title('Señal temporal (segmento sonoro de 30 ms)')
ax1.set_xlabel('Tiempo (ms)')
ax1.set_ylabel('Amplitud')
ax1.legend(loc='upper right')
ax1.grid(True)

# Subplot 2: Autocorrelación
lags_ms = np.arange(len(r_norm)) / fs * 1000.0
ax2.plot(lags_ms[:npitch_max+20], r_norm[:npitch_max+20])
ax2.plot(T0_ms, r_norm[lag_max], 'ro', label=f'Primer máximo secundario (lag = {lag_max}, T0 = {T0_ms:.2f} ms)')
ax2.set_title('Autocorrelación normalizada')
ax2.set_xlabel('Retardo (ms)')
ax2.set_ylabel('r[l] / r[0]')
ax2.legend(loc='upper right')
ax2.grid(True)

plt.tight_layout()
plt.savefig('grafica_pitch_30ms.png', dpi=300)