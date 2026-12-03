"""Independent audit of fiscal counts, source choices, service timing and probability-cube metrics."""
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from contextlib import ExitStack
import csv
import gzip
import hashlib
import itertools
import json
import math
from pathlib import Path
import time
import numpy as np

HERE=Path(__file__).resolve().parent
OUT=HERE/'results'
CASES=(('interaction',2),('interaction',1),('main_effect',2),('stationary',2))
SEEDS=range(92400,92424)
RES=('global','staged','direct','fixed_stump','fixed_pair')
NATIVE=('root','immediate','guarded','unguarded','base')
MODES=('base','root','immediate','guarded','unguarded','bank','pooled','rolling',*RES,'truth')
GRID=np.array([-1.5,-1,-.5,-.25,-.125,0.,.125,.25,.5,1,1.5])
CUBE=np.indices((2,)*12,dtype='u1').reshape(12,-1).T
BINARY=np.array([2**i for i in reversed(range(12))])
GATE=('I','R','T','S0','S1')
WINDOWS={'full':(24,216),'stable':(24,56),'changed':(56,216),'early_changed':(56,72),'post_early':(72,216),'late':(120,216)}
NAMES=('actions','service','reviews','openings','first_service','candidates')
MARGIN={'ti':('I','T'),'tr':('R','T'),'ts0':('S0','T'),'ts1':('S1','T'),'ri':('I','R')}


def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def signal(l,t):
    if t<56 or l=='stationary':return set()
    return {0} if l=='main_effect' else {0,1}


def check(v,w):
    if isinstance(w,(bool,np.bool_)):assert int(v)==int(w),(v,w)
    elif isinstance(w,(int,np.integer)):assert int(v)==w,(v,w)
    elif isinstance(w,(float,np.floating)):assert abs(float(v)-w)<1e-9,(v,w)
    elif w is None:assert v=='',v
    else:assert v==w,(v,w)


def embedded(v,w):
    assert json.loads(v)==w,(v,w)


def tree_values(tree):
    if tree[0]==0:return set(),np.full(4096,GRID[tree[1]])
    j=tree[1];left,p=tree_values(tree[2]);right,q=tree_values(tree[3])
    return left|right|{j},np.choose(CUBE[:,j],(p,q))


def correction(st):
    if not st[0]:
        return set(),np.full(4096,GRID[st[1][0]])
    idx=np.ravel_multi_index(CUBE[:,st[0]].T,(2,)*len(st[0]))
    return set(st[0]),GRID[np.asarray(st[1])[idx]]


