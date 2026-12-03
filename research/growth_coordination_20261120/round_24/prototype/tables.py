"""Summarize the paired controlled comparison with all fixed and historical alternatives."""
from collections import defaultdict
import json
import numpy as np
from scores import LABELS, ORDER, OUT, SEEDS, STRATA, estimate, rows, write

def table(col,data):
    return ['| '+' | '.join(col)+' |','| '+' | '.join(['---']*len(col))+' |',*['| '+' | '.join(map(str,r))+' |' for r in data],'']

def iv(x):
    return f"{float(x['mean']):+.2f} [{float(x['low']):+.2f}, {float(x['high']):+.2f}]"

def main():
    data=defaultdict(list);pairs={}
    for r in rows(OUT/'seed_scores.csv'):
        data[r['law'],int(r['delay']),r['window'],r['frame'],r['policy']].append(r)
    for r in rows(OUT/'paired_intervals.csv'):
        if r['policy']=='direct':
            pairs[r['law'],int(r['delay']),r['window'],r['frame'],r['reference'],r['metric']]=r
    def idx(l,d,ref,met='a_loss',w='full',fr='held'):return pairs[l,d,w,fr,ref,met]
    def total(v,k):return sum(float(x[k]) for x in v)
    report=['# Held-out forecast loss, calibration and fixed controls','',
            'Positive gains mean that the direct-pair learner reduced loss versus the named comparator. Estimates use all 24 seeds, including identical deployments. Each paired interval is the mean ±1.96 seed standard errors. Full windows cover all 192 scored issues.','',
            '## Direct pair versus staged admission','']
    mains=[];primary={};seeds=[]
    for law,d in STRATA:
        r=idx(law,d,'staged');v=data[law,d,'full','held','direct'];q=data[law,d,'full','held','staged']
        den=int(total(v,'n'));aa,bb=total(v,'a_loss'),total(q,'a_loss')
        mains.append((law,d,f'{den:,}',f'{aa:,.2f}',f'{bb:,.2f}',iv(r),f'{(bb-aa)/den:+.6f}',f"{r['wins']}/{r['ties']}/{r['losses']}",iv(idx(law,d,'staged','expected_a_loss'))))
        for i,j in zip(v,q,strict=True):
            assert i['seed']==j['seed'] and i['n']==j['n']
            a=dict(law=law,delay=d,seed=i['seed'],held=i['n'],busy=i['busy'],quiet=i['quiet'])
            for met in ('a_loss','one_loss','zero_loss','expected_a_loss'):
                a['direct_'+met]=i[met];a['staged_'+met]=j[met];a['gain_'+met]=float(j[met])-float(i[met])
            a['gain_per_held']=a['gain_a_loss']/int(i['n']);seeds.append(a)
        detail={}
        for met,nk in [('a_loss','n'),('one_loss','busy'),('zero_loss','quiet'),('expected_a_loss','n')]:
            n=int(total(v,nk));a,b=total(v,met),total(q,met)
            detail[met]=dict(held=n,direct_loss=a,staged_loss=b,gain=b-a,gain_per_reading=(b-a)/n,estimate=idx(law,d,'staged',met))
        primary[f'{law}_d{d}']=detail
    report+=table(['Law','Delay','Held','Direct loss','Staged loss','Gain/seed [interval]','Pooled gain/reading','Wins / ties / losses','Expected gain/seed'],mains)
    report+=['## Absolute loss and rank under every law','',
             'The two rightmost columns give the directly issued mean A probability and the fraction of held readings that were busy. Binned absolute calibration is pooled across the original held observations of all 24 seeds. Intervals for per-seed calibration differences are in the paired export.','']
    binrows=defaultdict(lambda:np.zeros((10,4)))
    for r in rows(OUT/'calibration_bins.csv.gz'):
        if r['window']=='full':
            b=binrows[r['law'],int(r['delay']),r['policy']][int(r['bin'])]
            b+=np.array([float(r[k]) for k in ('n','ones','predicted_sum','generating_sum')])
    for law,d in STRATA:
        rr=[];absolute={m:total(data[law,d,'full','held',m],'a_loss') for m in ORDER}
        for m in ORDER:
            v=data[law,d,'full','held',m];n=int(total(v,'n'));ll=absolute[m];rank=1+sum(x<ll for x in absolute.values())
            gain='—' if m=='direct' else iv(idx(law,d,m));b=binrows[law,d,m];den,ones,pred,truth=b.T
            ece=np.abs(ones-pred).sum()/n;true_ece=np.abs(truth-pred).sum()/n
            rr.append((LABELS[m],rank,f'{ll/24:,.2f}',f'{ll/n:.6f}',gain,f"{total(v,'brier_sum')/n:.5f}",
                       f'{ece:.5f}',f'{true_ece:.5f}',f'{pred.sum()/n:.5f}',f'{ones.sum()/n:.5f}'))
        report+=['### '+law+', '+str(d)+'-block feedback','']+table(['Policy','Rank','Loss/seed','Loss/reading','Direct gain/seed','Brier','Absolute bin error','Expected bin error','Mean price','Busy fraction'],rr)
    report+=['## Phases and classes on the delayed interaction law','']
    rr=[]
    for w in ('stable','changed','early_changed','post_early','late','full'):
        for ref in ('staged','bank','global','fixed_pair'):
            rr.append((w,LABELS[ref],*(iv(idx('interaction',2,ref,met,w)) for met in ('a_loss','zero_loss','one_loss','expected_a_loss'))))
    report+=table(['Window','Comparator','Total gain/seed','Quiet contribution','Busy contribution','Expected gain/seed'],rr)
    report+=['## Remaining calibration error across the four signal cells','',
        'Rows pool the held hours in each physical X/Z cell from block 56 onward. The bank continues to update with each release. Cell predictions and target rates are pooled by the number of observations in that cell.','']
    groups=defaultdict(lambda:np.zeros(4))
    for r in rows(OUT/'cell_calibration.csv'):
        if (r['law'],r['delay'],r['window'])==('interaction','2','changed'):
            groups[r['policy'],int(r['x']),int(r['z'])]+=np.array([float(r[k]) for k in ('n','busy','predicted_sum','true_sum')])
    rr=[]
    for x,z in ((-1,-1),(-1,1),(1,-1),(1,1)):
        n,b,p,t=groups['bank',x,z];rr.append((x,z,f'{int(n):,}',f'{b/n:.4f}',f'{t/n:.4f}',
            *(f"{groups[m,x,z][2]/n:.4f}" for m in ('bank','global','staged','direct','fixed_pair'))))
    report+=table(['X','Z','Held n','Observed A','Generating A','Bank','Global','Staged','Direct','Fixed pair'],rr)
    report+=['[Original held block prices](block_scores.csv.gz) · [All realized and expected seed scores](seed_scores.csv) · [All pairwise contrasts](paired_intervals.csv) · [Calibration bins](calibration_bins.csv.gz) · [Signal-cell records](cell_calibration.csv)']
    (OUT/'tables.md').write_text('\n'.join(report)+'\n')
    write(OUT/'primary_seeds.csv',seeds)
    (OUT/'primary.json').write_text(json.dumps(primary,indent=2)+'\n')

if __name__=='__main__':main()
