"""Summarize sealed labelwise exposures on held A hours. Does not fit or transform forecasts."""
import hashlib
import csv
import gzip
import json
import math
import zipfile
from pathlib import Path

import numpy as np

HERE=Path(__file__).resolve().parent
OUT=HERE/'results'
SOURCE=HERE.parents[1]/'round_25/prototype/results'
ARMS=('uniform','casewise','common_hour','common_subset')
DISPLAY=(*ARMS,'native_growth','neutral_bank')
COHORT=('band_d2','band_d1','threshold_d2','stationary_d2')
EPS=math.log1p(1/20)
TOL=2e-13
LO,HI=24,216


def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def authenticated():
    path=OUT/'issuance.json'
    m=json.loads(path.read_bytes())
    assert m['status']=='ISSUED' and tuple(m['arms'])==ARMS
    assert tuple(m['seeds'])==tuple(range(92500,92524)) and set(m['stems'])==set(COHORT)
    assert m['freeze_sha256']==sha(HERE/'freeze.json') and m['source_manifest_sha256']==sha(SOURCE/'controlled.json')
    for stem in COHORT:
        r=m['stems'][stem]
        assert sha(OUT/r['file'])==r['sha256'] and sha(SOURCE/(stem+'.npz'))==r['source_file_sha256']
    return m


