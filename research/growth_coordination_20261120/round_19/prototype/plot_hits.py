"""Plot empirical and generating-law utility changes for the two release clocks."""
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from analysis_common import LAWS,TITLES,OUT


def main():
    with (OUT/'paired_intervals.csv').open() as f:
        cells={(r['law'],r['delay'],r['metric']):[float(r[k]) for k in ('mean','lo','hi')] for r in csv.DictReader(f)
               if r['left']=='conditional' and r['right']=='root' and r['window']=='full'}
    fig,axes=plt.subplots(1,2,figsize=(8.8,3.8),sharey=True,sharex=True,layout='constrained')
    y=np.arange(len(LAWS))
    for ax,d in zip(axes,('2','1')):
        ax.axvline(0,color='#555',lw=.8)
        for met,offset,color,marker,label in [('exclusive_hits',-.11,'#05675e','o','Realized'),('exclusive_expected_hits',.11,'#ab5822','s','Expected')]:
            vals=np.array([cells[l,d,met] for l in LAWS]);m,lo,hi=vals.T
            ax.errorbar(m,y+offset,xerr=np.vstack((m-lo,hi-m)),fmt=marker,color=color,label=label,capsize=2.5,ms=5,lw=1.5)
        ax.set_title(d+'-block feedback');ax.set_xlabel('Additional exclusive hits per seed');ax.spines[['top','right','left']].set_visible(False);ax.grid(axis='y',alpha=.14)
    axes[0].set_yticks(y,TITLES);axes[0].invert_yaxis();axes[1].legend(loc='lower right',frameon=False,fontsize=8)
    fig.suptitle('Growing conditional tree versus root refitting',fontsize=14)
    fig.savefig(OUT/'exclusive_hits.png',dpi=180);plt.close(fig)


if __name__=='__main__':main()
