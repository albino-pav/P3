"""Fa servir el mateix Snack/ESPS que el panell de pitch de WaveSurfer (macOS)."""
from pathlib import Path
import tkinter as tk

arrel = Path(__file__).resolve().parents[1]
app = Path('/Applications/WaveSurfer.app/Contents')
finestra = tk.Tk()
finestra.withdraw()
finestra.tk.call('lappend', 'auto_path', str(app/'lib/snack2.2'))
finestra.tk.call('package', 'require', 'snack')
finestra.tk.call('snack::sound', 'so', '-file', str(arrel/'prueba.wav'))
valors = finestra.tk.call('so', 'pitch', '-method', 'ESPS', '-minpitch', 50,
                          '-maxpitch', 500, '-framelength', .015, '-windowlength', .0075)
with (arrel/'resultats/wavesurfer.tsv').open('w') as f:
    f.write('time\tf0\n')
    for i, fila in enumerate(valors):
        fila = finestra.tk.splitlist(fila) if isinstance(fila, str) else fila
        # WaveSurfer situa el primer punt a mitja finestra: 7.5/2 ms.
        f.write(f'{i*.015+.00375:.8f}\t{float(fila[0]):.8f}\n')
finestra.destroy()
print(len(valors), 'punts ESPS, salt de 15 ms')
