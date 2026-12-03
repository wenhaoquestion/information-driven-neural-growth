"""Audit released R9 probe calendars and forecasts without fitting a model."""
from collections import Counter, defaultdict
from hashlib import file_digest
from itertools import combinations
import json
from math import log, sqrt
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
PROTOTYPE = HERE.parent / 'prototype'
PAIRS = list(combinations(range(12), 2))
OFFSETS = np.array([-2., -1., 0., 1., 2.])
ARMS = ('fixed64', 'early')


def summarize(values):
    x = np.array(values, dtype=float)
    if not len(x):
        return {'n': 0}
    return dict(n=len(x), min=float(x.min()), median=float(np.median(x)),
                mean=float(np.mean(x)), max=float(x.max()))


def score_signs(values):
    x = np.array(values, dtype=float)
    result = summarize(x)
    result.update(negative=int(sum(x < -1e-8)), positive=int(sum(x > 1e-8)),
                  tied=int(sum(abs(x) <= 1e-8)))
    if len(x) > 1:
        halfwidth = 1.96*x.std(ddof=1)/sqrt(len(x))
        leave_one_out = (x.sum()-x)/(len(x)-1)
        result.update(mean_mc95=[float(x.mean()-halfwidth), float(x.mean()+halfwidth)],
                      leave_one_seed_out_mean_range=[float(leave_one_out.min()), float(leave_one_out.max())])
    return result


def log_evidence(p, y, masks, pair):
    """Bernoulli likelihood ratio for each signed logit shift, including zero."""
    i, j = pair
    parity = 1-2*((masks >> i ^ masks >> j) & 1).astype(int)
    shift = parity[:, None]*OFFSETS
    log_ratios = (y[:, None]*shift - np.log1p(p[:, None]*np.expm1(shift))).sum(axis=0)
    return np.logaddexp.reduce(log_ratios[[0, 1, 3, 4]])-log(4), np.logaddexp.reduce(log_ratios)-log(5)


def scan(arm, probes, e4, e5, p, y, masks, onset, target, reported):
    """Recover exact contiguous tests and classify local continuations on archived predictions."""
    horizon = len(y)
    bounds = np.r_[0, np.flatnonzero(np.diff(probes))+1, horizon]
    tests, fills = [], []
    counts = Counter()
    for a, b in zip(bounds[:-1], bounds[1:]):
        if probes[a] < 0:
            continue
        pair = PAIRS[probes[a]]
        end, start, age = int(b), int(a)+1, int(b-a)
        assert age <= 64
        abandoned = arm=='early' and 8<=age<64 and e4[b-1] <= -log(16)
        decision = ('abandoned' if abandoned else 'admitted' if age==64 and e5[b-1]>=log(10)
                    else 'rejected' if age==64 else 'partial')
        assert decision!='partial' or end==horizon
        if decision=='admitted':
            fills.append((pair,end))
        if pair==target or abandoned:
            actual4,actual5=log_evidence(p[a:b],y[a:b],masks[a:b],pair)
            assert max(abs(actual4-e4[b-1]),abs(actual5-e5[b-1]))<1e-10
        counterfactual=None
        if abandoned:
            counts['dismissed_all']+=1
            if a+64<=horizon:
                s=slice(a,a+64)
                _, log5=log_evidence(p[s],y[s],masks[s],pair)
                counterfactual=bool(log5>=log(10))
                counts['dismissed_with_complete_continuation']+=1
                counts['dismissed_would_pass_at_64']+=int(counterfactual)
            else:
                counts['dismissed_continuation_censored']+=1
        if pair==target:
            tests.append(dict(start=start,end=end,outcome=decision,age=age,would_pass=counterfactual))
    assert len(fills)==len(reported['policies'][arm]['final_pairs'])
    assert [list(pair) for pair,_ in fills]==reported['policies'][arm]['final_pairs']
    true_fill=next((end for pair,end in fills if pair==target),None)
    counts['all_admissions']=len(fills)
    counts['spurious_admissions']=sum(pair!=target or end<onset for pair,end in fills)
    if target is None:
        return dict(counts=counts)
    post=[t for t in tests if t['end']>=onset]
    fresh=[t for t in post if t['start']>=onset]
    for sample,group in [('post',post),('fresh',fresh)]:
        for t in group:
            counts[sample+'_true_'+t['outcome']]+=1
            if t['outcome']=='abandoned' and t['would_pass'] is not None:
                counts[sample+'_true_dismissed_complete']+=1
                counts[sample+'_true_dismissed_would_pass']+=int(t['would_pass'])
    intersect=lambda t:max(t['start'],onset)-onset
    return dict(counts=counts, first_probe_delay=intersect(post[0]) if post else None,
                first_fresh_probe_delay=intersect(fresh[0]) if fresh else None,
                first_outcome=post[0]['outcome'] if post else None,
                first_fresh_outcome=fresh[0]['outcome'] if fresh else None,
                admission_delay=max(0,true_fill-onset) if true_fill is not None else None,
                visits_before_first_service=max(0,true_fill-onset+1) if true_fill is not None else horizon-onset+1,
                pre_onset_fill=true_fill is not None and true_fill<onset,
                capped_miss=true_fill is None and len(fills)==4,
                rejected_then_admitted=true_fill is not None and any(t['outcome'] in ('abandoned','rejected') for t in post),
                dismissed_then_admitted=true_fill is not None and any(t['outcome']=='abandoned' for t in post),
                ever_terminal=any(t['age']==64 for t in post),
                ever_dismissed=any(t['outcome']=='abandoned' for t in post),
                ever_hypothetical_pass=any(t['would_pass'] for t in post),
                post_attempts=len(post))


