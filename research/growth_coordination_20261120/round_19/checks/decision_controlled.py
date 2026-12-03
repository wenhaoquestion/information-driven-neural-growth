"""Attribute changes in original Round 19 six-hour schedules to hour and direction choices."""
import argparse
from collections import defaultdict
import csv
import gzip
from hashlib import file_digest,sha256
import io
from itertools import combinations,product
import json
from pathlib import Path

import numpy as np
from decision_attribution import sharp_bounds

HERE=Path(__file__).resolve().parent
DATA=HERE.parent/'prototype/results'
WINDOWS=dict(full=(24,216),stable=(24,56),changed=(56,216),early=(56,72),late=(72,216))
KEYS=('root_hours_root_direction','growing_hours_root_direction','root_hours_growing_direction',
      'growing_hours_growing_direction','timing','direction','total')
MEASURES=('observed','truth','root_forecast','growing_forecast')


def digest(p):
    with p.open('rb') as f:return file_digest(f,'sha256').hexdigest()


def tie_ranks(blocks,hours):
    rank=np.empty((len(blocks),hours,2),dtype='i4')
    for t,block in enumerate(blocks):
        entries=sorted((sha256(f'R19-synthetic|{block}|{h}|{card}'.encode()).digest(),h,d)
                       for h in range(hours) for d,card in enumerate(('N','S')))
        for k,(_,h,d) in enumerate(entries):rank[t,h,d]=k
    return rank


def select(p,ranks,budget):
    a,b=p[:,:,0],p[:,:,1]
    direction=((b>a)|((b==a)&(ranks[:,:,1]<ranks[:,:,0]))).astype(np.int8)
    v=np.take_along_axis(p,direction[:,:,None],axis=2)[:,:,0]
    rk=np.take_along_axis(ranks,direction[:,:,None],axis=2)[:,:,0]
    order=np.lexsort((rk,-v),axis=1)
    chosen=order[:,:budget]
    hmask=np.zeros(v.shape,bool);np.put_along_axis(hmask,chosen,True,axis=1)
    cutoff=np.zeros(len(v),dtype=bool)
    if 0<budget<v.shape[1]:
        scores=np.take_along_axis(v,order,axis=1)
        cutoff=scores[:,budget-1]==scores[:,budget]
    slots=2*chosen+np.take_along_axis(direction,chosen,axis=1)
    return hmask,direction,slots,(a==b).sum(axis=1),cutoff


def hit_values(q,busy):
    return q[:,:,1:3]+q[:,:,3,None] if busy else q[:,:,1:3]


def paired(values,gh,rh,gd,rd):
    g=np.take_along_axis(values,gd[:,:,None],axis=2)[:,:,0]
    r=np.take_along_axis(values,rd[:,:,None],axis=2)[:,:,0]
    rr=(rh*r).sum(axis=1,dtype=float);gr=(gh*r).sum(axis=1,dtype=float);rg=(rh*g).sum(axis=1,dtype=float);gg=(gh*g).sum(axis=1,dtype=float)
    timing=((gr-rr)+(gg-rg))*.5
    direction=((rg-rr)+(gg-gr))*.5
    total=gg-rr
    arr=np.stack((rr,gr,rg,gg,timing,direction,total),axis=1)
    assert np.allclose(total,timing+direction,atol=3e-13,rtol=0.)
    return arr


