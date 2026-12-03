"""Post-seal original work/timer audit and assessor cost export. Never imports a model."""
from collections import Counter,defaultdict
import csv
import gzip
import hashlib
import io
import json
import math
from pathlib import Path
from statistics import mean,median
from time import perf_counter

import numpy as np

HERE=Path(__file__).resolve().parent
OUT=HERE/'results'
BASE=HERE.parents[1]
R25=BASE/'round_25/prototype/results';R26=BASE/'round_26/prototype/results'
STEMS=('band_d2','band_d1','threshold_d2','stationary_d2')
SEEDS=tuple(range(92500,92524))
PHASES={'whole':(0,216),'warm':(0,24),'scored':(24,216),'stable':(24,56),'early_changed':(56,72),'post_early':(72,216),'late':(120,216)}
BLOCKS=(12,40,60,90,150,215)
FROZEN_TIMERS=('construct_ns','warm_issue_ns','scored_issue_ns','warm_release_ns','scored_release_ns','terminal_release_ns')


def doc(p):return json.loads(p.read_bytes())


def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def rows(p):
    with (gzip.open if p.suffix=='.gz' else open)(p,'rt',newline='') as f:yield from csv.DictReader(f)


def times(obj):
    return {(f"{r['law']}_d{r['delay']}",r['seed']):r['policies'] for r in obj['streams']}


def idx(p,fields):
    result={}
    for r in rows(p):
        key=tuple(int(r[k]) if k in ('issue','seed','delay') else r[k] for k in fields)
        assert key not in result,(p,key)
        result[key]=r
    return result


def equal(row,expected):
    assert set(row)==set(expected),(set(row)-set(expected),set(expected)-set(row))
    for key,v in expected.items():
        if isinstance(v,(int,np.integer)):
            assert int(row[key])==v,(key,row[key],v)
        elif isinstance(v,(float,np.floating)):
            assert math.isclose(float(row[key]),v,rel_tol=5e-14,abs_tol=1e-13),(key,row[key],v)
        else:assert row[key]==v,(key,row[key],v)


def gather_native(stem,raw_times,source_csv):
    result={}
    with gzip.open(R25/(stem+'.jsonl.gz'),'rt') as f:
        for line in f:
            row=json.loads(line);s=row['seed'];policies=row['policies']
            bt,dt=(raw_times[stem,s][m] for m in ('bank','domain_direct'))
            bank_ns=sum(bt[c] for c in FROZEN_TIMERS);pro_ns=sum(dt[c] for c in FROZEN_TIMERS)
            bw,dw=(policies[m]['work'] for m in ('bank','domain_direct'))
            def count(w,key):return sum(w.get(bits,{}).get(key,0) for bits in ('warm','cut_work','scored','work'))
            c=source_csv[row['law'],row['delay'],s,'domain_direct']
            peak=dw['peak_state_array_bytes']+sum(dw[k] for k in ('certificate_array_bytes','certificate_lookup_metadata_bytes','catalog_metadata_bytes'))+bw['peak_state_array_bytes']
            raw=sum(len(r['candidates']) for r in policies['domain_direct']['openings'])
            assert raw==count(dw,'structural_candidates')
            cost=dict(native_bank_ns=bank_ns,native_proposal_increment_ns=pro_ns,native_standalone_ns=bank_ns+pro_ns,
                bank_expert_forecast_equivalents=count(bw,'bank_expert_rows_issued'),bank_expert_training_equivalents=count(bw,'bank_expert_rows_scored'),
                raw_census=raw,support_rows=count(dw,'support_rows'),review_loss_slots=count(dw,'review_loss_slots'),
                original_numerical_component_peak_bytes=peak,native_terminal_release_ns=dt['terminal_release_ns'])
            assert cost['native_standalone_ns']==int(c['standalone_call_ns']) and peak==int(c['standalone_sum_of_buffer_peaks_bytes'])
            for k in ('bank_expert_forecast_equivalents','bank_expert_training_equivalents','support_rows','review_loss_slots','raw_census'):
                assert int(c[k])==cost[k]
            result[s]=cost
    assert set(result)==set(SEEDS)
    return result


