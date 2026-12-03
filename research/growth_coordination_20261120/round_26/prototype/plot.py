"""Paired seed uncertainty in growth retained relative to the original bank."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator

OUT=Path(__file__).resolve().parent/'results'
MODES=['domain_direct','casewise','uniform','common_hour','common_subset']
LABELS=['Full growth','Casewise','Uniform','Common hourly','Common subset']
COLORS=['#585d62','#087a68','#9a6612','#496a99','#754c86']


def main():
    result=json.loads((OUT/'primary.json').read_text())
    fig,axs=plt.subplots(2,2,figsize=(10,6.8),layout='constrained')
    fig.suptitle('Gain over the original bank on held-out hours',ha='left',x=.01,fontsize=16,weight='bold')
    for ax,(stem,title) in zip(axs.flat,[('band_d2','Band · delayed'),('band_d1','Band · prompt'),
                         ('threshold_d2','Threshold · delayed'),('stationary_d2','Stationary · delayed')]):
        ax.axvline(0,color='#757575',lw=.8,zorder=0)
        for i,(mode,color) in enumerate(zip(MODES,COLORS)):
            a=result[stem]['arms'][mode]['bank_minus_arm']
            ax.errorbar([a['mean']],[i],xerr=[[a['mean']-a['low']],[a['high']-a['mean']]],fmt='o',
                        capsize=3,markersize=5,color=color,linewidth=1.3)
        ax.set_title(title,loc='left',fontsize=12,weight='bold')
        ax.set_yticks(range(len(MODES)),LABELS,fontsize=9);ax.invert_yaxis()
        ax.grid(axis='x',alpha=.16);ax.xaxis.set_major_locator(MaxNLocator(5))
        ax.tick_params(length=0,pad=5);ax.spines[['top','right','left']].set_visible(False)
        ax.spines['bottom'].set_color('#bbbbbb')
        ax.margins(x=.1,y=.14)
    fig.supxlabel('Bank loss minus arm loss, nats per seed (mean and paired 95% interval)',fontsize=10)
    fig.savefig(OUT/'retained_gain.png',dpi=175,facecolor='white')
    plt.close(fig)


if __name__=='__main__':
    main()
