"""Reconcile original top-K selections, bounded losses and partial label coverage without model calls."""
from collections import Counter,defaultdict
import csv
import gzip
import itertools
import json
import math
from pathlib import Path

import numpy as np

from study import ALL,BOUNDED,COHORT,EPSILON,HERE,ISSUED,N,OUT,R25,R26,SEEDS,STOP,WARM,WINDOWS,sha

K=N//10
PICKS=('menu','allocator','oracle')
KEYS=('law','delay','seed','policy','issue','schedule_mask')


def records(name):
    with gzip.open(OUT/(name+'.csv.gz'),'rt',newline='') as f:yield from csv.DictReader(f)


def json_doc(path):return json.loads(path.read_text())


def write(name,obj): (OUT/name).write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n')


def packed(mask):
    return np.packbits(mask,axis=-1,bitorder='little').copy().view('<u8')[...,0]


def unpack(arr):
    return np.unpackbits(np.ascontiguousarray(arr,dtype='<u8').view('u1').reshape(*arr.shape,8),axis=-1,bitorder='little').astype(bool)


def isclose(a,b,meta):
    if not math.isclose(a,b,rel_tol=5e-12,abs_tol=5e-12):raise ArithmeticError((meta,a,b))


def distribution(vals):
    x=np.asarray(vals,float)
    return dict(n=int(x.size),mean=float(x.mean()),minimum=float(x.min()),q05=float(np.quantile(x,.05)),median=float(np.median(x)),
                q95=float(np.quantile(x,.95)),maximum=float(x.max()))


def case_arrays(src,s):
    def read(k):return src[f'seed_{s}_{k}'][WARM:]
    y=read('labels')[...,0].astype(bool);t=read('true_a');hx=read('assessment_mask')
    native=src[f'seed_{s}_a_probabilities'][:,WARM:]
    idx=np.argsort(-native,axis=-1,kind='stable')[...,:K]
    sel=np.zeros_like(native,dtype=bool);np.put_along_axis(sel,idx,True,axis=-1)
    return y,t,hx,packed(sel)


def schedule_expectation(masks,y,t,h,c0,c1):
    take=unpack(masks);menu=take[ALL.index('menu')];alloc=take[ALL.index('allocator')]
    added=take&~menu;removed=~take&menu
    count=lambda rows:rows.sum(axis=-1)
    yn=take&y;hz=take&h;unknown=take&~h
    known=count(added&h&y)-count(removed&h&y);dfull=count(added&y)-count(removed&y)
    max_menu=np.maximum(c0[0],c1[0]);max_alloc=np.maximum(c0[1],c1[1])
    signed0=c0[0]-c0[1];signed1=c1[0]-c1[1];delta=np.where(y,signed1,signed0)
    dknown=count(hz*delta);m=count(unknown)
    return dict(k=count(take),overlap_menu_n=count(take&menu),different_from_menu=np.any(take!=menu,axis=-1),
        different_from_allocator=np.any(take!=alloc,axis=-1),full_hits=count(yn),expected_hits=count(take*t),held_n=count(hz),
        held_hits=count(yn&h),held_expected_hits=count(hz*t),unmeasured_n=m,hits_low=count(yn&h),hits_high=count(yn&h)+m,
        alone_added_n=count(added),alone_removed_n=count(removed),added_unknown_n=count(added&~h),removed_unknown_n=count(removed&~h),
        held_hit_diff_vs_menu=known,full_hit_diff_vs_menu=dfull,hit_diff_low=known-count(removed&~h),hit_diff_high=known+count(added&~h),
        expected_hit_diff_vs_menu=count(added*t)-count(removed*t),menu_set_bound=count(take*max_menu),allocator_set_bound=count(take*max_alloc),
        menu_held_bound=count(hz*max_menu),allocator_held_bound=count(hz*max_alloc),menu_minus_allocator_full=count(take*delta),
        menu_minus_allocator_held=dknown,menu_minus_allocator_completion_low=dknown+count(unknown*np.minimum(signed0,signed1)),
        menu_minus_allocator_completion_high=dknown+count(unknown*np.maximum(signed0,signed1)))


