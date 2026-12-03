"""Plot the registered learning path and three-band calibration on the delayed band law."""
from collections import defaultdict
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from scores import OUT,SEEDS,rows

def main():
    names=('direct','domain_pair','band','domain_direct')
    curves=np.zeros((len(names),24,192))
    for r in rows(OUT/'block_scores.csv.gz'):
        if r['law']=='band' and r['delay']=='2' and r['policy'] in names:
            curves[names.index(r['policy']),int(r['seed'])-SEEDS[0],int(r['issue'])-24]=float(r['a_loss'])
    cells=defaultdict(lambda:np.zeros(3))
    for r in rows(OUT/'cell_calibration.csv'):
        if (r['law'],r['delay'],r['window'])==('band','2','changed'):
            cells[r['policy'],int(r['x']),int(r['z'])]+=np.array([float(r[k]) for k in ('n','predicted_sum','true_sum')])
    fig,(left,right)=plt.subplots(1,2,figsize=(10.9,4.7),gridspec_kw={'width_ratios':[1.3,1]})
    fig.subplots_adjust(left=.08,right=.99,bottom=.19,top=.79,wspace=.28)
    colors=('#186b69','#ae512e','#626c9c')
    labels=('Original direct','Certified immediate pair','Informed immediate band')
    t=np.arange(24,216)
    for i in range(3):
        gain=(curves[i]-curves[3]).cumsum(-1);v=gain.mean(0);band=1.96*gain.std(axis=0,ddof=1)/np.sqrt(24)
        left.plot(t,v,lw=1.8,color=colors[i],label=labels[i]);left.fill_between(t,v-band,v+band,color=colors[i],alpha=.10)
    left.axhline(0,color='#666',lw=.8);left.axvline(56,ls=':',color='#666',lw=1)
    left.set(xlabel='Absolute issue',ylabel='Cumulative held-out nats saved per seed',xlim=(24,215))
    left.set_title('Certified direct gain against each comparator',fontsize=11)
    left.legend(loc='best',frameon=False,fontsize=8)
    x=np.arange(3);bits=((0,0),(1,0),(1,1))
    for i,(mode,color,label,marker) in enumerate([('bank',colors[1],'Bare bank','s'),('direct',colors[0],'Original direct','^'),
              ('domain_direct','#233951','Certified direct','o'),('truth','#111','Generating A','x')]):
        val=[]
        for a,b in bits:
            n,p,g=cells[mode,a,b];val.append((g if mode=='truth' else p)/n)
        right.scatter(x+(i-1.5)*.10,val,color=color,s=33,marker=marker,label=label,zorder=3)
    right.set_xticks(x,['00','10','11']);right.set(xlabel='Ordered threshold bits',ylabel='Probability of busy A',ylim=(0,1),xlim=(-.5,2.5))
    right.set_title('Mean probability after the change',fontsize=11)
    right.legend(frameon=False,fontsize=8,loc='best',ncols=2)
    for ax in (left,right):
        ax.spines[['top','right']].set_visible(False);ax.tick_params(labelsize=9);ax.grid(axis='y',alpha=.16)
    fig.suptitle('Certified threshold bands on the shared stump bank, two-block feedback',fontsize=14,y=.96)
    fig.savefig(OUT/'domain_gain.png',dpi=170);plt.close(fig)

if __name__=='__main__':main()
