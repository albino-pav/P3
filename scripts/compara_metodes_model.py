"""Comprova si els mètodes alternatius ajuden quan canviem la regla pel model."""
import json
import itertools
import numpy as np
from prova_combinacions import dades
from prova_metodes import ARREL, FITXERS, resultat, postprocessa
from entrena_sonoritat import entrada, entrena, probabilitat

if __name__ == '__main__':
    info=json.loads((ARREL/'resultats/classificador.json').read_text())
    folds=np.array([info['folds'][w.stem] for w in FITXERS])
    context=info['triat']['context']; alpha=info['triat']['alpha']; rows=[]
    variants=[('acf',[]),('amdf',['--method=amdf']),('cepstrum',['--method=cepstrum']),
              ('hamming',['--window=hamming']),('delmat',['--downsample=2']),
              ('dc i nivell',['--dc','--normalize'])]
    for name,extra in variants:
        opts=info['opcions']+extra
        d=dades(opts); xs=[entrada(f,context) for f,r in d]; ys=[r[1:1+len(f)]>0 for f,r in d]
        cv=[None]*len(d)
        for k in range(5):
            train=np.flatnonzero(folds!=k); test=np.flatnonzero(folds==k)
            model=entrena([xs[i][:len(ys[i])] for i in train],[ys[i] for i in train],alpha)
            for i in test: cv[i]=np.r_[0,np.where(probabilitat(model,xs[i])>=.5,d[i][0][:,6],0),0]
        model=entrena([x[:len(y)] for x,y in zip(xs,ys)],ys,alpha)
        train=[np.r_[0,np.where(probabilitat(model,x)>=.5,f[:,6],0),0] for x,(f,r) in zip(xs,d)]
        for octaves,gaps in itertools.product((False,True),repeat=2):
            c=resultat(d,[postprocessa(y,1,octaves,gaps) for y in cv])
            t=resultat(d,[postprocessa(y,1,octaves,gaps) for y in train])
            rows.append(dict(method=name,opcions=opts,octaves=octaves,gaps=gaps,train=t,cv=c))
        print(name, max(r['cv'][0] for r in rows[-4:]),flush=True)
    (ARREL/'resultats/metodes_model.json').write_text(json.dumps(rows,indent=2)+'\n')
    print('Millor:',max(rows,key=lambda r:r['cv'][0]),flush=True)
