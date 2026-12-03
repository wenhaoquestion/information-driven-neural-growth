"""Show full-window and within-phase gains for the incremental parent hurdle."""
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from analysis_common import *


def main():
    with (OUT/'paired_intervals.csv').open() as f:
        rows={(r['law'],r['window'],r['metric']):[float(r[k]) for k in ('mean','lo','hi')] for r in csv.DictReader(f)
              if r['policy']=='guarded' and r['reference']=='unguarded' and r['delay']=='2'}
    fig,axes=plt.subplots(1,3,figsize=(11.0,4.5),sharey=True)
    fig.subplots_adjust(left=.21,right=.99,top=.82,bottom=.25,wspace=.12)
    y=np.arange(len(LAWS))
    for ax,window,title in zip(axes,('full','phase_one','phase_two'),('All scored blocks','First changed phase','Second changed phase')):
        for metric,offset,colour,marker,label in [('held_a_loss',-.13,'#145e62','o','Realized'),('held_expected_a_loss',.13,'#a8452c','s','Expected')]:
            v=np.array([rows[l,window,metric] for l in LAWS]);m,lo,hi=v.T
            ax.errorbar(m,y+offset,xerr=np.vstack((m-lo,hi-m)),fmt=marker,color=colour,label=label,capsize=2.3,lw=1.2,ms=4.3)
        ax.axvline(0,color='#555',lw=.85,zorder=0);ax.set_title(title,fontsize=11)
        ax.spines[['top','right','left']].set_visible(False);ax.grid(axis='y',alpha=.16);ax.tick_params(axis='x',labelsize=9)
    axes[0].set_yticks(y,['Common shift\nthen subgroup',*LAW_NAMES[1:]]);axes[0].invert_yaxis()
    lo=min(ax.get_xlim()[0] for ax in axes);hi=max(ax.get_xlim()[1] for ax in axes)
    for ax in axes:ax.set_xlim(lo,hi)
    h,l=axes[0].get_legend_handles_labels();fig.legend(h,l,loc='lower center',bbox_to_anchor=(.595,.012),ncols=2,frameon=False)
    fig.supxlabel('Held-out A loss saved by testing the split against its parent (nats per seed)',x=.595,y=.115,fontsize=10)
    fig.suptitle('Incremental split hurdle with a common parent fallback',y=.98,fontsize=14)
    fig.savefig(OUT/'heldout_gain.png',dpi=170);plt.close(fig)


if __name__=='__main__':main()