def verify_work(arc,meta,cnt):
    fields=meta['work_fields'];array=arc['work'];strings=arc['work_json']
    assert array.shape[:-1]==strings.shape and array.shape[-1]==len(fields)
    assert len(fields)==len(set(fields)) and (array>=0).all()
    field_index={k:i for i,k in enumerate(fields)}
    for loc in np.ndindex(strings.shape):
        work=json.loads(str(strings[loc]))
        expected=np.zeros(len(fields),dtype=np.int64)
        for k,n in work.items():
            assert isinstance(n,int) and n>=0
            expected[field_index[k]]=n
        assert np.array_equal(array[loc],expected)
    assert np.all(array[...,field_index['intended_rows']]==64)
    assert np.all(array[...,field_index['post_issue_state_bytes']]==0)
    assert np.all(array[...,field_index['returned_array_bytes']]==64*9*8)
    cnt['work_receipts_v_numeric_archive']+=strings.size
    cnt['integer_work_scalars_checked_including_zero']+=array.size
    return fields,array


def audit_paired(stem,s,si,operational,rows_by_id,seen):
    for pos,t in enumerate(BLOCKS):
        key=(stem,s,t);r=rows_by_id[key];assert key not in seen; seen.add(key)
        assert int(r['warm'])==int(t<24) and int(r['forced_first'])==(si+pos)%2
        cf=json.loads(str(operational['certificate_json'][si,1,t]))
        path=str(operational['path'][si,1,t])
        assert r['default_path']==path and r['forced_path']==(path if path in ('neutral','unconstrained') else 'general')
        obj=float(operational['objective'][si,1,t]);gap=float(operational['gap_bound'][si,1,t])
        assert cf['primal']==obj and cf['gap_bound']==gap==float(r['default_gap_bound'])
        assert cf['primal_lower']<=obj+cf['roundoff_allowance'] and cf['primal_upper']>=obj-cf['roundoff_allowance']
        assert obj-cf['lower_bound']+1e-12>=gap
        assert int(r['default_iterations'])==cf['iterations'] and int(r['default_repair_steps'])==cf['repair_steps']
        eps=math.log1p(1/20)
        assert abs(cf['budget']-6*eps)<1e-15 and abs(cf['budget']-cf['budget_slack']-operational['top_k_cost'][si,1,t])<3e-15
        assert cf['budget_slack']>=-2e-13
        d=float(r['forced_minus_default_value_loss']);gf=float(r['forced_gap_bound'])
        assert -gap-1e-11<=d<=gf+1e-11
        nd=int(r['changed_rows']);dx=float(r['max_direct_difference'])
        assert 0<=nd<=64 and (dx==0)==(nd==0)
        assert all(int(r[k])>0 for k in ('default_wall_ns','default_cpu_ns','forced_wall_ns','forced_cpu_ns'))
        if not nd:assert d==0
        assert 0<=int(r['forced_iterations']) and 0<=int(r['forced_repair_steps'])
        if path in ('neutral','unconstrained'):
            assert d==gf==gap==0 and int(r['forced_iterations'])==int(r['default_iterations'])==0


def standalone_table(stem,arm,wall,cpu,s,by,operational,seed_i,arm_i,old):
    base=old['native_standalone_ns']
    equal(by['costs'].pop((stem,s,arm)),dict(stem=stem,seed=s,policy=arm,**old,
        protected_increment_wall_ns=int(sum(wall)),protected_increment_cpu_ns=int(sum(cpu)),
        combined_standalone_wall_ns=base+int(sum(wall)),scored_increment_wall_us_per_target=sum(wall[24:])/(192*64e3),
        scored_increment_cpu_us_per_target=sum(cpu[24:])/(192*64e3),
        combined_all_phases_ns_per_scored_target=(base+sum(wall))/(192*64)))
    for phase,(lo,hi) in PHASES.items():
        n=hi-lo;ww=int(sum(wall[lo:hi]));cc=int(sum(cpu[lo:hi]))
        equal(by['phases'].pop((stem,s,arm,phase)),dict(stem=stem,seed=s,policy=arm,phase=phase,issues=n,targets=n*64,
            increment_wall_ns=ww,increment_cpu_ns=cc,increment_wall_us_per_target=ww/(n*64e3),increment_cpu_us_per_target=cc/(n*64e3)))
    paths=operational['path'][seed_i,arm_i]
    for path in set(paths):
        ids=[i for i in range(216) if paths[i]==path];n=len(ids)
        ww=sum(wall[i] for i in ids);cc=sum(cpu[i] for i in ids)
        equal(by['paths'].pop((stem,s,arm,str(path))),dict(stem=stem,seed=s,policy=arm,path=str(path),issues=n,
            increment_wall_ns=ww,increment_cpu_ns=cc,increment_wall_us_per_target=ww/(n*64e3),increment_cpu_us_per_target=cc/(n*64e3)))


