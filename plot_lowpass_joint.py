import numpy as np
import matplotlib.pyplot as plt
import re
import os

os.makedirs("figures", exist_ok=True)

def plot_results(archivo, salida, titulo):

    with open(archivo) as f:
        texto = f.read()

    patron = (
        r"===== Cutoff = (\d+) \| pot = (-?\d+) "
        r"\| rmaxnorm = ([\d.]+) ====="
        r".*?TOTAL:\s*([\d.]+)"
    )

    resultados = {}

    for fc, pot, umbral, score in re.findall(
            patron, texto, re.DOTALL):

        resultados[(int(fc), int(pot), float(umbral))] = float(score)

    frecuencias = sorted(set(k[0] for k in resultados))
    potencias = sorted(set(k[1] for k in resultados))
    umbrales = sorted(set(k[2] for k in resultados))

    vmin = min(resultados.values())
    vmax = max(resultados.values())

    fig, axes = plt.subplots(
        1, len(frecuencias),
        figsize=(17, 5),
        constrained_layout=True
    )

    for ax, fc in zip(axes, frecuencias):

        matriz = np.array([
            [resultados[(fc, p, u)] for u in umbrales]
            for p in potencias
        ])

        im = ax.imshow(
            matriz,
            cmap="RdYlGn",
            vmin=vmin,
            vmax=vmax,
            aspect="auto",
            origin="lower"
        )

        ax.set_xticks(range(len(umbrales)))
        ax.set_xticklabels(umbrales)

        ax.set_yticks(range(len(potencias)))
        ax.set_yticklabels(potencias)

        ax.set_xlabel("rmaxnorm")
        ax.set_ylabel("pot (dB)")
        ax.set_title(f"Cutoff = {fc} Hz")

        for i in range(len(potencias)):
            for j in range(len(umbrales)):

                valor = matriz[i, j]

                ax.text(
                    j, i, f"{valor:.2f}",
                    ha="center",
                    va="center",
                    fontsize=9,
                    fontweight="bold" if valor == vmax else "normal"
                )

                if valor == vmax:
                    ax.add_patch(plt.Rectangle(
                        (j-0.5, i-0.5), 1, 1,
                        fill=False,
                        edgecolor="black",
                        linewidth=2.5
                    ))

    fig.colorbar(im, ax=axes, label="Score TOTAL (%)")
    fig.suptitle(titulo)

    plt.savefig(salida, dpi=300)
    plt.show()


plot_results(
    "resultados_lowpass_joint.txt",
    "figures/optimizacion_lowpass_joint.png",
    "Optimización conjunta con filtro paso bajo"
)

plot_results(
    "resultados_lowpass_joint_fino.txt",
    "figures/optimizacion_lowpass_joint_fino.png",
    "Optimización conjunta fina con filtro paso bajo"
)