def bound_expectation(z,o,y,t,h):
    high=np.maximum(z,o);low=np.minimum(z,o);desc=np.sort(high,axis=-1)[...,::-1];carry=desc.cumsum(axis=-1)
    n=h.sum(-1);zmask=h&~y;omask=h&y;act=np.where(y,o,z);expected=(1-t)*z+t*o
    count=lambda x:x.sum(-1)
    fixed=count(h*high);take_any=np.take_along_axis(carry,np.broadcast_to(np.maximum(n-1,0)[None,:,None],(*carry.shape[:2],1)),axis=-1)[...,0]
    return dict(held_n=n,held_zero_n=count(zmask),held_one_n=count(omask),held_bound=fixed,held_any_m_bound=np.where(n,take_any,0),
      held_min=count(h*low),held_realized_excess=count(h*act),held_expected_excess=count(h*expected),held_zero_excess=count(zmask*z),
      held_one_excess=count(omask*o),held_zero_bound=count(zmask*high),held_one_bound=count(omask*high),held_true_zero_excess=count(h*(1-t)*z),
      held_true_one_excess=count(h*t*o),held_harmed_n=count(h&(act>0)),held_helped_n=count(h&(act<0)),full_bound=count(high),full_min=count(low),
      full_realized_excess=count(act),full_expected_excess=count(expected),top_k_cost=carry[...,K-1],max_cost=desc[...,0],
      held_max_cost=np.where(h,high,0.).max(-1),**{f'any_{m}_bound':(carry[...,m-1] if m else np.zeros_like(fixed)) for m in range(K)})


def analyze():
    manifest=json_doc(OUT/'issuance.json');control=json_doc(OUT/'controlled.json')
    assert control['issuance_sha256']==sha(OUT/'issuance.json')
    for n,v in control['assessed_exports'].items():assert sha(OUT/n)==v
    schedule=iter(records('schedules'));bounds=iter(records('issue_bounds'));seed_sc=iter(records('seed_schedules'))
    nsc=nb=ns=0;summary={};worst_delta=0.
    for law,d in COHORT:
        stem=f'{law}_d{d}';entry=manifest['stems'][stem];oracle=control['oracle'][stem]
        vals=defaultdict(list);sched_sums=defaultdict(Counter);budget_sums=defaultdict(Counter)
        with np.load(R25/(stem+'.npz')) as src,np.load(R26/'results'/(stem+'_issues.npz')) as prices,np.load(OUT/entry['file']) as news,np.load(OUT/oracle['file']) as os:
            mask_all=np.concatenate((news['schedule_mask'],os['schedule_mask']),axis=1)[:,:,WARM:]
            z=np.concatenate((prices['excess_zero'],news['excess_zero'],os['excess_zero']),axis=1)[:,:,WARM:];o=np.concatenate((prices['excess_one'],news['excess_one'],os['excess_one']),axis=1)[:,:,WARM:]
            for si,s in enumerate(SEEDS):
                y,t,h,nm=case_arrays(src,s);masks=np.concatenate((nm,mask_all[si]),axis=0)
                expected=schedule_expectation(masks,y,t,h,z[si,-3:-1],o[si,-3:-1]);want_bounds=bound_expectation(z[si],o[si],y,t,h)
                agg=defaultdict(Counter)
                for ix in range(STOP-WARM):
                    crossed=[w for w,(lo,hi) in WINDOWS.items() if lo<=ix+WARM<hi]
                    for mid,mode in enumerate(ALL):
                        r=next(schedule);nsc+=1
                        assert (r['law'],int(r['delay']),int(r['seed']),r['policy'],int(r['issue']))==(law,d,s,mode,ix+WARM)
                        assert int(r['schedule_mask'],16)==int(masks[mid,ix])
                        for k,v in expected.items():
                            ans=float(v[mid,ix]);res=float(r[k]);isclose(ans,res,(stem,s,mode,ix,k));worst_delta=max(worst_delta,abs(ans-res))
                        row={k:float(v) for k,v in r.items() if k not in KEYS}
                        assert row['menu_set_bound']<=K*EPSILON+3e-14 and row['allocator_set_bound']<=K*EPSILON+3e-14
                        for w in crossed:
                            target=agg[w,mode];target.update(row);target['issues']+=1
                        sched_sums[mode].update(row)
                        if row['different_from_menu']:
                            sched_sums[mode].update(changed_full_hits_delta=row['full_hit_diff_vs_menu'],changed_held_hits_delta=row['held_hit_diff_vs_menu'])
                for modeid,mode in enumerate(BOUNDED):
                    for ix in range(STOP-WARM):
                        r=next(bounds);nb+=1
                        assert (r['law'],int(r['delay']),int(r['seed']),r['policy'],int(r['issue']))==(law,d,s,mode,ix+WARM)
                        for k,v in want_bounds.items():
                            ans=v[ix] if v.ndim==1 else v[modeid,ix];res=float(r[k]);isclose(ans,res,(stem,s,mode,ix,k))
                        raw={k:float(r[k]) for k in ('held_bound','held_any_m_bound','held_min','held_realized_excess','held_expected_excess','held_zero_excess',
                                                       'held_one_excess','held_n','held_harmed_n','held_helped_n','full_bound','full_realized_excess')}
                        b=budget_sums[mode];b['issues']+=1;b.update(raw)
                        b['held_below_k']+=int(r['held_below_k']);b['adverse_issues']+=int(raw['held_realized_excess']>1e-12)
                        for k in ('max_cost','any_1_bound','any_2_bound','any_3_bound','any_4_bound','any_5_bound','top_k_cost','full_bound','held_bound','held_any_m_bound','held_realized_excess','held_expected_excess'):
                            vals[mode,k].append(float(r[k]))
                for _ in range(len(ALL)*len(WINDOWS)):
                    r=next(seed_sc);ns+=1
                    assert (r['law'],int(r['delay']),int(r['seed']))==(law,d,s)
                    group=agg.pop((r['window'],r['policy']))
                    for k,v in group.items():isclose(float(r[k]),v,(stem,s,r['policy'],r['window'],k))
                assert not agg
        result={}
        for mode in ALL:
            item=dict(schedule=dict(sched_sums[mode]))
            if mode in BOUNDED:
                item.update(budgets=dict(budget_sums[mode]),issue_distributions={k:distribution(x) for (m,k),x in vals.items() if m==mode})
            result[mode]=item
        summary[stem]=result
    assert next(bounds,None) is next(schedule,None) is next(seed_sc,None) is None
    assert (nsc,nb,ns)==(96*192*25,96*192*7,96*6*25)
    return summary,dict(schedule_case_rows=nsc,issue_bound_rows=nb,seed_phase_schedule_rows=ns,max_numeric_schedule_error=worst_delta)


