"""Audit displayed totals from archived forecasts and native receipts without deploying models."""
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import json
from pathlib import Path
from statistics import mean, stdev
import sys
from time import perf_counter

import numpy as np

HERE=Path(__file__).resolve().parent
OUT=HERE/'results'
COHORTS=(('band',2),('band',1),('threshold',2),('stationary',2))
SEEDS=tuple(range(92500,92524))
WINDOW={'full':(24,216),'stable':(24,56),'changed':(56,216),'early_changed':(56,72),
        'post_early':(72,216),'late':(120,216)}
LABEL={'bank':'Bare bank','base':'Constant calendar','root':'Prior refitted root','guarded':'Prior guarded tree',
       'unguarded':'Prior unguarded tree','immediate':'Prior immediate tree','pooled':'Pooled A rate',
       'rolling':'Four-release A rate','global':'Global refit','staged':'Original staged','direct':'Original direct',
       'fixed_stump':'Immediate fixed stump','fixed_pair':'Original immediate pair','domain_staged':'Certified staged',
       'domain_direct':'Certified direct','domain_pair':'Certified immediate pair','band':'Informed immediate band','truth':'Generating law'}
OPT=('domain_direct','direct','domain_staged','staged','domain_pair','fixed_pair','band','fixed_stump','global')
NATIVE=('guarded','unguarded','immediate','root','base','pooled','rolling')
MET=('a_loss','zero_loss','one_loss','expected_a_loss')
SCOPE=('construct_ns','warm_issue_ns','scored_issue_ns','warm_release_ns','scored_release_ns','terminal_release_ns')


def read(p):
    return json.loads(p.read_bytes())


def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def markdown(p):
    tables=[]
    current=None
    for line in p.read_text().splitlines():
        if not line.startswith('|'):
            current=None
            continue
        row=tuple(s.strip() for s in line.strip().strip('|').split('|'))
        if not current:
            current=[row];tables.append(current)
        elif not all(set(s)<={'-',':',' '} for s in row):
            current.append(row)
    return tables


def interval(values):
    m=mean(values)
    span=1.96*stdev(values)/len(values)**.5
    return m,m-span,m+span


def ci(x):
    m,l,h=interval(x)
    return f'{m:+.2f} [{l:+.2f}, {h:+.2f}]'


def wtl(v):
    a=np.asarray(v)
    return f'{sum(a>1e-8)} / {sum(abs(a)<=1e-8)} / {sum(a< -1e-8)}'


def rows_match(got,expected):
    assert len(got)==len(expected),(len(got),len(expected))
    sg=sorted(got);sw=sorted(tuple(map(str,row)) for row in expected)
    for a,b in zip(sg,sw,strict=True):
        assert a==b,(a,b)


