"""Calculate registered seed totals and benchmark controls from the sealed score exports."""
import csv
import gzip
import math
from collections import defaultdict
from statistics import fmean,stdev
from release import HERE,R26,doc,dump,sha

OUT=HERE/'results'
STEMS=(('band','2'),('band','1'),('threshold','2'),('stationary','2'))
SEEDS=tuple(str(s) for s in range(92500,92524))
MEAS=('a_loss','expected_a_loss','zero_loss','one_loss','expected_zero_loss','expected_one_loss','joint_loss','expected_joint_loss')
CHECK=MEAS+('brier','expected_brier','mean_prediction','observed_rate','binned_absolute_error','true_binned_absolute_error','absolute_probability_error')
KEY=('law','delay','seed','policy','frame','window')
REFERENCES=('bank','menu','domain_direct','casewise','common_subset','guarded','band','domain_pair','oracle')
WINDOWS=('full','stable','changed','early_changed','post_early','late')


def read(path):
    with gzip.open(path,'rt',newline='') as f:yield from csv.DictReader(f)


def key(r):
    return tuple(r[k] for k in KEY)


def est(x):
    mean=fmean(x);sd=stdev(x);radius=1.96*sd/math.sqrt(len(x))
    return dict(mean=mean,sd=sd,low=mean-radius,high=mean+radius,minimum=min(x),maximum=max(x),
                wins=sum(y>1e-8 for y in x),ties=sum(abs(y)<=1e-8 for y in x),losses=sum(y< -1e-8 for y in x))


def interval(a):
    if all(a[k]==0 for k in ('mean','low','high')):
        return '0 [0, 0]'
    return f"{a['mean']:+.6g} [{a['low']:+.6g}, {a['high']:+.6g}]"


def ratio(x,y):
    return x/y if y!=0 else None


