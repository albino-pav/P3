"""Proves sobre train. Des del directori P3: python scripts/prova_metodes.py."""
from pathlib import Path
import argparse
import csv
import itertools
import subprocess
import tempfile
import numpy as np

ARREL = Path(__file__).resolve().parents[1]
BIN = ARREL / 'build/release/src/get_pitch/get_pitch'
FITXERS = sorted((ARREL / 'pitch_db/train').glob('*.wav'))


def carrega(opcions):
    dades = []
    with tempfile.TemporaryDirectory() as carpeta:
        for wav in FITXERS:
            tsv = Path(carpeta) / 'features.tsv'
            subprocess.run([str(BIN), "--preset=base", *opcions, '--features=' + str(tsv), str(wav),
                            str(Path(carpeta) / 'f0')], check=True, stdout=subprocess.DEVNULL)
            f = np.loadtxt(tsv, skiprows=1, ndmin=2)
            ref = np.loadtxt(wav.with_suffix('.f0ref'))
            assert abs(len(ref) - len(f) - 2) <= 3, wav
            dades.append((f, ref))
    return dades


def resultat(dades, prediccions):
    u = v = uv = vu = vv = gross = 0
    fines = []
    for (_, ref), pred in zip(dades, prediccions):
        n = min(len(ref), len(pred))
        ref, pred = ref[:n], pred[:n]
        a, b = ref > 0, pred > 0
        u += (~a).sum(); v += a.sum()
        uv += (~a & b).sum(); vu += (a & ~b).sum(); vv += (a & b).sum()
        err = np.abs(pred[a & b] / ref[a & b] - 1)
        gross += (err > .2).sum()
        fines.append(np.sqrt(np.mean(err[err <= .2] ** 2)) if np.any(err <= .2) else 0)
    uu, ve, ue = u - uv, vv - gross / 2, vu + gross / 2
    fu = 2 * uu / (2 * uu + uv + ue + 1e-12)
    fv = 2 * ve / (2 * ve + uv + ue + 1e-12)
    fi = np.mean(fines)
    return [100 * np.sqrt(fu * fv) * (1 - fi), 100*uv/u, 100*vu/v,
            100*gross/max(vv, 1), 100*fi]


def postprocessa(y, mediana=1, octaves=False, buits=False, tolerance=0):
    y = y.copy()
    if octaves:
        antic = y.copy()
        for i in range(1, len(y)-1):
            if min(antic[i-1:i+2]) <= 0:
                continue
            vei = (antic[i-1] + antic[i+1]) / 2
            if abs(antic[i-1]/antic[i+1]-1) > .15:
                continue
            if abs(y[i]/2/vei-1) < .15:
                y[i] /= 2
            elif abs(y[i]*2/vei-1) < .15:
                y[i] *= 2
    if buits:
        antic = y.copy()
        for i in range(1, len(y)-1):
            if antic[i] == 0 and min(antic[i-1], antic[i+1]) > 0 and abs(antic[i-1]/antic[i+1]-1) < .15:
                y[i] = (antic[i-1]+antic[i+1])/2
    if mediana > 1:
        # Es llegeix sempre el vector anterior, sense canvis en cadena.
        antic = y.copy()
        pad = np.pad(y, mediana//2, mode='edge')
        y = np.median(np.lib.stride_tricks.sliding_window_view(pad, mediana), axis=1)
        keep = (antic > 0) & (y > 0) & (np.abs(y / np.maximum(antic, 1e-20) - 1) <= tolerance)
        y[keep] = antic[keep]
    y[0] = y[-1] = 0
    return y


def prediu(dades, llindars, mediana=1, octaves=False, buits=False):
    power, r1, rmax, zcr = llindars
    sortida = []
    for f, _ in dades:
        sonor = (f[:, 1] >= power) & (f[:, 2] >= r1) & (f[:, 3] > rmax) & (f[:, 4] <= zcr)
        y = np.r_[0, np.where(sonor, f[:, 6], 0), 0]
        sortida.append(postprocessa(y, mediana, octaves, buits))
    return sortida


def ajusta(dades, post=(1, False, False)):
    # Comencem amb llindars normals i reduïm el pas si no millorem.
    valors = np.array([-25., .6, .4, 1.])
    passos = np.array([10., .15, .12, .15])
    limits = [(-100, 0), (-1, 1), (0, 1), (.05, 1)]
    millor = resultat(dades, prediu(dades, valors, *post))[0]
    for ronda in range(8):
        canvi = False
        for k, (lo, hi) in enumerate(limits):
            for signe in (-1, 1):
                nou = valors.copy(); nou[k] = np.clip(nou[k]+signe*passos[k], lo, hi)
                score = resultat(dades, prediu(dades, nou, *post))[0]
                if score > millor + 1e-7:
                    valors, millor, canvi = nou, score, True
        if not canvi:
            passos /= 2
    return valors, resultat(dades, prediu(dades, valors, *post))


if __name__ == '__main__':
    dades = carrega([])
    files = []
    for llindar in (.4, .5, .6):
        t = [-1000, -1, llindar, 1]
        files.append([str(llindar), *t, *resultat(dades, prediu(dades, t))])
    t, r = ajusta(dades)
    files.append(['tres indicadors i ZCR', *t, *r])
    with (ARREL/'resultats/llindars.csv').open('w') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['prova','power','r1','rmax','zcr','TOTAL','UV','VU','gross','fine'])
        w.writerows(files)
    print(*files, sep='\n')
