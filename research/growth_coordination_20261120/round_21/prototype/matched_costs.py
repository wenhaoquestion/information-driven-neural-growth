"""Price both support rules on the same historical rows and incumbent trees."""
from collections import Counter,defaultdict
import gzip
import json
from statistics import median
from time import perf_counter_ns
from analysis_common import *
from a_head import ATreeHead


def tree(x):return tuple(tree(a) for a in x) if isinstance(x,list) else x


def main():
    seed=92100;rows=[];totals={}
    for sc in SCENARIOS:
        stem='subgroup_'+sc
        with np.load(OUT/(stem+'.npz')) as src,gzip.open(OUT/(stem+'.jsonl.gz'),'rt') as ev:
            rec=json.loads(next(ev));assert rec['seed']==seed
            get=lambda k:src[f'seed_{seed}_{k}']
            q,m,y,x=get('bases'),get('base_a'),get('released_labels'),get('feature_masks')
            xx=((x[...,None]>>np.arange(12))&1).astype(bool);inp=np.concatenate((q,m[...,None]),axis=-1)
            for d in CLOCKS:
                ms={name:ATreeHead(12,name,d,24) for name in ('a_support','legacy')}
                for r in rec['clocks'][str(d)]['policies']['a_support']['rankings']:
                    hist=[(t,inp[t],xx[t],y[t]) for t in r['history_block_ids']]
                    prev=tree(r['incumbent_tree']);times=defaultdict(list);choices={}
                    for order in [ms.keys(),reversed(ms.keys()),ms.keys()]:
                        for name in order:
                            work=Counter();h=ms[name];tic=perf_counter_ns()
                            data=h._training(hist,'a',False,work)
                            result=h._rank(r['block_id'],prev,hist,data,('refit','split','merge'),work)
                            times[name].append(perf_counter_ns()-tic)
                            numeric=dict(candidates=result['candidate_count'],eligible=result['eligible_splits'],
                                         elapsed_unit='ns',winner=repr(result['winner_tree']),fit_rows=work['fit_a_rows'],
                                         offset_scores=work['score_offset_rows'],projection_cells=work['split_score_projection_cells'])
                            assert numeric==choices.setdefault(name,numeric)
                            if name=='a_support':
                                assert result['winner_tree']==tree(r['winner_tree']) and result['candidate_count']==r['candidate_count']
                    assert choices['a_support']['fit_rows']==choices['legacy']['fit_rows']
                    assert choices['a_support']['offset_scores']==choices['legacy']['offset_scores']
                    extra=choices['a_support']['candidates']-choices['legacy']['candidates']
                    assert extra==121*(choices['a_support']['eligible']-choices['legacy']['eligible'])
                    item=dict(scenario=sc,seed=seed,delay=d,issue=r['block_id'],history=repr(r['history_block_ids']),incumbent=repr(prev),
                              extra_candidates=extra,fit_rows=choices['a_support']['fit_rows'])
                    for mode in choices:
                        item.update({mode+'_'+k:v for k,v in choices[mode].items() if k not in ('fit_rows','elapsed_unit')})
                        item[mode+'_median_us']=median(times[mode])/1000
                    rows.append(item)
                rr=[v for v in rows if v['scenario']==sc and v['delay']==d]
                totals[f'{sc}_{d}']=dict(searches=len(rr),extra_candidates=sum(v['extra_candidates'] for v in rr),
                                          extra_locations=sum(v['extra_candidates'] for v in rr)//121,
                                          median_us={mode:median(v[mode+'_median_us'] for v in rr) for mode in ms})
    write(OUT/'matched_search_costs.csv',rows)
    record=dict(status='PASS',seed=seed,scope="Every search actually opened by A-support on this subgroup seed. Both predicates are applied to the same four original released blocks and same incumbent. Measured training plus ranking; subsequent confirmation, issue, I/O and calendar costs are separate.",totals=totals)
    (OUT/'matched_search_costs.json').write_text(json.dumps(record,indent=2)+'\n')


if __name__=='__main__':main()
