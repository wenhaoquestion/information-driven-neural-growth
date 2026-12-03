"""Draw whole-function service trajectories directly from the per-issue case ledgers."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

from read_ledgers import CLOCKS, LAWS, MODES, OUT

LINES=(('immediate','#ce8125','-.'),('mutable_one','#2877a3','--'),('protected_two','#8d790d',':'),('mutable_two','#7b3059','-'))


def main():
    fig,axes=plt.subplots(2,5,figsize=(13.8,6.0),sharex=True,sharey=True)
    for col,(law,name) in enumerate(LAWS.items()):
        with np.load(OUT/(law+'.npz')) as pack:
            avg=sum(pack[f'seed_{s}_function_match'].astype(float) for s in range(91400,91424))/24
        for k,delay in enumerate(CLOCKS):
            ax=axes[k,col]
            ax.axvspan(32,96,facecolor='#f2eee6')
            for arm,color,style in LINES:
                x=np.arange(192)
                ax.step(x,avg[k,MODES.index(arm),24:],where='post',color=color,ls=style,lw=1.5,label=arm.replace('_',' '))
            ax.set(xlim=(0,191),ylim=(-.04,1.04),xticks=[0,32,96,160],yticks=[0,.25,.5,.75,1])
            if k==0: ax.set_title(name,fontsize=11)
            if col==0:ax.set_ylabel(('Two-block' if delay==2 else 'One-block')+' delay\nFraction of 24 seeds')
            ax.grid(axis='y',alpha=.18);ax.spines[['top','right']].set_visible(False)
    fig.suptitle('When each policy served the complete generating function',y=.975,fontsize=16)
    h,l=axes[0,0].get_legend_handles_labels()
    fig.legend(h,l,loc='upper center',bbox_to_anchor=(.5,.928),ncol=4,frameon=False)
    fig.supxlabel('Scored issue (zero-based). Shading marks the 64 middle-phase issues.',fontsize=11,y=.035)
    fig.subplots_adjust(left=.072,right=.992,top=.80,bottom=.12,hspace=.21,wspace=.10)
    fig.savefig(OUT/'service.png',dpi=150)
    plt.close(fig)


if __name__=='__main__':main()
