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
    idx=index('paired_intervals.csv',('law','scenario','delay','window','policy','reference','metric'))
    scores=index('seed_scores.csv',('law','scenario','delay','window','policy'),True)
    dec=index('seed_decisions.csv',('law','scenario','delay','window','policy','schedule'),True)
    bounds=index('feedback_bounds.csv',('law','scenario','delay','window','metric'),True)
    avail=index('availability_intervals.csv',('law','scenario','delay','window','policy','metric'))
    d2=('subgroup','permanent','2','full')
    lines=['# Held-out first-meter loss and original shift decisions','',
           'Each model forecasts the same 64 physical hours at each issue. All 24 seeds contribute. Positive loss gains equal reference loss minus A-support loss. Positive hit gains equal A-support hits minus reference hits. Intervals use 1.96 paired seed standard errors. Expected losses and hits use the known probability of an A-busy event on the original physical hour.','',
           '## Gated A-support against legacy support','']
    for d in ('2','1'):
        rows=[]
        for l,z in product(LAWS,SCENARIOS):
            prefix=(l,z,d,'full','a_support','legacy')
            ac=scores[l,z,d,'full','a_support'];lc=scores[l,z,d,'full','legacy']
            gap=idx[prefix+('held_a_loss',)];n=int(total(ac,'held_n'))
            rows.append((LAW_NAMES[LAWS.index(l)],MASK_NAMES[SCENARIOS.index(z)],iv(gap),f"{gap['positive']}/{gap['tied']}/{gap['negative']}",
                         f"{(total(lc,'held_a_loss')-total(ac,'held_a_loss'))/n:+.5f}",
                         iv(idx[prefix+('held_expected_a_loss',)]),iv(idx[prefix+('a_busy_hits',)]),iv(idx[prefix+('a_busy_expected_hits',)])))
        lines+=['### '+d+'-block feedback','']+table(('Law','B feedback','Held-out A gain, nats/seed','Wins/ties/losses','Pooled nats/held A','Expected held-out gain','Busy hits','Expected busy hits'),rows)
    lines+=['## Primary class contributions','',
            'Totals pool the same 24 independent A holdout masks. Positive refers to a recorded busy A reading. A quiet reading contributes to the negative class.','']
    primary={}
    for ref in ('legacy','root','bank','base','immediate','topology','warm_tree','warm_root','truth'):
        ac=scores[d2+('a_support',)];rr=scores[d2+(ref,)]
        rows=[]
        for state,loss,nkey in [('A busy','held_positive_loss','held_positive'),('A quiet','held_negative_loss','held_negative'),('All held A','held_a_loss','held_n')]:
            lhs,rhs,n=total(ac,loss),total(rr,loss),int(total(ac,nkey));gap=rhs-lhs
            rows.append((state,f'{n:,}',f'{lhs:,.2f}',f'{rhs:,.2f}',f'{gap:+,.2f}',f'{gap/n:+.6f}' if n else '—',iv(idx[d2+('a_support',ref,loss)])))
            primary.setdefault(ref,{})[loss]=dict(count=n,a_support_loss=lhs,reference_loss=rhs,total_gain=gap,pooled_gain_per_reading=gap/n if n else None,interval=idx[d2+('a_support',ref,loss)])
        lines+=['### A-support against '+POLICY_NAMES[MODES.index(ref)],'']+table(('Class','Held readings','A-support nats','Reference nats','Gain, total nats','Gain / reading','Gain / seed, 95% interval'),rows)
    lines+=['## All issued policies','',
            'The loss columns are unnormalized mean per-seed totals on all held-out A readings. The hit columns use all 1,152 slots on each policy’s A-busy schedule. Per-policy full-hour joint and per-reading A scores appear in the accompanying seed file.','']
    for l,z in product(LAWS,SCENARIOS):
        rows=[]
        for m in MODES:
            metrics=[]
            for d in ('2','1'):
                rr=scores[l,z,d,'full',m];hh=dec[l,z,d,'full',m,'a_busy']
                metrics.extend([f"{avg(rr,'held_a_loss'):.2f}",f"{avg(rr,'held_expected_a_loss'):.2f}",f"{avg(hh,'hits'):.2f}",f"{avg(hh,'expected_hits'):.2f}"])
            rows.append((POLICY_NAMES[MODES.index(m)],*metrics))
        lines+=['### '+LAW_NAMES[LAWS.index(l)]+', '+MASK_NAMES[SCENARIOS.index(z)].lower(),'']+table(('Policy','Held A loss d2','Expected d2','Busy hits d2','Expected hits d2','Held A loss d1','Expected d1','Busy hits d1','Expected hits d1'),rows)
    lines+=['## Changed hours and identifiable exclusive hits','',
            'Six A-busy hours and six directed exclusive hours are chosen separately from every original scored panel. A-support and legacy may change the hour or reverse an exclusive direction on a shared hour. The final column gives the mean of sharp lower and upper completion bounds given only the released bits on the fixed exclusive schedules.','']
    rows=[]
    for l,z in product(LAWS,SCENARIOS):
        q=(l,z,'2','full');aa=dec[q+('a_support','a_busy')];ex=dec[q+('a_support','exclusive')];b=bounds[q+('exclusive_hit_gain',)]
        rows.append((LAW_NAMES[LAWS.index(l)],MASK_NAMES[SCENARIOS.index(z)],f"{avg(aa,'different_hours'):.2f}",f"{avg(ex,'different_hours'):.2f}",f"{avg(ex,'flipped_directions'):.2f}",iv(idx[q+('a_support','legacy','exclusive_hits')]),f"[{avg(b,'low'):+.2f}, {avg(b,'high'):+.2f}]"))
    lines+=table(('Law','B feedback','New A-busy hours','New exclusive hours','Reversed exclusive direction','Latent exclusive hit gain','Feasible from feedback'),rows)
    lines+=['## B availability and the support rule','',
            'Positive values are improvements compared with the same policy under available B on identical A targets. The synthetic base is supplied; any change within a policy must enter through legacy eligibility.','']
    rows=[]
    for l,z in product(LAWS,SCENARIOS[:2]):
        q=(l,z,'2','full')
        rows.append((LAW_NAMES[LAWS.index(l)],MASK_NAMES[SCENARIOS.index(z)],iv(avail[q+('legacy','held_a_loss')]),iv(avail[q+('a_support','held_a_loss')]),iv(avail[q+('root','held_a_loss')]),iv(avail[q+('bank','held_a_loss')])))
    lines+=table(('Law','B availability','Legacy A loss gain','A-support A loss gain','Root A loss gain','Bank A loss gain'),rows)
    lines+=['[Paired intervals](paired_intervals.csv) · [Seed class totals and denominators](seed_scores.csv) · [Original decisions](issued_schedules.npz) · [Per-seed changed-hour contributions](seed_decisions.csv) · [Sharp paired bounds](feedback_bounds.csv)']
    (OUT/'tables.md').write_text('\n'.join(lines)+'\n')
    (OUT/'primary_scores.json').write_text(json.dumps(primary,indent=2)+'\n')
    primary_seeds=[]
    for d,ref in product(('2','1'),('legacy','root','bank')):
        key=('subgroup','permanent',d,'full')
        first=scores[key+('a_support',)];second=scores[key+(ref,)]
        for x,y in zip(first,second,strict=True):
            assert x['seed']==y['seed'] and x['held_n']==y['held_n']
            rec=dict(seed=x['seed'],delay=d,reference=ref,held_n=x['held_n'],held_positive=x['held_positive'],held_negative=x['held_negative'])
            for name in ('held_a_loss','held_positive_loss','held_negative_loss','held_expected_a_loss'):
                aa,bb=float(x[name]),float(y[name])
                rec.update({name+'_a_support':aa,name+'_reference':bb,name+'_gain':bb-aa})
            rec['gain_per_held_reading']=rec['held_a_loss_gain']/int(x['held_n']);primary_seeds.append(rec)
    write(OUT/'primary_seeds.csv',primary_seeds)


if __name__=='__main__':main()