def by_arm(rows,arm,has_target):
    items=[r[arm] for r in rows]
    combined=Counter()
    for item in items:
        combined.update(item['counts'])
    out=dict(all_seed_counts=dict(sorted(combined.items())),seeds=len(items))
    if has_target:
        for key in ('first_probe_delay','first_fresh_probe_delay','admission_delay'):
            out[key]=summarize([x[key] for x in items if x[key] is not None])
        out['visits_before_first_service']=summarize([x['visits_before_first_service'] for x in items])
        out['true_attempts']=sum(x['post_attempts'] for x in items)
        out['terminal_passes_and_reviews']=[combined['post_true_admitted'],
                                             combined['post_true_admitted']+combined['post_true_rejected']]
        out['would_have_passed_seeds']=[r['seed'] for r in rows if r[arm]['ever_hypothetical_pass']]
        for key in ('first_outcome','first_fresh_outcome'):
            out[key]=dict(Counter(x[key] or 'no_test' for x in items))
        for key in ('pre_onset_fill','capped_miss','rejected_then_admitted','dismissed_then_admitted',
                    'ever_terminal','ever_dismissed','ever_hypothetical_pass'):
            out[key+'_seeds']=sum(x[key] for x in items)
        out['misses']=sum(x['admission_delay'] is None for x in items)
        out['missed_seed_ids']=[r['seed'] for r in rows if r[arm]['admission_delay'] is None]
    return out


def main():
    release=json.loads((PROTOTYPE/'results.json').read_text())
    seeds=release['seeds']
    assert seeds==list(range(90900,90924)) and release['search_policies']==list(ARMS)
    output={}
    for condition,source in release['conditions'].items():
        rows=[]
        path=PROTOTYPE/(condition+'_ledger.npz')
        with path.open('rb') as f:
            assert file_digest(f,'sha256').hexdigest()==release['ledgers'][path.name]
        with np.load(path,allow_pickle=False) as ledger:
            for row in source['seeds']:
                seed=row['seed']
                target=tuple(sorted((row['A'],row['B']))) if condition.startswith('parity') else None
                get=lambda key:ledger[f'seed_{seed}_{key}']
                y=get('labels')[release['warm_rows']:]
                masks=get('feature_masks')[release['warm_rows']:]
                probs=get('probabilities')
                ids,e4,e5=(get(k) for k in ('probe_ids','log_e4','log_e5'))
                item={'seed':seed}
                losses=[]
                for i,arm in enumerate(ARMS):
                    p=probs[release['policies'].index(arm)]
                    losses.append(-np.log(np.where(y,p,1-p)))
                    assert abs(losses[-1].sum()-row['policies'][arm]['loss_nats'])<1e-7
                    item[arm]=scan(arm,ids[i],e4[i],e5[i],p,y,masks,release['onset'],target,row)
                delta=losses[1]-losses[0]
                cut=release['onset']-1
                item.update(delta_nats=float(delta.sum()),pre_nats=float(delta[:cut].sum()),post_nats=float(delta[cut:].sum()))
                rows.append(item)
        assert [r['seed'] for r in rows]==seeds
        parity=condition.startswith('parity')
        result={arm:by_arm(rows,arm,parity) for arm in ARMS}
        result.update({k:score_signs([r[k] for r in rows]) for k in ('delta_nats','pre_nats','post_nats')})
        if parity:
            groups=defaultdict(list)
            for r in rows:
                group=tuple(k for k in ARMS if r[k]['admission_delay'] is not None)
                groups['+'.join(group) or 'neither'].append(r['delta_nats'])
            result['loss_by_ever_caught']=dict((k,score_signs(v)) for k,v in groups.items())
            for k in ('first_probe_delay','first_fresh_probe_delay','admission_delay'):
                result['paired_'+k]=score_signs([r['early'][k]-r['fixed64'][k] for r in rows
                                                 if all(r[arm][k] is not None for arm in ARMS)])
            result['paired_unserved_visits']=score_signs([r['early']['visits_before_first_service']
                                                          -r['fixed64']['visits_before_first_service'] for r in rows])
            def sign(value):
                return int(value>1e-8)-int(value< -1e-8)
            result['seeds_probe_delay_and_loss_sign_agree']=sum(
                sign(r['early']['first_probe_delay']-r['fixed64']['first_probe_delay'])==sign(r['delta_nats'])
                for r in rows if all(r[arm]['first_probe_delay'] is not None for arm in ARMS))
        result['seed_details']=rows
        output[condition]=result
    report=dict(policy_contrast='Early minus fixed-duration. Lower nats and delays favor early.',
                trial_unit='24 paired seeds per condition, 384 warm rows then 12,288 scored visits per seed.',
                definitions='Post-onset attempts include any true-pair test intersecting the changed law. Fresh attempts start at or after onset. Terminal power equals admitted / (admitted + terminal rejected) across attempts that survive to age 64. Distinct-seed and attempt counts differ. A local counterfactual keeps issued head probabilities fixed through the original window. Linear and stationary conditions have no true pair.',
                ledger_sha256=release['ledgers'],conditions=output)
    (HERE/'weak_audit.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    for name,d in output.items():
        print(name,'loss',d['delta_nats'])
        if 'paired_first_probe_delay' in d:
            for arm in ARMS:
                print(arm,{k:v for k,v in d[arm].items() if k not in ('all_seed_counts','missed_seed_ids')})
                print(arm,d[arm]['all_seed_counts'])
            print('paired delay',d['paired_first_probe_delay'],'acquisition',d['paired_admission_delay'])
            print('caught',d['loss_by_ever_caught'])


if __name__=='__main__':
    main()
