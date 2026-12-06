import numpy as np
import matplotlib.pyplot as plt

umbral = [0.35, 0.40, 0.41, 0.42, 0.43, 0.44, 0.45, 0.47]
pot = [-40, -35, -30, -25, -20, -15]

score = [
    [87.90, 88.95, 89.07, 89.15, 89.14, 89.05, 88.95, 88.80],
    [88.92, 89.79, 89.89, 89.94, 89.90, 89.79, 89.67, 89.46],
    [89.29, 90.04, 90.10, 90.13, 90.08, 89.98, 89.83, 89.61],
    [89.69, 90.33, 90.38, 90.37, 90.29, 90.18, 90.03, 89.79],
    [90.12, 90.57, 90.59, 90.57, 90.46, 90.35, 90.19, 89.89],
    [90.22, 90.53, 90.52, 90.44, 90.32, 90.19, 90.02, 89.66]
]

plt.figure(figsize=(10, 5))
plt.imshow(score, cmap="RdYlGn", aspect="auto")
plt.colorbar(label="Score TOTAL (%)")

plt.xticks(range(len(umbral)), umbral)
plt.yticks(range(len(pot)), pot)

for i in range(len(pot)):
    for j in range(len(umbral)):
        plt.text(j, i, f"{score[i][j]:.2f}", ha="center", va="center")

plt.xlabel("Umbral rmaxnorm")
plt.ylabel("Umbral de potencia (dB)")
plt.tight_layout()
plt.savefig("figures/optimizacion_conjunta.png", dpi=300)
plt.show()
