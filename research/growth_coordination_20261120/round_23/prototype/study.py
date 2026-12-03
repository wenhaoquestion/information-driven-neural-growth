"""Attribution on frozen Round 22 input streams; all prices use original issued A."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
import gzip
import hashlib
import io
import json
import math
import os
from pathlib import Path
import platform
import resource
import sys
import tempfile
import time
from collections import Counter

import numpy as np


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
ORIGINAL = HERE.parents[1] / 'round_22/prototype/results'
COHORT = (('common_subgroup', 2), ('common_subgroup', 1), ('persistent', 2), ('stationary', 2))
SEEDS = tuple(range(92200, 92224))
ORDERS = ('G_prefix', 'U_prefix')
ENGINE_MODES = ('guarded', 'unguarded')
WARM, STOP = 24, 216
WINDOWS = dict(full=(24,216), stable=(24,56), changed=(56,216), phase_one=(56,120),
               phase_two=(120,216), early_phase_one=(56,72), early_phase_two=(120,136),
               transient_after=(72,216))
METRICS = ('held_zero', 'held_one', 'held', 'expected_zero', 'expected_one', 'expected',
           'all_zero', 'all_one', 'all', 'all_expected_zero', 'all_expected_one', 'all_expected')
FILES = dict(horizons='controlled_horizons.csv.gz', switches='controlled_switches.csv.gz',
             seeds='controlled_seeds.csv', terminal='controlled_terminal.csv.gz',
             work='controlled_work.csv', paths='controlled_paths.jsonl.gz')
KEY = ('law', 'seed', 'delay', 'order')
COUNT = ('held_n', 'held_zero_n', 'held_one_n', 'all_n')
GAINS = tuple(k + '_gain' for k in METRICS)
SCOPES = ('first3', 'later', 'total')


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def native_value(v):
    if isinstance(v, np.ndarray):
        return v.tolist()
    if isinstance(v, np.generic):
        return v.item()
    raise TypeError(type(v).__name__)


def packed(v):
    return json.dumps(v, default=native_value, sort_keys=True, separators=(',', ':'), allow_nan=False)


def lock():
    freeze = HERE/'freeze.json'
    pins = json.loads(freeze.read_text())['sha256']
    required = [HERE/'study.py', HERE/'switch_head.py', HERE/'STUDY_API.md', ORIGINAL/'controlled.json']
    for src in required:
        if src.relative_to(ROOT).as_posix() not in pins:
            raise RuntimeError(f'Missing frozen source {src}')
    for name, want in pins.items():
        if sha(ROOT/name) != want:
            raise RuntimeError(f'Changed frozen source {name}')
    return sha(freeze)


def archive_inputs(seed, law, delay, manifest):
    from switch_head import Block
    source = ORIGINAL/(law+'_permanent.npz')
    ci = manifest['delays'].index(delay)
    modes = manifest['policies']
    with np.load(source, allow_pickle=False) as z:
        def get(name):
            return z[f'seed_{seed}_{name}']
        # These physically separate arrays are the only inputs passed to the engine.
        q, m, masks, visible = (get(k) for k in ('bases','base_a','feature_masks','released_labels'))
        x = ((masks[...,None] >> np.arange(12, dtype=np.uint16)) & 1).astype('u1')
        blocks = [Block(q[t], x[t], visible[t], m[t]) for t in range(len(q))]
        held = get('assessment_mask').astype(bool)
        a = get('label_states') & 1
        truth = get('true_a')
        expected = get('forecast_hash')
        direct = get('a_probabilities')
        checks = {mode: ([bytes(v).hex() for v in expected[ci,modes.index(mode),WARM:]],
                         direct[ci,modes.index(mode),WARM:].copy()) for mode in ENGINE_MODES}
    assert len(q)==STOP and q.shape[1]==64 and not held[:WARM].any()
    assert np.array_equal(visible[WARM:,:,0]<0, held[WARM:]) and (visible[WARM:,:,1]==-1).all()
    return blocks, held, a, truth, checks


def prices(p, held, y, true_a):
    zero = -np.log1p(-p)
    one = -np.log(p)
    out = {}
    for name, mask, expected in [('held', held, 'expected'), ('all', slice(None), 'all_expected')]:
        zh, oh, target, rate = zero[mask], one[mask], y[mask], true_a[mask]
        for label, v0, v1 in [(name, zh[target==0], oh[target==1]),
                              (expected, zh*(1.-rate), oh*rate)]:
            a, b = float(v0.sum()), float(v1.sum())
            out[label+'_zero'] = a
            out[label+'_one'] = b
            out[label] = a+b
    return out


def counts(held, y):
    return dict(held_n=int(held.sum()), held_zero_n=int((held & (y==0)).sum()),
                held_one_n=int((held & (y==1)).sum()), all_n=int(y.size))


def join_digests(values):
    h=hashlib.sha256()
    for v in values:
        h.update(bytes.fromhex(v))
    return h.hexdigest()


def rss():
    raw=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return int(raw if sys.platform=='darwin' else raw*1024)


def group(k, d, prefix=''):
    return {prefix+key: d[key] for key in k}


def stage_gain(values):
    return {f'{scope}_{key}_gain':float(np.sum(np.asarray(v)[sl],dtype=np.float64))
            for scope,sl in [('first3',slice(0,3)),('later',slice(3,None)),('total',slice(None))]
            for key,v in values.items()}


def named_tree(v):
    return packed(v) if v is not None else None


def nullable(value):
    return value or {}


def review_fields(release):
    r = nullable(nullable(release).get('review'))
    d = nullable(r.get('dispositions'))
    return dict(release_origin=nullable(release).get('block_id'), review_origin=r.get('origin'),
                edit=r.get('edit'), reason=r.get('reason'), g_role=d.get('guarded'), u_role=d.get('unguarded'),
                gain_ti=r.get('gain_ti'), gain_tp=r.get('gain_tp'), gain_pi=r.get('gain_pi'))


def report_window(rows, t):
    return [v for v in rows if v['lo']<=t<v['hi']]


def empty_work(key):
    return [dict(**key, window=w,lo=i,hi=j,literal_suffix_visits=0,actual_suffix_visits=0,
                 saved_suffix_visits=0,prefix_issues=0,changed_switch_starts=0)
            for w,(i,j) in WINDOWS.items()]


def metric_array(values, name):
    return np.asarray(values[name], dtype=np.float64)


def compare_native(result, checks, held, y, truth):
    for mode, (wanted, direct) in checks.items():
        actual=result['native'][mode]
        assert wanted==list(actual['issue_hashes']), (mode, 'Round 22 original numerical forecasts')
        assert join_digests(wanted)==actual['path_sha256']
        for i, p in enumerate(direct):
            e=prices(p,held[WARM+i],y[WARM+i],truth[WARM+i])
            for k,v in e.items():
                assert abs(actual['metrics'][k][i]-v)<1e-12,(mode,i,k)


def first_at(mask, start, skip=0):
    return next((start+i for i,val in enumerate(mask) if i>=skip and val),None)


def change_sign(x):
    return int(x>1e-8)-int(x< -1e-8)


COSTS = ('issue_blocks','release_blocks','issued_rows','released_rows','rankings','ranked_candidates',
         'candidate_score_rows','nominations','shadow_panels','used_shadow_panels','discarded_shadow_panels',
         'comparison_loss_rows','original_a_score_rows','confirmations','installs','pending_payload_bytes_written')
COMPONENTS = ('prefix_issue','prefix_release','alternative_release','suffix_issue','suffix_release')


def tally(work):
    out=Counter()
    for phase in ('warm','cut_work','scored'):
        out.update(work.get(phase,{}))
    return {name:int(out[name]) for name in COSTS}


def assign_work(rows, name, value):
    for row in rows:
        for k,v in value.items():
            col=name+'_'+k
            row[col]=row.get(col,0)+v


def closure_signature(release):
    r=nullable(nullable(release).get('review'))
    if not r:
        return None
    return (r['origin'],r['edit'],r['decision_role'],r['post_tree'],bool(r['installed']),r['reason'])


def export_result(meta,res,held,y,truth):
    tables={x:[] for x in FILES}
    start=WARM
    end=len(held)
    count_by_issue=[counts(h,z) for h,z in zip(held,y)]
    native=res['native']
    size=end-start
    want_dates=list(range(start,end))
    assert all(list(native[mode]['issue_ids'])==want_dates for mode in ENGINE_MODES)
    for order in ORDERS:
        key={**meta,'order':order}
        info=res['orders'][order]
        p_mode=info['prefix_rule']; c_mode=info['continuation_rule']
        pref=native[p_mode]; initial=native[c_mode]
        assert info['baseline_sha256']==initial['path_sha256']
        prev_hash=list(initial['issue_hashes']); prev_search=list(initial['search_hashes'])
        prev_trees=list(initial['trees']); prev_close=list(initial['releases'])
        sums={s:Counter() for s in SCOPES}
        actual_by_target={m:np.zeros(size) for m in METRICS}
        phases=empty_work(key)
        for phase in phases:
            for comp in COMPONENTS:
                assign_work([phase],comp,dict.fromkeys(COSTS,0))
        switches=[]
        terminal=[]
        for tail in pref['terminal_releases']:
            a=review_fields(tail)
            assert tail['terminal'] and not nullable(tail['review']).get('installed',False)
            terminal.append(dict(**key,**a,installed=0,future_issues=0,held_gain=0.,expected_gain=0.))
        tables['terminal'].extend(terminal)
        hybrid_paths=[]
        assert [s['issue_id'] for s in info['switches']]==want_dates
        for j,s in enumerate(info['switches']):
            t=s['issue_id']; later=end-t
            event=s['release']; outcome=review_fields(event)
            changed=bool(s['changed'])
            assert changed==(s['g_state_sha256']!=s['u_state_sha256'])
            assert not changed or (outcome['u_role']=='T' and outcome['g_role'] in ('P','I'))
            ages=report_window(phases,t)
            for phase in ages:
                phase['changed_switch_starts']+=int(changed)
                phase['prefix_issues']+=1
            assign_work(ages,'prefix_issue',tally(pref['issue_work'][j]))
            assign_work(ages,'prefix_release',tally(pref['release_work'][j]))
            # G and U are matched except their final split choice. Every alternative release
            # has identical arithmetic through closure; the engine supplies its actual work.
            alt=tally(s['alternative_release_work'])
            assign_work(ages,'alternative_release',alt)
            switch_cost=Counter()
            changes={k:[] for k in ('forecast','search','tree','disposition')}
            metric_delta=s['metric_delta']
            assert all(len(v)==later for v in metric_delta.values())
            if changed:
                assert set(metric_delta)==set(METRICS)
            suffix_releases=list(s['suffix_releases'])
            if changed:
                assert len(suffix_releases)==later and suffix_releases[0] is None
                suffix_releases[0]=event
            for h in range(later):
                idx=j+h; target=t+h
                windows=report_window(phases,target)
                for phase in windows:
                    phase['literal_suffix_visits']+=1
                    phase['actual_suffix_visits']+=int(changed)
                if not changed:
                    continue
                from_old=(prev_hash[idx],prev_search[idx],prev_trees[idx],closure_signature(prev_close[idx]))
                new=(s['suffix_issue_hashes'][h],s['suffix_search_hashes'][h],s['suffix_trees'][h],closure_signature(suffix_releases[h]))
                diff=[int(a!=b) for a,b in zip(from_old,new)]
                for name,val in zip(changes,diff):
                    changes[name].append(val)
                work_i=tally(s['suffix_issue_work'][h])
                work_r=tally(s['suffix_release_work'][h])
                assign_work(windows,'suffix_issue',work_i)
                assign_work(windows,'suffix_release',work_r)
                switch_cost.update(work_i);switch_cost.update(work_r)
                vals={m:float(metric_delta[m][h]) for m in METRICS}
                for m,v in vals.items():
                    actual_by_target[m][idx]+=v
                row=dict(**key,switch_issue=t,target_issue=target,horizon=h+1,**count_by_issue[target])
                row.update({f'changed_{k}':v for k,v in zip(changes,diff)})
                row.update({m+'_gain':v for m,v in vals.items()})
                tables['horizons'].append(row)
            if changed:
                prev_hash[j:]=s['suffix_issue_hashes'];prev_search[j:]=s['suffix_search_hashes']
                prev_trees[j:]=s['suffix_trees'];prev_close[j:]=suffix_releases
            assert join_digests(prev_hash)==s['hybrid_sha256']
            assert join_digests(prev_search)==s['hybrid_search_sha256']
            parts=stage_gain(metric_delta if changed else dict.fromkeys(METRICS,[]))
            rr=dict(**key,switch_issue=t,changed=int(changed),**outcome,
                    guarded_tree=named_tree(s['g_tree']),unguarded_tree=named_tree(s['u_tree']),
                    hybrid_sha256=s['hybrid_sha256'],hybrid_search_sha256=s['hybrid_search_sha256'],
                    available_issues=later,first3_issues=min(3,later),
                    literal_suffix_visits=later,actual_suffix_visits=later if changed else 0,
                    changed_forecasts=sum(changes['forecast']),changed_searches=sum(changes['search']),
                    changed_trees=sum(changes['tree']),changed_dispositions=sum(changes['disposition']),
                    first_changed_forecast=first_at(changes['forecast'],t),
                    last_changed_forecast=max((t+i for i,v in enumerate(changes['forecast']) if v),default=None),
                    first_changed_search=first_at(changes['search'],t),
                    first_later_changed_search=first_at(changes['search'],t,3),
                    first_later_changed_forecast=first_at(changes['forecast'],t,3),
                    first_later_changed_disposition=first_at(changes['disposition'],t,3),
                    sign_reversed=int(change_sign(parts['first3_held_gain'])*change_sign(parts['total_held_gain'])==-1),
                    **parts,**{'suffix_'+k:switch_cost[k] for k in COSTS})
            switches.append(rr)
            for scope in SCOPES:
                for m in METRICS:
                    sums[scope][m]+=parts[scope+'_'+m+'_gain']
            keep=('issue_id','k','changed','before_state_sha256','g_state_sha256','u_state_sha256',
                  'release','alternative_release','g_role','u_role','g_tree','u_tree','hybrid_sha256','hybrid_search_sha256')
            hg=group(keep,s)
            if changed:
                for field in ('suffix_issue_hashes','suffix_search_hashes','suffix_trees','suffix_releases','terminal_releases'):
                    hg[field]=s[field]
                hg['suffix_terminal_work']=s['terminal_work']
            hybrid_paths.append(hg)
        assert pref['issue_hashes']==prev_hash and pref['search_hashes']==prev_search
        assert pref['trees']==prev_trees
        for phase in phases:
            phase['saved_suffix_visits']=phase['literal_suffix_visits']-phase['actual_suffix_visits']
        tables['switches'].extend(switches);tables['work'].extend(phases)
        full=phases[0]
        ss=dict(**key,scored_issues=size,changed_switches=sum(r['changed'] for r in switches),
                unchanged_switches=sum(not r['changed'] for r in switches),
                split_closures=sum(r['edit']=='split' for r in switches),
                terminal_releases=len(terminal),terminal_split_closures=sum(r['edit']=='split' for r in terminal),
                terminal_disagreements=sum(r['g_role']!=r['u_role'] for r in terminal),
                changed_forecasts=sum(r['changed_forecasts'] for r in switches),
                changed_searches=sum(r['changed_searches'] for r in switches),
                changed_dispositions=sum(r['changed_dispositions'] for r in switches),
                **group(('literal_suffix_visits','actual_suffix_visits','saved_suffix_visits'),full),
                **counts(held[start:],y[start:]),**{mode+'_sha256':native[mode]['path_sha256'] for mode in ENGINE_MODES})
        for m in METRICS:
            u=metric_array(native['unguarded']['metrics'],m);g=metric_array(native['guarded']['metrics'],m)
            expected=u-g
            np.testing.assert_allclose(actual_by_target[m],expected,rtol=0,atol=1e-9)
            ss['guarded_'+m+'_loss']=float(g.sum());ss['unguarded_'+m+'_loss']=float(u.sum())
            ss['endpoint_'+m+'_gain']=float(expected.sum())
            for scope in SCOPES:
                ss[scope+'_'+m+'_gain']=sums[scope][m]
            ss['later_minus_first3_'+m+'_gain']=sums['later'][m]-sums['first3'][m]
            assert abs(sums['total'][m]-ss['endpoint_'+m+'_gain'])<1e-8
        tables['seeds'].append(ss)
        keys=('issue_ids','issue_hashes','search_hashes','trees','path_sha256','search_sha256','releases',
              'warm_work','terminal_releases','terminal_work','accounting')
        tables['paths'].append(dict(**key,prefix_rule=p_mode,continuation_rule=c_mode,
            baseline_sha256=initial['path_sha256'],baseline_search_sha256=initial['search_sha256'],
            native=group(keys,pref),switches=hybrid_paths,engine_work=res['work']))
    return tables


def gz_text(path):
    # An empty embedded filename and zero timestamp keep compressed publications reproducible.
    raw=path.open('wb')
    return raw,io.TextIOWrapper(gzip.GzipFile(fileobj=raw,filename='',mode='wb',mtime=0,compresslevel=5),
                                encoding='utf-8',newline='')


def generate(case):
    law, delay, seed, directory = case
    import switch_head
    meta=dict(law=law,seed=seed,delay=delay)
    tic, cpu=time.perf_counter_ns(),time.process_time_ns()
    manifest=json.loads((ORIGINAL/'controlled.json').read_text())
    blocks,held,y,truth,checks=archive_inputs(seed,law,delay,manifest)
    after_read=time.perf_counter_ns()
    def assessor(t,p):
        return prices(p.a_probabilities,held[t],y[t],truth[t])
    result=switch_head.decompose(blocks,WARM,delay,assess=assessor)
    engine_time=result['timing']
    end_engine=time.perf_counter_ns()
    compare_native(result,checks,held,y,truth)
    tables=export_result(meta,result,held,y,truth)
    del result
    dest=Path(directory)/(f'{law}.{delay}.{seed}.json.gz')
    original_size=0
    with dest.open('wb') as stream:
        with gzip.GzipFile(fileobj=stream,filename='',mode='wb',mtime=0,compresslevel=3) as gz:
            # One object per table row. Intermediate containers can be merged without
            # loading an entire cohort of trajectories into coordinator memory.
            for table in FILES:
                for row in tables[table]:
                    encoded=(packed([table,row])+'\n').encode()
                    gz.write(encoded); original_size+=len(encoded)
    timing=dict(**meta,wall_ns=time.perf_counter_ns()-tic,cpu_ns=time.process_time_ns()-cpu,
                input_load_wall_ns=after_read-tic,engine_wall_ns=end_engine-after_read,
                peak_worker_rss_bytes=rss(),engine_timing=engine_time,
                intermediate_uncompressed_bytes=original_size)
    return str(dest),timing


def publish(parts, out, staging):
    from contextlib import ExitStack
    sizes=Counter()
    columns={}
    with ExitStack() as stack:
        sinks={}
        for table,name in FILES.items():
            if name.endswith('.gz'):
                raw,t=gz_text(staging/name);stack.enter_context(raw);sinks[table]=stack.enter_context(t)
            else:
                sinks[table]=stack.enter_context((staging/name).open('w',encoding='utf-8',newline=''))
        writer={}
        for path in parts:
            with gzip.open(path,'rt',encoding='utf-8') as source:
                for line in source:
                    table,row=json.loads(line)
                    if table=='paths':
                        sinks[table].write(packed(row)+'\n')
                    else:
                        if table not in writer:
                            columns[table]=list(KEY)+sorted(k for k in row if k not in KEY)
                            writer[table]=csv.DictWriter(sinks[table],fieldnames=columns[table])
                            writer[table].writeheader()
                        assert set(row)==set(columns[table]),(table,set(row)^set(columns[table]))
                        writer[table].writerow(row)
                    sizes[table]+=1
    for table,name in FILES.items():
        assert sizes[table] or table=='horizons'
        if sizes[table]==0:
            # Cohort/subset with zero opportunities remains readable.
            fields=list(KEY)+['switch_issue','target_issue','horizon',*COUNT,'changed_forecast','changed_search',
                              'changed_tree','changed_disposition',*GAINS]
            raw,t=gz_text(staging/name)
            with raw,t:
                csv.writer(t).writerow(fields)
            columns[table]=fields
    for name in FILES.values():
        (staging/name).replace(out/name)
    return {name:dict(rows=sizes[table],sha256=sha(out/name),bytes=(out/name).stat().st_size,
                      columns=columns.get(table)) for table,name in FILES.items()}


def cpu_times():
    usage=[resource.getrusage(k) for k in (resource.RUSAGE_SELF,resource.RUSAGE_CHILDREN)]
    return [sum(getattr(v,f) for v in usage) for f in ('ru_utime','ru_stime')]


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('workers',type=int,nargs='?',default=6)
    parser.add_argument('--law',choices=[k[0] for k in COHORT]);parser.add_argument('--delay',type=int,choices=(1,2))
    parser.add_argument('--seed',type=int,choices=SEEDS)
    parser.add_argument('--output-dir',type=Path,default=HERE/'results')
    args=parser.parse_args()
    if not 1<=args.workers<=6:parser.error('Use one to six workers')
    selected=[(l,d,s) for l,d in COHORT for s in SEEDS if args.law in (None,l) and args.delay in (None,d)
              and args.seed in (None,s)]
    if not selected:parser.error('No registered cohort matches the requested subset')
    if len(selected)!=len(COHORT)*len(SEEDS) and args.output_dir.resolve()==(HERE/'results').resolve():
        parser.error('A partial replay requires a separate output directory')
    start=time.perf_counter_ns();u0,s0=cpu_times()
    freeze_sha=lock()
    prev=json.loads((ORIGINAL/'controlled.json').read_text())
    sources={'controlled.json':sha(ORIGINAL/'controlled.json')}
    for law in sorted(set(l for l,_,_ in selected)):
        name=law+'_permanent.npz'
        sources[name]=sha(ORIGINAL/name)
        assert sources[name]==prev['ledgers'][name]
    out=args.output_dir;out.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=out) as temp:
        folder=Path(temp);parts=[];times=[]
        jobs=[(*case,temp) for case in selected]
        with ProcessPoolExecutor(max_workers=args.workers,max_tasks_per_child=1) as pool:
            for i,(path,timing) in enumerate(pool.map(generate,jobs)):
                parts.append(path);times.append(timing)
                a,b,s=selected[i];print(a,b,s,'endpoints and both switch orders passed',flush=True)
        files=publish(parts,out,folder)
    controlled=dict(freeze_sha256=freeze_sha,source_folder=ORIGINAL.relative_to(ROOT).as_posix(),
                    source_sha256=sources,files=files,cohort=[dict(law=l,delay=d,seed=s) for l,d,s in selected],
                    orders=ORDERS,metrics=METRICS,windows=WINDOWS,warm_blocks=WARM,scored_blocks=STOP-WARM,
                    measured_separately='runtime.json')
    (out/'controlled.json').write_text(json.dumps(controlled,indent=2)+'\n')
    u1,s1=cpu_times()
    elapsed=dict(freeze_sha256=freeze_sha,controlled_sha256=sha(out/'controlled.json'),workers=args.workers,
                 wall_ns=time.perf_counter_ns()-start,user_cpu_seconds=u1-u0,system_cpu_seconds=s1-s0,
                 coordinator_rss_bytes=rss(),peak_single_worker_rss_bytes=max(t['peak_worker_rss_bytes'] for t in times),
                 peak_sum_bound_bytes=sum(sorted([r['peak_worker_rss_bytes'] for r in times],reverse=True)[:args.workers]),
                 worker_scope='one fresh process per seed/law/delay, including original tape, two native endpoints, branches and serialization',
                 workers_and_coordinator_peak_sum_is_not_measured=True,platform=platform.platform(),streams=times)
    (out/'runtime.json').write_text(json.dumps(elapsed,indent=2)+'\n')
    print('Published',len(times),'streams with',files[FILES['switches']]['rows'],'ordinary switches',flush=True)


if __name__=='__main__':
    main()
