"""Independent occurrence, eligibility, price and first-service reader for the R22 structural exports."""
import csv
import gzip
import hashlib
import itertools
import json
from collections import Counter
from contextlib import ExitStack
from functools import lru_cache
from pathlib import Path

import numpy as np

OUT=Path(__file__).resolve().parent/'results'
WINS={'full':(24,216),'stable':(24,56),'changed':(56,216),'phase_one':(56,120),'phase_two':(120,216),'early_phase_one':(56,72),'early_phase_two':(120,136),'transient_after':(72,216)}
MATCHED=('unguarded','guarded','unguarded_no_fallback','guarded_no_fallback')
MET=('known_a','held_a','held_a_zero','held_a_one','latent_a','expected_held_a','expected_a','latent_joint','expected_joint','complete_a','held_a_known_b')
N=Counter();MAX=Counter()
FILES={'service':'structure_service.csv','search':'structure_search.csv','review':'structure_reviews.csv.gz','first':'structure_first_service.csv.gz',
       'rank':'structure_rankings.csv.gz','stage':'structure_stages.csv.gz'}


def hashfile(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def field(row,k,v):
    orig=row[k]
    if v is None:assert orig=='',(k,orig)
    elif isinstance(v,str):assert orig==v,(k,orig,v)
    elif isinstance(v,(float,np.floating)):
        err=abs(float(orig)-float(v));assert err<1e-8,(k,orig,v)
        MAX[k]=max(MAX[k],err)
    else:assert int(orig)==int(v),(k,orig,v)


def fields(row,vals):
    for k,v in vals.items():field(row,k,v)


def marginal_losses(joint,meter,states,true_m,truth,marked,known):
    # One scalar score per possible binary outcome; evaluate or integrate against true_m.
    grid=-np.log(np.stack((1-meter,meter),axis=-1));bit=states%2
    loss=np.take_along_axis(grid,bit[...,None],-1)[...,0]
    risk=(grid*np.stack((1-true_m,true_m),axis=-1)).sum(-1)
    j=-np.log(joint);latent=np.take_along_axis(j,states[...,None],-1)[...,0]
    mask=lambda v,u:np.where(u,v,0.).sum(-1)
    valid=known[...,0]>=0
    return np.stack([mask(loss,valid),mask(loss,marked),mask(loss,marked&(bit==0)),mask(loss,marked&(bit==1)),loss.sum(-1),
         mask(risk,marked),risk.sum(-1),latent.sum(-1),(j*truth).sum((-1,-2)),mask(loss,(known>=0).all(-1)),mask(loss,marked&(known[...,1]>=0))],axis=-1)


def detail(tree,roles,law,phase):
    pred=set()
    def size(n):
        if n[0]==0:return 1
        pred.add(n[1]);return size(n[2])+size(n[3])
    sz=size(tree);varies=phase>0 and (law=='persistent' or law=='transient' and phase==1 or law=='common_subgroup' and phase==3)
    truth={roles['X']} if varies else set()
    axes=sorted(truth|pred);tab={};sse=0.
    for x in itertools.product((0,1),repeat=len(axes)):
        q=dict(zip(axes,x));node=tree
        while node[0]==1:node=node[2+q[node[1]]]
        val=(-1.5,-1,-.5,-.25,-.125,0,.125,.25,.5,1,1.5)[node[1]]
        tar=2*q[roles['X']]-1 if varies else int(phase>0 and law in ('common','common_subgroup'))
        if law=='common_subgroup' and phase==3:tar=.75+.75*tar
        tab[x]=val;sse+=(val-tar)**2
    active={j for i,j in enumerate(axes) if any(v!=tab[x[:i]+(1-x[i],)+x[i+1:]] for x,v in tab.items())}
    return sz,bool(truth&active),bool(active-truth),bool(truth&pred),bool(pred-truth),sse/len(tab),sse==0


def split_locations(tree,feature,known,disc):
    # At depth two no further split is legal. For each other leaf check both 0 and 1 in both support sets.
    result=np.zeros(3,int)
    def visit(node,reach,path):
        if len(path)>=2:return
        if node[0]==1:
            j=node[1]
            visit(node[2],reach & ~feature[:,j],path+(j,));visit(node[3],reach & feature[:,j],path+(j,));return
        legal=np.array([i not in path for i in range(feature.shape[1])])
        result[0]+=legal.sum()
        for slot,labels in ((1,known),(2,disc)):
            picked=feature[reach&labels]
            result[slot]+=(legal & picked.any(axis=0) & (~picked).any(axis=0)).sum()
    visit(tree,np.ones(len(known),bool),())
    return tuple(int(k) for k in result)


def as_tuple(t):
    if t is None or t[0]==0:return tuple(t) if t is not None else None
    return (1,t[1],as_tuple(t[2]),as_tuple(t[3]))


@lru_cache(None)
def tie(t,i):return hashlib.sha256(f'R19-synthetic|{t}|{i}|N'.encode()).digest()


def pick(a,t):return sorted(range(64),key=lambda i:(-a[i],tie(t,i),i))[:6]


def first(v):
    where=np.flatnonzero(v);return int(where[0]) if len(where) else None


def verify(rec,get,readers,man):
    law,sc,seed=rec['law'],rec['scenario'],rec['seed'];cat=rec['tree_catalog'];lookup={as_tuple(t):i for i,t in enumerate(cat)}
    p=get('probabilities');meter=get('a_probabilities');truth=get('true_probabilities');true_m=get('true_a');y=get('label_states').astype(int)
    marked=get('assessment_mask');known=get('released_labels');tid=get('tree_ids')
    mask=get('feature_masks');x=((mask[...,None]>>np.arange(12))&1).astype(bool)
    sprob=get('shadow_probabilities');sa=get('shadow_a_probabilities');parent=get('parent_probabilities');pa=get('parent_a_probabilities')
    cube_cache={};counts={}
    def read(k,keys):
        r=next(readers[k]);fields(r,keys);N[k]+=1;return r
    for ci,d in enumerate(man['delays']):
        for mi,m in enumerate(man['policies']):
            k=dict(law=law,scenario=sc,seed=seed,delay=d,policy=m);arm=rec['clocks'][str(d)]['policies'].get(m,{})
            ranks=arm.get('rankings',[]);events=arm.get('reviews',[]);stages=arm.get('progress',[]);immediate=arm.get('immediate_edits',[])
            warm=(arm.get('commission') or {}).get('warm_rankings',[])
            for r in ranks:
                t=r['block_id'];h=list(range(max(0,t-d-3),t-d+1));it=r['incumbent_tree'];key=(ci,t,as_tuple(it))
                row=read('rank',dict(**k,issue=t,incumbent=lookup[key[-1]],winner=lookup[as_tuple(r['winner_tree'])],
                    strict=r['strict'],edit=r['edit'],predicate=r['predicate'],history_origins=' '.join(map(str,h))))
                feedback=known[h].reshape(-1,2);ok=feedback>=0;disc=ok.all(-1)&(feedback[:,0]!=feedback[:,1]);valid=ok[:,0]
                if m in ('original','immediate',*MATCHED):
                    if key not in counts:counts[key]=split_locations(it,x[h].reshape(-1,12),valid,disc)
                    legal,ea,el=counts[key]
                else:legal=ea=el=0
                active=ea
                fields(row,dict(known_a=valid.sum(),complete=ok.all(-1).sum(),discordant=disc.sum(),a_only=(valid&~ok[:,1]).sum(),
                    b_only=(~valid&ok[:,1]).sum(),neither=(~ok.any(-1)).sum(),legal_locations=legal,eligible_a=ea,eligible_legacy=el,
                    blocked_by_legacy=ea-el,active_eligible=active,ineligible_child_fits=121*(legal-active),candidates=r['candidate_count']))
            matched={}
            for z,e in zip(arm.get('service_comparisons',[]),arm.get('split_service',[]),strict=True):
                t,o=z['block_id'],z['origin'];r=read('first',dict(**k,service_issue=t,origin=o,source=z['source'],decision_role=z['decision_role']))
                val={};choose={}
                for rn,name in [('I','incumbent'),('P','parent'),('T','nominee')]:
                    val[rn]=marginal_losses(np.array(z[name+'_probabilities']),np.array(z[name+'_a_probabilities']),y[t],true_m[t],truth[t],marked[t],known[t])
                    choose[rn]=pick(z[name+'_a_probabilities'],t);field(r,name,lookup[as_tuple(z[name+'_tree'])])
                for pair,i,j in [('ti','T','I'),('tp','T','P'),('pi','P','I')]:
                    g=val[j]-val[i];one,two=choose[i],choose[j]
                    for n,v in zip(MET,g):field(r,pair+'_'+n,v)
                    assert abs(g[0]-e['gain_'+pair])<1e-8
                    field(r,'replaced_hours_'+pair,len(set(one)-set(two)))
                    field(r,'busy_hits_gain_'+pair,(y[t,one]%2).sum()-(y[t,two]%2).sum())
                    field(r,'expected_hits_gain_'+pair,true_m[t,one].sum()-true_m[t,two].sum())
                fields(r,dict(served_tree=lookup[as_tuple(z['served_tree'])],known_a=(~marked[t]).sum(),held_a=marked[t].sum(),held_pos=(marked[t]*(y[t]%2)).sum(),terminal_release=e['terminal']))
                if z['source'] in ('confirmed','fallback','retained'):matched[o]=(t,val)
            if m in man['search_policies']:
                gi=man['search_policies'].index(m);orig=marginal_losses(p[ci,mi],meter[ci,mi],y,true_m,truth,marked,known)
                cand=marginal_losses(sprob[ci,gi],sa[ci,gi],y,true_m,truth,marked,known)
                fit=marginal_losses(parent[ci,gi],pa[ci,gi],y,true_m,truth,marked,known)
            by_orig={};rank={r['block_id']:r for r in ranks}
            for s in stages:
                t,o=s['block_id'],s['origin'];by_orig.setdefault(o,[]).append(s);edit=rank[o]['edit']
                r=read('stage',dict(**k,stage=t,origin=o,index=s['shadow_index'],edit=edit,used=s['used'],discarded=s['discarded'],terminal=s['terminal']))
                fields(r,dict(known_a=(~marked[t]).sum(),held_a=marked[t].sum(),held_pos=(marked[t]*(y[t]&1)).sum()))
                for name,l,rhs in [('ti',cand,orig),('pi',fit,orig),('tp',cand,fit)]:
                    gain=rhs[t]-l[t] if name=='ti' or edit=='split' else None
                    for i,n in enumerate(MET):field(r,name+'_'+n,gain[i] if gain is not None else None)
            true_func={}
            def same(one,two):
                def refs(n):return set() if n[0]==0 else {n[1]}|refs(n[2])|refs(n[3])
                def leaf(n,bits):
                    while n[0]:n=n[2+bits[n[1]]]
                    return n[1]
                key=(as_tuple(one),as_tuple(two))
                if key not in true_func:
                    coords=sorted(refs(one)|refs(two));pairs=(dict(zip(coords,b)) for b in itertools.product((0,1),repeat=len(coords)))
                    true_func[key]=all(leaf(one,b)==leaf(two,b) for b in pairs)
                return true_func[key]
            for e in events:
                o=e['origin'];hist=rank[o];edit=e['edit'];split=edit=='split';use=[s['block_id'] for s in by_orig[o] if s['used']]
                retired=[s['block_id'] for s in by_orig[o] if not s['used']]
                assert use+retired==e['issued_issue_ids'] and retired==e['discarded_issue_ids']
                g_ti=(orig[use]-cand[use]).sum(0);g_tp=(fit[use]-cand[use]).sum(0) if split else None;g_pi=(orig[use]-fit[use]).sum(0) if split else None
                tri={'I':e['incumbent_tree'],'T':e['nominee_tree'],'P':e['parent_tree']}
                n=len(use);tail=e['terminal'];tif=float(g_ti[0])
                orig_cross=np.flatnonzero(abs(np.cumsum((orig[use]-cand[use])[:,0]))>=np.log(10))
                orig_end=int(orig_cross[0])+1 if len(orig_cross) else n
                ratio=(orig[use[:orig_end]]-cand[use[:orig_end]]).sum(0)[0]
                orig_why=('upper' if ratio>0 else 'lower') if len(orig_cross) else 'horizon' if n==4 else 'censored'
                why=lambda threshold: 'upper' if tif>=threshold else 'lower' if tif<=-threshold else 'horizon' if n==4 else 'terminal_censored' if tail and len(e['issued_issue_ids'])==n else None
                actual_reason=why(np.log(20) if split and m in MATCHED else np.log(10));assert actual_reason==e['reason']
                matched_reason=why(np.log(20)) if split else None
                if split:
                    if matched_reason in ('upper','lower','horizon'):
                        upper=tif>=np.log(20);incr=g_tp[0]>=np.log(10);pu=g_pi[0]>=np.log(20)
                        disp=dict(unguarded='T' if upper else 'P' if pu else 'I',
                            guarded='T' if upper and incr else 'P' if pu else 'I',
                            guarded_no_fallback='T' if upper and incr else 'I',unguarded_no_fallback='T' if upper else 'I')
                    else:disp=dict.fromkeys(MATCHED,'censored' if matched_reason=='terminal_censored' else 'pending')
                else:disp={}
                role=('censored' if actual_reason=='terminal_censored' else disp[m] if split and m in MATCHED else 'T' if actual_reason=='upper' else 'I')
                install=role in ('T','P') and not tail;installed_role=role if install else None;post=tri[role] if install else tri['I']
                assert role==e['decision_role'] and installed_role==e['installed_role'] and as_tuple(post)==as_tuple(e['post_tree'])
                r=read('review',dict(**k,origin=o,decisive_origin=e['block_id'],effective_issue=e['effective_issue_id'],edit=edit,predicate=e['predicate'],
                    incumbent=lookup[as_tuple(tri['I'])],nominee=lookup[as_tuple(tri['T'])],parent=lookup[as_tuple(tri['P'])] if split else None,
                    post=lookup[as_tuple(post)],reason=actual_reason,matched_close_reason=matched_reason,qualified=(role in ('P','T')),
                    installed=install,decision_role=role,installed_role=installed_role,terminal=tail))
                f,fprices=matched.get(o,(None,None));assert (f is not None)==bool(split and not tail);field(r,'comparison_issue',f)
                fields(r,dict(history_ti=hist['incumbent_loss']-hist['winner_loss'],history_tp=(hist['parent_history_loss']-hist['winner_loss'] if split else None),
                    history_pi=hist['incumbent_loss']-hist['parent_history_loss'] if split else None,issued=len(use)+len(retired),used=n,discarded=len(retired),
                    known_a=(~marked[use]).sum(),held_a=marked[use].sum(),held_pos=(marked[use]*(y[use]&1)).sum(),
                    same_original_stages=orig_end if split else None,same_original_reason=orig_why if split else None,
                    same_function_i_p=same(tri['I'],tri['P']) if split else None,same_function_t_p=same(tri['T'],tri['P']) if split else None))
                eligible=bool(disp and disp['guarded'] in tri)
                for dname in MATCHED:field(r,dname,disp.get(dname))
                field(r,'guard_disagreement',disp['guarded']!=disp['unguarded'] if eligible else None)
                field(r,'guard_function_disagreement',not same(tri[disp['guarded']],tri[disp['unguarded']]) if eligible else None)
                for pref,gg,left,right in [('ti',g_ti,'T','I'),('tp',g_tp,'T','P'),('pi',g_pi,'P','I')]:
                    for idx,name in enumerate(MET):
                        field(r,'confirmation_'+pref+'_'+name,gg[idx] if gg is not None else None)
                        field(r,'next_'+pref+'_'+name,fprices[right][idx]-fprices[left][idx] if f is not None else None)
                for pref,g,u in [('guarded_vs_unguarded','guarded','unguarded'),('no_fallback_guard','guarded_no_fallback','unguarded_no_fallback'),
                    ('guarded_fallback','guarded','guarded_no_fallback'),('unguarded_fallback','unguarded','unguarded_no_fallback')]:
                    diff=fprices[disp[u]]-fprices[disp[g]] if f is not None and eligible else None
                    for idx,name in enumerate(MET):field(r,'next_gain_'+pref+'_'+name,diff[idx] if diff is not None else None)
            tree_model=m in man['native_policies'] and m!='bank'
            if tree_model:
                diagnostics=[]
                for t,id_ in enumerate(tid[ci,mi]):
                    phase=0 if t<56 else 1 if t<72 else 2 if t<120 else 3;ck=(phase,int(id_))
                    if ck not in cube_cache:cube_cache[ck]=detail(cat[id_],rec['coordinates'],law,phase)
                    diagnostics.append(cube_cache[ck])
                prop=np.array(diagnostics);exact=prop[:,-1].astype(bool)
            elif m=='truth':exact=np.ones(216,bool)
            else:
                exact=np.max(abs(meter[ci,mi]-true_m),axis=-1)<1e-13;assert not exact[24:].any()
            for window,(lo,hi) in WINS.items():
                win=dict(**k,window=window,issues=hi-lo);srv=read('service',win);rs=read('search',win);inside=lambda t:lo<=t<hi
                f=exact[lo:hi];joint=f.copy()
                sub=prop[lo:hi] if tree_model else None;grow=sub[:,0]>1 if tree_model else None
                closed=[e for e in events if inside(e['block_id'])];inst=[e for e in events if e['installed'] and inside(e['effective_issue_id'])]
                edits=[(e['effective_issue_id'],'refit' if e['installed_role']=='P' else e['edit'],e['predicate']) for e in inst]
                edits.extend((e['effective_issue_id'],e['edit'],e['predicate']) for e in immediate if inside(e['block_id']))
                core=[s for s in warm if s['strict'] and inside(24)];edits.extend((24,'split',r['predicate']) for r in core)
                fields(srv,dict(multileaf_issues=grow.sum() if tree_model else None,never_served_branch=not grow.any() if tree_model else None,
                    signal_censored=not (sub[:,1]>0).any() if tree_model else None,nuisance_censored=not (sub[:,2]>0).any() if tree_model else None,first_signal_delay=first(sub[:,1]>0) if tree_model else None,first_nuisance_delay=first(sub[:,2]>0) if tree_model else None,first_multileaf_delay=first(grow) if tree_model else None,exact_a_issues=f.sum(),first_exact_a_delay=first(f),a_censored=not f.any(),
                    exact_joint_issues=joint.sum(),first_exact_joint_delay=first(joint),joint_censored=not joint.any(),
                    no_confirmed_split=not any(v['edit']=='split' and v['installed_role']=='T' for v in inst),mean_cube_mse=prop[lo:hi,5].mean() if tree_model else None))
                for i,n in enumerate(('leaf_sum','signal_effective_issues','nuisance_effective_issues','signal_named_issues','nuisance_named_issues')):
                    field(srv,n,int(sub[:,i].sum()) if tree_model else None)
                rr=[r for r in ranks if inside(r['block_id'])];ss=[v for v in stages if inside(v['block_id'])]
                def sig(t,j):
                    return j==rec['coordinates']['X'] and (law=='persistent' and t>=56 or law=='transient' and 56<=t<72 or law=='common_subgroup' and t>=120)
                n_sig=sum(sig(t,j) for t,kind,j in edits if kind=='split');n_split=sum(kind=='split' for _,kind,_ in edits)
                sp=[v for v in closed if v['edit']=='split'];auth=[v for v in sp if v['dispositions']['guarded'] in ('I','T','P')]
                fields(rs,dict(split_reviews=len(sp),fallbacks=sum(v['installed_role']=='P' for v in inst),
                    kept_splits=sum(not v['terminal'] and v['decision_role']=='I' for v in sp),same_history_pairings=len(auth),
                    guard_disagreements=sum(v['dispositions']['guarded']!=v['dispositions']['unguarded'] for v in auth)))
                fields(rs,dict(rankings=len(rr),strict_rankings=sum(v['strict'] for v in rr),nominations=sum(inside(e['origin']) for e in events),
                    confirmed_splits=sum(v['edit']=='split' and v['installed_role']=='T' for v in inst),installed=len(inst),qualified=sum(v['qualified'] for v in closed),
                    terminal_qualified=sum(v['terminal'] and v['qualified'] for v in closed),shadows=len(ss),used=sum(v['used'] for v in ss),
                    discarded=sum(v['discarded'] for v in ss),immediate=sum(inside(v['block_id']) for v in immediate),warm_splits=len(core),
                    signal_split_edits=n_sig,nuisance_split_edits=n_split-n_sig))
                for edit in ('split','refit','merge'):field(rs,edit+'_edits',sum(kind==edit for _,kind,_ in edits))
                for q0 in ('upper','lower','horizon','terminal_censored'):field(rs,q0,sum(v['reason']==q0 for v in closed))
                for out,src in [('candidate_trees','candidate_count'),('legal_locations','legal_split_locations'),('eligible_a','eligible_a_splits'),
                    ('eligible_legacy','eligible_legacy_splits'),('blocked_by_legacy','blocked_by_legacy_locations'),('chosen_supported','eligible_splits'),
                    ('chosen_unsupported','ineligible_splits'),('removed_child_fits','ineligible_split_candidates'),('history_known_a','known_a_rows'),
                    ('history_complete_discordant','discordant_rows')]:field(rs,out,sum(v[src] for v in rr))


def validate_display():
    from collections import defaultdict
    from statistics import mean
    def csvrows(k):
        name=FILES[k]
        with (gzip.open if name.endswith('gz') else open)(OUT/name,'rt') as f:yield from csv.DictReader(f)
    expected={};laws=('common_subgroup','common','persistent','transient','stationary')
    modes=('unguarded','guarded','unguarded_no_fallback','guarded_no_fallback','original','root','bank')
    src=defaultdict(list)
    for r in csvrows('service'):
        if r['law']=='common_subgroup' and r['delay']=='2' and r['window'] in ('phase_one','phase_two'):src[r['window'],r['policy']].append(r)
    search=defaultdict(list)
    for r in csvrows('search'):
        if r['law']=='common_subgroup' and r['delay']=='2' and r['window'] in ('phase_one','phase_two'):search[r['window'],r['policy']].append(r)
    add=lambda rr,k:sum(int(r[k]) for r in rr)
    for w,m in itertools.product(('phase_one','phase_two'),modes):
        k=w,m;rows=src[k];ss=search[k];assert len(rows)==len(ss)==24
        delays=[int(v['first_signal_delay']) for v in rows if v['first_signal_delay']!='']
        counts=' / '.join(str(add(ss,k)) for k in ('split_edits','refit_edits','merge_edits'))
        sig=' / '.join(str(add(rows,n)) for n in ('signal_effective_issues','nuisance_effective_issues')) if m!='bank' else '—'
        expected['service',w,m]=(counts,str(add(ss,'fallbacks')),sig,str(add(rows,'exact_a_issues')),f'{mean(delays):.2f} ({len(delays)}/24)' if delays else '— (0/24)')
    groups=defaultdict(list);all_split=defaultdict(list)
    for r in csvrows('review'):
        if r['delay']!='2' or r['edit']!='split':continue
        # Keep only fields needed for independent report reconciliation.
        d={k:r[k] for k in ('guarded','unguarded','guard_disagreement','guard_function_disagreement','comparison_issue','reason','terminal','decision_role',
            'same_function_i_p','same_function_t_p','same_original_stages','used','installed_role','discarded',
            'next_gain_guarded_vs_unguarded_held_a','next_gain_guarded_vs_unguarded_expected_held_a')}
        all_split[r['policy']].append(d)
        if r['policy'] in ('unguarded','guarded'):
            for w in ('full','phase_one','early_phase_two','phase_two'):
                lo,hi=WINS[w]
                if lo<=int(r['origin'])<hi:groups[r['law'],w,r['policy']].append(d)
    for law,w,m in itertools.product(laws,('full','phase_one','early_phase_two','phase_two'),('unguarded','guarded')):
        rr=groups[law,w,m];au=[r for r in rr if r['guard_disagreement']!=''];different=[r for r in au if r['guard_disagreement']=='1']
        observed=[r for r in different if r['comparison_issue']!=''];g=[float(r['next_gain_guarded_vs_unguarded_held_a']) for r in observed]
        ge=[float(r['next_gain_guarded_vs_unguarded_expected_held_a']) for r in observed];better=sum(v>1e-10 for v in g);worse=sum(v< -1e-10 for v in g);ties=len(g)-better-worse
        if w=='full':
            expected['same',law,m]=(str(len(rr)),str(len(au)),f"{len(different)} / {add(different,'guard_function_disagreement')}",str(len(g)),
                f'{better} / {ties} / {worse}',f'{sum(g):+.2f}',f'{sum(ge):+.2f}')
        elif law=='common_subgroup':
            expected['early',w,m]=(str(len(g)),f"{sum(r['guarded']=='P' for r in observed)} / {sum(r['guarded']=='I' for r in observed)}",
                f'{better} / {worse} / {ties}',f'{sum(g):+.2f}',f'{sum(ge):+.2f}')
    for m in ('original',*MATCHED):
        rr=all_split[m];pair=lambda vals:' / '.join(str(v) for v in vals)
        expected['rare',m]=(str(len(rr)),pair([add(rr,'same_function_i_p'),add(rr,'same_function_t_p')]),
            pair([sum(r['guarded']==v for r in rr) for v in ('pending','censored')]),
            str(sum(int(r['same_original_stages'])<int(r['used']) for r in rr)),
            pair([sum(r['installed_role']=='P' and r['reason']==x for r in rr) for x in ('horizon','lower')]),
            pair([sum(r['terminal']=='1' and r['decision_role']==x for r in rr) for x in ('T','P')]),str(add(rr,'discarded')))
    next_rows=defaultdict(list)
    for r in csvrows('first'):
        if r['delay']=='2' and r['policy'] in ('unguarded','guarded') and r['source'] in ('confirmed','fallback','retained'):
            next_rows[r['law'],r['policy'],{'confirmed':'T','fallback':'P','retained':'I'}[r['source']]].append(
                tuple(float(r[k+'_held_a']) for k in ('ti','pi','tp'))+(int(r['replaced_hours_tp']),int(r['busy_hits_gain_tp'])))
    for law,m,role in itertools.product(laws,('unguarded','guarded'),('T','P','I')):
        vals=next_rows[law,m,role]
        sums=[sum(row[i] for row in vals) for i in range(5)]
        expected['next',law,m,role]=(str(len(vals)),*(f'{v:+.2f}' for v in sums[:3]),f'{sums[3]} / {sums[4]:+}')
    titles={'Service under the primary alternating law, delayed clock':'service','Alternate decisions on identical confirmation evidence':'same',
        'Early cost during the primary change':'early','Coincident alternatives, fallback and censoring':'rare','What was ready to serve after closure':'next'}
    section=None
    for line in (OUT/'structural_report.md').read_text().splitlines():
        if line.startswith('## '):section=titles[line[3:]]
        if not line.startswith('|'):continue
        rr=tuple(v.strip() for v in line.strip('|').split('|'))
        if rr[0] in ('Phase','Law','Origin phase','Actual policy') or rr[0].startswith('---'):continue
        n={'service':2,'same':2,'early':2,'rare':1,'next':3}[section]
        assert rr[n:]==expected.pop((section,*rr[:n])),(section,rr)
        N['display_rows']+=1
    assert not expected and N['display_rows']==65


def main():
    man=json.loads((OUT/'controlled.json').read_text())
    with ExitStack() as st:
        readers={k:csv.DictReader(st.enter_context((gzip.open if n.endswith('.gz') else open)(OUT/n,'rt'))) for k,n in FILES.items()}
        for law,sc in itertools.product(man['laws'],man['scenarios']):
            stem=law+'_'+sc
            with np.load(OUT/(stem+'.npz')) as ar,gzip.open(OUT/(stem+'.jsonl.gz'),'rt') as src:
                for rr in src:
                    rec=json.loads(rr);verify(rec,lambda n:ar[f"seed_{rec['seed']}_{n}"],readers,man);N['streams']+=1
            print('independent location and service reconciliation',stem,flush=True)
        for reader in readers.values():assert next(reader,None) is None
    assert N['streams']==120 and N['service']==N['search']==24960
    validate_display()
    receipt=dict(status='PASS',rows=dict(N),max_abs_error=max(MAX.values()),controlled_sha256=hashfile(OUT/'controlled.json'),
        sources={f:hashfile(OUT.parent/f) for f in ('structure.py','verify_structure.py')},
        exports={f:hashfile(OUT/f) for f in (*FILES.values(),'structural_report.md')},
        scope='Independent candidate support and full-cube service, every consumed/discarded stage and original threshold, each policy choice and actual installation, and all three original functions scored by observed, held-out, latent and generating outcomes. Every eligible next-service schedule is independently sorted from its native direct A forecast.')
    (OUT/'structure_verification.json').write_text(json.dumps(receipt,indent=2)+'\n');print(dict(N))


if __name__=='__main__':main()