def price():
    manifest=read(OUT/'controlled.json')
    modes=manifest['policies']
    assert len(modes)==18 and set(modes)==set(LABEL)
    seed_price={}
    bin_totals=defaultdict(lambda:np.zeros((4,10)))
    cells=defaultdict(lambda:np.zeros(4))
    times={};held_total=0
    for l,d in COHORTS:
        start=perf_counter()
        with np.load(OUT/f'{l}_d{d}.npz') as arc:
            for s in SEEDS:
                def raw(name):
                    return arc[f'seed_{s}_{name}']
                y=raw('labels')[:,:,0]
                fp=raw('feature_masks')
                fb=raw('released_labels')[:,:,0]
                mask=raw('assessment_mask').astype(bool)
                assert np.array_equal(mask[24:],fb[24:]<0)
                gates=np.fromiter((hashlib.sha256(f'R25-A|{s}|{t}|{i}'.encode()).digest()[0]<64
                                  for t in range(24,216) for i in range(64)),bool).reshape(192,64)
                assert np.array_equal(gates,mask[24:])
                assert not np.any((fp&3)==2)
                truth=raw('true_a')
                forecast=raw('a_probabilities')
                held_total+=int(mask[24:].sum())
                for i,m in enumerate(modes):
                    p=forecast[i]
                    for win,(lo,hi) in WINDOW.items():
                        keep=mask[lo:hi]
                        pp,yy,tt=(v[lo:hi][keep] for v in (p,y,truth))
                        quiet=yy==0; busy=yy==1
                        ll0=float(-np.log1p(-pp[quiet]).sum());ll1=float(-np.log(pp[busy]).sum())
                        ex=float(np.sum(-tt*np.log(pp)-(1-tt)*np.log1p(-pp)))
                        cnt=(len(pp),int(quiet.sum()),int(busy.sum()))
                        seed_price[l,d,s,m,win]=dict(zip(MET,(ll0+ll1,ll0,ll1,ex)),
                            n=cnt[0],quiet=cnt[1],busy=cnt[2],brier=float(np.square(pp-yy).sum()))
                        if win=='full':
                            # Assign by the mathematical interval p>=edge, including exact boundaries.
                            groups=np.zeros(len(pp),dtype='u1')
                            for k in range(1,10):
                                groups+=pp>=k/10.
                            for g in range(10):
                                sel=groups==g
                                bin_totals[l,d,m][:,g]+=(int(sel.sum()),yy[sel].sum(),pp[sel].sum(),tt[sel].sum())
                        if (l,d,win)==('band',2,'changed'):
                            pattern=fp[lo:hi][keep]&3
                            for code in (0,1,3):
                                sel=pattern==code
                                cells[m,code]+=(int(sel.sum()),yy[sel].sum(),tt[sel].sum(),pp[sel].sum())
        times[f'{l}_d{d}']=perf_counter()-start
    return seed_price,bin_totals,cells,held_total,times