def integer_summary(names,ops,sel):
    vals=ops[sel]
    result={}
    for j,field in enumerate(names):
        peak=any(key in field for key in ('peak_','_bytes','state_bytes'))
        result[('max_work_' if peak else 'sum_work_')+field]=int(vals[:,j].max() if peak else vals[:,j].sum())
    return result


def summarize_oracle(m,seed_i,stem,s,orig,orwork,ops,raw,new_time,old_time,old,storage,ref26,by):
    names=m['work_fields'];which=orig['path'][seed_i,0]
    wall=np.array(raw['issue_time_ns']);cpu=np.array(raw['cpu_time_ns'])
    rows_out=[];ix=np.arange(216)
    for phase,(lo,hi) in PHASES.items():
        for path in ('all',*sorted(set(which[lo:hi]))):
            select=((ix>=lo)&(ix<hi))&((which==path) if path!='all' else True);n=int(select.sum())
            wall_total=int(wall[select].sum());cpu_total=int(cpu[select].sum())
            row=dict(stem=stem,seed=s,phase=phase,path=str(path),issues=n,intended_targets=n*64,oracle_wall_ns=wall_total,
                oracle_cpu_ns=cpu_total,oracle_cpu_us_per_target=cpu_total/(n*64e3),oracle_wall_us_per_target=wall_total/(n*64e3))
            for name,tm in {**new_time,**old_time}.items():
                if name not in ('allocator','menu','casewise','common_subset'):continue
                row[name+'_same_issues_cpu_ns']=int(np.asarray(tm['cpu_time_ns'])[select].sum())
                row[name+'_same_issues_wall_ns']=int(np.asarray(tm['issue_time_ns'])[select].sum())
            if phase=='whole' and path=='all':
                row.update(r25_bank_full_ns=old['native_bank_ns'],r25_growth_full_increment_ns=old['native_proposal_increment_ns'],
                           r25_bank_growth_full_ns=old['native_standalone_ns'],r25_component_peak_sum_bytes=old['original_numerical_component_peak_bytes'],
                           oracle_plus_source_full_wall_ns=old['native_standalone_ns']+wall_total)
                for a in ('casewise','common_subset'):
                    rr=ref26[stem.rsplit('_d',1)[0],int(stem.rsplit('_d',1)[1]),s,a]
                    assert int(rr['original_standalone_ns'])==old['native_standalone_ns']
                    assert int(rr['transform_ns'])==row[a+'_same_issues_wall_ns']
                    assert int(rr['transform_cpu_ns'])==row[a+'_same_issues_cpu_ns']
                    row[a+'_r26_returned_bytes_peak']=int(rr['transform_returned_array_bytes'])
                    row[a+'_r26_persistent_bytes_peak']=int(rr['transform_post_issue_state_bytes'])
            row.update(integer_summary(names,orwork[seed_i,0],select))
            for key in ('menu','allocator'):
                source,source_names=storage
                j=('menu','allocator').index(key)
                row[key+'_returned_numeric_peak_bytes']=int(source[seed_i,j,select,source_names.index('returned_array_bytes')].max())
                row[key+'_persistent_bytes']=int(source[seed_i,j,select,source_names.index('post_issue_state_bytes')].max())
            rows_out.append(row)
    return rows_out


def write(path,data):
    names=list(dict.fromkeys(k for r in data for k in r))
    with path.open('wb') as raw,gzip.GzipFile(fileobj=raw,filename='',mode='wb',mtime=0) as z,io.TextIOWrapper(z,newline='') as f:
        w=csv.DictWriter(f,fieldnames=names);w.writeheader();w.writerows(data)


