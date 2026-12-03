"""Independent occurrence, eligibility, price and first-service reader for the R21 structural exports."""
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
WINS={'full':(24,216),'stable':(24,56),'changed':(56,216),'early':(56,72),'late':(72,216),'before_recovery':(24,120),'after_recovery':(120,216)}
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


def detail(tree,roles,law,ch):
    pred=set()
    def size(n):
        if n[0]==0:return 1
        pred.add(n[1]);return size(n[2])+size(n[3])
    sz=size(tree);kind=law if ch else 'stationary';truth={'subgroup':{roles['X']},'interaction':{roles['X'],roles['Z']}}.get(kind,set())
    axes=sorted(truth|pred);tab={};sse=0.
    for x in itertools.product((0,1),repeat=len(axes)):
        q=dict(zip(axes,x));node=tree
        while node[0]==1:node=node[2+q[node[1]]]
        val=(-1.5,-1,-.5,-.25,-.125,0,.125,.25,.5,1,1.5)[node[1]]
        tar=int(np.prod([2*q[i]-1 for i in truth])) if truth else int(kind=='uniform')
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
                if m in ('a_support','legacy','immediate'):
                    if key not in counts:counts[key]=split_locations(it,x[h].reshape(-1,12),valid,disc)
                    legal,ea,el=counts[key]
                else:legal=ea=el=0
                active=el if m=='legacy' else ea
                fields(row,dict(known_a=valid.sum(),complete=ok.all(-1).sum(),discordant=disc.sum(),a_only=(valid&~ok[:,1]).sum(),
                    b_only=(~valid&ok[:,1]).sum(),neither=(~ok.any(-1)).sum(),legal_locations=legal,eligible_a=ea,eligible_legacy=el,
                    blocked_by_legacy=ea-el,active_eligible=active,ineligible_child_fits=121*(legal-active),candidates=r['candidate_count']))
            matched={}
            for z,e in zip(arm.get('service_comparisons',[]),arm.get('split_service',[]),strict=True):
                t,o=z['block_id'],z['origin'];r=read('first',dict(**k,service_issue=t,origin=o,source=z['source']))
                calc=lambda j,a:marginal_losses(np.array(j),np.array(a),y[t],true_m[t],truth[t],marked[t],known[t])
                val=calc(z['parent_probabilities'],z['parent_a_probabilities'])-calc(z['probabilities'],z['a_probabilities'])
                for met,v in zip(MET,val):field(r,'gain_'+met,v)
                assert abs(val[0]-e['gain_over_parent'])<1e-8
                new=pick(z['a_probabilities'],t);old=pick(z['parent_a_probabilities'],t);bit=y[t]%2;held=marked[t]
                ins=len(set(new)-set(old));field(r,'changed_a_hours',ins)
                fields(r,dict(tree_id=lookup[as_tuple(z['tree'])],parent_id=lookup[as_tuple(z['parent_tree'])],known_a=(~held).sum(),held_a=held.sum(),
                    held_pos=(bit*held).sum(),complete=(known[t]>=0).all(-1).sum(),discordant=((known[t]>=0).all(-1)&np.isin(y[t],[1,2])).sum(),
                    terminal=e['terminal'],split_busy_hits=bit[new].sum(),parent_busy_hits=bit[old].sum(),busy_hits_gain=bit[new].sum()-bit[old].sum(),
                    expected_busy_hits_gain=true_m[t,new].sum()-true_m[t,old].sum(),held_busy_hits_gain=(bit*held)[new].sum()-(bit*held)[old].sum()))
                if z['source']=='confirmed':matched[o]=(t,val,ins)
            if m in man['search_policies']:
                gi=man['search_policies'].index(m);orig=marginal_losses(p[ci,mi],meter[ci,mi],y,true_m,truth,marked,known)
                cand=marginal_losses(sprob[ci,gi],sa[ci,gi],y,true_m,truth,marked,known)
                fit=marginal_losses(parent[ci,gi],pa[ci,gi],y,true_m,truth,marked,known)
            by_orig={};rank={r['block_id']:r for r in ranks}
            for s in stages:
                t,o=s['block_id'],s['origin'];by_orig.setdefault(o,[]).append(s);edit=rank[o]['edit']
                r=read('stage',dict(**k,stage=t,origin=o,index=s['shadow_index'],edit=edit,used=s['used'],discarded=s['discarded'],terminal=s['terminal']))
                fields(r,dict(known_a=(~marked[t]).sum(),held_a=marked[t].sum(),held_pos=(marked[t]*(y[t]&1)).sum()))
                inc=orig[t]-cand[t];pg=fit[t]-cand[t] if edit=='split' else None
                for i,name in enumerate(MET):field(r,'gain_'+name,inc[i]);field(r,'parent_gain_'+name,pg[i] if pg is not None else None)
            for e in events:
                o=e['origin'];hist=rank[o];edit=e['edit'];use=[s['block_id'] for s in by_orig[o] if s['used']]
                retired=[s['block_id'] for s in by_orig[o] if not s['used']]
                assert use+retired==e['issued_issue_ids'] and retired==e['discarded_issue_ids']
                r=read('review',dict(**k,origin=o,decisive_origin=e['block_id'],effective_issue=e['effective_issue_id'],edit=edit,predicate=e['predicate'],
                    support_rule=hist['support_rule'],incumbent=lookup[as_tuple(e['incumbent_tree'])],nominee=lookup[as_tuple(e['nominee_tree'])],
                    parent=lookup[as_tuple(e['parent_tree'])] if edit=='split' else None,reason=e['reason'],qualified=e['qualified'],installed=e['installed'],terminal=e['terminal']))
                g=(orig[use]-cand[use]).sum(0);pg=(fit[use]-cand[use]).sum(0) if edit=='split' else None
                t,fg,ins=matched.get(o,(None,None,None));assert (t is not None)==bool(e['installed'] and edit=='split')
                fields(r,dict(history_incumbent_gain=hist['incumbent_loss']-hist['winner_loss'],
                    history_parent_gain=(hist['parent_history_loss']-hist['winner_loss'] if edit=='split' else None),
                    issued=len(use)+len(retired),used=len(use),discarded=len(retired),known_a=(~marked[use]).sum(),held_a=marked[use].sum(),
                    held_pos=(marked[use]*(y[use]&1)).sum(),first_service=t,first_changed_hours=ins))
                for i,name in enumerate(MET):
                    field(r,'confirmation_gain_'+name,g[i]);field(r,'confirmation_parent_gain_'+name,pg[i] if pg is not None else None)
                    field(r,'first_parent_gain_'+name,fg[i] if fg is not None else None)
            tree_model=m in man['native_policies'] and m!='bank'
            if tree_model:
                diagnostics=[]
                for t,id_ in enumerate(tid[ci,mi]):
                    ck=(t>=56,int(id_))
                    if ck not in cube_cache:cube_cache[ck]=detail(cat[id_],rec['coordinates'],law,t>=56)
                    diagnostics.append(cube_cache[ck])
                prop=np.array(diagnostics);exact=prop[:,-1].astype(bool)
            elif m=='truth':exact=np.ones(216,bool)
            else:
                exact=np.max(abs(meter[ci,mi]-true_m),axis=-1)<1e-13;assert not exact[24:].any()
            for window,(lo,hi) in WINS.items():
                win=dict(**k,window=window,issues=hi-lo);srv=read('service',win);rs=read('search',win);inside=lambda t:lo<=t<hi
                f=exact[lo:hi];joint=f.copy()
                if law=='second_only' and m!='truth':joint[np.arange(lo,hi)>=56]=False
                sub=prop[lo:hi] if tree_model else None;grow=sub[:,0]>1 if tree_model else None
                closed=[e for e in events if inside(e['block_id'])];inst=[e for e in events if e['installed'] and inside(e['effective_issue_id'])]
                edits=[(e['effective_issue_id'],e['edit'],e['predicate']) for e in inst+[e for e in immediate if inside(e['block_id'])]]
                core=[s for s in warm if s['strict'] and inside(24)];edits.extend((24,'split',r['predicate']) for r in core)
                fields(srv,dict(multileaf_issues=grow.sum() if tree_model else None,never_served_branch=not grow.any() if tree_model else None,
                    first_multileaf_delay=first(grow) if tree_model else None,exact_a_issues=f.sum(),first_exact_a_delay=first(f),a_censored=not f.any(),
                    exact_joint_issues=joint.sum(),first_exact_joint_delay=first(joint),joint_censored=not joint.any(),
                    no_confirmed_split=not any(v['edit']=='split' for v in inst),mean_cube_mse=prop[lo:hi,5].mean() if tree_model else None))
                for i,n in enumerate(('leaf_sum','signal_effective_issues','nuisance_effective_issues','signal_named_issues','nuisance_named_issues')):
                    field(srv,n,int(sub[:,i].sum()) if tree_model else None)
                rr=[r for r in ranks if inside(r['block_id'])];ss=[v for v in stages if inside(v['block_id'])]
                sig={rec['coordinates']['X']} if law=='subgroup' else {rec['coordinates']['X'],rec['coordinates']['Z']} if law=='interaction' else set()
                n_sig=sum(t>=56 and j in sig for t,kind,j in edits if kind=='split');n_split=sum(kind=='split' for _,kind,_ in edits)
                fields(rs,dict(rankings=len(rr),strict_rankings=sum(v['strict'] for v in rr),nominations=sum(inside(e['origin']) for e in events),
                    confirmed_splits=sum(v['edit']=='split' for v in inst),installed=len(inst),qualified=sum(v['qualified'] for v in closed),
                    terminal_qualified=sum(v['terminal'] and v['qualified'] for v in closed),shadows=len(ss),used=sum(v['used'] for v in ss),
                    discarded=sum(v['discarded'] for v in ss),immediate=sum(inside(v['block_id']) for v in immediate),warm_splits=len(core),
                    signal_split_edits=n_sig,nuisance_split_edits=n_split-n_sig))
                for edit in ('split','refit','merge'):field(rs,edit+'_edits',sum(kind==edit for _,kind,_ in edits))
                for q0 in ('upper','lower','horizon','terminal_censored'):field(rs,q0,sum(v['reason']==q0 for v in closed))
                for out,src in [('candidate_trees','candidate_count'),('legal_locations','legal_split_locations'),('eligible_a','eligible_a_splits'),
                    ('eligible_legacy','eligible_legacy_splits'),('blocked_by_legacy','blocked_by_legacy_locations'),('chosen_supported','eligible_splits'),
                    ('chosen_unsupported','ineligible_splits'),('removed_child_fits','ineligible_split_candidates'),('history_known_a','known_a_rows'),
                    ('history_complete_discordant','discordant_rows')]:field(rs,out,sum(v[src] for v in rr))


