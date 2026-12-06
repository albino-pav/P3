import matplotlib.pyplot as plt

umbral = [0.38, 0.39, 0.40, 0.41, 0.42, 0.43]
pot = [-24, -22, -21, -20, -19, -18, -16]

score = [
    [90.27, 90.34, 90.40, 90.45, 90.43, 90.35],
    [90.35, 90.42, 90.45, 90.49, 90.48, 90.38],
    [90.41, 90.48, 90.50, 90.54, 90.52, 90.42],
    [90.49, 90.55, 90.57, 90.59, 90.57, 90.46],
    [90.59, 90.65, 90.67, 90.69, 90.66, 90.56],
    [90.63, 90.68, 90.69, 90.70, 90.66, 90.55],
    [90.53, 90.58, 90.58, 90.58, 90.53, 90.40]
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
plt.savefig("figures/optimizacion_fina.png", dpi=300)
plt.show()
