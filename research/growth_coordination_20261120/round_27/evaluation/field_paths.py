"""Join previously issued forecast paths to the immutable audit, without model or oracle calls."""
import csv
from collections import Counter
from contextlib import ExitStack
import gzip
from itertools import groupby
import json
import math
from pathlib import Path
import numpy as np
from cohorts import HERE,ROUND26,SITES,paths

CLOCKS=('delayed','prompt')


def rows(file):
    for (c,t),group in groupby(csv.DictReader(file),lambda z:(z['clock'],int(z['block']))):
        yield (c,t),list(group)


def log_ratio(p,q):
    """Compute log(p/q) directly with a cancellation-safe near-equality branch."""
    p,q=np.asarray(p),np.asarray(q)
    v=p-q
    out=np.empty_like(p)
    near=np.abs(v)<=.5*q
    out[near]=np.log1p(v[near]/q[near])
    out[~near]=np.log(p[~near])-np.log(q[~near])
    return out


def binary_gains(p,q):
    # log((1-p)/(1-q)) near one can lose p differences if we first form both complements.
    delta=q-p
    base=1-q
    zero=np.empty_like(p)
    near=abs(delta)<=.5*base
    zero[near]=np.log1p(delta[near]/base[near])
    zero[~near]=np.log1p(-p[~near])-np.log1p(-q[~near])
    return zero,log_ratio(p,q)


def total(values):
    return math.fsum(map(float,values))


def compatible(gains,y,mask):
    z,o=gains
    known=mask & (y>=0);missing=mask & (y<0)
    observed=total(z[known & (y==0)])+total(o[known & (y==1)])
    return observed,observed+total(np.minimum(z[missing],o[missing])),observed+total(np.maximum(z[missing],o[missing]))


def valued(pair,g):
    z,o=pair
    return total((1-g)*z)+total(g*o)


def compact_missing_stamps(stamps,mask,missing_hash):
    for stamp,selected in zip(stamps,mask,strict=True):
        if selected:missing_hash.update((stamp+'\n').encode())