def display():
    from collections import defaultdict
    svc=defaultdict(Counter);srch=defaultdict(Counter);adopt=defaultdict(list);choice=defaultdict(Counter);black=defaultdict(Counter)
    def rows(name):
        with (gzip.open if name.endswith('.gz') else open)(OUT/name,'rt') as f:yield from csv.DictReader(f)
    for k,bag in [('service',svc),('search',srch)]:
        for r in rows(FILES[k]):
            if (r['delay'],r['scenario'],r['window'])==('2','permanent','changed'):
                fields_=('never_served_branch','signal_effective_issues','nuisance_effective_issues','exact_a_issues','exact_joint_issues') if k=='service' else ('split_edits','refit_edits','merge_edits')
                bag[r['law'],r['policy']].update({f:int(r[f]) for f in fields_ if r[f]})
    for r in rows(FILES['review']):
        if (r['delay'],r['scenario'],r['edit'])==('2','permanent','split') and int(r['origin'])>=56:adopt[r['law'],r['policy']].append(r)
    for r in rows(FILES['first']):
        if (r['delay'],r['scenario'],r['source'])==('2','permanent','confirmed') and int(r['origin'])>=56:
            choice[r['law'],r['policy']].update(changed=int(r['changed_a_hours']),gain=int(r['busy_hits_gain']))
    for r in rows(FILES['rank']):
        d=int(r['delay']);sc=r['scenario'];t=int(r['issue'])
        if r['policy'] in ('legacy','a_support') and sc!='available' and 24+d+3<=t<(216 if sc=='permanent' else 120+d):
            black[d,sc,r['policy']].update(searches=1,legal=int(r['legal_locations']),aa=int(r['eligible_a']),ll=int(r['eligible_legacy']))
    expect={}
    laws=('subgroup','uniform','second_only','interaction','stationary')
    for k in itertools.product(laws,('a_support','legacy','root','immediate')):
        a=svc[k];b=srch[k]
        fmt=lambda source,columns:' / '.join(str(source[c]) for c in columns)
        expect[('service',*k)]=(str(a['never_served_branch']),fmt(a,('signal_effective_issues','nuisance_effective_issues')),fmt(a,('exact_a_issues','exact_joint_issues')),fmt(b,('split_edits','refit_edits','merge_edits')))
    for k in itertools.product(laws,('a_support','legacy')):
        rr=adopt[k];accepted=[v for v in rr if v['installed']=='1']
        pair=lambda prefix:' / '.join(f"{sum(float(v[prefix+m]) for v in accepted):.2f}" for m in ('known_a','held_a'))
        c=choice[k]
        expect[('parent',*k)]=(f'{len(rr)} / {len(accepted)}',pair('confirmation_parent_gain_'),pair('first_parent_gain_'),
            str(sum(float(v['first_parent_gain_held_a'])>1e-10 for v in accepted)),f"{c['changed']} / {c['gain']:+}")
    for (d,sc,m),c in black.items():expect['support',str(d),sc,m]=(str(c['searches']),str(c['legal']),f"{c['aa']} / {c['ll']}")
    text=(OUT/'structural_report.md').read_text();section=None
    for line in text.splitlines():
        if line.startswith('## '):
            section={'Structural service on the permanent outage':'service','What each supported split added beyond refitting its parent':'parent','Losing all legacy split support':'support'}[line[3:]]
        if not line.startswith('|'):continue
        row=tuple(v.strip() for v in line.strip('|').split('|'))
        if row[0] in ('Law','Clock') or row[0].startswith('---'):continue
        keys=3 if section=='support' else 2
        assert row[keys:]==expect.pop((section,*row[:keys]))
        N['displayed_rows']+=1
    assert not expect and N['displayed_rows']==38
    primary=svc['subgroup','a_support'];legacy=svc['subgroup','legacy']
    assert f"{primary['exact_a_issues']:,} of 3,840" in text and f"{legacy['exact_a_issues']:,}." in text
    assert f"{primary['never_served_branch']}/24 and {legacy['never_served_branch']}/24" in text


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
    assert N['streams']==360 and N['service']==N['search']==50400
    display()
    receipt=dict(status='PASS',rows=dict(N),max_abs_error=max(MAX.values()),controlled_sha256=hashfile(OUT/'controlled.json'),
        sources={f:hashfile(OUT.parent/f) for f in ('structure.py','verify_structure.py')},
        exports={f:hashfile(OUT/f) for f in (*FILES.values(),'structural_report.md')},
        scope='Independent leaf routing for every candidate location and support denominator, exhaustive functions on all relevant variable assignments, scoring directly by outcome, and independent sorted original top-six matches for all service, review and shadow records.')
    (OUT/'structure_verification.json').write_text(json.dumps(receipt,indent=2)+'\n');print(dict(N))


if __name__=='__main__':main()