def fixture():
    # Fully enumerate four-state outcomes on a three-hour issue with disjoint and shared selections.
    blocks=[24];nh=3;k=2;ranks=tie_ranks(blocks,nh)
    g=np.array([[[.15,.70,.10,.05],[.3,.15,.45,.1],[.4,.10,.10,.40]]])
    r=np.array([[[.4,.10,.45,.05],[.35,.25,.10,.3],[.20,.35,.35,.10]]])
    truth=np.array([[[.12,.51,.24,.13],[.22,.31,.39,.08],[.27,.17,.33,.23]]])
    largest=0.;cases=0
    for busy in (True,False):
        gp,rp=hit_values(g,busy),hit_values(r,busy)
        gh,gd,gs,*_=select(gp,ranks,k);rh,rd,rs,*_=select(rp,ranks,k)
        for policies,values in ((gs,gp),(rs,rp)):
            feasible=[tuple(2*h+d for h,d in zip(hours,ds)) for hours in combinations(range(nh),k) for ds in product(range(2),repeat=k)]
            scores=values.reshape(-1);best=max(sum(scores[i] for i in s) for s in feasible)
            assert abs(scores[policies].sum()-best)<1e-12
        expected=np.zeros(len(KEYS));direct=paired(hit_values(truth,busy),gh,rh,gd,rd)[0]
        for states in product(range(4),repeat=nh):
            obs=np.eye(4,dtype=int)[np.array(states)][None,:,:]
            utility=paired(hit_values(obs,busy),gh,rh,gd,rd)[0]
            north=obs[:,:,1]+obs[:,:,3];south=obs[:,:,2]+obs[:,:,3]
            args=[(gh[0,i],rh[0,i],int(gd[0,i]),int(rd[0,i]),int(north[0,i]),int(south[0,i])) for i in range(nh)]
            bounds=sharp_bounds(args,exclusive=not busy)
            assert bounds['lower']==bounds['upper']==bounds['complete_pairs']
            assert np.array_equal(utility[-3:],list(bounds['lower'].values()))
            w=np.prod([truth[0,i,state] for i,state in enumerate(states)]);expected+=w*utility;cases+=1
        largest=max(largest,float(np.max(abs(expected-direct))))
    assert largest<1e-13
    return dict(exhaustive_joint_outcomes_checked=cases,goals=['exclusive','ordinary_busy'],budget=k,
                largest_expected_hit_error=largest,common_helper_verified=True)


SCHEMES={'exclusive':0,'busy':2}
COUNTS=('growing_direction_ties','root_direction_ties','growing_cutoff_tied','root_cutoff_tied',
        'hour_set_changes','direction_changes_on_shared','direction_disagreement_all_hours','common_hours',
        'growing_north','root_north','growing_hour_root_north','root_hour_growing_north')
ARM_ORDER=('base','warm_root','warm_tree','topology','immediate','conditional','root','marginal','marginal_root',
           'bank','named','product','truth')
LAWS=('hetero','uniform','interaction','volume','stationary')
SEEDS=tuple(range(91900,91924))


def read_arrays(archive,meta):
    out={}
    for name in ('probabilities','true_probabilities','labels','valid','label_states','complete'):
        v=archive[f"seed_{meta['seed']}_{name}"]
        assert sha256(np.ascontiguousarray(v).view('u1')).hexdigest()==meta['array_sha256'][name]
        out[name]=v
    return out


