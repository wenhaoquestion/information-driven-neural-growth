#!/usr/bin/env python3
"""Render the saved exact frontier; does not recompute or simulate outcomes."""
from pathlib import Path
import json
import os
os.environ.setdefault('MPLCONFIGDIR', str(Path(__file__).resolve().parents[1]/'tmp'/'mpl'))
os.environ.setdefault('XDG_CACHE_HOME', str(Path(__file__).resolve().parents[1]/'tmp'/'cache'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root=Path(__file__).resolve().parents[1]
data=json.loads((root/'results'/'verification.json').read_text())['paths']
w=[r['width'] for r in data]
b=[r['barrier'] for r in data]
fig,ax=plt.subplots(figsize=(7.2,4.3),layout='constrained')
ax.plot(w,b,color='#2355a4',marker='o',linewidth=2.1,markersize=6)
for row in data:
    ax.annotate(row['barrier_exact'],(row['width'],row['barrier']),
                xytext=(0,11),textcoords='offset points',ha='center',fontsize=10)
ax.set(xticks=w,xlim=(11.7,16.3),ylim=(-.10,2.8),
       xlabel='Peak resident width',ylabel='Minimum transient squared risk',
       title='Exact replacement frontier: 12 old units → 4 new units')
ax.grid(axis='y',alpha=.2)
ax.spines[['top','right']].set_visible(False)
fig.text(.5,-.025,'Fixed dictionary; exact coefficient refits; target energy = 12. Lines connect integer budgets.',
         ha='center',fontsize=8,color='#444444')
for suffix in ('svg','png'):
    fig.savefig(root/'results'/f'width_risk_frontier.{suffix}',dpi=180,bbox_inches='tight')
print('Saved results/width_risk_frontier.svg and .png from verification.json')
