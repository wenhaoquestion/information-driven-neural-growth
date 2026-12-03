"""Check every native score against R25 and compute the registered paired contrasts."""
import csv
import gzip
import math
from collections import defaultdict
from statistics import fmean,stdev
from release import HERE,OLD,doc,dump,sha

OUT=HERE/'results'
PRIMARY=('casewise','uniform')
SECONDARY=('common_subset','common_hour')
SEEDS=tuple(range(92500,92524))
METRICS=('a_loss','zero_loss','one_loss','expected_a_loss','expected_zero_loss','expected_one_loss','joint_loss','expected_joint_loss',
         'mean_loss','brier','expected_brier','mean_prediction','observed_rate','generating_rate','absolute_probability_error',
         'binned_absolute_error','true_binned_absolute_error')
KEY=('law','delay','seed','policy','frame','window')
NAMES={'bank':'Bare bank','domain_direct':'Fully served growth','uniform':'Uniform mixture','casewise':'Casewise cap','common_hour':'Common hourly',
       'common_subset':'Common subset','band':'Informed band','guarded':'Guarded tree','truth':'Generating law'}


def rows(p):
    with (gzip.open if p.suffix=='.gz' else open)(p,'rt',newline='') as f:
        yield from csv.DictReader(f)


def key(row):
    return tuple(row[n] for n in KEY)


def paired(vals):
    mu=fmean(vals);sd=stdev(vals);half=1.96*sd/math.sqrt(len(vals))
    return dict(n=len(vals),mean=mu,sd=sd,low=mu-half,high=mu+half,minimum=min(vals),maximum=max(vals),
                wins=sum(v>1e-8 for v in vals),ties=sum(abs(v)<=1e-8 for v in vals),losses=sum(v< -1e-8 for v in vals))


