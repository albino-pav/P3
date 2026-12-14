"""Busca el tall i el clipping amb passos cada cop més petits, separant WAVs."""
import json
import numpy as np
from prova_combinacions import dades
from prova_metodes import ARREL, FITXERS, resultat
from entrena_sonoritat import entrada, entrena, prediccions

if __name__ == '__main__':
    info=json.loads((ARREL/'resultats/classificador.json').read_text())
    folds=np.array([info['folds'][w.stem] for w in FITXERS])
    context=info['triat']['context']; alpha=info['triat']['alpha']; rows=[]
    def avalua(cut,clip):
        opts=['--fft','--parabola',f'--lowpass={cut:g}',f'--clip={clip:g}','--refine=10']
        d=dades(opts); xs=[entrada(f,context) for f,r in d]; ys=[r[1:1+len(f)]>0 for f,r in d]
        pred=[None]*len(d)
        for k in range(5):
            train=np.flatnonzero(folds!=k); test=np.flatnonzero(folds==k)
            model=entrena([xs[i][:len(ys[i])] for i in train],[ys[i] for i in train],alpha)
            for i,p in zip(test,prediccions(d,xs,model,test)): pred[i]=p
        cv=resultat(d,pred)
        row=dict(cut=cut,clip=clip,opcions=opts,cv=cv)
        rows.append(row); print(row,flush=True)
        (ARREL/'resultats/cerca_preprocessat.json').write_text(json.dumps(rows,indent=2)+'\n')
        return cv[0]
    values=np.array([400.,.25]); steps=np.array([150.,.15]); best=avalua(*values)
    for _ in range(6):
        moved=False
        for k,(lo,hi) in enumerate(((100,1200),(0,.75))):
            for sign in (-1,1):
                trial=values.copy(); trial[k]=np.clip(trial[k]+sign*steps[k],lo,hi)
                score=avalua(*trial)
                if score>best+1e-6: values,best,moved=trial,score,True
        if not moved: steps/=2
    (ARREL/'resultats/millor_preprocessat.json').write_text(json.dumps(max(rows,key=lambda r:r['cv'][0]),indent=2)+'\n')