def audit_scores(prices, bins, cells):
    actual=markdown(OUT/'tables.md')
    assert len(actual)==8
    def v(l,d,m,w,metric):
        return np.array([prices[l,d,s,m,w][metric] for s in SEEDS])
    def gains(l,d,m,r,w='full',metric='a_loss'):
        return v(l,d,r,w,metric)-v(l,d,m,w,metric)
    expected=[]
    pjson=read(OUT/'primary.json')
    checked_seeds=0; max_seed_error=0.
    with (OUT/'primary_seeds.csv').open() as f:
        rows=list(csv.DictReader(f))
    keys=set()
    for row in rows:
        l,d,s=row['law'],int(row['delay']),int(row['seed'])
        assert (l,d,s) not in keys
        keys.add((l,d,s))
        o,c=(prices[l,d,s,m,'full'] for m in ('direct','domain_direct'))
        for k in ('held','busy','quiet'):
            assert int(row[k])==o['n' if k=='held' else k]
        for k in MET:
            for pre,value in [('original_',o[k]),('certified_',c[k]),('gain_',o[k]-c[k])]:
                err=abs(float(row[pre+k])-value)
                max_seed_error=max(err,max_seed_error)
                assert err<1e-8
        assert abs(float(row['gain_per_reading'])-(o['a_loss']-c['a_loss'])/c['n'])<1e-11
        checked_seeds+=1
    assert keys=={(l,d,s) for l,d in COHORTS for s in SEEDS}
    for l,d in COHORTS:
        g=gains(l,d,'domain_direct','direct')
        n=sum(v(l,d,'direct','full','n'))
        for metric,den in zip(MET,['n','quiet','busy','n']):
            item=pjson[f'{l}_d{d}'][metric]
            orig=v(l,d,'direct','full',metric); cert=v(l,d,'domain_direct','full',metric)
            gap=orig-cert; deno=sum(v(l,d,'direct','full',den))
            for k,e in {'held':deno,'original_loss':sum(orig),'certified_loss':sum(cert),'gain':sum(gap),'gain_per_reading':sum(gap)/deno}.items():
                assert abs(e-item[k])<1e-8
            for k,e in zip(('mean','low','high'),interval(gap)):assert abs(e-float(item['estimate'][k]))<1e-8
        expected.append((l,d,f'{n:,}',f"{sum(v(l,d,'direct','full','a_loss')):,.2f}",
                         f"{sum(v(l,d,'domain_direct','full','a_loss')):,.2f}",ci(g),f'{sum(g)/n:+.6f}',wtl(g),
                         ci(gains(l,d,'domain_direct','direct',metric='expected_a_loss'))))
    rows_match(actual[0][1:],expected)
    for j,(l,d) in enumerate(COHORTS):
        losses={m:sum(v(l,d,m,'full','a_loss')) for m in LABEL}
        report=[]
        for m in LABEL:
            ns,ones,pp,truth=bins[l,d,m]
            n=int(sum(ns));loss=losses[m]
            # Treat prices identical at the grouping precision as a rank tie.
            rank=1+sum(x<loss-1e-8 for x in losses.values())
            report.append((LABEL[m],rank,f'{loss/24:,.2f}',f'{loss/n:.6f}',
                           '—' if m=='domain_direct' else ci(gains(l,d,'domain_direct',m)),
                           f"{sum(v(l,d,m,'full','brier'))/n:.5f}",f'{sum(abs(ones-pp))/n:.5f}',f'{sum(abs(truth-pp))/n:.5f}'))
        rows_match(actual[1+j][1:],report)
    pairs=[]
    for l,d in COHORTS:
        for m,r in [('domain_direct','direct'),('domain_staged','staged'),('domain_pair','fixed_pair')]:
            g=gains(l,d,m,r)
            pairs.append((l,d,LABEL[m],ci(g),ci(gains(l,d,m,r,metric='expected_a_loss')),wtl(g)))
    rows_match(actual[5][1:],pairs)
    rows_match(actual[6][1:],[(w,LABEL[r],*[ci(gains('band',2,'domain_direct',r,w,k)) for k in MET]) for w in WINDOW
                  for r in ('direct','domain_staged','fixed_pair','domain_pair','band','bank','global')])
    band=[]
    for code,name in ((0,'00'),(1,'10'),(3,'11')):
        n,y,theta,p=cells['bank',code]
        band.append((name,f'{int(n):,}',f'{y/n:.4f}',f'{theta/n:.4f}',f'{p/n:.4f}',
                     *[f'{cells[m,code][3]/n:.4f}' for m in ('direct','domain_direct','fixed_pair','domain_pair','band')]))
    rows_match(actual[7][1:],band)
    return dict(score_tables=len(actual),displayed_score_rows=sum(len(t)-1 for t in actual),distinct_policies=len(LABEL),
                primary_seed_rows=checked_seeds,primary_json_metric_records=16,max_abs_seed_loss_or_gain_error=max_seed_error)


