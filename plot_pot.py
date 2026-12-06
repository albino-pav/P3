import matplotlib.pyplot as plt

umbral = [0.30, 0.35, 0.40, 0.43, 0.45, 0.47, 0.50, 0.55]

sin_pot = [80.35, 84.23, 86.65, 87.38, 87.56, 87.65, 87.21, 86.41]

con_pot = [87.76, 89.29, 90.04, 90.08, 89.83, 89.61, 88.78, 87.43]

plt.figure(figsize=(9, 5))

plt.plot(umbral, sin_pot, 'o-', label="Sin umbral de potencia")
plt.plot(umbral, con_pot, 'o-', label="Umbral de potencia = -30 dB")

plt.xlabel("Umbral rmaxnorm")
plt.ylabel("Score TOTAL (%)")
plt.legend()
plt.grid()
plt.tight_layout()
plt.savefig("figures/comparacion_pot.png", dpi=300)
plt.show()
