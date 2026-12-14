"""Compara la mediana normal amb canviar només els salts grans de pitch."""
import json
import numpy as np
from prova_combinacions import dades
from prova_metodes import ARREL, FITXERS, resultat, postprocessa
from entrena_sonoritat import entrada, entrena, probabilitat

if __name__ == '__main__':
    info=json.loads((ARREL/'resultats/classificador.json').read_text())
    folds=np.array([info['folds'][w.stem] for w in FITXERS])
    context=info['triat']['context']; alpha=info['triat']['alpha']
    d=dades(info['opcions']); xs=[entrada(f,context) for f,r in d]; ys=[r[1:1+len(f)]>0 for f,r in d]
    cv=[None]*len(d)
    for k in range(5):
        train=np.flatnonzero(folds!=k); test=np.flatnonzero(folds==k)
        model=entrena([xs[i][:len(ys[i])] for i in train],[ys[i] for i in train],alpha)
        for i in test: cv[i]=np.r_[0,np.where(probabilitat(model,xs[i])>=.5,d[i][0][:,6],0),0]
    model=entrena([x[:len(y)] for x,y in zip(xs,ys)],ys,alpha)
    train=[np.r_[0,np.where(probabilitat(model,x)>=.5,f[:,6],0),0] for x,(f,r) in zip(xs,d)]
    rows=[]
    for n in (1,3,5,7):
        for tol in (0,.1,.2,.3,.4,.5) if n>1 else (0,):
            c=resultat(d,[postprocessa(y,n,tolerance=tol) for y in cv])
            t=resultat(d,[postprocessa(y,n,tolerance=tol) for y in train])
            rows.append(dict(median=n,tolerance=tol,train=t,cv=c))
    (ARREL/'resultats/mediana_model.json').write_text(json.dumps(rows,indent=2)+'\n')
    best=max(rows,key=lambda r:r['cv'][0]);print(best)
    (ARREL/'resultats/millor_mediana.json').write_text(json.dumps(best,indent=2)+'\n')
