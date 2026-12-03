"""Cumulative gain and exposure under each lifetime allowance on the primary law."""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from scores import BUDGETS,MODES,OUT,SEEDS,WRAPS,xent


def main():
    panels={};colors=['#7568a7','#09695f','#aa531d','#5c6472'];styles=['-','-','-','--']
    with np.load(OUT/'replace.npz') as source:
        for seed in SEEDS:
            read=lambda name:source[f'seed_{seed}_{name}']
            prob=read('probabilities')[0,:,24:];y=read('labels')[24:]
            div=np.max(abs(prob[4]-prob[5]),axis=-1)>1e-10
            for m in BUDGETS:
                gain=(xent(prob[4],y)-xent(prob[MODES.index(m)],y)).sum(axis=-1).cumsum()
                share=read('exposures')[0,WRAPS.index(m),24:]
                panels.setdefault(m,[]).append((gain,share,div))
    fig,axes=plt.subplots(2,1,figsize=(8.4,6.15),sharex=True,layout='constrained')
    step=np.arange(1,193);leg=[]
    for m,color,sty in zip(BUDGETS,colors,styles,strict=True):
        gain,share,div=np.array(panels[m]).transpose(1,0,2)
        total=div.sum(axis=0)
        val=np.divide((share*div).sum(axis=0),total,out=np.full(192,np.nan),where=total>0)
        axes[0].plot(step,gain.mean(axis=0),color=color,ls=sty,lw=2);axes[1].plot(step,val,color=color,ls=sty,lw=1.8)
        label=f'B = {BUDGETS[m]:g}'+(' (gains discarded)' if m=='no_reinvest' else '')
        leg.append(Line2D([0],[0],color=color,ls=sty,lw=2,label=label))
    axes[0].axhline(0,color='#444',lw=.7);axes[0].set_title('Mean cumulative gain over the fixed reference');axes[0].set_ylabel('Log-loss gain (nats)')
    axes[1].set_title('Mean proposal weight on materially divergent panels');axes[1].set_ylabel('Proposal weight');axes[1].set_xlabel('Scored issue (1–192)');axes[1].set_ylim(-.01,1.02)
    for ax in axes:
        ax.axvline(33,color='#888',lw=1,linestyle=':');ax.grid(axis='y',alpha=.18);ax.spines[['top','right']].set_visible(False);ax.set_xlim(1,192)
    axes[0].text(34,.94,'Replacement starts',transform=axes[0].get_xaxis_transform(),size=9,color='#4f4f4f',va='top')
    fig.legend(handles=leg,loc='outside lower center',ncols=4,frameon=False,fontsize=8.5)
    fig.suptitle('Replacement law with two-block feedback',fontsize=15)
    fig.savefig(OUT/'replacement_frontier.png',dpi=190)
    plt.close(fig)


if __name__=='__main__':main()