def main():
    summary,checks=analyze()
    exposure=defaultdict(dict)
    for r in records('seed_exposure'):
        if r['frame']=='held' and r['window']=='full':
            stem=f"{r['law']}_d{r['delay']}";cat=r['category'];person=exposure[stem,r['policy']].setdefault(cat,Counter())
            for k in ('n','zero_n','one_n','gain_vs_bank','raw_gain','gain_vs_menu','expected_gain','raw_expected_gain','expected_gain_vs_menu','max_harm',
                      'raw_movement','issued_movement','helped_n','harmed_n'):person[k]+=float(r[k])
    for stem,group in summary.items():
        for m in BOUNDED:
            b=group[m]['budgets'];ret=exposure[stem,m];all0=ret['all_native']
            assert all0['n']==ret['changed_native']['n']+ret['unchanged_native']['n']==b['held_n']
            assert ret['changed_native']['n']==sum(ret[c]['n'] for c in ('retained_full','retained_partial','retained_none'))
            for k,sig,ref in (('gain_vs_bank',-1,'held_realized_excess'),('expected_gain',-1,'held_expected_excess'),('max_harm',1,'held_bound')):
                assert math.isclose(all0[k],sig*b[ref],rel_tol=3e-12,abs_tol=2e-8)
            group[m]['exposure']={c:dict(v) for c,v in ret.items()}
    write('mechanism.json',dict(controlled_sha256=sha(OUT/'controlled.json'),cohorts=summary))
    lines=['# Retained growth, sharp losses and selected hours','',
        'Each stratum includes 24 seeds and 4,608 scored issues. The six selected hours are the largest issued A probabilities, with original hour index breaking ties. Every synthetic hour has a label. The held-only columns use the preassigned audit subset. Their completion intervals allow either label on each remaining selected hour.','',
        '## Growth reaching the original withheld hours','',
        '| Stratum | Policy | Held | Original changed | Fully / partly / zero retained | Original gain vs bank | Served gain vs bank | Expected served gain |',
        '|---|---|---:|---:|---:|---:|---:|---:|']
    for st,group in summary.items():
        for m in PICKS:
            r=group[m]['exposure'];v=r['all_native'];parts=' / '.join(f"{r[c]['n']:,.0f}" for c in ('retained_full','retained_partial','retained_none'))
            lines.append(f"| {st} | {m} | {v['n']:,.0f} | {r['changed_native']['n']:,.0f} | {parts} | {v['raw_gain']:.3f} | {v['gain_vs_bank']:.3f} | {v['expected_gain']:.3f} |")
    lines+=['','## Sharp excess loss on common sets','',
        'The singleton, three-hour and six-hour columns give the largest attainable sums seen on any such subset in the stratum. The full-issue column uses all 64 hours. Each held-set bound uses its exact members, then sums over issues. Positive observed excess means higher loss than the bank.','',
        '| Stratum | Policy | Worst one / three / six / full | Sum of held bounds | Observed held excess | Held sets below six | Adverse held issues |',
        '|---|---|---:|---:|---:|---:|---:|']
    for st,group in summary.items():
        for m in PICKS:
            r=group[m];b=r['budgets'];d=r['issue_distributions'];mags=' / '.join(f"{d[c]['maximum']:.4f}" for c in ('max_cost','any_3_bound','top_k_cost','full_bound'))
            lines.append(f"| {st} | {m} | {mags} | {b['held_bound']:.3f} | {b['held_realized_excess']:.3f} | {int(b['held_below_k'])} | {int(b['adverse_issues'])} |")
    lines+=['','## Hits when schedules may differ','',
        'Hit differences use each policy’s own six hours minus the menu’s six hours. Completion bounds cancel unknown labels on the overlap of the two schedules. The expected hit difference sums original generating probabilities over the hours exchanged.','',
        '| Stratum | Policy | Changed schedules / 4,608 | Full hits | Known hits / held selected | Full hit difference | Expected difference | Held-only completion interval |',
        '|---|---|---:|---:|---:|---:|---:|---:|']
    for st,group in summary.items():
        for m in PICKS:
            a=group[m]['schedule']
            lines.append(f"| {st} | {m} | {a['different_from_menu']:,.0f} | {a['full_hits']:,.0f} | {a['held_hits']:,.0f} / {a['held_n']:,.0f} | {a['full_hit_diff_vs_menu']:.0f} | {a['expected_hit_diff_vs_menu']:.3f} | [{a['hit_diff_low']:.0f}, {a['hit_diff_high']:.0f}] |")
    lines+=['','## Loss when both policies use the same selected hours','',
        'Each row fixes a single policy’s selection. The loss difference is menu minus allocator on that fixed set. The two bank-relative harm columns sum the sharp bounds that each policy had on those same hours.','',
        '| Stratum | Selection | Full / held loss difference | Held-only completion interval for full difference | Menu / allocator bank-relative harm bounds |',
        '|---|---|---:|---:|---:|']
    for st,group in summary.items():
        for m in PICKS:
            a=group[m]['schedule']
            lines.append(f"| {st} | {m} | {a['menu_minus_allocator_full']:.5f} / {a['menu_minus_allocator_held']:.5f} | [{a['menu_minus_allocator_completion_low']:.5f}, {a['menu_minus_allocator_completion_high']:.5f}] | {a['menu_set_bound']:.3f} / {a['allocator_set_bound']:.3f} |")
    lines+=['','[All 25 schedules and size-specific risk distributions](results/mechanism.json) · [Every original selection](results/schedules.csv.gz) · [Phase and seed totals](results/seed_schedules.csv.gz) · [Seven protected policies on each issue](results/issue_bounds.csv.gz) · [Verification receipt](results/mechanism_verification.json)']
    (HERE/'mechanism.md').write_text('\n'.join(lines)+'\n')
    write('mechanism_verification.json',dict(status='PASS',controlled_sha256=sha(OUT/'controlled.json'),driver_sha256=sha(Path(__file__)),
         **checks,original_native_and_committed_selections_checked=True,all_empirical_hits_and_sharp_completion_endpoints_checked=True,
         all_retention_and_issuewise_excess_totals_reconciled=True,results_sha256=sha(OUT/'mechanism.json'),report_sha256=sha(HERE/'mechanism.md')))


if __name__=='__main__':main()
