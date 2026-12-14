"""Compara la puntuació del script amb el pitch_evaluate original."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
from prova_metodes import ARREL, BIN, FITXERS

p=argparse.ArgumentParser()
p.add_argument('--regla', action='store_true')
p.add_argument('--sortida',default='resultats/verificacio.txt')
a=p.parse_args()
options=[]
if a.regla:
    r=json.loads((ARREL/'resultats/millor_regla.json').read_text())
    options=['--preset=base']+r['opcions']+[f'--median={r["mediana"]}']
    options += [f'--{n}={v}' for n,v in zip(('power','r1','rmaxnorm','zcr'),r['llindars'])]
    if r['octaves']: options+=['--octaves']
    if r['buits']: options+=['--gaps']
with tempfile.TemporaryDirectory() as folder:
    folder=Path(folder)
    refs=[]
    for wav in FITXERS:
        ref=folder/(wav.stem+'.f0ref'); shutil.copyfile(wav.with_suffix('.f0ref'),ref); refs.append(str(ref))
        subprocess.run([str(BIN),*options,str(wav),str(folder/(wav.stem+'.f0'))],check=True)
    result=subprocess.run([str(BIN.with_name('pitch_evaluate')),*refs],capture_output=True,text=True,check=True)
    text='Opcions: '+' '.join(options)+'\n\n'+result.stdout[result.stdout.index('### Summary'):]
    (ARREL/a.sortida).write_text(text)
    print(text)
