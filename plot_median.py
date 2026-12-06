import matplotlib.pyplot as plt

longitud = [1, 3, 5, 7, 9, 11]

score = [90.77, 91.22, 90.76, 89.33, 87.92, 85.65]

uv = [3.99, 3.55, 3.53, 3.95, 4.41, 5.34]
vu = [10.16, 9.10, 9.63, 11.36, 12.66, 15.72]

plt.figure(figsize=(9, 7))

plt.subplot(2, 1, 1)
plt.plot(longitud, score, 'o-')
plt.xlabel("Longitud del filtro de mediana")
plt.ylabel("Score TOTAL (%)")
plt.xticks(longitud)
plt.grid()

plt.subplot(2, 1, 2)
plt.plot(longitud, uv, 'o-', label="Sordo a sonoro")
plt.plot(longitud, vu, 'o-', label="Sonoro a sordo")
plt.xlabel("Longitud del filtro de mediana")
plt.ylabel("Error (%)")
plt.xticks(longitud)
plt.legend()
plt.grid()

plt.tight_layout()
plt.savefig("figures/optimizacion_mediana.png", dpi=300)
plt.show()
