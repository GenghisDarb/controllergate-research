"""Reproducible explanatory figure from the saved, checked observer model.

Dense curves evaluate the saved analytic rates. Markers are the six separately
checked lags; no measurements or extra experiments are implied by plotting.
"""
from pathlib import Path
import hashlib
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'figures'
OUT.mkdir(exist_ok=True)
source = ROOT / 'kinetic_lane/OBSERVER_TEST_RESULTS.json'
data = json.loads(source.read_text())
cases = {x['affinity']: x for x in data['cases']}
ts = np.linspace(0, 20, 401)
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10,
                     'axes.labelcolor': '#253449', 'text.color': '#182535',
                     'axes.edgecolor': '#8495a5', 'xtick.color': '#45576a',
                     'ytick.color': '#45576a', 'svg.hashsalt':'torus-pass3-observer'})
fig, axes = plt.subplots(1, 2, figsize=(10.4, 4.35))
colors = {10:'#007e9c', -10:'#b64c26', 0:'#777e87'}
styles = {10:'-', -10:'--', 0:':'}
series = []
for affinity in [10, -10, 0]:
    case = cases[affinity]
    decay, omega = float(case['gamma']), float(case['omega'])
    autocorr = .5*np.exp(-decay*ts)*np.cos(omega*ts)
    asym = np.exp(-decay*ts)*np.sin(omega*ts)
    label = f'A = {affinity:+d}' if affinity else 'Equilibrium (A = 0)'
    axes[0].plot(ts, autocorr, styles[affinity], color=colors[affinity],
                 lw=2.4 if affinity==10 else 1.8, label=label)
    axes[1].plot(ts, asym, styles[affinity], color=colors[affinity], lw=2.1)
    for row in case['correlations']:
        lag = float(row['lag'])
        expected_cc = .5*np.exp(-decay*lag)*np.cos(omega*lag)
        expected_asym = np.exp(-decay*lag)*np.sin(omega*lag)
        assert abs(expected_cc-float(row['C_cc'])) < 1e-14
        assert abs(expected_asym-float(row['ordered_asymmetry'])) < 1e-14
    lags = [x['lag'] for x in case['correlations']]
    axes[1].scatter(lags, [float(x['ordered_asymmetry']) for x in case['correlations']],
                    color=colors[affinity], s=17, zorder=4)
    series.append({'affinity':affinity,'saved_gamma':case['gamma'],'saved_omega':case['omega'],
                   'time':[float(x) for x in ts], 'C_cc':autocorr.tolist(),
                   'ordered_asymmetry':asym.tolist()})

axes[0].set_title('One observable hides the direction', loc='left', fontweight='bold', fontsize=11)
axes[1].set_title('Time-ordered observations reveal it', loc='left', fontweight='bold', fontsize=11)
axes[0].set_ylabel('Autocorrelation of cos(phase)')
axes[1].set_ylabel('Ordered cross-correlation difference')
for ax in axes:
    ax.axhline(0, color='#bcc7d1', lw=.8, zorder=0)
    ax.set_xlabel('Time lag (normalized model units)')
    ax.set_xlim(0,20)
    ax.set_xticks([0,5,10,15,20])
    ax.grid(alpha=.17)
    ax.spines[['top','right']].set_visible(False)
axes[0].text(11,.34,'Opposite drives overlap',fontsize=9,color='#3d5363')
axes[0].annotate('',xy=(11,.5*np.exp(-float(cases[10]['gamma'])*11)*np.cos(float(cases[10]['omega'])*11)),
                 xytext=(13,.30),arrowprops={'arrowstyle':'->','color':'#718493','lw':.8})
axes[0].legend(frameon=False, fontsize=8.5, loc='lower left')
axes[1].set_ylim(-.5,.5)
fig.suptitle('Same phase distribution; opposite circulation',fontsize=14,fontweight='bold',y=.98)
fig.text(.5,.905,'Declared 14-state ring • total hopping rate = 1 • every stationary phase probability = 1/14',
         ha='center',fontsize=9,color='#526475')
fig.text(.5,.018,'Analytic curves; markers are independently checked lags. Synthetic model, not biological measurements.',
         ha='center',fontsize=9,color='#526475')
fig.subplots_adjust(left=.085,right=.98,bottom=.18,top=.79,wspace=.32)
fig.savefig(OUT/'observer_time_order.png',dpi=190,facecolor='white')
fig.savefig(OUT/'observer_time_order.svg',metadata={'Date':None},facecolor='white')
plt.close(fig)
(OUT/'FIGURE_DATA.json').write_text(json.dumps({'source':'kinetic_lane/OBSERVER_TEST_RESULTS.json',
    'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
    'meaning':'Analytic plotting interpolation, not additional sampled experiments',
    'series':series},indent=2)+'\n')
print(json.dumps({'figure':'observer_time_order','saved_lags_checked':18,'status':'PASS'}))