def main():
    records={key(r):r for r in rows(OUT/'seed_scores.csv.gz')}
    assert len(records)==96*22*3*6
    err=defaultdict(float);checked=0
    for native in rows(OLD/'results/seed_scores.csv'):
        now=records[key(native)];checked+=1
        assert int(now['n'])==int(native['n'])
        for col in METRICS:
            diff=abs(float(now[col])-float(native[col]))
            err[col]=max(err[col],diff)
            assert math.isclose(float(now[col]),float(native[col]),rel_tol=8e-13,abs_tol=1e-10),(key(native),col,diff)
    assert checked==96*18*3*6
    cfg=doc(OUT/'issuance.json');out={};seed_out=[]
    for cohort in cfg['cohort']:
        law,d=cohort['law'],cohort['delay']
        def rec(s,m,window='full'):
            return records[(law,str(d),str(s),m,'held',window)]
        out[f'{law}_d{d}']=res={}
        for label,(m,ref) in [('primary',PRIMARY),('secondary',SECONDARY)]:
            vals=defaultdict(list);total_n=0
            for seed in SEEDS:
                a,b=rec(seed,m),rec(seed,ref)
                n=int(a['n']);assert n==int(b['n']);total_n+=n
                differences={c:float(b[c])-float(a[c]) for c in METRICS[:8]}
                assert abs(differences['zero_loss']+differences['one_loss']-differences['a_loss'])<1e-9
                assert abs(differences['expected_zero_loss']+differences['expected_one_loss']-differences['expected_a_loss'])<1e-9
                for c,v in differences.items():vals[c].append(v)
                seed_out.append(dict(law=law,delay=d,comparison=label,policy=m,reference=ref,seed=seed,n=n,**differences))
            res[label]=dict(policy=m,reference=ref,held_targets=total_n,per_target=sum(vals['a_loss'])/total_n,
                            expected_per_target=sum(vals['expected_a_loss'])/total_n,**{c:paired(v) for c,v in vals.items()})
        res['arms']={}
        for arm in (*cfg['native'],*cfg['arms']):
            series=[rec(s,arm) for s in SEEDS];arm_data={}
            for col in ('a_loss','expected_a_loss','zero_loss','one_loss','joint_loss','expected_joint_loss','brier','expected_brier',
                        'binned_absolute_error','true_binned_absolute_error','prediction_sd'):
                arm_data[col]=fmean(float(r[col]) for r in series)
            for ref in ('bank','domain_direct','guarded','band'):
                arm_data[ref+'_minus_arm']=paired([float(rec(s,ref)['a_loss'])-float(r['a_loss']) for s,r in zip(SEEDS,series)])
            res['arms'][arm]=arm_data
        res['phases']={}
        for window in ('stable','early_changed','post_early','late','full','changed'):
            res['phases'][window]={label:paired([float(rec(s,ref,window)['a_loss'])-float(rec(s,m,window)['a_loss']) for s in SEEDS])
                                    for label,(m,ref) in [('primary',PRIMARY),('secondary',SECONDARY)]}
    dump(OUT/'primary.json',out)
    with (OUT/'primary_seeds.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(seed_out[0]));writer.writeheader();writer.writerows(seed_out)
    lines=['# Original held-out A comparisons','',
           'The first table uses all 24 paired seed totals per row. A positive difference favors the second policy in the stated comparison. The intervals use 1.96 paired standard errors.','',
           '| Stratum | Comparison | Measured nats/seed [95%] | Expected nats/seed [95%] | Measured nats/target | Won / tied / lost |',
           '|---|---|---:|---:|---:|---:|']
    for st,r in out.items():
        for l in ('primary','secondary'):
            k=r[l];a=k['a_loss'];e=k['expected_a_loss']
            lines.append(f"| {st} | {NAMES[k['reference']]} minus {NAMES[k['policy']]} | {a['mean']:.3f} [{a['low']:.3f}, {a['high']:.3f}] | {e['mean']:.3f} [{e['low']:.3f}, {e['high']:.3f}] | {k['per_target']:.5f} | {a['wins']} / {a['ties']} / {a['losses']} |")
    for st,r in out.items():
        lines+=['',f'## {st}','',
                'Absolute log losses and gains are means of seed totals on the full held window. Brier is the mean of seed-level per-target Brier scores. Bank minus arm and growth minus arm are positive when the named arm has lower loss.','',
                '| Arm | A loss | Expected A loss | Quiet / busy contributions | Bank minus arm [95%] | Growth minus arm | Brier |',
                '|---|---:|---:|---:|---:|---:|---:|']
        for arm,v in r['arms'].items():
            b=v['bank_minus_arm'];g=v['domain_direct_minus_arm']
            lines.append(f"| {NAMES.get(arm,arm)} | {v['a_loss']:.3f} | {v['expected_a_loss']:.3f} | {v['zero_loss']:.3f} / {v['one_loss']:.3f} | {b['mean']:.3f} [{b['low']:.3f}, {b['high']:.3f}] | {g['mean']:.3f} | {v['brier']:.5f} |")
        lines+=['','| Phase | Uniform minus casewise [95%] | Hourly minus subset [95%] |','|---|---:|---:|']
        for w,x in r['phases'].items():
            vals=' | '.join(f"{a['mean']:.3f} [{a['low']:.3f}, {a['high']:.3f}]" for a in x.values())
            lines.append(f'| {w} | {vals} |')
    (OUT/'tables.md').write_text('\n'.join(lines)+'\n')
    dump(OUT/'summary_verification.json',dict(status='PASS',controlled_sha256=sha(OUT/'controlled.json'),
        source_sha256=sha(OUT/'seed_scores.csv.gz'),native_source_sha256=sha(OLD/'results/seed_scores.csv'),native_rows=checked,
        native_metrics=list(METRICS),max_native_absolute_deviation=err,paired_full_seed_rows=len(seed_out),
        files={n:sha(OUT/n) for n in ('primary.json','primary_seeds.csv','tables.md')},code_sha256=sha(HERE/'summary.py')))


if __name__=='__main__':
    main()
