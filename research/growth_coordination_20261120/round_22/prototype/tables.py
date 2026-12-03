"""Summarize registered contrasts, controls and the held-out positive/negative targets."""
from collections import defaultdict
from itertools import product
from statistics import mean
import json

from analysis_common import *


def index(name,cols,multi=False):
    collection=defaultdict(list) if multi else {}
    with (OUT/name).open() as f:
        for r in csv.DictReader(f):
            key=tuple(r[k] for k in cols)
            if multi:collection[key].append(r)
            else:
                assert key not in collection
                collection[key]=r
    return collection


def table(names,rows):
    return ['| '+' | '.join(names)+' |','| '+' | '.join('---' for _ in names)+' |',
            *('| '+' | '.join(map(str,r))+' |' for r in rows),'']


def iv(r):
    return f"{float(r['mean']):+.2f} [{float(r['lo']):+.2f}, {float(r['hi']):+.2f}]"


def avg(rr,k):return mean(float(row[k]) for row in rr)


def total(rr,k):return sum(float(row[k]) for row in rr)


def main():
    paired=index('paired_intervals.csv',('law','delay','window','policy','reference','metric'))
    raw=index('seed_scores.csv',('law','delay','window','policy'),True)
    decisions=index('seed_decisions.csv',('law','delay','window','policy','schedule'),True)
    bounds=index('feedback_bounds.csv',('law','delay','window','metric'),True)
    factorial=index('factorial_intervals.csv',('law','delay','window','contrast','metric'))
    key=lambda l,d,w,r,k:(l,d,w,'guarded',r,k)
    lines=['# Held-out A scores and fixed-budget schedules','',
           'Each row uses all 24 paired seeds. Positive loss gains equal reference loss minus candidate loss; positive hit gains equal candidate coverage minus reference coverage. Intervals use 1.96 paired seed standard errors. Every policy assigns six of the 64 hours per scored issue.','',
           '## Parent-tested minus unguarded performance, both with fallback','']
    for d in ('2','1'):
        rr=[]
        for l,label in zip(LAWS,LAW_NAMES):
            get=lambda k:paired[key(l,d,'full','unguarded',k)]
            ac=raw[l,d,'full','guarded'];ref=raw[l,d,'full','unguarded'];n=int(total(ac,'held_n'))
            s=get('held_a_loss');pooled=(total(ref,'held_a_loss')-total(ac,'held_a_loss'))/n
            rr.append((label,iv(s),f"{s['positive']}/{s['tied']}/{s['negative']}",f'{pooled:+.6f}',iv(get('held_expected_a_loss')),iv(get('a_busy_hits')),iv(get('a_busy_expected_hits'))))
        lines+=['### '+d+'-block release','']+table(('Law','Held-out A gain, nats per seed','Win/tie/loss','Pooled gain / held A','Expected held-out gain','Busy hits','Expected busy hits'),rr)
    lines+=['## Common shift followed by a subgroup','']
    primary={};seeds=[]
    for d in ('2','1'):
        l=LAWS[0];rr=[]
        for ref in ORDER[1:]:
            a=raw[l,d,'full','guarded'];b=raw[l,d,'full',ref]
            detail={}
            for cl,k,nk in [('All','held_a_loss','held_n'),('Busy','held_positive_loss','held_positive'),('Quiet','held_negative_loss','held_negative')]:
                aa,bb,n=total(a,k),total(b,k),int(total(a,nk));diff=bb-aa;z=paired[key(l,d,'full',ref,k)]
                detail[k]=dict(readings=n,candidate_loss=aa,reference_loss=bb,gain=diff,gain_per_reading=diff/n if n else None,estimate=z)
                rr.append((POLICY_NAMES[MODES.index(ref)],cl,f'{n:,}',f'{aa:,.2f}',f'{bb:,.2f}',f'{diff:+,.2f}',f'{diff/n:+.6f}' if n else '—',iv(z)))
            primary.setdefault(d,{})[ref]=detail
            for x,y in zip(a,b,strict=True):
                assert x['seed']==y['seed']
                v=dict(seed=x['seed'],delay=d,reference=ref,held_n=x['held_n'],held_positive=x['held_positive'],held_negative=x['held_negative'])
                for k in ('held_a_loss','held_positive_loss','held_negative_loss','held_expected_a_loss'):
                    aa,bb=float(x[k]),float(y[k]);v.update({k+'_candidate':aa,k+'_reference':bb,k+'_gain':bb-aa})
                v['gain_per_held_reading']=v['held_a_loss_gain']/int(x['held_n']);seeds.append(v)
        lines+=['### '+d+'-block class totals','']+table(('Reference','Class','Held readings','Guarded loss','Reference loss','Total gain','Gain / reading','Gain / seed, interval'),rr)
    lines+=['## When the loss difference appeared','']
    for d in ('2','1'):
        rr=[]
        for l,label in zip(LAWS,LAW_NAMES):
            for w in ('stable','phase_one','early_phase_two','phase_two'):
                rr.append((label,w,*(iv(paired[key(l,d,w,'unguarded',k)]) for k in ('held_a_loss','held_expected_a_loss','a_busy_hits','exclusive_hits'))))
        lines+=['### '+d+'-block release','']+table(('Law','Window','Held-out A gain','Expected A gain','A-busy hits','Exclusive hits'),rr)
    lines+=['## Matched factorial comparisons','',
            'The guard effect compares parent-tested with unguarded given the same fallback option. The fallback effect compares allowing the fitted parent with retaining the incumbent under the same structural rule. Interaction is the guard effect with fallback minus the guard effect without it.','']
    for d in ('2','1'):
        rr=[]
        for l,label in zip(LAWS,LAW_NAMES):
            for contrast in ('guard_with_fallback','guard_without_fallback','fallback_with_guard','fallback_without_guard','interaction'):
                rr.append((label,contrast,*(iv(factorial[l,d,'full',contrast,k]) for k in ('held_a_loss','held_expected_a_loss','a_busy_hits'))))
        lines+=['### '+d+'-block release','']+table(('Law','Comparison','Held-out A gain','Expected gain','A-busy hit gain'),rr)
    lines+=['## Policy totals','',
            'Loss totals and hits are means over the 24 complete deployments. The busy schedule covers every intended hour in the allocation frame, including administratively withheld A readings.','']
    for l,label in zip(LAWS,LAW_NAMES):
        rr=[]
        for m in MODES:
            v=[]
            for d in ('2','1'):
                s=raw[l,d,'full',m];h=decisions[l,d,'full',m,'a_busy']
                v.extend(f'{avg(x,k):.2f}' for x,k in [(s,'held_a_loss'),(s,'held_expected_a_loss'),(s,'all_joint_loss'),(h,'hits'),(h,'expected_hits')])
            rr.append((POLICY_NAMES[MODES.index(m)],*v))
        lines+=['### '+label,'']+table(('Policy','Held loss d2','Expected d2','Joint d2','Busy hits d2','Expected hits d2','Held loss d1','Expected d1','Joint d1','Busy hits d1','Expected hits d1'),rr)
    lines+=['## Which hours changed under the guard','']
    rr=[]
    for d,l in product(('2','1'),LAWS):
        ex=decisions[l,d,'full','guarded','exclusive'];bu=decisions[l,d,'full','guarded','a_busy'];ab=bounds[l,d,'full','exclusive_hit_gain']
        rr.append((LAW_NAMES[LAWS.index(l)],d,f"{avg(bu,'different_hours'):.2f}",f"{avg(ex,'different_hours'):.2f}",f"{avg(ex,'flipped_directions'):.2f}",
                   iv(paired[key(l,d,'full','unguarded','exclusive_hits')]),f"[{avg(ab,'low'):+.2f}, {avg(ab,'high'):+.2f}]"))
    lines+=table(('Law','Clock','New A-busy hours','New exclusive hours','Reversed direction','Latent exclusive gain','Feasible gain from released bits'),rr)
    lines+=['[All per-seed scores](seed_scores.csv) · [Primary seed and class gains](primary_seeds.csv) · [Every scored block](block_scores.csv.gz) · [All paired intervals](paired_intervals.csv) · [Original assignments](issued_schedules.npz)']
    (OUT/'tables.md').write_text('\n'.join(lines)+'\n')
    (OUT/'primary_scores.json').write_text(json.dumps(primary,indent=2)+'\n');write(OUT/'primary_seeds.csv',seeds)


if __name__=='__main__':main()
