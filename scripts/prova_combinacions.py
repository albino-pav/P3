"""Matriu de proves. Les dades de referència només es fan servir per puntuar."""
from pathlib import Path
import csv
import itertools
import json
import hashlib
import pickle
import numpy as np
from prova_metodes import ARREL, carrega, ajusta, prediu, resultat

CACHE = ARREL / 'resultats/cache'
CACHE.mkdir(exist_ok=True)
FILES = []


def dades(opcions):
    key = hashlib.sha256(('precisio9:'+json.dumps(opcions)).encode()).hexdigest()[:20]
    path = CACHE / (key + '.pickle')
    if not path.exists():
        path.write_bytes(pickle.dumps(carrega(opcions)))
    return pickle.loads(path.read_bytes())


def prova(nom, opcions, post=(1, False, False), tunar=True, llindars=None):
    d = dades(opcions)
    t, r = ajusta(d, post) if tunar else (llindars, resultat(d, prediu(d, llindars, *post)))
    row = dict(nom=nom, opcions=opcions, mediana=post[0], octaves=post[1], buits=post[2],
               llindars=list(t), TOTAL=r[0], UV=r[1], VU=r[2], gross=r[3], fine=r[4])
    FILES.append(row)
    return row


def desa():
    with (ARREL/'resultats/combinacions.csv').open('w') as f:
        w=csv.writer(f, lineterminator='\n')
        w.writerow(['prova','opcions','mediana','octaves','buits','power','r1','rmax','zcr','TOTAL','UV','VU','gross','fine'])
        for r in FILES:
            w.writerow([r['nom'],' '.join(r['opcions']),r['mediana'],int(r['octaves']),int(r['buits']),
                        *[format(float(v),'.9g') for v in r['llindars']],*[round(r[k],6) for k in ('TOTAL','UV','VU','gross','fine')]])


if __name__ == '__main__':
    noms = ['dc','normalize','lowpass=400','clip=0.25','window=hamming']
    for bits in itertools.product((0,1), repeat=len(noms)):
        options=['--fft','--parabola']+['--'+n for n,b in zip(noms,bits) if b]
        label=' + '.join(n for n,b in zip(noms,bits) if b) or 'base'
        d = dades(options)
        t, _ = ajusta(d)
        for interpolation, med, octaves, gaps in itertools.product((0,1),(1,3),(False,True),(False,True)):
            dd = [(f.copy(),ref) for f,ref in d]
            if not interpolation:
                for f,ref in dd: f[:,6]=20000/f[:,7]  # totes les gravacions de train són de 20 kHz
            r=resultat(dd,prediu(dd,t,med,octaves,gaps))
            FILES.append(dict(nom=label+(' + paràbola' if interpolation else ''),
              opcions=options if interpolation else [o for o in options if o!='--parabola'],
              mediana=med,octaves=octaves,buits=gaps,llindars=list(t),
              **dict(zip(('TOTAL','UV','VU','gross','fine'),r))))
        print(label, max(r['TOTAL'] for r in FILES[-16:]), flush=True)
        desa()
    best=max(FILES,key=lambda r:r['TOTAL'])
    # Tornem a ajustar els llindars tenint en compte el postprocessat guanyador.
    best=prova('reajust amb postprocessat',best['opcions'],(best['mediana'],best['octaves'],best['buits']))
    print('Millor combinació:',best,flush=True)
    for method in ('amdf','cepstrum'):
        for opts in (['--fft','--parabola'],best['opcions']):
            row=prova(method,opts+['--method='+method],(3,False,False))
            print(method,row['TOTAL'],flush=True)
    for n in (1,3,5,7):
        row=prova('mida mediana',best['opcions'],(n,False,False))
    for n in (2,4):
        row=prova('delmat',best['opcions']+['--downsample='+str(n)],(3,False,False))
        print('delmat',n,row['TOTAL'],flush=True)
    for ms in (5,10,15):
        row=prova('afinament local',best['opcions']+['--refine='+str(ms)],(3,False,False))
        print('afinament',ms,row['TOTAL'],flush=True)
    desa()
    (ARREL/'resultats/millor_regla.json').write_text(json.dumps(max(FILES,key=lambda r:r['TOTAL']),indent=2)+'\n')