def original_costs():
    """Compute the displayed cohort's rows from original timings, ranks and paid forward trials."""
    import itertools
    runtime=read(OUT/'runtime.json')
    original_times={r['seed']:r['policies'] for r in runtime['streams'] if r['law']=='band' and r['delay']==2}
    axes=[()]+[(j,) for j in range(12)]+list(itertools.combinations(range(12),2))
    physical=np.arange(4096)
    physical=physical[((physical&2)==0)|((physical&1)!=0)]
    def codes(m,fs):
        out=np.zeros(m.shape,dtype=np.int8)
        for j in fs:out=2*out+((m>>j)&1).astype(np.int8)
        return out
    projection={fs:tuple(map(int,np.unique(codes(physical,fs)))) for fs in axes}
    partitions=set()
    for fs in axes:
        vals=codes(physical,fs)
        labels={}
        partitions.add(bytes(labels.setdefault(int(x),len(labels)) for x in vals))
    assert len(partitions)==len(axes)==79
    assert [fs for fs in axes if len(fs)==2 and len(projection[fs])<4]==[(0,1)]
    samples=defaultdict(list)
    checked=Counter()
    bank_meta=set()
    with np.load(OUT/'band_d2.npz') as arc,gzip.open(OUT/'band_d2.jsonl.gz','rt') as events:
        for line in events:
            path=json.loads(line);s=path['seed']; trace=original_times[s]
            assert {tuple(r['features']):tuple(r['reachable_cells']) for r in path['domain_catalog']}==projection
            x=arc[f'seed_{s}_feature_masks']
            yy=arc[f'seed_{s}_released_labels'][:,:,0]
            known=yy>=0
            histories={}
            for fs in axes:
                code=codes(x,fs)
                hist=np.stack([(known&(code==k)).sum(axis=1) for k in range(1<<len(fs))],axis=1)
                histories[fs]=np.concatenate((np.zeros((1,hist.shape[1]),dtype=int),np.cumsum(hist,axis=0)))
            bank=path['policies']['bank']['work']
            bank_meta.add(bank['bank_metadata_bytes'])
            for m in (*OPT,'bank',*NATIVE):
                policy=path['policies'][m]
                final=policy['work']
                w=Counter()
                for part in ('warm','cut_work','scored','work'):w.update(final.get(part,{}))
                r=Counter()
                certified=m.startswith('domain_') or m=='band'
                if m in OPT:
                    for op in policy['openings']:
                        ids=op['history_block_ids']
                        assert ids==list(range(op['block_id']-5,op['block_id']-1))
                        fitted=set()
                        if op['refit'] is not None:fitted.add(tuple(op['refit']['features']))
                        for nested in op['nested'].values():fitted.add(tuple(nested['features']))
                        for v in op['candidates']:
                            fs=tuple(v['features'])
                            vals=histories[fs][ids[-1]+1]-histories[fs][ids[0]]
                            assert tuple(vals)==tuple(v['cell_counts'])
                            cells=projection[fs] if certified else tuple(range(len(vals)))
                            if certified:
                                assert tuple(v['reachable_cells'])==cells
                            support=all(vals[k]>=8 for k in cells) and len(cells)>=len(fs)+1
                            assert v['eligible']==support
                            r['raw']+=1
                            if support:
                                r['eligible']+=1
                                r[f'leaf{len(cells)}']+=1
                                fitted.add(fs)
                            checked['candidate_supports_from_original_releases']+=1
                        r['leaf_options']+=11*sum(len(projection[fs]) if certified else 1<<len(fs) for fs in fitted)
                        checked['raw_search_openings']+=1
                    r['role_slots']=sum(int(known[st['block_id']].sum())*len(st['role_states']) for st in policy['stages'])
                    assert r['role_slots']==w['review_loss_slots'] and r['leaf_options']==w['scored_leaf_offset_options']
                    assert r['raw']==w['structural_candidates'] and r['eligible']==w['eligible_candidates']
                r['own_ns']=sum(trace[m][k] for k in SCOPE)
                bank_ns=sum(trace['bank'][k] for k in SCOPE)
                r['full_ns']=r['own_ns']+(bank_ns if m in OPT else 0)
                r['build']=trace[m]['construct_ns']
                r['terminal']=trace[m]['terminal_release_ns']+(trace['bank']['terminal_release_ns'] if m in OPT else 0)
                r['own_mem']=final.get('peak_state_array_bytes',final.get('peak_numeric_payload_bytes',0))
                if certified:
                    assert final['domain_errors']==0
                    cat=final['catalog_work']
                    assert (cat['projection_feature_values'],cat['certificate_rows'],cat['distinct_catalog_partitions'])==(
                        len(physical)*sum(map(len,axes)),len(physical),len(partitions))
                    assert final['certificate_array_bytes']==3072*12
                    assert w['certificate_validated_rows']==216*64 and w['certificate_validated_values']==216*64*12
                    r['own_mem']+=sum(final[k] for k in ('certificate_array_bytes','certificate_lookup_metadata_bytes','catalog_metadata_bytes'))
                    assert r['own_mem']==final['peak_state_with_certificate_bytes']
                    checked['certified_full_path_memory_and_validations']+=1
                r['full_mem']=r['own_mem']+(bank['peak_state_array_bytes'] if m in OPT else 0)
                r['search_scratch']=final.get('peak_group_workspace_bytes',0)
                r['catalog_scratch']=final.get('peak_catalog_build_workspace_estimate_bytes',0)
                r['rank_bytes']=final.get('peak_returned_ranking_metadata_bytes',0)
                r['ranked']=w['ranked_candidates']; r['candidate_rows']=w['candidate_score_rows']
                r['detach_ns']=trace[m].get('detached_audit_ns',0)
                if m=='bank':
                    r['bank_forecast']=192*64*1331
                    r['bank_training']=int(known.sum())*1331
                    assert (w['bank_expert_rows_issued'],w['bank_expert_rows_scored'])==(r['bank_forecast'],r['bank_training'])
                samples[m].append(r)
    tables=markdown(HERE/'costs.md')
    assert len(tables)==3
    def avg(m,k):return mean(v[k] for v in samples[m])
    def peak(m,k):return max(v[k] for v in samples[m])
    e1,e2=[],[]
    for m in (*OPT,'bank'):
        c,e=avg(m,'raw'),avg(m,'eligible')
        e1.append((LABEL[m],f'{c:,.1f}',f'{c:,.1f}',f'{e:,.1f} / {e:,.1f}',f"{avg(m,'leaf3'):,.1f} / {avg(m,'leaf4'):,.1f}",
                   f"{avg(m,'leaf_options'):,.0f}",f"{avg(m,'role_slots'):,.0f}",f"{avg(m,'own_ns')/1e6:.2f} / {avg(m,'full_ns')/1e6:.2f}"))
        e2.append((LABEL[m],f"{avg(m,'build')/1e6:.2f}",f"{peak(m,'own_mem'):,}",f"{peak(m,'full_mem'):,}",f"{peak(m,'search_scratch'):,}",
                   f"{peak(m,'catalog_scratch'):,}",f"{peak(m,'rank_bytes'):,}",f"{avg(m,'terminal')/1e3:.2f}"))
    rows_match(tables[0][1:],e1);rows_match(tables[1][1:],e2)
    rows_match(tables[2][1:],[(LABEL[m],f"{avg(m,'ranked'):,.1f}",f"{avg(m,'candidate_rows'):,.0f}",f"{avg(m,'own_ns')/1e6:.2f}",
                              f"{peak(m,'own_mem'):,}") for m in NATIVE])
    physical_bytes=sum((OUT/f'{l}_d{d}.npz').stat().st_size for l,d in COHORTS)
    event_bytes=sum((OUT/f'{l}_d{d}.jsonl.gz').stat().st_size for l,d in COHORTS)
    prose=(HERE/'costs.md').read_text()
    facts=[f"{avg('bank','bank_forecast'):,.0f} expert-hour",f"{avg('bank','bank_training'):,.0f} expert-reading",
           f"{sum(avg(m,'own_ns') for m in (*OPT,'bank'))/1e6:,.2f} ms",
           f"{sum(avg(m,'detach_ns') for m in ('direct','staged','fixed_pair'))/1e6:,.2f} additional ms",
           f"{runtime['wall_ns']/1e9:.2f} wall seconds",f"{runtime['user_cpu_seconds']+runtime['system_cpu_seconds']:.2f} combined CPU seconds",
           f"{runtime['peak_worker_rss_bytes']:,} bytes",f'{physical_bytes:,} bytes',f'{event_bytes:,} bytes']
    assert all(k in prose for k in facts),[k for k in facts if k not in prose]
    return dict(cost_tables=len(tables),displayed_cost_rows=sum(len(v)-1 for v in tables),prose_numeric_checks=len(facts),
                raw_checks=dict(checked),physical_rows=len(physical),raw_physical_partitions=len(partitions),
                original_bank_catalog_python_bytes_outside_component_array_peaks=sorted(bank_meta))


