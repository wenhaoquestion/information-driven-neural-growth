"""Time split decision arithmetic and the numerical cost of a fresh parent forecast."""
from collections import Counter
import gzip
import json
from statistics import median
from time import perf_counter_ns
from analysis_common import *
from gate_head import WHOLE,INCREMENT,split_dispositions,predict_a,lift_joint


def canonical(x):
    return tuple(canonical(z) for z in x) if isinstance(x,list) else x


def disposition(mode,ti,tp,pi):
    if ti>=WHOLE:
        if mode in ('unguarded','unguarded_no_fallback') or tp>=INCREMENT:return 'T'
    if mode in ('guarded','unguarded') and pi>=WHOLE:return 'P'
    return 'I'


def main():
    stem='common_subgroup_permanent';seed=92200
    with gzip.open(OUT/(stem+'.jsonl.gz'),'rt') as f:rec=json.loads(next(f))
    assert rec['seed']==seed
    modes=('unguarded','guarded','unguarded_no_fallback','guarded_no_fallback')
    decisions=[];samples=[];prices=[];aliases=0
    with np.load(OUT/(stem+'.npz')) as f:
        get=lambda k:f[f'seed_{seed}_{k}']
        q,m,read,bits=get('bases'),get('base_a'),get('released_labels'),get('feature_masks')
        x=((bits[...,None]>>np.arange(12))&1).astype(bool)
        original=get('parent_a_probabilities');joint=get('parent_probabilities')
        manifest=json.loads((OUT/'controlled.json').read_text())
        gi=manifest['search_policies'].index('guarded')
        for ci,d in enumerate(CLOCKS):
            path=rec['clocks'][str(d)]['policies']['guarded']
            for e in path['reviews']:
                if e['edit']=='split' and e['dispositions']['guarded'] in ('I','P','T'):
                    v=[e[k] for k in ('gain_ti','gain_tp','gain_pi')]
                    assert split_dispositions(*v)=={name:disposition(name,*v) for name in modes}==e['dispositions']
                    decisions.append(v)
            ranks={e['block_id']:e for e in path['rankings']}
            for e in path['progress']:
                rank=ranks[e['origin']]
                if rank['edit']!='split' or not e['used']:continue
                t=e['block_id']
                if rank['parent_tree']==rank['incumbent_tree']:aliases+=1;continue
                tree=canonical(rank['parent_tree']);v=predict_a(tree,m[t],x[t])
                assert np.array_equal(v,original[ci,gi,t]) and np.array_equal(lift_joint(q[t],v),joint[ci,gi,t])
                known=read[t,:,0]>=0;yy=read[t,known,0]
                samples.append((tree,m[t],x[t],q[t],v,known,yy))
                parent_loss=-np.where(yy,np.log(v[known]),np.log1p(-v[known])).sum()
                assert abs(parent_loss-e['parent_loss'])<1e-10
    assert decisions and samples
    for label in (*modes,'all_four'):
        timed=[]
        for _ in range(5):
            tic=perf_counter_ns()
            for rep in range(300):
                for ti,tp,pi in decisions:
                    if label=='all_four':split_dispositions(ti,tp,pi)
                    else:disposition(label,ti,tp,pi)
            timed.append((perf_counter_ns()-tic)/(300*len(decisions)))
        prices.append(dict(component=label,unit='ns/closure',median=median(timed),samples=timed))
    for what in ('construct_parent_A','lift_parent_joint','score_parent_A'):
        timed=[]
        for _ in range(5):
            tic=perf_counter_ns()
            for tree,m,x,q,v,known,yy in samples:
                if what=='construct_parent_A':predict_a(tree,m,x)
                elif what=='lift_parent_joint':lift_joint(q,v)
                else:-np.where(yy,np.log(v[known]),np.log1p(-v[known])).sum()
            timed.append((perf_counter_ns()-tic)/len(samples)/1000)
        prices.append(dict(component=what,unit='us/panel',median=median(timed),samples=timed))
    record=dict(status='PASS',seed=seed,law='common_subgroup',clocks=[2,1],closures=len(decisions),
                distinct_parent_consumed_panels=len(samples),incumbent_parent_aliases=aliases,
                known_A_on_priced_panels=sum(len(row[-1]) for row in samples),prices=prices,
                scope='Same original guarded reviews for every decision. All timings include Python traversal of fixed in-memory inputs. Fresh parent routing, joint lifting and scoring are priced separately on consumed panels with P distinct from I. Input I/O, subsequent model actions and assessor-only service work are outside the benchmark.')
    (OUT/'gate_costs.json').write_text(json.dumps(record,indent=2)+'\n')


if __name__=='__main__':main()
