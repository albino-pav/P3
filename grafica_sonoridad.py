

import json
import os
import subprocess
import wave
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.io import wavfile

ROOT = os.path.dirname(os.path.abspath(__file__))
IMG_DIR = os.path.join(ROOT, "graficas")
os.makedirs(IMG_DIR, exist_ok=True)

GET_PITCH = os.path.join(ROOT, "build", "release", "src", "get_pitch", "get_pitch")
WAV_PATH = os.path.join(ROOT, "prueba.wav")
F0_PATH = os.path.join(ROOT, "prueba.f0")
F0REF_PATH = os.path.join(ROOT, "prueba.f0ref")

pot_th=-50.0
r1_th=0.25
rmax_th=0.33
zcr_th=0.12

# Ejecutar get_pitch sin --dump-features
subprocess.run([GET_PITCH, WAV_PATH, F0_PATH], check=True)

# Leer audio y calcular características trama a trama (30 ms ventana, 15 ms desplazamiento)
fs, x = wavfile.read(WAV_PATH)
x = x.astype(np.float32) / 32768.0  # Normalizar PCM 16-bit como wavfile_mono

frame_len = int(0.030 * fs)
frame_shift = int(0.015 * fs)
i_hamm = np.arange(frame_len, dtype=np.float32)
window = 0.53836 - 0.46164 * np.cos(2.0 * np.pi * i_hamm / (frame_len - 1))

npitch_min = max(2, int(fs / 500.0))
npitch_max = min(frame_len // 2, 1 + int(fs / 50.0))

pot_list, r1_list, rmax_list, zcr_list = [], [], [], []

for start in range(0, len(x) - frame_len + 1, frame_shift):
    frame = x[start:start + frame_len]
    
    # ZCR (antes o después de enventanar, el signo no cambia con Hamming > 0)
    zcr_val = np.mean(np.abs(np.diff(np.signbit(frame))))
    
    # Enventanado y autocorrelación
    xw = frame * window
    r = np.array([np.dot(xw[l:], xw[:frame_len - l]) / frame_len for l in range(npitch_max)])
    if r[0] == 0.0:
        r[0] = 1e-10
        
    pot_val = 10.0 * np.log10(r[0])
    r1_val = r[1] / r[0]
    
    k = 1
    while k < len(r) and r[k] >= 0.0:
        k += 1
    inicio = max(k, npitch_min)
    if inicio < len(r):
        lag = inicio + int(np.argmax(r[inicio:]))
        rmax_val = max(0.0, r[lag] / r[0])
    else:
        rmax_val = 0.0
        
    pot_list.append(pot_val)
    r1_list.append(r1_val)
    rmax_list.append(rmax_val)
    zcr_list.append(zcr_val)

pot = np.array(pot_list)
r1norm = np.array(r1_list)
rmaxnorm = np.array(rmax_list)
zcr = np.array(zcr_list)

f0 = np.loadtxt(F0_PATH)
f0ref = np.loadtxt(F0REF_PATH)

n = min(len(f0), len(f0ref), len(pot))
f0 = f0[:n]
f0ref = f0ref[:n]
pot = pot[:n]
r1norm = r1norm[:n]
rmaxnorm = rmaxnorm[:n]
zcr = zcr[:n]
t = np.arange(n) * 0.015

# Sonoritat + pitch
fig, axs = plt.subplots(5, 1, figsize=(11, 11), sharex=True)
f0ref_plot = np.where(f0ref == 0, np.nan, f0ref)
axs[0].plot(t, f0ref_plot, "o", color="#1f77b4", markersize=3.5, label="Referència / Wavesurfer (F0)")
axs[0].set_ylabel("F0 (Hz)")
axs[0].set_title("Estimació de pitch (Wavesurfer/ref) i característiques de sonoritat (desplaçament = 15 ms)")
axs[0].legend(loc="upper right")
axs[0].grid(True, alpha=0.4)

axs[1].plot(t, pot, color="#2ca02c", linewidth=1.1)
axs[1].axhline(y=pot_th, color="r", linestyle="--", alpha=0.8, label=f"Llindar ({pot_th:.1f} dB)")
axs[1].set_ylabel("Potència (dB)")
axs[1].legend(loc="upper right")
axs[1].grid(True, alpha=0.4)

axs[2].plot(t, r1norm, color="#9467bd", linewidth=1.1)
axs[2].axhline(y=r1_th, color="r", linestyle="--", alpha=0.8, label=f"Llindar ({r1_th:.2f})")
axs[2].set_ylabel("r1norm")
axs[2].legend(loc="upper right")
axs[2].grid(True, alpha=0.4)

axs[3].plot(t, rmaxnorm, color="#17becf", linewidth=1.1)
axs[3].axhline(y=rmax_th, color="r", linestyle="--", alpha=0.8, label=f"Llindar ({rmax_th:.2f})")
axs[3].set_ylabel("rmaxnorm")
axs[3].legend(loc="upper right")
axs[3].grid(True, alpha=0.4)

axs[4].plot(t, zcr, color="#333333", linewidth=1.1)
axs[4].axhline(y=zcr_th, color="r", linestyle="--", alpha=0.8, label=f"Llindar ({zcr_th:.2f})")
axs[4].set_ylabel("ZCR")
axs[4].set_xlabel("Temps (s)")
axs[4].legend(loc="upper right")
axs[4].grid(True, alpha=0.4)

plt.tight_layout()
out_son = os.path.join(IMG_DIR, "grafica_completa_sonoritat.png")
plt.savefig(out_son, dpi=180)
plt.close(fig)
print("Saved", out_son)

# Comparativa Pitch
fig2, ax = plt.subplots(figsize=(11, 4.8))
f0_plot = np.where(f0 == 0, np.nan, f0)
ax.plot(t, f0ref_plot, "s", color="#ff7f0e", markersize=5.5, alpha=0.75, label="Referència (Wavesurfer / .f0ref)")
ax.plot(t, f0_plot, "o", color="#1f77b4", markersize=3.5, label="Estimador propi (get_pitch)")
ax.set_title("Comparativa de l'estimador de pitch: Referència vs get_pitch (prueba.wav)")
ax.set_xlabel("Temps (s)")
ax.set_ylabel("F0 (Hz)")
ax.legend(loc="upper right")
ax.grid(True, alpha=0.4)
plt.tight_layout()
out_cmp = os.path.join(IMG_DIR, "grafica_comparativa_pitch.png")
plt.savefig(out_cmp, dpi=180)
plt.close(fig2)
print("Saved", out_cmp)