def account_service(table,src,arr,l,err):
    maps={}
    for typ,domain,func in [('r',src['residual_states'],correction),('n',src['native_trees'],tree_values)]:
        for i,v in enumerate(domain):
            axes,offset=func(v);grid=offset.reshape((2,)*12)
            active={j for j in axes if np.any(np.diff(grid,axis=j)!=0)}
            mixed=np.diff(np.diff(grid,axis=0),axis=1)
            maps[typ,i]=(axes,active,offset,float(np.abs(mixed).max()))
    # Independently marginalize the 1,331 original experts into their expectation
    # conditional on each bit separately. This code works in reverse cube index order.
    left,right=np.where(~np.eye(11,dtype=bool));pr=np.exp(GRID)/(1+np.exp(GRID))
    w=arr('bank_weights');by=w[:,11:].reshape(-1,12,110)
    w0=by@pr[left];w1=by@pr[right]
    bank=(w[:,:11]@pr[[5,0,1,2,3,4,6,7,8,9,10]])[:,None]+w0.sum(axis=1)[:,None]+(w1-w0)@CUBE.T
    x=2*CUBE[:,0].astype(float)-1;z=2*CUBE[:,1].astype(float)-1
    truth=np.repeat((.5+np.zeros((1,4096))),192,axis=0)
    if l!='stationary':truth[32:]=1/(1+np.exp(-(.5*x+(x*z if l=='interaction' else 0.))))
    state_ids=arr('residual_state_ids');tree_ids=arr('native_tree_ids');served=arr('a_probabilities')
    pos=arr('feature_masks')[24:];indices=(((pos[...,None]>>np.arange(12))&1)@BINARY).astype(int)
    rowmap={(r['policy'],r['window']):r for r in table};assert len(rowmap)==len(MODES)*len(WINDOWS)
    for mi,m in enumerate(MODES):
        flags=defaultdict(list);worst=[];avg=[];max_phi=[]
        for i,t in enumerate(range(24,216)):
            if m in RES:
                axes,active,v,phi=maps['r',state_ids[RES.index(m),t]]
                pred=bank[i]/(bank[i]+(1-bank[i])*np.exp(-v))
            elif m in NATIVE:
                axes,active,v,phi=maps['n',tree_ids[NATIVE.index(m),t]]
                pred=1/(1+np.exp(-v))
            else:
                axes=set();active=set();v=np.array([0.]);phi=0.
                pred=bank[i] if m=='bank' else truth[i] if m=='truth' else np.full(4096,served[mi,t,0])
            e=float(np.max(abs(pred[indices[i]]-served[mi,t])))
            err['cube_vs_original_forecasts']=max(e,err['cube_vs_original_forecasts']);assert e<2e-13
            distance=abs(pred-truth[i]);target=signal(l,t)
            f=dict(structural_pair=len(axes)==2,nominal_x=0 in axes,nominal_z=1 in axes,
                   nominal_xz={0,1}<=axes,nominal_only_xz=axes=={0,1},nominal_wrong=bool(axes-target),
                   function_x=0 in active,function_z=1 in active,function_both={0,1}<=active,
                   function_wrong=bool(active-target),function_exact_features=target==active,
                   function_only_xz=active=={0,1},nonadditive_xz=phi!=0,any_nonzero_offset=np.any(v!=0),
                   wrong_pair=len(axes)==2 and bool(axes-target),whole_probability_exact=distance.max()<=1e-12)
            for k,b in f.items():flags[k].append(b)
            avg.append(distance.mean());worst.append(distance.max());max_phi.append(phi)
        for win,(lo,hi) in WINDOWS.items():
            rec=rowmap[m,win];sl=slice(lo-24,hi-24)
            check(rec['lo'],lo);check(rec['hi'],hi);check(rec['issues'],hi-lo)
            for k,b in flags.items():
                idx=np.flatnonzero(b[sl])
                check(rec[k+'_issues'],len(idx));check(rec[k+'_censored'],not len(idx))
                check(rec['first_'+k+'_issue'],lo+int(idx[0]) if len(idx) else None)
                check(rec['first_'+k+'_delay'],int(idx[0]) if len(idx) else None)
            check(rec['max_abs_xz_offset_contrast'],max(max_phi[sl]))
            check(rec['mean_full_cube_max_abs_probability_error'],float(np.mean(worst[sl])))
            check(rec['mean_full_cube_absolute_probability_error'],float(np.mean(avg[sl])))
            check(rec['nominal_interpretation'],'bank_residual' if m in RES else 'original_tree' if m in NATIVE else 'no_fitted_tree')


