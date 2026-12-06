"""Original scientific figure from the declared model results; no external data."""
from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'figures'
OUT.mkdir(exist_ok=True)
r=json.loads((ROOT/'observer_inference_lane/RESULTS.json').read_text())
c=next(x for x in r['ring']['cases'] if x['N']==14 and x['affinity']==10)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none'})
fig,axes=plt.subplots(1,2,figsize=(12,4.8))
ax=axes[0]
t=np.array([x['lag'] for x in c['lags']]);bound=[x['Raux_bound'] for x in c['lags']]
ax.axhline(c['true_epr'],color='#15465f',lw=2,label='Actual model entropy rate')
ax.plot(t,bound,'o-',color='#087f8c',lw=2,label='Finite-lag lower bound')
ax.set_xscale('log');ax.set_xlabel('Observation lag (model-time)');ax.set_ylabel('Entropy rate / kB (model-time)')
ax.set_title('A. Direction can bound dissipation',loc='left',fontweight='bold',pad=15)
ax.set_ylim(0,.27);ax.grid(axis='y',alpha=.17);ax.legend(frameon=False,fontsize=9,loc='lower left')
ax.annotate('Lag 1: 86.98% of actual rate',xy=(1,c['lags'][3]['Raux_bound']),xytext=(.013,.135),arrowprops={'arrowstyle':'->','color':'#536879'},fontsize=10,color='#173d59')
ax.text(0,-.28,'N = 14; affinity = 10; normalized rates.\nSynthetic model, not a measured biological rate.',transform=ax.transAxes,fontsize=9,color='#536879')
ax=axes[1]
R=np.linspace(.4,5,400)
ax.axhline(1,color='#15465f',lw=2,label='Magnitude of global degree')
ax.plot(R,25/(25+R*R),color='#b75b24',lw=2,label='Charge inside fixed aperture A = 5')
ax.axhline(.95,color='#6a7182',ls='--',lw=1,label='Illustrative 95% criterion')
for x in [1,2,4]:ax.scatter(x,25/(25+x*x),color='#b75b24',s=40,zorder=4)
ax.set_xlabel('Texture scale R');ax.set_ylabel('Magnitude of captured charge')
ax.set_title('B. The observation boundary matters',loc='left',fontweight='bold',pad=15)
ax.set_ylim(.45,1.05);ax.grid(axis='y',alpha=.17);ax.legend(frameon=False,fontsize=9,loc='lower left')
ax.text(0,-.28,'Full topology stays fixed. A finite window can\nchange the reported result without changing it.',transform=ax.transAxes,fontsize=9,color='#536879')
fig.subplots_adjust(left=.075,right=.99,top=.87,bottom=.26,wspace=.28)
for ext in ['png','svg']:fig.savefig(OUT/f'observer_evidence.{ext}',dpi=200,facecolor='white')
print(json.dumps({'files':[str(OUT/'observer_evidence.png'),str(OUT/'observer_evidence.svg')],'classification':'Original illustration of executed mathematical models; no external data.'}))
