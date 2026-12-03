"""Realized and true expected changes in the value of the selected hours."""
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from analysis_common import *


def main():
    with (OUT/'paired_intervals.csv').open() as f:
        cells={(r['law'],r['scenario'],r['metric']):[float(r[k]) for k in ('mean','lo','hi')] for r in csv.DictReader(f)
               if r['left']=='oo' and r['right']=='cc' and r['window']=='full' and r['delay']=='2'}
    fig,axes=plt.subplots(1,3,figsize=(10.2,4.3),sharex=True,sharey=True)
    fig.subplots_adjust(left=.16,right=.99,top=.82,bottom=.24,wspace=.05)
    y=np.arange(4)
    for ax,law,title in zip(axes,LAWS,TITLES):
        ax.axvline(0,color='#555',lw=.8)
        for met,off,col,mark,name in [('exclusive_hits',-.11,'#096a63','o','Realized'),('exclusive_expected_hits',.11,'#aa5424','s','Expected')]:
            v=np.array([cells[law,z,met] for z in SCENARIOS]);m,lo,hi=v.T
            ax.errorbar(m,y+off,xerr=np.vstack((m-lo,hi-m)),fmt=mark,color=col,label=name,capsize=2.4,ms=4.5,lw=1.4)
        ax.set_title(title);ax.spines[['top','right','left']].set_visible(False);ax.grid(axis='y',alpha=.17)
    axes[0].set_yticks(y,['Random outage','Complete telemetry','Depends on\nobserved north','Depends on\nhidden south']);axes[0].invert_yaxis()
    handles,labels=axes[-1].get_legend_handles_labels();fig.legend(handles,labels,loc='lower center',bbox_to_anchor=(.57,.004),ncols=2,frameon=False)
    fig.supxlabel('Additional exclusive hits per seed from using partial readings',x=.57,y=.115,fontsize=10)
    fig.suptitle('Observed-reading versus complete-only growth under two-block feedback',fontsize=13)
    fig.savefig(OUT/'exclusive_hits.png',dpi=185);plt.close(fig)


if __name__=='__main__':main()