def summary(stem, manifest, compare):
    meta=manifest['stems'][stem]
    sources=[]
    source=SOURCE/(stem+'.npz')
    native=manifest['native']
    with np.load(source) as originals, zipfile.ZipFile(source) as zipped:
        for seed in manifest['seeds']:
            # Only original mask and A target labels become visible after all four archives have been sealed.
            keep=originals[f'seed_{seed}_assessment_mask'][LO:HI].astype(bool)
            y=originals[f'seed_{seed}_labels'][LO:HI,:,0]
            assert y.shape==keep.shape==(192,64) and np.all((y==0)|(y==1))
            with zipped.open(f'seed_{seed}_a_probabilities.npy') as member:
                assert np.lib.format.read_magic(member)==(1,0)
                shape,fortran,dtype=np.lib.format.read_array_header_1_0(member)
                assert shape==(len(native),216,64) and not fortran
                unit=216*64*dtype.itemsize;offset=member.tell()
                member.seek(offset+native.index('domain_direct')*unit)
                g=np.frombuffer(member.read(unit),dtype).reshape(216,64)[LO:HI]
            q=originals[f'seed_{seed}_bank_a'][LO:HI]
            sources.append((keep,y,q,g))
    held=np.stack([r[0] for r in sources]);y=np.stack([r[1] for r in sources])
    q=np.stack([r[2] for r in sources]);g=np.stack([r[3] for r in sources])
    assert np.all((q>0)&(q<1)&(g>0)&(g<1))
    count=held.sum(-1); k=6
    with np.load(OUT/meta['file']) as original:
        def read(name):return original[name][:,:,LO:HI]
        eff=read('effective_weights')
        neg,pos=read('excess_zero'),read('excess_one')
        nchanged=read('changed_native')
        full,partial,none=(read('retained_'+kind) for kind in ('full','partial','none'))
        roots={key:read(key) for key in ('lower','upper','residual','binding')}
        issue_max,issue_top=read('max_cost'),read('top_k_cost')
        severity=read('max_severity')
        assert np.all(read('k')==k)
        assert np.all(nchanged+read('unchanged_native')==64)
    # Every known movement is witnessed by at least one positive retained fraction.
    # Exact archived issue census proves that the union has no invisible changed row.
    assert np.all(np.isfinite(eff)) and np.all((eff>=0)&(eff<=1))
    changed=q!=g
    assert np.array_equal(changed,np.any(eff>0,axis=1))
    assert np.array_equal(np.broadcast_to(changed.sum(-1)[:,None,:],nchanged.shape),nchanged)
    held_changed=held&changed
    md=((count>0)&(count<k))
    coverage=dict(issues=int(count.size),held=int(count.sum()),held_busy=int(y[held].sum()),held_quiet=int((1-y[held]).sum()),
                  k=k,size_histogram={str(i):int(np.count_nonzero(count==i)) for i in np.unique(count)},
                  zero=int(np.count_nonzero(count==0)),below_k_including_empty=int(np.count_nonzero(count<k)),
                  below_k_nonempty=int(md.sum()),at_k=int((count==k).sum()),above_k=int((count>k).sum()),
                  intended_hours=int(held.size),intended_native_move=int(changed.sum()),
                  held_native_move=int(held_changed.sum()),held_no_native_move=int((held&~changed).sum()),
                  no_native_move_issues=int((changed.sum(-1)==0).sum()))
    out={}; examples={}
    for i,mode in enumerate(DISPLAY):
        if mode in ARMS:
            w=eff[:,i]; c0,c1=neg[:,i],pos[:,i]
        elif mode=='native_growth':
            w=changed.astype(float)
            c0=np.log1p((g-q)/(1-g));c1=np.log1p((q-g)/g)
            assert np.all(np.isfinite(c0)&np.isfinite(c1))
        else:
            w=np.zeros_like(q);c0=c1=w
        worst=np.maximum(c0,c1)
        realized=np.where(y==0,c0,c1)
        ranked=np.sort(worst,axis=-1)[:,:,::-1]
        actual=(worst*held).sum(-1);paid=(realized*held).sum(-1)
        # The top-m set can include intended hours outside the actual held set.
        same_size=(ranked*(np.arange(64)<count[:,:,None])).sum(-1)
        if mode in ARMS:
            assert np.max(abs(ranked[:,:,0]-issue_max[:,i]))<2e-13
            assert np.max(abs(ranked[:,:,:k].sum(-1)-issue_top[:,i]))<1e-12
            assert np.max(issue_top[:,i]/k)<=EPS+TOL
        assert np.all(paid<=actual+1e-12) and np.all(actual<=same_size+1e-12)
        if mode not in ('common_subset','native_growth'):assert np.max(worst)<=EPS+TOL
        good=count>0
        stats={k:np.divide(a,count,out=np.full(count.shape,np.nan),where=good)
               for k,a in dict(realized=paid,held=actual,top_m=same_size).items()}
        exceed={}
        for name,arr in stats.items():
            over=arr>EPS+TOL
            if mode!='native_growth':assert not np.any(over&(count>=k))
            if mode not in ('native_growth','common_subset'):assert not np.any(over)
            exceed[name]=dict(material=int(over.sum()),above_by_roundoff_only=int(((arr>EPS)&~over).sum()))
        def witness(ii,jj):
            m=int(count[ii,jj])
            return dict(seed=int(manifest['seeds'][ii]),issue=int(LO+jj),m=m,k=k,held_busy=int(y[ii,jj][held[ii,jj]].sum()),
                        realized_nats=float(paid[ii,jj]),attainable_nats=float(actual[ii,jj]),any_m_attainable_nats=float(same_size[ii,jj]),
                        realized_mean=float(stats['realized'][ii,jj]) if m else None,
                        attainable_mean=float(stats['held'][ii,jj]) if m else None,
                        any_m_attainable_mean=float(stats['top_m'][ii,jj]) if m else None)
        def atmax(arr,mask):
            if not np.any(mask):return None
            where=np.unravel_index(np.argmax(np.where(mask,arr,-np.inf)),arr.shape)
            return witness(*where)
        largest={'realized_mean':atmax(stats['realized'],good),'attainable_mean':atmax(stats['held'],good),
                 'any_m_attainable_mean':atmax(stats['top_m'],good),'realized_sum':atmax(paid,good),
                 'attainable_sum':atmax(actual,good),'any_m_attainable_sum':atmax(same_size,good)}
        size_types={}
        for group,which in [('empty',count==0),('below_k_nonempty',md),('equal_k',count==k),('above_k',count>k)]:
            size_types[group]=dict(issues=int(which.sum()),held=int(count[which].sum()),
                                   realized_nats=float(paid[which].sum()),attainable_nats=float(actual[which].sum()),
                                   max_realized_mean=atmax(stats['realized'],which&good),
                                   max_attainable_mean=atmax(stats['held'],which&good),max_any_m_mean=atmax(stats['top_m'],which&good))
        total=float(count.sum())
        masks={'full':changed&(w==1),'partial':changed&(w>0)&(w<1),'none':changed&(w==0)}
        if mode in ARMS:
            for name,basis in [('full',full),('partial',partial),('none',none)]:
                assert np.array_equal(masks[name].sum(-1),basis[:,i])
        exposed=int(held_changed.sum())
        fractions={name:int((select&held).sum()) for name,select in masks.items()}
        assert sum(fractions.values())==exposed
        pred=dict(changed_native=exposed,unchanged_native=coverage['held_no_native_move'],eligible_fraction_of_held=exposed/total,
                  mean_absolute_retained_fraction_given_movement=float(abs(w[held_changed]).mean()) if exposed else None,
                  mean_absolute_retained_fraction_all_held=float(abs(w[held]).mean()),
                  movement_outcomes=fractions,share_of_native_movement={k:n/exposed if exposed else None for k,n in fractions.items()})
        root=None
        if mode.startswith('common'):
            lo,hi,r,bind=(roots[z][:,i] for z in ('lower','upper','residual','binding'))
            active=bind.astype(bool)
            assert np.all(hi[~active]==1.) and np.all(lo[~active]==1.)
            assert np.array_equal(np.nextafter(lo[active],1.),hi[active]) and np.all(r>=0)
            root=dict(binding_issues=int(active.sum()),fully_feasible_issues=int((~active).sum()),
                      max_binding_budget_slack_nats=float(np.max(r[active])) if active.any() else None,
                      max_binding_bracket_width=float(np.max((hi-lo)[active])) if active.any() else None,
                      max_binding_width_ulps=1 if active.any() else None,min_binding_weight=float(np.min(lo[active])) if active.any() else None,
                      max_full_endpoint_slack_nats=float(np.max(r[~active])) if (~active).any() else None)
        per_size={}
        for m in sorted(set([0,*map(int,np.unique(count))])):
            select=count==m
            per_size[str(m)]=dict(issues=int(select.sum()),realized_total=float(paid[select].sum()),
                attainable_total=float(actual[select].sum()),any_m_attainable_total=float(same_size[select].sum()),
                max_realized_mean=float(stats['realized'][select].max()) if m and select.any() else None,
                max_attainable_mean=float(stats['held'][select].max()) if m and select.any() else None,
                max_any_m_mean=float(stats['top_m'][select].max()) if m and select.any() else None)
        out[mode]=dict(held_witness_maxima=largest,by_exact_size=per_size,
                       max_intended_hour_worst=float(worst.max()),max_held_hour_worst=float(worst[held].max()),
                       max_observed_single_held_hour_excess=float(realized[held].max()),size_strata=size_types,mean_exceed_epsilon=exceed,
                       realized_held_total_nats=float(paid.sum()),attainable_held_total_nats=float(actual.sum()),
                       any_same_size_attainable_sum_nats=float(same_size.sum()),realized_per_held=float(paid.sum()/total),
                       attainable_per_held=float(actual.sum()/total),retention=pred,root=root,
                       maximum_raw_native_severity=float(severity[:,0].max()))
        compare[stem,mode]=(actual,paid,same_size,count)
        if mode=='common_subset':
            i0,j0,hour=np.unravel_index(np.argmax(np.where(held,worst,-np.inf)),held.shape)
            examples['individual_held_hour_in_larger_issue']=dict(seed=int(manifest['seeds'][i0]),issue=int(LO+j0),hour=int(hour),
                observed_a=int(y[i0,j0,hour]),bank_q=float(q[i0,j0,hour]),native_g=float(g[i0,j0,hour]),
                held_size=int(count[i0,j0]),excess_zero=float(c0[i0,j0,hour]),excess_one=float(c1[i0,j0,hour]),
                realized=float(realized[i0,j0,hour]),attainable=float(worst[i0,j0,hour]),whole_audit=witness(i0,j0))
            small=size_types['below_k_nonempty']['max_attainable_mean']
            examples['largest_actual_attainable_on_small_audit']=small
            examples['largest_attainable_alternative_small_set']=size_types['below_k_nonempty']['max_any_m_mean']
    return dict(held_coverage=coverage,arms=out,small_audit_examples=examples)


