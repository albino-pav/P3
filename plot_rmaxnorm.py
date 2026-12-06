import matplotlib.pyplot as plt

umbral = [0.30, 0.35, 0.40, 0.43, 0.44, 0.45, 0.46, 0.47, 0.48, 0.50, 0.55]

score = [80.35, 84.23, 86.65, 87.38, 87.53, 87.56, 87.62, 87.65, 87.61, 87.21, 86.41]

uv = [24.09, 16.56, 11.20, 9.04, 8.36, 7.91, 7.35, 6.78, 6.37, 5.71, 3.93]

vu = [3.97, 6.09, 8.86, 10.78, 11.58, 12.35, 13.16, 14.06, 14.87, 17.04, 21.83]

plt.figure(figsize=(9, 7))

plt.subplot(2, 1, 1)
plt.plot(umbral, score, 'o-')
plt.xlabel("Umbral rmaxnorm")
plt.ylabel("Score TOTAL (%)")
plt.grid()

plt.subplot(2, 1, 2)
plt.plot(umbral, uv, 'o-', label="Sordo a sonoro")
plt.plot(umbral, vu, 'o-', label="Sonoro a sordo")
plt.xlabel("Umbral rmaxnorm")
plt.ylabel("Error (%)")
plt.legend()
plt.grid()

plt.tight_layout()
plt.savefig("figures/optimizacion_rmaxnorm.png", dpi=300)
plt.show()