def account_events(csvs,src,arr,l,err):
    key=lambda row:(row['policy'],int(row['opening']))
    openings={key(r):r for r in csvs['openings']};reviews={key(r):r for r in csvs['reviews']}
    firsts={key(r):r for r in csvs['first_service']};grouped=defaultdict(list)
    for r in csvs['candidates']:grouped[key(r)].append(r)
    service=arr('residual_state_ids');forecasts=arr('forecast_hash');masks=arr('assessment_mask');labels=arr('labels')[...,0];theta=arr('true_a')
    prob=arr('role_a_probabilities');fb=arr('released_labels')[...,0];features=arr('feature_masks')
    scores=defaultdict(list);post=defaultdict(list);lst=defaultdict(list)
    for ri,m in enumerate(RES):
        series=src['policies'][m]
        for origin in series['openings']:
            t=origin['block_id'];idx=m,t;row=openings.pop(idx);comp=grouped.pop(idx,[])
            hist=origin['history_block_ids'];known=fb[hist]>=0
            counts=int(known.sum());check(row['known_a'],counts)
            embedded(row['history_ids'],hist);check(row['history_rows'],known.size)
            check(row['positive'],int((fb[hist]==1).sum()));check(row['negative'],int((fb[hist]==0).sum()))
            for field,k in [('incumbent','incumbent_state'),('selected','selected_state'),('refit','refit_state'),('nominee','challenger_state')]:
                embedded(row[field],origin[k])
            best=None;elig=0;data=features[hist][known]
            selected_min=None;selected_counts=[]
            check(len(comp),len(origin['candidates']))
            for r,n in zip(comp,origin['candidates'],strict=True):
                ax=n['features'];bits=[(data>>j)&1 for j in ax]
                cc=np.bincount(bits[0] if len(ax)==1 else 2*bits[0]+bits[1], minlength=2**len(ax)).tolist()
                assert cc==n['cell_counts'];ok=min(cc)>=8;elig+=ok
                embedded(r['features'],ax);embedded(r['cell_counts'],cc);embedded(r['candidate'],n['state'])
                check(r['min_child'],min(cc));check(r['max_child'],max(cc));check(r['eligible'],ok);check(r['n_features'],len(ax))
                check(r['true_axes'],set(ax)==signal(l,t))
                chosen=n['state'] is not None and n['state']==origin['challenger_state'];check(r['selected'],chosen)
                if chosen:selected_min=min(cc);selected_counts=cc
                for a,b in [('historical_data_loss','data_loss'),('offset_penalty','penalty'),('penalized_objective','objective')]:check(r[a],n[b])
                if ok:
                    x=(n['objective'],len(ax),tuple(ax),n['state'])
                    if best is None or x[:3]<best[:3]:best=x
            assert (best[3] if best else None)==origin['challenger_state']
            check(row['eligible'],elig);check(row['ineligible'],len(comp)-elig);check(row['attempted'],len(comp))
            check(row['nominee_min_child'],selected_min);embedded(row['nominee_cell_counts'],selected_counts)
            check(row['nominee_penalized_objective'],best[0] if best else None)
            check(row['refit_penalized_objective'],(origin['refit'] or {}).get('objective'))
            scores[m].append(row)
        for rec in series['reviews']:
            t=rec['origin'];row=reviews.pop((m,t));ids=rec['issued_issue_ids']
            original={f:{} for f in ('held','expected','released')};lookup=rec['role_states']
            for role,st in lookup.items():
                a=prob[ri,GATE.index(role),ids];z=-np.log1p(-a);o=-np.log(a);h=masks[ids];y=labels[ids];truth=theta[ids]
                per=np.where(y==0,z,o)
                for tag,v in [('held',per[h].sum()),('expected',((1-truth)*z+truth*o)[h].sum()),('released',per[~h].sum())]:
                    original[tag][role]=v
                e=abs(original['released'][role]-rec['role_losses'][role]);err['released_role_loss']=max(err['released_role_loss'],e)
            for f,values in original.items():
                for role in GATE:check(row[f+'_loss_'+role],values.get(role))
                for k,(a,b) in MARGIN.items():check(row[f+'_'+k],values[a]-values[b] if b in values and a in values else None)
            for role in GATE:embedded(row['state_'+role],lookup.get(role))
            for k in ('reason','decision_role','installed_role'):check(row[k],rec[k])
            check(row['terminal'],rec['terminal']);check(row['effective_issue'],rec['effective_issue']);embedded(row['vetoes'],rec['vetoes'])
            proposal=lookup.get('T')
            check(row['direct_global_pair'],proposal is not None and len(proposal[0])==2 and not lookup['I'][0])
            check(row['true_pair_proposal'],proposal is not None and proposal[0]==[0,1])
            check(row['nested_only_veto'],bool(rec['vetoes']) and 'ti' not in rec['vetoes'] and rec['reason']=='four_releases')
            check(row['components_only_veto'],bool(rec['vetoes']) and set(rec['vetoes'])<=set(('ts0','ts1')) and rec['reason']=='four_releases')
            for k in ('ti','tr','ts0','ts1'):check(row['veto_'+k],k in rec['vetoes'])
            check(row['veto_ri'],rec['reason']=='four_releases' and rec['gains']['ri']<math.log(20))
            check(row['held_n'],int(masks[ids].sum()));check(row['known_a'],int((~masks[ids]).sum()));check(row['issued_n'],masks[ids].size)
            post[m].append(row)
        for rec in series['first_service']:
            t=rec['effective_issue'];r=firsts.pop((m,rec['review_origin']));st=src['residual_states'][service[ri,t]]
            assert st==rec['state'];embedded(r['state'],st);embedded(r['features'],st[0]);embedded(r['offset_indices'],st[1])
            check(r['forecast_hash'],forecasts[MODES.index(m),t].tobytes().hex());check(r['effective_issue'],t)
            check(r['wrong_feature'],bool(set(st[0])-signal(l,t)));check(r['nominal_true_pair'],st[0]==[0,1])
            for k in ('decision_role','installed_role','source'):check(r[k],rec.get(k))
            lst[m].append(r)
    assert not any((openings,reviews,firsts,grouped))
    for r in csvs['actions']:
        m=r['policy'];lo,hi=WINDOWS[r['window']]
        rank=[s for s in scores[m] if lo<=int(s['opening'])<hi];review=[s for s in post[m] if lo<=int(s['opening'])<hi];serve=[s for s in lst[m] if lo<=int(s['effective_issue'])<hi]
        check(r['issues'],hi-lo);check(r['openings'],len(rank));check(r['reviews'],len(review));check(r['first_services'],len(serve))
        check(r['immediate_services'],sum(s['source']=='immediate' for s in serve))
        for k in ('eligible','ineligible','attempted'):check(r[k+'_candidates'],sum(int(s[k]) for s in rank))
        for k in ('terminal','structural_proposal','direct_global_pair','true_pair_proposal','nested_only_veto','components_only_veto','installed_wrong_feature',*('veto_'+k for k in MARGIN)):
            check(r[k],sum(int(s[k]) for s in review))
        check(r['ordinary'],len(review)-sum(int(s['terminal']) for s in review))
        for role in ('I','R','T','censored'):
            check(r['decided_'+role],sum(s['decision_role']==role for s in review))
            check(r['installed_'+role],sum(s['installed_role']==role for s in review))