def check_seed(data,assignments,seed,law,rank,writer,receipt):
    native=data['probabilities'];assert native.shape==(2,13,216,64,4)
    truth=data['true_probabilities'][24:];labels=data['labels'][24:];state=data['label_states'][24:]
    assert labels.shape==(192,64,2) and data['valid'][24:].all() and data['complete'][24:].all()
    assert np.array_equal(state,labels[...,0]+2*labels[...,1])
    assert all(np.array_equal(native[ci,ARM_ORDER.index('truth'),24:],truth) for ci in range(2))
    observed=np.eye(4)[state]
    assert assignments.shape==(2,13,3,192,6)
    seed_rows=[]
    for ci,d in enumerate((2,1)):
        gj=native[ci,ARM_ORDER.index('conditional'),24:];rj=native[ci,ARM_ORDER.index('root'),24:]
        assert np.allclose(gj.sum(axis=2),1,atol=1e-14,rtol=0.) and np.allclose(rj.sum(axis=2),1,atol=1e-14,rtol=0.)
        for goal,si in SCHEMES.items():
            busy=goal=='busy';gv=hit_values(gj,busy);rv=hit_values(rj,busy)
            gh,gd,gs,gti,gcut=select(gv,rank,6);rh,rd,rs,rti,rcut=select(rv,rank,6)
            for sel,mode in ((gs,'conditional'),(rs,'root')):
                assert np.array_equal(sel,assignments[ci,ARM_ORDER.index(mode),si]),(seed,law,d,goal,mode)
                receipt['original_schedules_verified']+=len(sel)
            # Hours retain their original rank in each hybrid.
            gr=2*(gs//2)+np.take_along_axis(rd,gs//2,axis=1)
            rg=2*(rs//2)+np.take_along_axis(gd,rs//2,axis=1)
            ob=hit_values(observed,busy);tr=hit_values(truth,busy)
            metrics={}
            for kind,v in zip(MEASURES,(ob,tr,rv,gv),strict=True):
                m=paired(v,gh,rh,gd,rd);metrics[kind]=m
                for ix,hybrid in enumerate((rs,gr,rg,gs)):
                    by_slots=np.take_along_axis(v.reshape(192,128),hybrid,axis=1).sum(axis=1)
                    assert np.allclose(by_slots,m[:,ix],atol=1e-13,rtol=0.)
                e=float(np.max(abs(m[:,-1]-m[:,-3]-m[:,-2])))
                receipt['max_additive_error_hits_per_issue']=max(e,receipt['max_additive_error_hits_per_issue'])
            counts=np.stack((gti,rti,gcut,rcut,(gh&~rh).sum(axis=1),(gh&rh&(gd!=rd)).sum(axis=1),
                (gd!=rd).sum(axis=1),(gh&rh).sum(axis=1),(gh&(gd==0)).sum(axis=1),(rh&(rd==0)).sum(axis=1),
                (gh&(rd==0)).sum(axis=1),(rh&(gd==0)).sum(axis=1)),axis=1)
            for j in range(192):
                common=(law,seed,d,goal,j+24)
                slot_lists=(' '.join(map(str,z[j])) for z in (rs,gr,rg,gs))
                direction_rules=(np.packbits(z[j],bitorder='little').tobytes().hex() for z in (rd,gd))
                writer.writerow((*common,*slot_lists,*direction_rules,*counts[j],*(x for k in MEASURES for x in metrics[k][j])))
            for window,(start,end) in WINDOWS.items():
                s=slice(start-24,end-24);n=end-start
                row=dict(law=law,seed=seed,delay=d,goal=goal,window=window,issues=n,intended=n*64,shifts=n*6)
                row.update(zip(COUNTS,map(int,counts[s].sum(axis=0)),strict=True))
                for kind in MEASURES:row.update(zip((kind+'_'+k for k in KEYS),metrics[kind][s].sum(axis=0),strict=True))
                seed_rows.append(row)
            receipt['compared_issues']+=192
    return seed_rows


def aggregate(rows):
    groups=defaultdict(list)
    for r in rows:groups[r['law'],r['delay'],r['goal'],r['window']].append(r)
    out=[]
    for (law,d,goal,window),gg in groups.items():
        assert sorted(x['seed'] for x in gg)==list(SEEDS)
        row=dict(law=law,delay=d,goal=goal,window=window,n=len(gg),shifts_per_seed=gg[0]['shifts'])
        for name in (*COUNTS,*(kind+'_'+k for kind in MEASURES for k in KEYS)):
            a=np.array([r[name] for r in gg]);mean=float(a.mean());row[name+'_mean']=mean
            if name.endswith(('_timing','_direction','_total')) and name not in COUNTS and not name.endswith(('_root_direction','_growing_direction')):
                hw=float(1.96*a.std(ddof=1)/np.sqrt(len(a)))
                row[name+'_lo']=mean-hw;row[name+'_hi']=mean+hw
                for key,ix in (('lower',a < -1e-8),('tied',abs(a)<=1e-8),('higher',a>1e-8)):
                    row[name+'_'+key]=int(ix.sum())
        out.append(row)
    return out


def write_csv(path,rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)


def verify_exported_decisions(rows,receipt):
    source=DATA/'seed_decisions.csv'
    ours={(r['law'],r['seed'],r['delay'],r['goal'],r['window']):r for r in rows}
    n=0;worst=0.
    with source.open(newline='') as f:
        for r in csv.DictReader(f):
            policy=r['policy'];goal=r['schedule']
            if policy not in ('conditional','root') or goal not in SCHEMES:continue
            o=ours[r['law'],int(r['seed']),int(r['delay']),goal,r['window']]
            mode='growing' if policy=='conditional' else 'root'
            side=mode+'_hours_'+mode+'_direction'
            assert int(r['slots'])==o['shifts'] and int(r['hits'])==o['observed_'+side]
            e=abs(float(r['expected_hits'])-o['truth_'+side]);worst=max(worst,e)
            assert e<1e-9 and int(r['north'])==o[mode+'_north']
            assert int(r['direction_ties'])==o[mode+'_direction_ties']
            assert int(r['cutoff_tied_panels'])==o[mode+'_cutoff_tied']
            if policy=='conditional':
                assert int(r['different_selected_hours'])==o['hour_set_changes']
                assert int(r['flipped_direction'])==o['direction_changes_on_shared']
            n+=1
    assert n==2*len(rows)
    receipt['original_seed_window_rows_verified']=n
    receipt['original_hit_tallies_max_expected_discrepancy']=worst
    receipt['seed_decisions_sha256']=digest(source)


def report(means):
    table={(r['law'],r['delay'],r['goal'],r['window']):r for r in means}
    p=table['hetero',2,'exclusive','full']
    def interval(r,k):
        return f"{r[k+'_mean']:+.2f} [{r[k+'_lo']:+.2f}, {r[k+'_hi']:+.2f}]"
    sections=[
        '# Which hours and directions accounted for changes in coverage?', '',
        f"On the heterogeneous synthetic law with two-block feedback, the conditional tree averaged {p['observed_growing_hours_growing_direction_mean']:.2f} exclusive hits against {p['observed_root_hours_root_direction_mean']:.2f} from root-only refits over 1,152 assignments per seed. Their paired difference was **{interval(p,'observed_total')} hits**. The contribution from changing hours was {interval(p,'observed_timing')}, and the contribution from changing direction was {interval(p,'observed_direction')}. Each interval describes variation across 24 paired seeds. [Seed totals](decision_controlled.seeds.csv) · [Intervals](decision_controlled.means.csv)", '',
        f"Under the known generating probabilities on those same assignments, changing hours contributed {interval(p,'truth_timing')} expected hits and changing direction contributed {interval(p,'truth_direction')}, for {interval(p,'truth_total')} combined. Holding directions to the root rule while switching to the growing tree’s hours gave {p['truth_growing_hours_root_direction_mean']:.2f} expected hits. Holding hours to the root set while adopting the growing direction rule gave {p['truth_root_hours_growing_direction_mean']:.2f}. The tree replaced {p['hour_set_changes_mean']:.2f} of the root assignments’ hours per seed, on average, and flipped direction on {p['direction_changes_on_shared_mean']:.2f} shared hours. The direction contribution also values changes of direction on the two hybrid schedules. [All issued and hybrid selections](decision_controlled.issues.csv.gz)", '',
    ]
    sections.extend([f"All {p['observed_total_higher']} seeds gained observed exclusive hits, and all {p['truth_total_higher']} gained in true expectation. Scoring both plans and both hybrids under the growing forecast gave a predicted lift of {p['growing_forecast_total_mean']:+.2f} hits ({p['growing_forecast_timing_mean']:+.2f} timing, {p['growing_forecast_direction_mean']:+.2f} direction). The root forecast assigned {p['root_forecast_total_mean']:+.2f} to the same change ({p['root_forecast_timing_mean']:+.2f} timing, {p['root_forecast_direction_mean']:+.2f} direction). At the six-hour cutoff the growing tree encountered ties on an average {p['growing_cutoff_tied_mean']:.2f} of 192 issues and the root on {p['root_cutoff_tied_mean']:.2f}; both used the registered SHA tie ordering. [Forecast-specific utilities and tie counts](decision_controlled.means.csv)", ''])
    labels={'hetero':'Heterogeneous','uniform':'Uniform','interaction':'Interaction','volume':'Volume','stationary':'Stationary'}
    for goal,title in [('exclusive','Exclusive busy-direction hits'),('busy','Ordinary busy-direction hits')]:
        sections.extend(['## '+title,'',
            ('Positive differences favor growth. Values are mean cumulative changes per seed across 192 panels, with six choices among 64 hours per panel. Expected hits use the generating law. ' if goal=='exclusive' else 'These schedules rank the two marginal busy probabilities on every original issue. A selected busy direction can earn a hit when both directions are busy. ')+'[All components and paired seed intervals](decision_controlled.means.csv)','',
            '| Law | Delay | Observed timing | Observed direction | Observed total [95% interval] | Expected timing | Expected direction | Expected total [95% interval] |',
            '| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |'])
        for law in LAWS:
            for delay in (2,1):
                r=table[law,delay,goal,'full']
                sections.append(f"| {labels[law]} | {delay} | {r['observed_timing_mean']:+.2f} | {r['observed_direction_mean']:+.2f} | {interval(r,'observed_total')} | {r['truth_timing_mean']:+.2f} | {r['truth_direction_mean']:+.2f} | {interval(r,'truth_total')} |")
        sections.append('')
    sections.extend(['## What the decomposition holds fixed','',
        'For each original issue, the two tree forecasts determine a set of six hours and a preferred direction on all 64 hours. Cross the hour set of either tree with the direction rule of either tree. The timing component averages the difference from changing hours under each of the two fixed direction rules. The direction component averages the difference from changing direction on each of the two fixed hour sets. Together these equal the growing tree’s hit total minus the root’s. For observed binary outcomes they can take half-hit values. The two mixed choices are hypothetical assignments computed on the original panel. [Registered identity](decision_attribution.md) · [Schedule protocol](../prototype/PROTOCOL.md)','',
        'The issue ledger preserves both original and both hybrid six-assignment lists, every preferred direction, tie counts, and all four utilities under realized outcomes, the known truth, and each model’s forecast. Each directed assignment is twice the hour index plus 0 for north or 1 for south. The 64 direction bits use little-endian order within each byte and 1 for south. Per-seed totals cover full, stable, changed, early and late periods. The interval is the paired seed mean ±1.96 sample standard errors. Since every direction label in the simulation is present, the two sharp completion bounds for each observed component equal its realized value. [Issued schedules and utilities](decision_controlled.issues.csv.gz) · [Seed totals by phase](decision_controlled.seeds.csv)','',
        'The checker reproduced all 184,320 original six-assignment schedules and checked direction/cutoff ties and observed and expected totals on all 4,800 original seed-window-policy records. Its fixture independently enumerated all joint outcomes on three hours, matched the frozen half-hit identity, and recovered the direct probability expectation to machine precision. [Audit receipt and source hashes](decision_controlled.json) · [Fixture](decision_controlled.fixture.json) · [Runnable checker](decision_controlled.py) · [Original decision export](../prototype/results/seed_decisions.csv)',''])
    (HERE/'decision_controlled.md').write_text('\n'.join(sections))


def run_archive():
    path=DATA/'controlled.json';manifest=json.loads(path.read_text())
    assert digest(path)==json.loads((DATA/'runtime.json').read_text())['controlled_sha256']
    assert tuple(manifest['laws'])==LAWS and tuple(manifest['seeds'])==SEEDS and tuple(manifest['delays'])==(2,1)
    assert tuple(manifest['policies'])==ARM_ORDER
    issued=DATA/'issued_schedules.npz';rank=tie_ranks(range(24,216),64)
    receipt=dict(manifest_sha256=digest(path),issued_schedules_sha256=digest(issued),law_archives={},
                 max_additive_error_hits_per_issue=0.,original_schedules_verified=0,compared_issues=0,
                 protocol_sha256=digest(HERE/'decision_attribution.md'),helper_sha256=digest(HERE/'decision_attribution.py'),
                 checker_sha256=digest(Path(__file__)))
    rows=[];out=HERE/'decision_controlled.issues.csv.gz'
    with np.load(issued,allow_pickle=False) as original,out.open('wb') as raw,gzip.GzipFile(filename='',fileobj=raw,mode='wb',mtime=0) as gz,io.TextIOWrapper(gz,newline='') as f:
        w=csv.writer(f);w.writerow(('law','seed','delay','goal','issue',*KEYS[:4],'root_direction_bits_little_endian_hex',
            'growing_direction_bits_little_endian_hex',*COUNTS,*(m+'_'+k for m in MEASURES for k in KEYS)))
        for law in LAWS:
            spec=manifest['conditions'][law];p=DATA/spec['archive']
            assert digest(p)==manifest['ledgers'][p.name];receipt['law_archives'][p.name]=manifest['ledgers'][p.name]
            with np.load(p,allow_pickle=False) as archive:
                for meta in spec['seeds']:
                    a=original[f"{law}_{meta['seed']}_assignments"]
                    rows.extend(check_seed(read_arrays(archive,meta),a,meta['seed'],law,rank,w,receipt))
            print(law,'verified',flush=True)
    assert receipt['compared_issues']==5*24*2*2*192 and receipt['original_schedules_verified']==2*receipt['compared_issues']
    verify_exported_decisions(rows,receipt)
    total=aggregate(rows);write_csv(HERE/'decision_controlled.seeds.csv',rows);write_csv(HERE/'decision_controlled.means.csv',total)
    with gzip.open(out,'rt',newline='') as opened:assert sum(1 for _ in csv.DictReader(opened))==receipt['compared_issues']
    receipt['outputs']={k:digest(HERE/k) for k in ('decision_controlled.issues.csv.gz','decision_controlled.seeds.csv','decision_controlled.means.csv','decision_controlled.fixture.json')}
    receipt['scored_hours_per_clock_including_both_goals_as_separate_comparisons']=receipt['compared_issues']*64//2
    receipt['bounds']='All archived north and south labels valid. Observed timing, direction, and total each equal both their own sharp endpoints on every issue.'
    (HERE/'decision_controlled.json').write_text(json.dumps(receipt,indent=2)+'\n')
    report(total)
    print(json.dumps(receipt))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--fixture',action='store_true')
    if parser.parse_args().fixture:
        fx=fixture();(HERE/'decision_controlled.fixture.json').write_text(json.dumps(fx,indent=2)+'\n');print(fx)
    else:run_archive()
