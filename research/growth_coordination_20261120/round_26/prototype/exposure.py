"""Summarize realized service, retained corrections, and attainable issue loss envelopes."""
from collections import Counter,defaultdict
import csv
import gzip
import json
import math
from pathlib import Path

from study import ARMS,COHORT,HERE,ORIG,OUT,SEEDS,sha
from transform import EPSILON


def records(name):
    with gzip.open(OUT/(name+'.csv.gz'),'rt',newline='') as f:yield from csv.DictReader(f)


def ratio(a,b):
    return a/b if b else None


def dump(name,data):
    (OUT/name).write_text(json.dumps(data,indent=2,allow_nan=False)+'\n')


def main():
    report=json.loads((OUT/'controlled.json').read_text())
    for k in ('issue_bounds','seed_exposure','seed_native_service','seed_scores'):
        assert sha(OUT/(k+'.csv.gz'))==report['assessed_exports'][k+'.csv.gz']
    shapes=defaultdict(list)
    with (ORIG/'seed_resources.csv').open(newline='') as f:
        native={(r['law'],r['delay'],r['seed']):r for r in csv.DictReader(f) if r['policy']=='domain_direct'}
    for r in records('seed_native_service'):
        reference=native[r['law'],r['delay'],r['seed']]
        assert int(r['native_structural_installs'])==int(reference['structural_installs'])
        assert int(r['native_terminal_censored'])==int(reference['terminal_censored'])
        assert int(r['native_closed_reviews'])==int(reference['completed_reviews'])+int(reference['terminal_censored'])
        shapes[r['law'],int(r['delay'])].append(r)
    totals=defaultdict(Counter);seedex=defaultdict(Counter);extreme={}
    hist=defaultdict(Counter);budget=defaultdict(Counter);rows=0
    for r in records('issue_bounds'):
        k=r['law'],int(r['delay']),r['policy'];b=budget[k];seed=int(r['seed']);issue=int(r['issue'])
        nf=lambda c:float(r[c]);ni=lambda c:int(r[c])
        n=ni('held_n');v=nf('held_realized_excess');w=nf('held_bound');upper=nf('held_any_m_bound');lo=nf('held_min')
        zero=nf('held_zero_excess');one=nf('held_one_excess');top=nf('top_k_cost');size=ni('k')
        assert ni('held_zero_n')+ni('held_one_n')==n
        assert lo-2e-14<=v<=w+2e-14 and w<=upper+2e-14 and abs(v-zero-one)<2e-14
        assert top<=EPSILON*size+2e-14 and (n<size or upper<=n*EPSILON+2e-14)
        b.update(issues=1,held=n,zero=ni('held_zero_n'),one=ni('held_one_n'),below_k=int(n<size),empty=int(n==0),
                 positive_excess_issues=int(v>1e-12),negative_excess_issues=int(v< -1e-12),tie_excess_issues=int(abs(v)<=1e-12),
                 below_k_above_m_epsilon=int(n<size and w>n*EPSILON+2e-14),
                 positive_hours=ni('held_harmed_n'),negative_hours=ni('held_helped_n'),unchanged_hours=ni('held_unchanged_n'),
                 bound=w,realized=v,raw=nf('held_raw_excess'),expected=nf('held_expected_excess'),
                 zero_excess=zero,one_excess=one,held_above_point_budget_n=ni('held_above_point_budget_n'),
                 changed_at_bound=ni('held_changed_observed_at_bound_n'))
        seedex[(*k,seed)].update(realized=v,raw=nf('held_raw_excess'),bound=w)
        hist[k][n]+=1
        for metric,val in [('adverse',v),('largest_per_hour_price',nf('held_max_cost')),('sharp_set_bound',w),('any_set_minus_actual_set',upper-w)]:
            tag=(*k,metric)
            if tag not in extreme or val>extreme[tag][0]:
                extreme[tag]=(val,dict(seed=seed,issue=issue,held_n=n,zero=ni('held_zero_n'),one=ni('held_one_n'),
                                        measured_excess=v,expected_excess=nf('held_expected_excess'),raw_excess=nf('held_raw_excess'),
                                        sharp_bound=w,sharp_any_m=upper,best_possible=lo,held_changed_native=ni('held_changed_native'),
                                        held_full_n=ni('held_full_n'),held_partial_n=ni('held_partial_n'),max_case_price=nf('held_max_cost')))
        rows+=1
    assert rows==len(COHORT)*len(SEEDS)*len(ARMS)*192
    for r in records('seed_exposure'):
        k=r['law'],int(r['delay']),r['policy'],r['frame'],r['window'],r['category']
        for f in ('n','zero_n','one_n','structural_service_n','harmed_n','helped_n'):totals[k][f]+=int(r[f])
        for f in ('gain_vs_bank','raw_gain','gain_vs_grown','expected_gain','raw_expected_gain','expected_gain_vs_grown',
                  'zero_gain','one_gain','raw_zero_gain','raw_one_gain','raw_movement','issued_movement','effective_weight','max_harm'):
            totals[k][f]+=float(r[f])
    profiles={};lines=['# How much native growth was available and served?','',
        'Each row pools 24 original seeds over their 192 scored issues. The exposure table uses the original measured held hours. '
        'A changed hour has different bank and fully grown forecasts. Full or partial retention compares the printed forecast with those two original endpoints. '
        'Positive gain favors the served policy over its bank. The sharp sum is the greatest possible total excess loss over these same held hours, allowing either label independently.','',
        '| Stratum | Policy | Held hours | Native changed | Full / partial / none | Raw bank gain | Issued bank gain | Expected gain | Sharp harm sum | Observed harmed hours |',
        '|---|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    for l,d in COHORT:
        s=shapes[l,d];assert [int(v['seed']) for v in s]==list(SEEDS)
        scope=dict(structural_service_seeds=sum(int(v['structural_service_censored'])==0 for v in s),
            nonzero_growth_seeds=sum(int(v['nonzero_censored'])==0 for v in s),native_terminal_censored=sum(int(v['native_terminal_censored']) for v in s),
            first_nonzero_issue_by_seed=[None if not v['first_nonzero_issue'] else int(v['first_nonzero_issue']) for v in s],arms={})
        profiles[f'{l}_d{d}']=scope
        for a in ARMS:
            k=l,d,a;dat=budget[k];cs={c:totals[(*k,'held','full',c)] for c in ('all_native','changed_native','unchanged_native','retained_full','retained_partial','retained_none')}
            all0=cs['all_native'];mov=cs['changed_native']
            close=lambda x,y:math.isclose(x,y,rel_tol=1e-12,abs_tol=5e-9)
            assert all0['n']==dat['held']==cs['unchanged_native']['n']+mov['n']
            assert mov['n']==sum(cs[q]['n'] for q in ('retained_full','retained_partial','retained_none'))
            assert close(dat['realized'],-all0['gain_vs_bank']) and close(dat['expected'],-all0['expected_gain']) and close(dat['bound'],all0['max_harm'])
            harm=[seedex[(*k,seed)]['realized'] for seed in SEEDS]
            pos=sum(x>1e-8 for x in harm);neg=sum(x< -1e-8 for x in harm)
            phases={w:dict(totals[(*k,'held',w,'all_native')]) for w in ('stable','early_changed','post_early','late')}
            scope['arms'][a]=dict(cumulative=dict(dat),held_size_histogram=dict(sorted(hist[k].items())),retention=cs,phases=phases,
                 adverse_seeds=pos,beneficial_seeds=neg,tied_seeds=24-pos-neg,retained_movement_fraction=ratio(all0['issued_movement'],all0['raw_movement']),
                 held_gain_ratio=ratio(all0['gain_vs_bank'],all0['raw_gain']),
                 extrema={m:extreme[(*k,m)][1] for m in ('adverse','largest_per_hour_price','sharp_set_bound','any_set_minus_actual_set')})
            counts=' / '.join(str(cs[q]['n']) for q in ('retained_full','retained_partial','retained_none'))
            lines.append(f"| {l} / {d} | {a} | {all0['n']:,} | {mov['n']:,} | {counts} | {all0['raw_gain']:.2f} | {all0['gain_vs_bank']:.2f} | {all0['expected_gain']:.2f} | {dat['bound']:.2f} | {dat['positive_hours']:,} |")
    lines+=['','## Measured losses and the sharp issue bound','',
        'Adverse seeds have positive total excess greater than 1e-8 nats. Adverse issues have positive excess greater than 1e-12 nats. Each maximum below refers to one original measured held set; the sharp bound is for that issue and the exact same hours. A zero maximum means no observed held issue had positive excess.','',
        '| Stratum | Policy | Adverse / tied / beneficial seeds | Adverse issues / all | Largest observed excess | Sharp bound on that set | Seed / issue / held | Sets below K |',
        '|---|---|---:|---:|---:|---:|---|---:|']
    for l,d in COHORT:
        item=profiles[f'{l}_d{d}']
        for a,info in item['arms'].items():
            x=info['extrema']['adverse'];b=info['cumulative']
            lines.append(f"| {l} / {d} | {a} | {info['adverse_seeds']} / {info['tied_seeds']} / {info['beneficial_seeds']} | {b['positive_excess_issues']} / {b['issues']} | {x['measured_excess']:.4f} | {x['sharp_bound']:.4f} | {x['seed']} / {x['issue']} / {x['held_n']} | {b['below_k']} |")
    lines+=['','## Native opportunities','',
        '| Stratum | Seeds with native structural service / 24 | Seeds with changed probabilities / 24 | Native censored reviews |',
        '|---|---:|---:|---:|']
    for k,item in profiles.items():lines.append(f"| {k} | {item['structural_service_seeds']} | {item['nonzero_growth_seeds']} | {item['native_terminal_censored']} |")
    lines+=['','[Per-issue actual and worst-case loss](results/issue_bounds.csv.gz) · [Seed and phase exposure](results/seed_exposure.csv.gz) · [Native service and censoring](results/seed_native_service.csv.gz) · [Pooled exposure, adverse issues and phases](results/guarantee.json)']
    dump('guarantee.json',dict(issuance_sha256=report['issuance_sha256'],controlled_sha256=sha(OUT/'controlled.json'),cohort=profiles))
    (HERE/'exposure.md').write_text('\n'.join(lines)+'\n')
    dump('exposure_verification.json',dict(status='PASS',checked_issue_rows=rows,checked_exposure_rows=report['rows']['seed_exposure'],
        checked_native_paths=sum(map(len,shapes.values())),native_original_resource_sha256=sha(ORIG/'seed_resources.csv'),
        original_structural_installs_censored_and_closed_review_counts_equal=True,issue_class_partition=True,sharp_bounds_all_issues=True,
        retained_exposure_partition=True,independent_exposure_vs_per_issue_pooled_checks=['measured gain','expected gain','sharp worst-case harm','hours'],
        source=sha(Path(__file__)),results={'guarantee.json':sha(OUT/'guarantee.json'),'exposure.md':sha(HERE/'exposure.md')}))


if __name__=='__main__':main()