def fmt(x,places=6):
    return '—' if x is None else f'{x:.{places}f}'


def report(rows):
    lines=['# How much loss could the held sets incur?','',
           'Each row uses the original 192 scored issues for each of 24 seeds. Excess is protected forecast loss minus bank loss. The attainable excess on an actual held set assigns each held hour whichever binary label makes the protected forecast lose most against the bank. The any-m bound chooses the m most costly intended hours before assigning their worst labels. Empirical excess uses the observed labels on the actual held set. The first risk table reports maximum issue-level means in nats per held hour. The totals table also identifies individual-hour harm.','',
           '| Stratum | Held hours | Empty audits | 0 < m < 6 | m = 6 | m > 6 | Held hours with native correction |',
           '|---|---:|---:|---:|---:|---:|---:|']
    for stem,z in rows.items():
        c=z['held_coverage']
        lines.append(f"| {stem} | {c['held']:,} | {c['zero']:,} | {c['below_k_nonempty']:,} | {c['at_k']:,} | {c['above_k']:,} | {c['held_native_move']:,} |")
    lines+=['','## Empirical and attainable loss','',
            '| Stratum | Transform | Max empirical | Max actual-set attainable | Max any-m attainable | Rows above ε, empirical / actual attainable / any-m |',
            '|---|---|---:|---:|---:|---:|']
    for stem,z in rows.items():
        for m in DISPLAY:
            a=z['arms'][m];d=a['held_witness_maxima'];e=a['mean_exceed_epsilon']
            amax=lambda k:fmt(d[k][k]) if d[k] else '—'
            lines.append(f"| {stem} | {m} | {amax('realized_mean')} | {amax('attainable_mean')} | {amax('any_m_attainable_mean')} | "
                         + ' / '.join(str(e[n]['material']) for n in ('realized','held','top_m'))+' |')
    lines+=['','## Totals over the full scored window','',
            '| Stratum | Forecast | Empirical excess, nats | Attainable excess on held sets, nats | Empirical / attainable per held hour | Worst attainable individual held hour |',
            '|---|---|---:|---:|---:|---:|']
    for stem,z in rows.items():
        for mode in DISPLAY:
            a=z['arms'][mode]
            lines.append(f"| {stem} | {mode} | {a['realized_held_total_nats']:+,.2f} | {a['attainable_held_total_nats']:,.2f} | "
                         f"{a['realized_per_held']:+.6f} / {a['attainable_per_held']:.6f} | {a['max_held_hour_worst']:.6f} |")
    lines+=['',f'ε = log(1.05) = {EPS:.9f} nats per hour. Exceedance counts use a {TOL:g}-nat margin to distinguish binary64 reporting error. The JSON records positive differences within that margin separately. A zero-size audit has zero total and an undefined mean. Each maximum may come from a different issue.','',
            '## Exposure to native growth','',
            '| Stratum | Transform | Mean retained fraction on moved hours | Held full / partial / none among moved | Full / partial / none, % |',
            '|---|---|---:|---:|---:|']
    for stem,z in rows.items():
        for m in ARMS:
            r=z['arms'][m]['retention']
            nums=' / '.join(f"{r['movement_outcomes'][k]:,}" for k in ('full','partial','none'))
            rates=' / '.join(fmt(100*r['share_of_native_movement'][k],1) if r['changed_native'] else '—' for k in ('full','partial','none'))
            lines.append(f"| {stem} | {m} | {fmt(r['mean_absolute_retained_fraction_given_movement'])} | {nums} | {rates} |")
    lines+=['','The fraction is the absolute realized movement divided by the available native movement on the same hour. The movement mask compares the original q and g directly. It matches the union of positive realized fractions across the four arms and the archived native movement count on every original issue. Original no-movement hours are included in the coverage table’s denominator.','',
            '## Common-weight boundary','',
            '| Stratum | Common cap | Binding issues | Largest binding slack, nats | Largest bracket width | Width, ulps |',
            '|---|---|---:|---:|---:|---:|']
    for stem,z in rows.items():
        for m in ARMS[2:]:
            r=z['arms'][m]['root']
            vals=['—' if r[k] is None else f'{r[k]:.3g}' for k in ('max_binding_budget_slack_nats','max_binding_bracket_width','max_binding_width_ulps')]
            lines.append('| '+' | '.join([stem,m,f"{r['binding_issues']:,}",*vals])+' |')
    lines+=['','Slack is at the accepted mathematical weight. The next larger binary64 weight exceeds the registered cap at each binding root. The subset slack is total across K=6 intended hours. The emitted, signed per-label excesses drive every held-set calculation above.','',
            '## Small-set checks','']
    any_small=False
    for stem,z in rows.items():
        v=z['small_audit_examples']['largest_actual_attainable_on_small_audit']
        if v is not None:
            any_small=True
            lines.append(f"On {stem}, seed {v['seed']}, issue {v['issue']}, the audit held {v['m']} hours. The subset arm’s empirical mean excess was {v['realized_mean']:+.6f} nats, the attainable mean on those same hours was {v['attainable_mean']:.6f}, and the largest mean over any {v['m']} intended hours was {v['any_m_attainable_mean']:.6f}.")
            lines.append('')
    if not any_small:
        lines+=['Every nonempty observed audit had at least K hours.','']
    e=rows['band_d2']['small_audit_examples']['individual_held_hour_in_larger_issue']
    lines += [f"An actual individual hour illustrates the distinction. On delayed band seed {e['seed']}, issue {e['issue']}, "
              f"hour {e['hour']}, the subset arm’s attainable harm was {e['attainable']:.6f} nats and observed harm was {e['realized']:+.6f} "
              f"with A={e['observed_a']}. The full held audit contained {e['held_size']} hours; its attainable mean was "
              f"{e['whole_audit']['attainable_mean']:.6f} and its realized mean was {e['whole_audit']['realized_mean']:+.6f}.",'']
    if not any(z['arms']['common_subset']['mean_exceed_epsilon']['held']['material'] for z in rows.values()):
        lines+=['A separate constructed example shows possible small-set harm. Take 20 intended hours, K=2, bank probability ½ throughout and a candidate probability of 0.99 on one hour and ½ on the rest. At the ideal subset boundary the single exposed hour can incur 2ε = 0.097580 nats when its label is zero. The two-hour worst mean equals ε.','']
    lines+=['[Per-stratum counts, unrounded totals and witness issue IDs](results/risk_summary.json)']
    return '\n'.join(lines)+'\n'


