"""Compare held-out A loss changes under both eligibility rules and the fixed bank."""
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from analysis_common import *


def main():
    with (OUT/'paired_intervals.csv').open() as f:
        rr={(r['law'],r['scenario'],r['reference']):[float(r[k]) for k in ('mean','lo','hi')]
            for r in csv.DictReader(f) if r['delay']=='2' and r['window']=='full' and r['policy']=='a_support' and r['metric']=='held_a_loss'}
    fig,axes=plt.subplots(1,3,figsize=(11.3,4.75),sharey=True)
    fig.subplots_adjust(left=.16,right=.99,top=.82,bottom=.25,wspace=.11)
    y=np.arange(len(LAWS))
    for ax,z,title in zip(axes,SCENARIOS,MASK_NAMES):
        ax.axvline(0,color='#555',lw=.85)
        for m,off,col,mark,label in [('legacy',-.13,'#116962','o','Legacy support'),('bank',.13,'#a34826','s','Fixed bank')]:
            v=np.array([rr[l,z,m] for l in LAWS]);c,lo,hi=v.T
            ax.errorbar(c,y+off,xerr=np.vstack((c-lo,hi-c)),fmt=mark,color=col,label=label,capsize=2.3,ms=4.4,lw=1.25)
        ax.set_title(title,fontsize=12);ax.spines[['top','right','left']].set_visible(False);ax.grid(axis='y',alpha=.18)
    axes[0].set_yticks(y,LAW_NAMES);axes[0].invert_yaxis()
    lo=min(ax.get_xlim()[0] for ax in axes);hi=max(ax.get_xlim()[1] for ax in axes)
    for ax in axes:ax.set_xlim(lo,hi);ax.tick_params(axis='x',labelsize=9)
    h,l=axes[0].get_legend_handles_labels();fig.legend(h,l,loc='lower center',bbox_to_anchor=(.56,.015),ncols=2,frameon=False)
    fig.supxlabel('Held-out A loss saved by A-support growth (nats per seed)',x=.56,y=.12,fontsize=11)
    fig.suptitle('First-meter forecasting under two-block feedback',y=.98,fontsize=15)
    fig.savefig(OUT/'heldout_gain.png',dpi=170);plt.close(fig)


if __name__=='__main__':main()