def main():
    score={key(r):r for r in read(OUT/'seed_scores.csv.gz')}
    assert len(score)==96*25*3*6
    mm=defaultdict(float);rows=0
    for old in read(R26/'results/seed_scores.csv.gz'):
        new=score[key(old)];rows+=1
        assert int(new['n'])==int(old['n'])
        for k in CHECK:
            a,b=float(new[k]),float(old[k]);mm[k]=max(mm[k],abs(a-b))
            assert math.isclose(a,b,rel_tol=2e-12,abs_tol=1e-10),(key(new),k,a,b)
    assert rows==96*22*3*6
    modes=list(dict.fromkeys(r['policy'] for r in score.values()))
    perm=['bank','domain_direct','casewise','common_subset','menu','allocator','oracle','guarded','band','domain_pair']
    allm=perm+[m for m in modes if m not in perm]
    pred=doc(OUT/'issuance.json')
    seeds=[];result={};primary_values={}
    for law,d in STEMS:
        nm=law+'_d'+d
        def get(s,m,win='full',frame='held'):
            return score[(law,d,s,m,frame,win)]
        result[nm]=rr={}
        nb=sum(int(get(s,'allocator')['n']) for s in SEEDS)
        rr['held']=nb
        pairs=[('menu','allocator'),('menu','oracle'),('allocator','oracle'),('bank','allocator'),('bank','domain_direct')]
        rr['phases']={}
        for win in WINDOWS:
            for frame in ('held','all'):
                ident=win+'_'+frame
                rr['phases'][ident]=by={}
                for ref,arm in pairs:
                    name=ref+'_minus_'+arm;by[name]={}
                    for metric in MEAS:
                        x=[float(get(s,ref,win,frame)[metric])-float(get(s,arm,win,frame)[metric]) for s in SEEDS]
                        by[name][metric]=est(x)
                        if win=='full' and frame=='held' and name=='menu_minus_allocator':
                            primary_values[nm,metric]=x
        rr['absolute']={}
        for m in allm:
            vals=[get(s,m) for s in SEEDS]
            a={k:fmean(float(v[k]) for v in vals) for k in CHECK}
            for ref in REFERENCES:
                a[ref+'_minus_arm']=est([float(get(s,ref)['a_loss'])-float(v['a_loss']) for s,v in zip(SEEDS,vals)])
            rr['absolute'][m]=a
        for ix,s in enumerate(SEEDS):
            menu=get(s,'menu');al=get(s,'allocator');q=get(s,'bank');g=get(s,'domain_direct');o=get(s,'oracle')
            raw=float(q['a_loss'])-float(g['a_loss'])
            raw_expected=float(q['expected_a_loss'])-float(g['expected_a_loss'])
            gain=float(q['a_loss'])-float(al['a_loss'])
            ag=float(menu['a_loss'])-float(al['a_loss'])
            eg=float(q['expected_a_loss'])-float(al['expected_a_loss'])
            seeds.append(dict(law=law,delay=d,seed=s,n=int(al['n']),measured_raw_gain=raw,expected_raw_gain=raw_expected,
                fraction_of_raw_gain=ratio(gain,raw),increment_fraction_of_raw_gain=ratio(ag,raw),
                expected_fraction_of_raw_gain=ratio(eg,raw_expected),menu_minus_allocator_rate=ag/int(al['n']),
                menu_loss=float(menu['a_loss']),allocator_loss=float(al['a_loss']),oracle_loss=float(o['a_loss']),
                **{m:primary_values[nm,m][ix] for m in MEAS}))
        a=rr['absolute'];diff=rr['phases']['full_held']['menu_minus_allocator']
        base=a['bank']['a_loss']-a['domain_direct']['a_loss']
        true_base=a['bank']['expected_a_loss']-a['domain_direct']['expected_a_loss']
        rr['summary']=dict(realized_per_held=diff['a_loss']['mean']*24/nb,expected_per_held=diff['expected_a_loss']['mean']*24/nb,
            raw_gain=base,raw_expected_gain=true_base,retained_fraction=ratio(a['bank']['a_loss']-a['allocator']['a_loss'],base),
            increment_fraction=ratio(diff['a_loss']['mean'],base),
            retained_expected_fraction=ratio(a['bank']['expected_a_loss']-a['allocator']['expected_a_loss'],true_base))
    dump(OUT/'primary.json',result)
    with (OUT/'primary_seeds.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(seeds[0]));writer.writeheader();writer.writerows(seeds)
    lines=['# Menu minus allocator on original held A','',
           'Differences use 24 paired seed totals in each stratum. A positive value favors the allocator. Interval endpoints use 1.96 paired standard errors. The final column counts wins, ties and losses with a 1e−8 nat threshold.','',
           '| Stratum | Held targets | Measured gain [95%] | Known-law gain [95%] | Measured gain / held target | W / T / L |',
           '|---|---:|---:|---:|---:|---:|']
    for st,r in result.items():
        a=r['phases']['full_held']['menu_minus_allocator'];m=a['a_loss']
        lines.append(f"| {st} | {r['held']:,} | {interval(m)} | {interval(a['expected_a_loss'])} | {r['summary']['realized_per_held']:.9g} | {m['wins']} / {m['ties']} / {m['losses']} |")
    for st,r in result.items():
        lines+=['',f'## {st}','',
                'The absolute A, class and joint scores are mean seed totals. The Brier score is the mean seed-level per-target score. The oracle optimizes known conditional rates across the whole intended issue within the same growth and risk limits. The truth row issues the generating probabilities directly.','',
                '| Arm | Absolute A | Expected A | Quiet loss | Busy loss | Joint loss | Brier | Bank minus arm [95%] |',
                '|---|---:|---:|---:|---:|---:|---:|---:|']
        for m,a in r['absolute'].items():
            lines.append(f"| {m} | {a['a_loss']:.6f} | {a['expected_a_loss']:.6f} | {a['zero_loss']:.4f} | {a['one_loss']:.4f} | {a['joint_loss']:.4f} | {a['brier']:.6f} | {interval(a['bank_minus_arm'])} |")
        lines+=['','| Held window | Menu minus allocator, measured | Menu minus allocator, expected | Allocator minus oracle, expected |',
                '|---|---:|---:|---:|']
        for w in WINDOWS:
            a=r['phases'][w+'_held']
            lines.append(f"| {w} | {interval(a['menu_minus_allocator']['a_loss'])} | {interval(a['menu_minus_allocator']['expected_a_loss'])} | {interval(a['allocator_minus_oracle']['expected_a_loss'])} |")
    lines+=['','[All unrounded summaries](primary.json) · [Every primary seed and fraction](primary_seeds.csv) · [Original absolute scores](seed_scores.csv.gz)']
    (OUT/'tables.md').write_text('\n'.join(lines)+'\n')
    dump(OUT/'summary_verification.json',dict(status='PASS',code_sha256=sha(HERE/'summary.py'),
        controlled_sha256=sha(OUT/'controlled.json'),source_sha256=sha(OUT/'seed_scores.csv.gz'),
        checked_historical_records=rows,historical_scores_sha256=sha(R26/'results/seed_scores.csv.gz'),
        largest_historical_differences=mm,published={n:sha(OUT/n) for n in ('primary.json','primary_seeds.csv','tables.md')}))


if __name__=='__main__':
    main()
