"""Dibuixos de la pràctica. Executar des de P3, amb NumPy, matplotlib i soundfile."""
from pathlib import Path
import csv
import itertools
import subprocess
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import soundfile as sf

ARREL = Path(__file__).resolve().parents[1]
BIN = ARREL/'build/release/src/get_pitch/get_pitch'
IMG = ARREL/'img'
IMG.mkdir(exist_ok=True)
plt.rcParams.update({'font.size':10, 'axes.spines.top':False, 'axes.spines.right':False})
x,rate=sf.read(ARREL/'prueba.wav')
ref=np.loadtxt(ARREL/'prueba.f0ref')
subprocess.run([str(BIN),str(ARREL/'prueba.wav'),str(ARREL/'prueba.f0')],check=True)
subprocess.run([str(BIN),'--preset=base','--features='+str(ARREL/'resultats/prueba_indicadors.tsv'),
                str(ARREL/'prueba.wav'),str(ARREL/'resultats/prueba_base.f0')],check=True)
f=np.loadtxt(ARREL/'resultats/prueba_indicadors.tsv',skiprows=1)
y=np.loadtxt(ARREL/'prueba.f0')
ws=np.loadtxt(ARREL/'resultats/wavesurfer.tsv',skiprows=1)


def desa(fig, nom):
    fig.tight_layout(); fig.savefig(IMG/nom,dpi=160); plt.close(fig)


def veu(v):
    return np.where(v>0,v,np.nan)


# Triem un bloc sonor on el pic es veu bé, sense modificar el senyal.
possibles=[]
for i in range(3,min(len(ref)-3,len(f))):
    if ref[i]<=0: continue
    start=int((i*.015-.015)*rate); a=x[start:start+int(.03*rate)]
    if len(a)!=int(.03*rate): continue
    r=np.correlate(a,a,'full')[len(a)-1:]
    lag=40+np.argmax(r[40:len(a)//2])
    peaks=np.flatnonzero((r[41:len(a)//2-1]>r[40:len(a)//2-2]) & (r[41:len(a)//2-1]>=r[42:len(a)//2]))+41
    if len(peaks) and peaks[0]==lag and abs(rate/lag/ref[i]-1)<.08:
        possibles.append((np.sum(a*a),i,a,r,lag))
_,i,a,r,lag=max(possibles,key=lambda item:item[0])
fig,axs=plt.subplots(2,1,figsize=(9,5.8))
t=np.arange(len(a))/rate*1000
axs[0].plot(t,a,lw=1); axs[0].set(xlabel='Temps dins del bloc (ms)',ylabel='Amplitud',title=f'Bloc sonor de prueba.wav, centre a {i*.015:.3f} s')
k=np.argmax(a[:lag]); h=max(a)*.78
axs[0].annotate('',xy=(1000*(k+lag)/rate,h),xytext=(1000*k/rate,h),arrowprops={'arrowstyle':'<->','color':'tab:red'})
axs[0].text(1000*(k+lag/2)/rate,h,f' T ≈ {lag/rate*1000:.2f} ms',ha='center',va='bottom',color='tab:red')
axs[1].plot(t[:len(a)//2],r[:len(a)//2]/r[0]); axs[1].axvline(lag/rate*1000,color='tab:red',ls='--')
axs[1].scatter([lag/rate*1000],[r[lag]/r[0]],color='tab:red',zorder=3)
axs[1].set(xlabel='Retard (ms)',ylabel='r[lag] / r[0]',title=f'Màxim secundari triat: retard {lag}, f0 ≈ {rate/lag:.1f} Hz')
desa(fig,'periode.png')

fig,axs=plt.subplots(4,1,figsize=(10,8.5),sharex=True)
axs[0].plot(ws[:,0],veu(ws[:,1]),'.-',ms=2,label='WaveSurfer · Snack ESPS');axs[0].set(ylabel='Pitch (Hz)');axs[0].legend(loc='upper right')
for ax,col,label in zip(axs[1:],[1,2,3],['Potència (dB)','r1norm','rmaxnorm']):
    ax.plot(f[:,0],f[:,col]);ax.set_ylabel(label);ax.grid(alpha=.2)
axs[0].set_title('prueba.wav · salt de 15 ms; indicadors amb blocs rectangulars de 30 ms')
axs[-1].set_xlabel('Temps (s)');desa(fig,'indicadors.png')

fig,axs=plt.subplots(2,1,figsize=(10,6.2),sharex=True)
axs[0].plot(np.arange(len(x))/rate,x,lw=.6,color='0.4');axs[0].set(ylabel='Amplitud',title='Comparació sobre prueba.wav')
axs[1].plot(np.arange(len(y))*.015,veu(y),'.-',ms=3,label='El nostre, versió final')
axs[1].plot(ws[:,0],veu(ws[:,1]),'.--',ms=2,label='WaveSurfer · Snack ESPS',alpha=.8)
axs[1].plot(np.arange(len(ref))*.015,veu(ref),color='0.4',alpha=.45,lw=1,label='Referència .f0ref')
axs[1].set(xlabel='Temps (s)',ylabel='Pitch (Hz)');axs[1].legend();axs[1].grid(alpha=.2)
desa(fig,'comparacio.png')

# Una casella per combinació; el CSV guarda les opcions i llindars exactes.
rows=list(csv.DictReader((ARREL/'resultats/combinacions.csv').open()))[:512]
matrix=np.array([float(r['TOTAL']) for r in rows]).reshape(32,16)
fig,ax=plt.subplots(figsize=(12,13))
im=ax.imshow(matrix,vmin=84,vmax=94,aspect='auto',cmap='YlGnBu')
ax.set_xticks(range(16),[''.join(map(str,b)) for b in itertools.product((0,1),repeat=4)],rotation=90)
ax.set_yticks(range(32),[''.join(map(str,b)) for b in itertools.product((0,1),repeat=5)])
for row in range(32):
    for col in range(16): ax.text(col,row,f'{matrix[row,col]:.2f}',ha='center',va='center',fontsize=7,color='white' if matrix[row,col]>90.8 else 'black')
ax.set_xlabel('P M O B: paràbola, mediana 3, octaves, buits (1 = actiu)')
ax.set_ylabel('D N L C H: DC, nivell, passa-baixos 400 Hz, clipping 0.25, Hamming')
ax.set_title('512 combinacions · score TOTAL a train (%)')
fig.colorbar(im,ax=ax,label='TOTAL (%)',shrink=.6);desa(fig,'matriu.png')

help_text=subprocess.run([str(BIN),'--help'],capture_output=True,text=True,check=True).stdout
example=subprocess.run([str(BIN),'--preset=base','--rmaxnorm=.5',str(ARREL/'prueba.wav'),'/tmp/exemple_p3.f0'],capture_output=True,text=True,check=True)
text='$ get_pitch --help\n'+help_text+'\n$ get_pitch --preset=base --rmaxnorm=.5 prueba.wav /tmp/exemple_p3.f0\n$ head -n 4 /tmp/exemple_p3.f0\n'+'\n'.join(Path('/tmp/exemple_p3.f0').read_text().splitlines()[:4])
fig=plt.figure(figsize=(12,13));fig.text(.03,.98,text,va='top',fontfamily='monospace',fontsize=8.5);fig.savefig(IMG/'ajuda.png',dpi=150,bbox_inches='tight');plt.close(fig)
print('Figures desades a img/')
