"""Compare self-valued objective, held performance and true-law headroom on original forecasts."""
import csv
import gzip
import io
import json
import math
from collections import Counter,defaultdict
from statistics import fmean
import numpy as np
from release import HERE,R25,doc,dump,sha

OUT=HERE/'results'
WARM=24


def numbers(v):
    x=np.asarray(v,float)
    return dict(n=int(x.size),mean=float(x.mean()),sd=float(x.std()),minimum=float(x.min()),maximum=float(x.max()))


def main():
    issue=doc(OUT/'issuance.json')
    assessed=doc(OUT/'assessment.json')
    assert assessed['issuance_sha256']==sha(OUT/'issuance.json')
    all_rows=[];summary={}
    for stem,im in issue['stems'].items():
        law,delay=im['law'],im['delay'];om=assessed['oracle'][stem]
        for r in (im,om):assert r['sha256']==sha(OUT/r['file'])
        with np.load(OUT/im['file']) as z,np.load(OUT/om['file']) as oz,np.load(R25/'results'/(stem+'.npz')) as src:
            c0=z['excess_zero'][:,:,WARM:];c1=z['excess_one'][:,:,WARM:];o0=oz['excess_zero'][:,0,WARM:];o1=oz['excess_one'][:,0,WARM:]
            paths=[z['path'][:,1,WARM:],oz['path'][:,0,WARM:]];choices=z['menu_choice'][:,0,WARM:]
            gaps=[z['gap_bound'][:,1,WARM:],oz['gap_bound'][:,0,WARM:]]
            certs=[z['certificate_json'][:,1,WARM:],oz['certificate_json'][:,0,WARM:]]
            moves=z['diff_menu_exact'][:,1,WARM:];large=z['diff_menu_1e12'][:,1,WARM:]
            agg=dict(nissues=int(moves.size),nrows=int(c0[:,0].size),exact_identical_issues=int((moves==0).sum()),
                     differing_rows=int(moves.sum()),differing_rows_gt_1e12=int(large.sum()),
                     changed_issues_above_1e12=int((large!=0).sum()),menu_choices=dict(Counter(choices.ravel().tolist())))
            for label,path,gs,cs in zip(('allocator','oracle'),paths,gaps,certs):
                fb=Counter();viol=steps=repaired=0;repair=0.;maxrepair=0.;work=0
                for text in cs.ravel():
                    c=json.loads(str(text));viol+=int(not c['tolerance_met'])
                    if c['fallback_reason']:fb[c['fallback_reason']]+=1
                    steps+=c['repair_steps'];repaired+=int(c['repair_steps']>0);work+=c['iterations']
                    repair+=c['repair_objective_cost'];maxrepair=max(maxrepair,c['repair_objective_cost'])
                agg[label]=dict(paths=dict(Counter(path.ravel().tolist())),max_gap=float(gs.max()),
                    mean_seed_sum_gap=float(gs.sum()/len(issue['seeds'])),above_tolerance=viol,fallback=dict(fb),
                    summed_repair_objective_upper=repair,maximum_repair_objective_upper=maxrepair,issues_repaired=repaired,repair_steps=steps,
                    solver_iterations=work)
            heldg=[];held_e=[];within=[];busy=[];quiet=[];targets=0;exact_held=0
            for si,s in enumerate(issue['seeds']):
                a=src[f'seed_{s}_a_probabilities']
                g=a[issue['native'].index('domain_direct'),WARM:];pr=src[f'seed_{s}_true_a'][WARM:]
                lab=src[f'seed_{s}_labels'][WARM:,:,0].astype(bool)
                held=src[f'seed_{s}_assessment_mask'][WARM:].astype(bool)
                z0=c0[si,0]-c0[si,1];z1=c1[si,0]-c1[si,1]
                # Menu and allocator are scored on the same targets. These are accurate signed differences even near ties.
                gv=(1-g)*z0+g*z1;actual=np.where(lab,z1,z0);ex=(1-pr)*z0+pr*z1
                oracle_delta=(1-pr)*(c0[si,0]-o0[si])+pr*(c1[si,0]-o1[si])
                bank_oracle=-((1-pr)*o0[si]+pr*o1[si])
                raw_oracle=oracle_delta.sum(axis=1);raw_self=gv.sum(axis=1)
                assert np.all(raw_oracle>=-gaps[1][si]-3e-12) and np.all(raw_self>=-gaps[0][si]-3e-12)
                heldg.append(actual[held]);held_e.append(ex[held]);within.append((pr*(1-pr)*(z1-z0)**2)[held])
                busy.append(actual[held&lab]);quiet.append(actual[held&~lab])
                exact_held+=np.count_nonzero(held&((z0!=0)|(z1!=0)));targets+=held.sum()
                all_rows.append(dict(stem=stem,seed=s,n=int(held.sum()),quiet_n=int((held&~lab).sum()),busy_n=int((held&lab).sum()),
                    menu_minus_allocator_all_g=math.fsum(gv.ravel()),menu_minus_allocator_all_g_upper=math.fsum(np.maximum(raw_self,0)+gaps[0][si]),
                    menu_minus_allocator_all_expected=math.fsum(ex.ravel()),menu_minus_allocator_held_actual=math.fsum(actual[held]),
                    menu_minus_allocator_held_expected=math.fsum(ex[held]),menu_minus_oracle_held_expected=math.fsum(oracle_delta[held]),
                    menu_minus_oracle_all_expected=math.fsum(oracle_delta.ravel()),bank_minus_oracle_all_expected=math.fsum(bank_oracle.ravel()),
                    bank_minus_oracle_held_expected=math.fsum(bank_oracle[held]),menu_minus_oracle_all_expected_upper=math.fsum(np.maximum(raw_oracle,0)+gaps[1][si]),
                    held_quiet_actual=math.fsum(actual[held&~lab]),held_busy_actual=math.fsum(actual[held&lab])))
            val=np.concatenate(heldg);expect=np.concatenate(held_e);conditional=np.concatenate(within)
            agg['held']=dict(n=int(targets),nonidentical_label_costs=int(exact_held),observed=numbers(val),
                    observed_quiet=numbers(np.concatenate(quiet)),observed_busy=numbers(np.concatenate(busy)),held_expected=numbers(expect),
                    known_law_per_hour_sd=math.sqrt(expect.var()+conditional.mean()),helped=int((val>0).sum()),harmed=int((val<0).sum()),tied=int((val==0).sum()))
            agg['means']={key:fmean(r[key] for r in all_rows if r['stem']==stem) for key in list(all_rows[0])[5:]}
            summary[stem]=agg
    with (OUT/'valuation_seeds.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(all_rows[0]));writer.writeheader();writer.writerows(all_rows)
    dump(OUT/'valuation.json',dict(status='PASS',sha256=sha(OUT/'controlled.json'),stems=summary,code=sha(HERE/'objectives.py')))
    lines=['# Valuation, forecast identity and oracle headroom','',
        'Each stratum contains 24 seeds and 4,608 scored issues. Self and true objectives sum over all 64 intended targets. The measured primary and held expectations use the original audit membership. The oracle chooses movements from the same q-to-g segments as the allocator. Its upper bound on the best possible improvement adds its certified gap on every intended issue. Its held performance is an evaluation on a subset of that optimization domain.','',
        '| Stratum | Exact identical issues | Differing targets / above 1e−12 | Differing held label prices | Menu minus allocator, self | Menu minus allocator, all true | Menu minus allocator, held measured | Menu minus oracle, all true |',
        '|---|---:|---:|---:|---:|---:|---:|---:|']
    for st,r in summary.items():
        v=r['means'];h=r['held']
        lines.append(f"| {st} | {r['exact_identical_issues']:,} | {r['differing_rows']:,} / {r['differing_rows_gt_1e12']:,} | {h['nonidentical_label_costs']:,} | {v['menu_minus_allocator_all_g']:.9g} | {v['menu_minus_allocator_all_expected']:.9g} | {v['menu_minus_allocator_held_actual']:.9g} | {v['menu_minus_oracle_all_expected']:.9g} |")
    lines+=['','The following counts refer to scored issues. Gaps and repair costs are upper bounds in nats. The accrued gap sums each issue certificate and divides by 24. The issue-level error bound applies to the valuation used for that optimization.','',
            '| Stratum | Solver | Neutral / unconstrained / equal cap / general | Fallbacks | Above target | Largest gap | Accrued gap / seed | Repaired issues | Largest repair cost |',
            '|---|---|---:|---:|---:|---:|---:|---:|---:|']
    for st,s in summary.items():
        for arm in ('allocator','oracle'):
            r=s[arm];counts=' / '.join(str(r['paths'].get(n,0)) for n in ('neutral','unconstrained','equal_cap','general'))
            lines.append(f"| {st} | {arm} | {counts} | {sum(r['fallback'].values())} | {r['above_tolerance']} | {r['max_gap']:.3g} | {r['mean_seed_sum_gap']:.3g} | {r['issues_repaired']} | {r['maximum_repair_objective_upper']:.3g} |")
    lines+=['','[Oracle and valuation details by seed](results/valuation_seeds.csv) · [Held dispersion, signed costs, full branch and fallback counts](results/valuation.json)']
    (HERE/'valuation.md').write_text('\n'.join(lines)+'\n')


if __name__=='__main__':
    main()