def readme(rows):
    full=[r for r in rows if r['phase']=='whole' and r['path']=='all']
    lines=['# Cost of the constrained generating-law oracle','',
           'The oracle uses the known Bernoulli generating rate only after deployable forecasts are sealed. Each seed contains 24 warm and 192 scored issues of 64 targets. Numbers below are mean measured CPU milliseconds per seed, except for the final column, which adds oracle wall time to the original bank and proposal wall measurements. The underlying forecasts came from three separately timed rounds.','',
           '| Cohort | R25 bank + growth wall ms | R26 casewise CPU ms | R26 subset CPU ms | R27 menu CPU ms | R27 allocator CPU ms | Oracle CPU ms | Oracle + original stack wall ms |',
           '|---|---:|---:|---:|---:|---:|---:|---:|']
    for stem in STEMS:
        v=[r for r in full if r['stem']==stem];assert len(v)==24
        keys=['r25_bank_growth_full_ns','casewise_same_issues_cpu_ns','common_subset_same_issues_cpu_ns','menu_same_issues_cpu_ns',
              'allocator_same_issues_cpu_ns','oracle_cpu_ns','oracle_plus_source_full_wall_ns']
        lines.append('| '+stem+' | '+' | '.join(f"{mean(r[k] for r in v)/1e6:,.2f}" for k in keys)+' |')
    lines+=['','## Where the oracle spent time','',
            '| Cohort | Oracle branch | Calls | CPU µs / intended target | Exact feasibility row checks | Threshold / dual steps | Primal log enclosures |',
            '|---|---|---:|---:|---:|---:|---:|']
    for stem in STEMS:
        paths=sorted({r['path'] for r in rows if r['phase']=='whole' and r['stem']==stem and r['path']!='all'})
        for path in paths:
            v=[r for r in rows if r['stem']==stem and r['phase']=='whole' and r['path']==path]
            tot=lambda k:sum(r.get(k,0) for r in v)
            lines.append(f"| {stem} | {path} | {tot('issues'):,} | {tot('oracle_cpu_ns')/(tot('intended_targets')*1e3):.3f} | "
                         f"{tot('sum_work_exact_risk_rows'):,} | {tot('sum_work_threshold_steps'):,} / {tot('sum_work_dual_steps'):,} | {tot('sum_work_primal_log_enclosures'):,} |")
    lines+=['','## Memory and charging','']
    for m,key in [('R26 casewise','casewise_r26_returned_bytes_peak'),('R26 subset-common','common_subset_r26_returned_bytes_peak'),
                  ('R27 menu','menu_returned_numeric_peak_bytes'),('R27 allocator','allocator_returned_numeric_peak_bytes'),
                  ('R27 oracle','max_work_returned_array_bytes')]:
        lines.append(f"- {m} returned up to {max(r[key] for r in full):,} bytes of numerical issue arrays. Its persistent adaptive state was zero bytes.")
    lines+=['',f"The underlying bank and proposal had a maximum sum of separately recorded component buffer peaks of {max(r['r25_component_peak_sum_bytes'] for r in full):,} bytes. This includes fixed certificate storage. The original bank’s Python catalogue metadata and transient search storage have separate scopes. Returned vector payloads have shorter lifetimes than the upstream learner state. The technical allocator trace measures transient Python and NumPy allocations together.",'',
            'The phase/branch export includes the full original work-counter union for all 96 oracle streams, plus registered deployable and R26 reference times on those same issue IDs. Read one phase and branch selection at a time: whole, scored, overlapping subwindows and branch totals reuse the same original calls. Maximum byte and integer-bit fields use a per-issue maximum; remaining work counters are summed. A general-path menu fallback prices both R26 components inside the oracle or allocator call. The separate R26 comparator columns give historical reference timings and do not add an extra charge to that call.','',
            '[Oracle phase, branch and work ledger](results/oracle_costs.csv.gz) · [Resource audit](resource_export_verification.json) · [Technical allocation traces](timing.md)']
    return '\n'.join(lines)+'\n'
