"""Show where native loss differences accrue on the registered delayed primary cohort."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

from analysis_common import OUT, SEEDS, rows

def main():
    orders=('G_prefix','U_prefix')
    x=np.zeros((2,len(SEEDS),192))
    for row in rows(OUT/'controlled_horizons.csv.gz'):
        if row['law']=='common_subgroup' and row['delay']=='2':
            x[orders.index(row['order']),SEEDS.index(int(row['seed'])),int(row['horizon'])-1]+=float(row['held_gain'])
    fig,(left,right)=plt.subplots(1,2,figsize=(10.6,4.1),gridspec_kw={'width_ratios':[1.1,1.6]})
    fig.subplots_adjust(left=.095,right=.98,bottom=.20,top=.80,wspace=.30)
    tones=('#03646b','#b84f29');names=('Guarded prefix, then unguarded','Unguarded prefix, then guarded')
    for i in (0,1):
        parts=np.stack((x[i,:,:3].sum(1),x[i,:,3:].sum(1)))
        y=parts.mean(1);r=1.96*parts.std(1,ddof=1)/np.sqrt(len(SEEDS))
        left.errorbar(np.arange(2)+(-.09 if i==0 else .09),y,yerr=r,fmt=('o','s')[i],color=tones[i],
                      capsize=3,lw=1.4,label=names[i])
        path=x[i].cumsum(1);m=path.mean(0);r=1.96*path.std(0,ddof=1)/np.sqrt(len(SEEDS));h=np.arange(1,193)
        right.plot(h,m,color=tones[i],lw=1.65)
        right.fill_between(h,m-r,m+r,color=tones[i],alpha=.13,lw=0)
    for ax in (left,right):
        ax.spines[['top','right']].set_visible(False);ax.axhline(0,color='#777',lw=.8);ax.tick_params(labelsize=9)
    left.set_xticks([0,1],['First 3 issues','All later issues']);left.set_xlim(-.45,1.45)
    left.set_title('Contribution by time after the switch',fontsize=10)
    left.set_ylabel('Held-out nats saved per seed',fontsize=9)
    right.set_title('Cumulative gain through each horizon',fontsize=10);right.set_xlim(1,192)
    right.set_xlabel('Issues since the switch, including its first issue',fontsize=9);right.axvline(3,color='#999',lw=.8,ls=':')
    fig.suptitle('Common shift followed by subgroup drift, two-block feedback',fontsize=13,y=.97)
    fig.legend(*left.get_legend_handles_labels(),loc='lower center',ncol=2,frameon=False,fontsize=9,bbox_to_anchor=(.5,-.005))
    fig.savefig(OUT/'attribution.png',dpi=170)
    plt.close(fig)

if __name__=='__main__':main()