def analyze(site):
    import hashlib
    loc=paths(site);d=loc['directory'];src=loc['source']
    assert (d/'allocation_receipt.json').is_file()
    with gzip.open(src/'assessment.csv.gz','rt') as f:
        label={r['timestamp']:int(r[loc['a']]) if r[loc['a']] else -1 for r in csv.DictReader(f)}
    with (src/'day_mask.csv').open() as f:
        held={r['date'] for r in csv.DictReader(f) if int(r['A_held_out'])}
    with (ROUND26/'field_paths.csv').open() as f:
        prior={(r['clock'],int(r['block'])):r for r in csv.DictReader(f) if r['site']==site}
    with gzip.open(d/'allocation_issues.jsonl.gz','rt') as f:
        issues={(r['clock'],r['block'],r['arm']):r for r in map(json.loads,f)}
    mis={c:hashlib.sha256() for c in CLOCKS};out=[]
    with ExitStack() as ctx:
        streams=[rows(ctx.enter_context(gzip.open(file,'rt'))) for file in (loc['native']/'panels.csv.gz',loc['prior']/'transformed.csv.gz',d/'allocated.csv.gz')]
        for group in zip(*streams,strict=True):
            (ix,native),(jx,protected),(kx,allocated)=group
            assert ix==jx==kx
            clock,t=ix
            if t<24:continue
            keys=[r['timestamp'] for r in native];month=keys[0][:7]
            assert [r['timestamp'] for r in protected]==keys==[r['timestamp'] for r in allocated]
            def vector(dataset,k):return np.array([float(r['m_'+k]) for r in dataset])
            q,g=[vector(native,k) for k in ('bank','domain_direct')]
            case,subset=[vector(protected,k) for k in ('casewise','subset_common')]
            p,m=[vector(allocated,k) for k in ('allocator','menu')]
            ar,mr=[issues[clock,t,k] for k in ('allocator','menu')]
            cert=ar['certificate'];menu_cert=mr['certificate']
            y=np.array([label[k] for k in keys]);audit=np.array([k[:10] in held for k in keys])
            raw=g!=q;diff=p!=m;missing=audit & (y<0);known=audit & (y>=0)
            p_m=binary_gains(p,m);p_g=binary_gains(p,g);m_g=binary_gains(m,g)
            assert np.all(~diff|raw)
            es={id:binary_gains(v,q) for id,v in (('raw',g),('menu',m),('allocator',p))}
            cs_val=valued(binary_gains(case,subset),g)
            assert np.array_equal(m,case if mr['menu_choice']=='casewise' else subset)
            assert np.array_equal(p,m)==ar['menu_and_allocator_identical']
            prior_row=prior[ix]
            assert (int(raw.sum()),int((missing&raw).sum()),int((known&raw).sum()))==tuple(int(prior_row[k]) for k in ('all_changed','changed_missing','changed_known'))
            compact_missing_stamps(keys,missing&raw,mis[clock])
            point,low,high=compatible(p_m,y,audit)
            row=dict(site=site,clock=clock,issue=t,month=month,served_state=prior_row['served'],features=prior_row['features'],
                 coefficients=prior_row['offsets'],native_installed_role=prior_row['installed_role'],intended=len(keys),risk_K=ar['K'],
                 route=ar['path'],menu_choice=mr['menu_choice'],menu_candidates_identical=bool(np.array_equal(case,subset)),
                 allocator_equals_menu=bool(np.array_equal(p,m)),allocator_equals_growth=bool(np.array_equal(p,g)),
                 nominal_menu_gain_case_vs_subset=cs_val,raw_disagrees=int(raw.sum()),allocator_menu_different=int(diff.sum()),
                 probs_differ_over_2e_12=int((abs(p-m)>2e-12).sum()),max_abs_difference=float(np.max(abs(p-m),initial=0)),
                 audit_intended=int(audit.sum()),audit_known=int(known.sum()),audit_missing=int(missing.sum()),
                 raw_changed_audit_known=int((known&raw).sum()),raw_changed_audit_missing=int((missing&raw).sum()),
                 relative_changed_audit_quiet=int((audit&diff&(y==0)).sum()),relative_changed_audit_busy=int((audit&diff&(y==1)).sum()),
                 relative_changed_audit_missing=int((missing&diff).sum()),raw_changed_dropped_relative_audit_missing=int((missing&raw&~diff).sum()),
                 relative_changed_non_audit_known=int((~audit&diff&(y>=0)).sum()),absolute_menu_objective=mr['objective'],absolute_allocator_objective=ar['objective'],
                 issued_ledger_menu_minus_allocator_objective=ar['menu_minus_allocator_objective_nats'],
                 valued_allocator_vs_menu=valued(p_m,g),valued_raw_vs_allocator=-valued(p_g,g),valued_raw_vs_menu=-valued(m_g,g),
                 observed_allocator_vs_menu=point if known.any() else None,observed_additive_allocator_vs_menu=point,
                 observed_gain_quiet=total(p_m[0][audit&(y==0)]),observed_gain_busy=total(p_m[1][audit&(y==1)]),
                 audit_lower_gain=low,audit_upper_gain=high,gap_bound=ar['gap_bound'],roundoff_allowance=cert.get('roundoff_allowance'),
                 repair_objective_cost=cert.get('repair_objective_cost'),repair_steps=cert.get('repair_steps'),iterations=cert.get('iterations'),
                 dual_price=cert.get('dual_lambda'),menu_objective_tie=(menu_cert['casewise_minus_subset_lower']==0==menu_cert['casewise_minus_subset_upper']),
                 menu_case_minus_subset_lower=menu_cert['casewise_minus_subset_lower'],menu_case_minus_subset_upper=menu_cert['casewise_minus_subset_upper'],
                 fallback_reason=cert.get('fallback_reason'),equal_cap_real_optimum=cert.get('equal_cap_kkt'),tolerance_met=cert['tolerance_met'],gap_target=cert['gap_target'],budget_slack=ar['K']*ar['allowance']-ar['top_k_sum_c'])
            if row['menu_objective_tie']:
                assert mr['menu_choice']=='casewise'
            if row['menu_candidates_identical']:
                assert row['menu_objective_tie']
            assert row['menu_case_minus_subset_lower']-1e-9<=-cs_val<=row['menu_case_minus_subset_upper']+1e-9
            for k,v in es.items():
                row['valued_'+k+'_vs_bank']=valued(v,g)
                obs,_,_=compatible(v,y,audit);row['observed_'+k+'_vs_bank']=obs if known.any() else None
                row[k+'_audit_quiet_gain_vs_bank']=total(v[0][audit&(y==0)])
                row[k+'_audit_busy_gain_vs_bank']=total(v[1][audit&(y==1)])
            assert abs(row['valued_allocator_vs_menu']-ar['menu_minus_allocator_objective_nats'])<=1e-9
            out.append(row)
    src_check=json.loads((HERE/'source/verification.json').read_bytes())['cohorts'][site]
    assert {c:h.hexdigest() for c,h in mis.items()}==src_check['missing_reached_stamps_sha256']
    if (d/'results.json').exists():
        results=json.loads((d/'results.json').read_bytes())
        with gzip.open(d/'score_groups.json.gz','rt') as f:
            scored=json.load(f)['scenarios']['permanent']['clocks']
        for c in CLOCKS:
            group=[r for r in out if r['clock']==c]
            target=results['clocks'][c]['primary']['a']['withheld']
            for field,key in [('observed_additive_allocator_vs_menu','additive_nats'),('audit_lower_gain','lower_nats'),('audit_upper_gain','upper_nats')]:
                assert abs(math.fsum(r[field] for r in group)-target[key]) <= 1.e-9,(site,c,field)
            for r in group:
                pairs=scored[c]['months'][r['month']]['comparisons']
                for key,arm in [('raw','domain_direct'),('menu','menu'),('allocator','allocator')]:
                    pair=pairs[arm+'_vs_bank']['a']['withheld']
                    assert abs((r['observed_'+key+'_vs_bank'] or 0)-pair['additive_nats'])<=1e-9
                    for cl in ('quiet','busy'):
                        assert abs(r[key+'_audit_'+cl+'_gain_vs_bank']-pair['by_class'][cl]['additive_nats'])<=1e-9
                primary=pairs['allocator_vs_menu']['a']['withheld']
                for rawkey,official in [('observed_additive_allocator_vs_menu','additive_nats'),('audit_lower_gain','lower_nats'),('audit_upper_gain','upper_nats')]:
                    assert abs(r[rawkey]-primary[official])<=1e-9
    return out