def audit_detailed(compare,manifest):
    ledger=OUT/'issue_bounds.csv.gz'
    counts=0;max_error=0.
    seen=set()
    with gzip.open(ledger,'rt') as f:
        for row in csv.DictReader(f):
            stem=f"{row['law']}_d{row['delay']}"
            i=int(row['seed'])-manifest['seeds'][0];t=int(row['issue'])-LO
            arm=row['policy']; key=(stem,i,t,arm)
            assert key not in seen;seen.add(key)
            actual,measured,anym,count=compare[stem,arm]
            assert count[i,t]==int(row['held_n'])
            pairs=((actual[i,t],'held_bound'),(measured[i,t],'held_realized_excess'),
                   (anym[i,t],'held_any_m_bound'),(compare[stem,'native_growth'][1][i,t],'held_raw_excess'))
            for value,field in pairs:
                err=abs(float(row[field])-value);max_error=max(max_error,err)
                assert err<2e-12,(key,field,value,row[field])
            counts+=1
    assert counts==24*192*4*4
    return dict(rows=counts,fields_per_issue=5,max_abs_loss_error=max_error,source_sha256=sha(ledger))


def main():
    m=authenticated()
    collected={}
    rows={s:summary(s,m,collected) for s in COHORT}
    comparison=audit_detailed(collected,m)
    doc=dict(status='PASS',issuance_sha256=sha(OUT/'issuance.json'),source_sha256=sha(HERE/'risk_report.py'),
             strata=rows,epsilon=EPS,reported_excess_tolerance=TOL,independent_detailed_ledger_crosscheck=comparison,
             issued_stems_sha256={s:m['stems'][s]['sha256'] for s in COHORT},
             scope='Reads only sealed R26 signed costs, weights and issue scalar records, plus the original R25 intended audit mask, A target labels, and direct bank and growth forecasts for the uncapped and neutral comparisons. No transformed or underlying forecasts are recomputed. Actual membership and measured labels are consumed after global issuance authentication.')
    (OUT/'risk_summary.json').write_text(json.dumps(doc,indent=2,allow_nan=False)+'\n')
    (HERE/'risk.md').write_text(report(rows))
    print('PASS: original held membership, measured and labelwise attainable loss, original exposure and common brackets for four strata.')


if __name__=='__main__':main()