def timing_table():
    raw=read(HERE/'timing.json')
    by={(r['law'],r['delay'],r['mode']):r for r in raw['arms']}
    assert set(by)=={(l,d,m) for l,d in COHORTS for m in LABEL}
    lines=['# Standalone technical timings','',
           'Median native call time in milliseconds per pass on 24 warm and 48 scored blocks of 64 rows. Each residual runs its own bank. The values include construction, warm updates, scored forecasts and final releases. The informed band searches its single designated pair.','',
           '| Policy | Band, delay 2 | Band, delay 1 | Threshold, delay 2 | Stationary, delay 2 |',
           '|---|---:|---:|---:|---:|']
    for m in ('bank','global','staged','domain_staged','direct','domain_direct','fixed_stump','fixed_pair','domain_pair','band',
              'guarded','unguarded','immediate','root','base','pooled','rolling','truth'):
        nums=[]
        for l,d in COHORTS:
            r=by[l,d,m]
            assert r['median_native_milliseconds']==sorted(r['complete_native_pass_ns'])[1]/1e6
            nums.append(f"{r['median_native_milliseconds']:.2f}")
        lines.append('| '+' | '.join((LABEL[m],*nums))+' |')
    lines+=['','Each cell used one fresh process, three timed passes and one separate allocation-traced pass. All four produced the same forecast hash. Seed 731861 and a change at block 36 define this technical tape. Standalone times depend on the realized search path and machine load. The generating-law row times only evaluation of its four-state probabilities.','',
            'The timing receipt includes per-stage wall and CPU samples, history ages, remaining FIFO and history bytes after each terminal release, traced peaks and per-process RSS. Logical component buffer maxima can occur at different calls. The separate certificate, bank-catalog and temporary allocations have their own accounting scopes. [Full timing receipt](timing.json)']
    (HERE/'timing.md').write_text('\n'.join(lines)+'\n')
    return len(by)


