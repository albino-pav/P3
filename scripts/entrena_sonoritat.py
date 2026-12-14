"""Regressió logística: aprèn sonoritat, no el valor del pitch. Només cal NumPy."""
import json
from pathlib import Path
import numpy as np
from prova_combinacions import dades
from prova_metodes import ARREL, FITXERS, resultat, postprocessa

OPCIONS = ['--fft', '--parabola', '--lowpass=400', '--clip=0.25', '--refine=10']
# potència relativa, r1, rmax, NCCF i tres indicadors abans del filtre
COLUMNES = [8, 2, 3, 5, 9, 10, 11]


def entrada(f, context):
    x = f[:, COLUMNES]
    pad = np.pad(x, ((context, context), (0, 0)), mode='edge')
    return np.concatenate([pad[i:i+len(x)] for i in range(2*context+1)], axis=1)


def entrena(xs, ys, alpha):
    x, y = np.concatenate(xs), np.concatenate(ys)
    mean, scale = x.mean(axis=0), x.std(axis=0)
    scale[scale < 1e-8] = 1
    z = np.c_[np.ones(len(x)), np.clip((x-mean)/scale, -8, 8)]
    w = np.zeros(z.shape[1])
    penalty = np.eye(len(w))*alpha; penalty[0,0]=0
    for _ in range(30):
        p = 1/(1+np.exp(-np.clip(z@w,-30,30)))
        g = z.T@(p-y)+penalty@w
        h = z.T@((p*(1-p))[:,None]*z)+penalty+np.eye(len(w))*1e-9
        step = np.linalg.solve(h,g); w -= step
        if np.max(abs(step)) < 1e-6: break
    return mean, scale, w


def probabilitat(model, x):
    m,s,w = model
    return 1/(1+np.exp(-np.clip(w[0]+np.clip((x-m)/s,-8,8)@w[1:],-30,30)))


def prediccions(d, xs, model, ids, median=3):
    return [postprocessa(np.r_[0,np.where(probabilitat(model,xs[i])>=.5,d[i][0][:,6],0),0],median)
            for i in ids]


if __name__ == '__main__':
    path=ARREL/'resultats/millor_preprocessat.json'
    if path.exists(): OPCIONS=json.loads(path.read_text())['opcions']
    d = dades(OPCIONS)
    # Repartim separadament les dues famílies de fitxers. Cap gravació es divideix.
    fold = np.zeros(len(d),dtype=int)
    for prefix in ('rl','sb'):
        indices = [i for i,p in enumerate(FITXERS) if p.stem.startswith(prefix)]
        for k,i in enumerate(indices): fold[i]=k%5
    trials=[]; full_models={}
    for context in (0,1,2):
        xs=[entrada(f,context) for f,r in d]
        ys=[r[1:1+len(f)]>0 for f,r in d]
        # Algunes referències acaben un bloc abans que el WAV.
        train_x=[x[:len(y)] for x,y in zip(xs,ys)]
        outer_pred=[None]*len(d); alphas=[]
        for k in range(5):
            train=np.flatnonzero(fold!=k); test=np.flatnonzero(fold==k)
            candidates=[]
            for alpha in (1.,10.,100.):
                inner_pred=[]; inner_data=[]
                for j in range(5):
                    if j==k: continue
                    fit=np.flatnonzero((fold!=k)&(fold!=j)); valid=np.flatnonzero(fold==j)
                    model=entrena([train_x[i] for i in fit],[ys[i] for i in fit],alpha)
                    inner_pred.extend(prediccions(d,xs,model,valid)); inner_data.extend(d[i] for i in valid)
                candidates.append((resultat(inner_data,inner_pred)[0],alpha))
            alpha=max(candidates)[1]; alphas.append(alpha)
            model=entrena([train_x[i] for i in train],[ys[i] for i in train],alpha)
            for i,p in zip(test,prediccions(d,xs,model,test)): outer_pred[i]=p
        cv=resultat(d,outer_pred)
        alpha=float(np.median(alphas))
        model=entrena(train_x,ys,alpha)
        train_score=resultat(d,prediccions(d,xs,model,range(len(d))))
        trials.append(dict(context=context,alpha=alpha,alphas=alphas,train=train_score,cv=cv))
        full_models[context]=model
        print(trials[-1],flush=True)
    # Tria exploratòria del context. La validació no substitueix el test cec.
    best=max(trials,key=lambda t:t['cv'][0]); context=best['context']
    mean,scale,w=full_models[context]
    def vector(v): return '\n  '+',\n  '.join(', '.join(format(float(a),'.10g') for a in v[i:i+7]) for i in range(0,len(v),7))+'\n'
    header='''// Generat amb scripts/entrena_sonoritat.py, a partir de pitch_db/train.
#ifndef SONORITAT_MODEL_H
#define SONORITAT_MODEL_H
namespace upc {
'''
    params={o.split('=')[0]:float(o.split('=')[1]) for o in OPCIONS if '=' in o}
    header+=f'const float MODEL_CUTOFF={params["--lowpass"]}, MODEL_CLIP={params["--clip"]};\n'
    post_path=ARREL/'resultats/millor_mediana.json'
    post=json.loads(post_path.read_text()) if post_path.exists() else {'median':3,'tolerance':0}
    header+=f'const int MODEL_MEDIAN={post["median"]};\nconst float MODEL_TOLERANCE={post["tolerance"]};\n'
    header+=f'const int MODEL_CONTEXT={context}, MODEL_FEATURES={len(mean)};\n'
    for name,value in [('MODEL_MEAN',mean),('MODEL_SCALE',scale),('MODEL_WEIGHT',w)]:
        header+='const double '+name+'[] = {'+vector(value)+'};\n'
    header+='}\n#endif\n'
    (ARREL/'src/get_pitch/sonoritat_model.h').write_text(header)
    report=dict(opcions=OPCIONS,columnes=COLUMNES,folds={p.stem:int(f) for p,f in zip(FITXERS,fold)},
                proves=trials,triat=best)
    (ARREL/'resultats/classificador.json').write_text(json.dumps(report,indent=2)+'\n')