def pub(rows):
    path=HERE/'field_paths.csv'
    with path.open('w',newline='') as f:
        out=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        out.writeheader();out.writerows(rows)


def table(columns,rows):
    def line(values):
        return '| '+' | '.join(map(str,values))+' |'
    return '\n'.join([line(columns),line(['---']*len(columns)),*map(line,rows)])


def fmt(x):
    if x==0:return '0'
    return f"{x:+.5f}" if abs(x)>=1e-4 else f"{x:+.3g}"


def render(rows):
    names={'broadway_2019':'Broadway 2019–20','broadway_2017':'Broadway 2017–18','fremont_2015':'Fremont 2015–16'}
    routes=[];values=[];act=[];tech=[]
    independent=json.loads((HERE.parent/"checks/tangent_bound.json").read_bytes())["field"]
    for (site,clock),issue_rows in groupby(rows,lambda r:(r['site'],r['clock'])):
        z=list(issue_rows)
        def summed(k):return math.fsum(r[k] or 0 for r in z)
        def num(k):return int(summed(k))
        count=Counter(r['route'] for r in z)
        proof=independent[f'{site}/{clock}']
        assert proof['case_optimal']==sum(r['route']=='neutral' or r['equal_cap_real_optimum'] is True for r in z)
        assert proof['issues']==len(z) and proof['zero_motion']==count['neutral']
        routes.append([names[site],clock,' / '.join(str(count[k]) for k in ('neutral','unconstrained','equal_cap','general')),
               sum(r['menu_choice']=='casewise' for r in z),num('menu_objective_tie'),num('allocator_equals_menu'),sum(r['allocator_menu_different']>0 for r in z),
               num('raw_disagrees'),num('allocator_menu_different')])
        values.append([names[site],clock,*[fmt(summed(k)) for k in ('valued_raw_vs_bank','valued_menu_vs_bank','valued_allocator_vs_bank',
                       'valued_allocator_vs_menu','valued_raw_vs_allocator','observed_raw_vs_bank','observed_menu_vs_bank','observed_allocator_vs_bank','observed_additive_allocator_vs_menu')]])
        act.append([names[site],clock,num('raw_changed_audit_known'),num('raw_changed_audit_missing'),num('relative_changed_audit_quiet'),
                    num('relative_changed_audit_busy'),num('relative_changed_audit_missing'),num('raw_changed_dropped_relative_audit_missing'),
                    fmt(summed('observed_gain_quiet')),fmt(summed('observed_gain_busy')),
                    f"[{fmt(summed('audit_lower_gain'))}, {fmt(summed('audit_upper_gain'))}]"])
        tech.append([names[site],clock,f"{max(r['gap_bound'] for r in z):.3g}",sum(not r['tolerance_met'] for r in z),
                     sum(bool(r['fallback_reason']) for r in z),sum(r['repair_steps']>0 for r in z),int(summed('repair_steps')),
                     fmt(summed('repair_objective_cost')),f"{min(r['budget_slack'] for r in z):.3g}"])
    body=['# Which original growth paths changed the allocation?',
          'Each row describes 24 previously studied monthly issues. The menu chooses between the frozen casewise and subset-common forecasts using the growth model’s own probabilities on every intended hour. The allocator may move further along that same bank-to-growth segment subject to the same top-K loss limit. A neutral underlying forecast leaves both issuers at the bank. No field generating rates are known. [Study design](PROTOCOL.md) · [Six frozen source and forecast paths](source/CUSTODY.md)',
          '## Menu decisions and allocator routes',
          'Routes list neutral input, feasible raw growth, the certified equal-cap branch and the general solver. Menu value ties and equality of the two issued policies are counted separately. Every exact menu value tie selects casewise. The KKT test establishes optimality of the real-valued equal-cap solution. On that branch the allocator serves the original R26 casewise binary64 vector, including its inward rounding. The separate equality counts below compare the emitted vectors bit for bit, before labels are joined. [Independent tangent calculation](../checks/tangent_bound.md)',
          table(['Cohort','Clock','Route counts, neutral / feasible / equal cap / general','Casewise selections','Menu value ties','Identical issues','Changed months','Raw g≠q hours','Allocator≠menu hours'],routes),
          '## Value under the grower and gain on observed outcomes',
          'The first five gain columns use the raw grower as the probability law on **all intended hours**. Raw relative to allocator measures the valuation cost of protection. The last four columns use known audit readings. All gains are in nats, positive for lower log loss. The full-issue valuation and audit gains have different denominators.',
          table(['Cohort','Clock','Valued raw vs bank','Valued menu vs bank','Valued allocator vs bank','Valued allocator vs menu','Valued raw vs allocator','Observed raw vs bank','Observed menu vs bank','Observed allocator vs bank','Observed allocator vs menu'],values),
          '## Where a missing label can affect this comparison',
          'The first two counts are the previously identified audit hours where raw growth differs from the bank. The next three count the audit hours where the newly issued allocator differs from its menu. Raw-change missing hours that become identical contribute exactly zero to the paired bound for either label. Sharp intervals use every intended audit hour and permit the feasible outcomes on each missing reading.',
          table(['Cohort','Clock','Raw changed, known','Raw changed, missing','Relative changed, quiet','Relative changed, busy','Relative changed, missing','Raw changed missing, now tied','Observed quiet gain','Observed busy gain','Full audit gain interval'],act),
          '## Numerical certificates',
          'The gap bounds the excess grower-valued loss of an emitted monthly forecast over the constrained optimum. The repair cost is the summed native upper bound on the objective cost of an inward numerical repair. Budget slack is K log(1.05) minus summed adverse cost over the K worst issued hours. The displayed signed binary64 subtraction can have roundoff. The shared solver checks exact product feasibility separately.',
          table(['Cohort','Clock','Largest issue gap, nats','Tolerance misses','Fallback flags','Repaired issues','Inward steps','Repair cost bound, nats','Smallest printed slack, nats'],tech),
          'Every monthly state, relative exposure and comparator valuation is available in the [issued-path ledger](field_paths.csv). Underlying growth was neutral throughout Broadway 2017–18. Newer Broadway and prompt Fremont issued global refits. Delayed Fremont served an hour-by-weekday pair and then refit its coefficients. The 455 newer Broadway missing cases come from September through November 2020. The only 96 known raw-growth disagreements there were quiet readings from December. The older missing-label witness applied to a distinct pair of forecasts. [Original structural service](../../round_26/evaluation/FIELD_PATHS.md) · [Pre-study raw support](source/verification.json)']
    return '\n\n'.join(body)+'\n'


if __name__=='__main__':
    data=[r for s in SITES for r in analyze(s)]
    pub(data)
    (HERE/'FIELD_PATHS.md').write_text(render(data))