def displayed(actions,service,reviews):
    a=defaultdict(Counter);v=defaultdict(list);g=defaultdict(list)
    for r in actions:
        if r['window']=='full':
            c=a[r['law'],int(r['delay']),r['policy']]
            for k in r:
                if k not in ('law','delay','seed','policy','window'):c[k]+=int(r[k])
    for r in service:
        if r['window']=='changed':v[r['law'],int(r['delay']),r['policy']].append(r)
    for r in reviews:g[r['law'],int(r['delay']),r['policy']].append(r)
    exp=[[] for _ in range(5)]
    for l,d in CASES:
        for m in ('staged','direct'):
            c=a[l,d,m];fs=('reviews','structural_proposal','direct_global_pair','installed_T','installed_R','decided_I','terminal','installed_wrong_feature')
            exp[0].append([l,d,m,*[c[f] for f in fs]])
        rr=[r for r in g[l,d,'direct'] if r['reason']=='four_releases' and int(r['direct_global_pair'])]
        exp[1].append([l,d,len(rr),*[sum(int(r[k]) for r in rr) for k in ('veto_ti','veto_tr','veto_ts0','veto_ts1','nested_only_veto','components_only_veto')]])
        for m in ('staged','direct','fixed_pair'):
            rs=v[l,d,m];e=[int(q['first_nonadditive_xz_delay']) for q in rs if q['first_nonadditive_xz_delay']]
            fs=('issues','nominal_only_xz_issues','function_only_xz_issues','nonadditive_xz_issues','wrong_pair_issues','whole_probability_exact_issues')
            exp[2].append([l,d,m,*[sum(int(q[k]) for q in rs) for k in fs],f'{len(e)}/24',f'{np.mean(e):.2f}' if e else '—'])
    for m in ('truth','base','rolling','pooled','root','immediate','guarded','unguarded','bank','global','staged','direct','fixed_stump','fixed_pair'):
        rs=v['interaction',2,m]
        exp[3].append([m,sum(int(q['whole_probability_exact_issues']) for q in rs),
                       *[f'{sum(float(q[k]) for q in rs)/24:.5f}' for k in ('mean_full_cube_absolute_probability_error','mean_full_cube_max_abs_probability_error')]])
    for m in RES:
        c=a['interaction',2,m];xs=g['interaction',2,m];mins=[int(z['nominee_min_child']) for z in xs if z['nominee_min_child']]
        exp[4].append([m,c['openings'],c['attempted_candidates'],c['eligible_candidates'],c['ineligible_candidates'],min(mins) if mins else '—',c['first_services']])
    content=(OUT/'structure.md').read_text().splitlines()
    got=[]
    for line in content:
        if line.startswith('| ---'):got.append([])
        elif line.startswith('|') and (got and got[-1] is not None):
            if line.startswith(('| Law |','| Class |','| Policy |')):continue
            got[-1].append([col.strip() for col in line[1:-1].split('|')])
    assert len(got)==len(exp)
    for aa,bb in zip(got,exp):
        assert aa==[[str(v) for v in row] for row in bb],(aa,bb)
    return sum(map(len,exp))


