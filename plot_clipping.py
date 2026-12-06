import matplotlib.pyplot as plt

ratio = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7]

score_v1 = [91.22, 91.17, 90.99, 90.88, 90.78, 90.39, 89.71, 88.35]
score_v2 = [91.22, 91.20, 91.18, 91.10, 91.00, 90.86, 90.63, 90.16]

gross_v1 = [1.30, 1.27, 1.12, 1.00, 0.98, 1.05, 1.26, 2.07]
gross_v2 = [1.30, 1.27, 1.16, 1.14, 1.40, 1.75, 2.54, 4.16]

plt.figure(figsize=(9, 7))

plt.subplot(2, 1, 1)
plt.plot(ratio, score_v1, 'o-', label="Implementación 1")
plt.plot(ratio, score_v2, 'o-', label="Implementación 2")
plt.xlabel("Ratio de clipping")
plt.ylabel("Score TOTAL (%)")
plt.xticks(ratio)
plt.legend()
plt.grid()

plt.subplot(2, 1, 2)
plt.plot(ratio, gross_v1, 'o-', label="Implementación 1")
plt.plot(ratio, gross_v2, 'o-', label="Implementación 2")
plt.xlabel("Ratio de clipping")
plt.ylabel("Error grueso (%)")
plt.xticks(ratio)
plt.legend()
plt.grid()

plt.tight_layout()
plt.savefig("figures/optimizacion_clipping.png", dpi=300)
plt.show()