def main():
    n=timing_table()
    if '--timing-only' in sys.argv:return
    tic=perf_counter()
    p,b,c,held,duration=price()
    scores=audit_scores(p,b,c)
    costs=original_costs()
    files=[HERE/'check_display.py',OUT/'tables.md',HERE/'costs.md',OUT/'primary.json',OUT/'primary_seeds.csv',HERE/'timing.md',
           HERE/'timing.json',OUT/'controlled.json',OUT/'runtime.json']
    files+=[OUT/f'{l}_d{d}.npz' for l,d in COHORTS]+[OUT/f'{l}_d{d}.jsonl.gz' for l,d in COHORTS]
    rec=dict(status='PASS',cohort_seed_streams=96,withheld_readings_counted_across_scored_streams=held,
             original_policy_streams=96*18,scored_original_policy_rows=96*18*192*64,windows_checked=WINDOW,
             **scores,**costs,technical_timing_cells=n,processing_seconds=perf_counter()-tic,archive_pricing_seconds=duration,
             scope='Every displayed score, absolute rank, comparator interval, held class/expectation gain, three-band and calibration cell was independently derived from saved original A forecasts, feedback masks, target labels and generating probabilities. Costs use archived work, original rank support, issued stage roles, actual measured runtimes and filesystem sizes for the displayed delayed band cohort. Retained bytes sum component maxima; separate bank catalog Python metadata and temporary or allocator costs lie outside this retained-byte column. Reported cells are compared at their displayed precision.',
             sha256={str(p.relative_to(HERE)):sha(p) for p in files})
    (HERE/'display_verification.json').write_text(json.dumps(rec,indent=2)+'\n')
    print(json.dumps({k:v for k,v in rec.items() if k in ('status','displayed_score_rows','displayed_cost_rows','raw_checks','processing_seconds')}))


if __name__=='__main__':main()