def verify_stream(args):
    l,d,s,source,paths=args;err=Counter()
    with gzip.open(paths,'rt') as p:tbl=json.load(p)
    ev=json.loads(source)
    with np.load(OUT/f'{l}_d{d}.npz') as z:
        read=lambda k:z[f'seed_{s}_{k}']
        account_service(tbl['service'],ev,read,l,err)
        account_events(tbl,ev,read,l,err)
    return (l,d,s),dict(err)


def main():
    import tempfile
    tic=time.perf_counter()
    frequencies=Counter();err=Counter();report_data=defaultdict(list);checked=[]
    paths={k:OUT/('structure_'+k+('.csv' if k in ('service','actions') else '.csv.gz')) for k in NAMES}
    with tempfile.TemporaryDirectory(dir=OUT) as temp, ExitStack() as stack, ProcessPoolExecutor(max_workers=3) as pool:
        readers={}
        by_seed=lambda r:(r['law'],int(r['delay']),int(r['seed']))
        for k,path in paths.items():
            fp=(gzip.open if path.name.endswith('.gz') else open)(path,'rt',newline='')
            readers[k]=itertools.groupby(csv.DictReader(stack.enter_context(fp)),by_seed)
        for l,d in CASES:
            tasks=[]
            with gzip.open(OUT/f'{l}_d{d}.jsonl.gz','rt') as orig:
                for s,source in zip(SEEDS,orig,strict=True):
                    records={}
                    for k,groups in readers.items():
                        idx,rows=next(groups);assert idx==(l,d,s),(k,idx,(l,d,s))
                        records[k]=list(rows);frequencies[k]+=len(records[k])
                        if k in ('actions','service','reviews'):
                            report_data[k].extend(records[k])
                    tmp=Path(temp)/f'{s}.json.gz'
                    with gzip.open(tmp,'wt',compresslevel=1) as x:json.dump(records,x,separators=(',',':'))
                    tasks.append((l,d,s,source,tmp))
            for key,scale in pool.map(verify_stream,tasks):
                checked.append(key)
                for k,v in scale.items():err[k]=max(err[k],v)
            print(l,d,'structural rows verified',flush=True)
        for r in readers.values():assert next(r,None) is None
    n=displayed(report_data['actions'],report_data['service'],report_data['reviews'])
    sources={str(p.name):sha(p) for p in (HERE/'structure.py',HERE/'verify_structure.py',OUT/'controlled.json')}
    receipts={'status':'PASS','streams':len(checked),'rows':dict(frequencies),'displayed_mechanism_rows':n,
              'maximum_absolute_error':dict(err),'sources':sources,
              'exports':{p.name:sha(p) for p in [*paths.values(),OUT/'structure.md']},
              'scope':'Independent original-level checks for every candidate support and archived selection, review/three-way forward role prices and all nested thresholds, service states and phase denominators. Reverse binary cube order independently recomputes every one of 4096 potential input patterns per scored issue for each policy, compares originally issued probabilities, topology and probability recovery, all first dates and censoring, plus all display rows.'}
    (OUT/'structure_verification.json').write_text(json.dumps(receipts,indent=2)+'\n')
    print('PASS',n,'display rows and',dict(frequencies),'elapsed',time.perf_counter()-tic,flush=True)


if __name__=='__main__':
    main()
