import numpy as np
import matplotlib.pyplot as plt
import re
import os

os.makedirs("figures", exist_ok=True)

# Lectura de resultados
resultados = {}

for archivo in ["resultados_lowpass.txt",
                "resultados_lowpass_fino.txt"]:

    with open(archivo) as f:
        texto = f.read()

    bloques = texto.split("===== Cutoff = ")[1:]

    for bloque in bloques:

        fc = int(bloque.split()[0])

        uv = float(re.search(
            r"Unvoiced frames as voiced:.*?\(([\d.]+) %",
            bloque).group(1))

        vu = float(re.search(
            r"Voiced frames as unvoiced:.*?\(([\d.]+) %",
            bloque).group(1))

        gross = float(re.search(
            r"Gross voiced errors.*?:.*?\(([\d.]+) %",
            bloque).group(1))

        score = float(re.search(
            r"TOTAL:\s*([\d.]+)", bloque).group(1))

        resultados[fc] = [score, uv, vu, gross]

# Separar la referencia sin filtro
referencia = resultados.pop(0)[0]

fc = sorted(resultados.keys())
datos = np.array([resultados[f] for f in fc])

fig, ax = plt.subplots(3, 1, figsize=(11, 10),
                       sharex=True)

# Score TOTAL
ax[0].plot(fc, datos[:, 0], "o-", label="Con filtro")
ax[0].axhline(referencia, linestyle="--",
              color="gray", label="Sin filtro")
ax[0].set_ylabel("Score TOTAL (%)")
ax[0].set_title("Optimización de la frecuencia de corte")
ax[0].legend()
ax[0].grid()

# Clasificación sonoro/sordo
ax[1].plot(fc, datos[:, 1], "o-",
           label="Sordo a sonoro")
ax[1].plot(fc, datos[:, 2], "o-",
           label="Sonoro a sordo")
ax[1].set_ylabel("Error (%)")
ax[1].legend()
ax[1].grid()

# Error grueso
ax[2].plot(fc, datos[:, 3], "o-")
ax[2].set_ylabel("Error grueso (%)")
ax[2].set_xlabel("Frecuencia de corte (Hz)")
ax[2].grid()

plt.tight_layout()
plt.savefig("figures/optimizacion_lowpass.png", dpi=300)
plt.show()
