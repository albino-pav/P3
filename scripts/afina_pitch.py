"""Afina la finestra de correlació local reduint el pas de la cerca."""
import json
from prova_combinacions import dades
from entrena_sonoritat import entrada, entrena, prediccions, OPCIONS
from prova_metodes import ARREL, resultat

if __name__ == '__main__':
    report=json.loads((ARREL/'resultats/classificador.json').read_text())
    context=report['triat']['context']; alpha=report['triat']['alpha']
    d=dades(OPCIONS); xs=[entrada(f,context) for f,r in d]; ys=[r[1:1+len(f)]>0 for f,r in d]
    model=entrena([x[:len(y)] for x,y in zip(xs,ys)],ys,alpha)
    files=[]
    def avalua(ms, source):
        opts=[o for o in OPCIONS if not o.startswith('--refine=')]+[f'--refine={ms:g}','--refine-source='+source]
        dd=dades(opts); xx=[entrada(f,context) for f,r in dd]
        r=resultat(dd,prediccions(dd,xx,model,range(len(dd))))
        files.append(dict(ms=ms,source=source,TOTAL=r[0],UV=r[1],VU=r[2],gross=r[3],fine=r[4]))
        print(files[-1],flush=True)
        return r[0]
    for source in ('filtered','raw'):
        value=10.; step=5.; best=avalua(value,source)
        for _ in range(6):
            moved=False
            for sign in (-1,1):
                trial=max(1.,min(25.,value+sign*step)); score=avalua(trial,source)
                if score>best+1e-6: value,best,moved=trial,score,True
            if not moved: step/=2
    (ARREL/'resultats/afinament.json').write_text(json.dumps(dict(opcions=OPCIONS,proves=files),indent=2)+'\n')
