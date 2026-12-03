"""Plot all-intended valuation and oracle headroom on a common log-loss scale."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

OUT=Path(__file__).resolve().parent/'results'


def main():
    with (OUT/'valuation_seeds.csv').open(newline='') as f:
        rows=list(csv.DictReader(f))
    groups=[('band_d2','Band · delayed'),('band_d1','Band · prompt'),('threshold_d2','Threshold · delayed'),('stationary_d2','Stationary · delayed')]
    fig,axes=plt.subplots(2,2,figsize=(10,6.4),layout='constrained')
    fig.suptitle('Room to improve on the two-policy menu',x=.01,ha='left',weight='bold',fontsize=16)
    measures=[('menu_minus_allocator_all_g','Allocator under growth’s valuation','#5c7796'),
              ('menu_minus_allocator_all_expected','Allocator under the true law','#0b7a67'),
              ('menu_minus_oracle_all_expected','Oracle under the true law','#ad6b2d')]
    for ax,(name,label) in zip(axes.flat,groups):
        stem=[r for r in rows if r['stem']==name]
        rng=np.random.default_rng(2701)
        for i,(field,desc,col) in enumerate(measures):
            vals=np.array([float(r[field]) for r in stem]);x=vals.mean();rad=1.96*vals.std(ddof=1)/np.sqrt(len(vals))
            ax.scatter(vals,i+rng.uniform(-.11,.11,len(vals)),c=col,alpha=.23,s=13,edgecolors='none')
            ax.errorbar(x,i,xerr=rad,fmt='o',capsize=4,linewidth=1.7,color=col,zorder=3)
        ax.axvline(0,lw=.8,color='#666666',zorder=0);ax.set_title(label,loc='left',fontsize=12,weight='bold')
        ax.set_yticks([0,1,2],[v[1] for v in measures],fontsize=9);ax.invert_yaxis()
        ax.spines[['top','right','left']].set_visible(False);ax.spines['bottom'].set_color('#bbbbbb')
        ax.grid(axis='x',alpha=.12);ax.tick_params(length=0,pad=4);ax.margins(x=.06,y=.18)
    fig.supxlabel('Menu loss minus policy loss over all scored targets, nats per seed',fontsize=11)
    fig.savefig(OUT/'headroom.png',facecolor='white',dpi=165)
    plt.close(fig)

if __name__=='__main__':
    main()
