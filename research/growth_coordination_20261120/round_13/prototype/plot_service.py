"""Plot the fraction of seeds whose current issued terms represent the complete law."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
import numpy as np

from read_ledgers import CHANGE, CLOCKS, END, MODES, NAMES, OUT, terms

STYLES = [('warm_two','#777777',':'),('immediate','#cb7916','-.'),('single','#15669a','--'),('protected','#7f3057','-')]


def main():
    fig, axes = plt.subplots(2,5,figsize=(13,5.6),sharex=True,sharey=True)
    for col,(law,title) in enumerate(NAMES.items()):
        curves = np.zeros((2,len(STYLES),END-CHANGE))
        with np.load(OUT/(law+'.npz')) as pack:
            for seed in range(91300,91324):
                _, ids = terms(seed,law)
                history = pack[f'seed_{seed}_active_ids']
                for k in range(2):
                    for m,(arm,_,_) in enumerate(STYLES):
                        active = history[k,MODES.index(arm),CHANGE:]
                        curves[k,m] += np.array([set(row[row>0]) == set(ids) for row in active])
        for k,delay in enumerate(CLOCKS):
            ax=axes[k,col]
            for m,(arm,color,style) in enumerate(STYLES):
                ax.step(np.arange(END-CHANGE),curves[k,m]/24,where='post',color=color,ls=style,
                        lw=1.8,label=arm.replace('_',' '),alpha=.94)
            ax.set_ylim(-.04,1.04)
            ax.set_xlim(0,159)
            ax.set_xticks([0,40,80,120,159],labels=['0','40','80','120','159'])
            ax.yaxis.set_major_locator(MultipleLocator(.25))
            ax.spines[['top','right']].set_visible(False)
            ax.grid(axis='y',alpha=.2)
            if k==0: ax.set_title(title,fontsize=12)
            if col==0: ax.set_ylabel(('Delayed' if delay==2 else 'Prompt')+' release\nFraction of 24 seeds')
    fig.suptitle('Exact signed terms in service after the change',fontsize=16,y=.98)
    handles,labels=axes[0,0].get_legend_handles_labels()
    fig.legend(handles,labels,loc='upper center',bbox_to_anchor=(.5,.935),ncol=4,frameon=False)
    fig.supxlabel('Blocks since the change (0 is the first changed issue)',fontsize=11,y=.035)
    fig.subplots_adjust(left=.075,right=.99,top=.80,bottom=.13,hspace=.24,wspace=.12)
    fig.savefig(OUT/'service.png',dpi=150)
    plt.close(fig)


if __name__=='__main__':
    main()
