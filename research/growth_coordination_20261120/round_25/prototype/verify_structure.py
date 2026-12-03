"""Validate complete physical-domain and structural event summaries against original issues."""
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
import tempfile
import time
import numpy as np

HERE=Path(__file__).resolve().parent;OUT=HERE/'results'
CASES=(('band',2),('band',1),('threshold',2),('stationary',2))
MM=('base','root','immediate','guarded','unguarded','bank','pooled','rolling','global','staged','direct','fixed_stump','fixed_pair','domain_staged','domain_direct','domain_pair','band','truth')
RS=('global','staged','direct','fixed_stump','fixed_pair','domain_staged','domain_direct','domain_pair','band')
NT=('root','immediate','guarded','unguarded','base')
GG=('global','staged','direct','domain_staged','domain_direct')
RL=('I','R','T','S0','S1')
STEPS={'full':(24,216),'stable':(24,56),'changed':(56,216),'early_changed':(56,72),'post_early':(72,216),'late':(120,216)}
DS=np.array([-1.5,-1,-.5,-.25,-.125,0.,.125,.25,.5,1.,1.5]);P=1/(1+np.exp(-DS))
XX=np.array([v for v in itertools.product((0,1),repeat=12) if v[0] or not v[1]],dtype='u1')
K=XX@np.array([1<<j for j in range(12)])
MAP=np.full(4096,-1);MAP[K]=np.arange(3072)
CODES=XX[:,1]+2*XX[:,0];LL,HH=np.where(np.eye(11)==0)
PAIRS={'ti':('I','T'),'tr':('R','T'),'ts0':('S0','T'),'ts1':('S1','T'),'ri':('I','R')}
NAMES=('openings','reviews','displacements','firsts','service','actions','cases','synchronized')
FIELDS={k:'structure_'+k+('.csv' if k in ('actions','service','cases') else '.csv.gz') for k in NAMES}


def ck(actual,expected):
    if expected is None:assert actual=='',(actual,expected)
    elif isinstance(expected,(bool,np.bool_,int,np.integer)):assert int(actual)==int(expected),(actual,expected)
    elif isinstance(expected,(float,np.floating)):assert abs(float(actual)-expected)<2e-9,(actual,expected)
    else:assert actual==expected,(actual,expected)


def lookup(m,t):
    return set() if t<56 or m=='stationary' else {0} if m=='threshold' else {0,1}


def map_tree(q):
    if q[0]==0:return set(),np.full(len(XX),DS[q[1]]),np.zeros(len(XX),int)
    j=q[1];la,l,lc=map_tree(q[2]);ra,r,rc=map_tree(q[3]);idx=XX[:,j]
    return la|ra|{j},np.choose(idx,(l,r)),np.choose(idx,(lc,rc+lc.max()+1))


def shape(s,r):
    axes=s[0]
    reg=np.ravel_multi_index(r[:,axes].T,(2,)*len(axes)) if axes else np.zeros(len(r),int)
    return reg,DS[np.asarray(s[1])[reg]]


def rotate(b,d):
    return b/(b+(1-b)*np.exp(-d))


def service_stats(rec,src,get,l,err):
    rr=get('residual_state_ids');nt=get('native_tree_ids')
    state_map={}
    for j,t in enumerate(src['residual_states']):
        cells,d=shape(t,XX);state_map['r',j]=(set(t[0]),d,cells)
    for j,tr in enumerate(src['native_trees']):state_map['n',j]=map_tree(tr)
    state_map['x',0]=(set(),np.zeros(len(XX)),np.zeros(len(XX),int))
    details={}
    for key,(axes,d,cells) in state_map.items():
        vals=np.unique(cells,return_index=True)[1]
        active=set()
        for j in axes:
            pair=MAP[K^(1<<j)];ok=pair>=0
            if np.any(d[ok]!=d[pair[ok]]):active.add(j)
        band=[np.unique(d[CODES==i]) for i in (0,2,3)]
        pure=all(len(z)==1 for z in band)
        raised=pure and band[1][0]>max(band[0][0],band[2][0])
        equivalent=len(vals)==3 and all(len(np.unique(cells[CODES==i]))==1 for i in (0,2,3))
        details[key]=(axes,active,len(vals),int((d[vals]!=0).sum()),equivalent,
            pure and band[0][0]!=band[1][0] and band[1][0]!=band[2][0],raised,raised and band[0][0]==band[2][0])
    p=get('a_probabilities');w=get('bank_weights');mask=get('feature_masks')
    e=w[:,11:].reshape(-1,12,110);left=e@P[LL];right=e@P[HH];base=w[:,:11]@P[[5,0,1,2,3,4,6,7,8,9,10]]
    b=base[:,None]+left.sum(axis=1)[:,None]+(right-left)@XX.T
    truth=np.full((192,len(XX)),.5)
    if l!='stationary':
        eta=np.where(CODES==2,1.5,-1.5) if l=='band' else np.where(XX[:,0],1.,-1.)
        truth[32:]=1/(1+np.exp(-eta))
    indexed={(q['policy'],q['window']):q for q in rec}
    assert len(indexed)==len(MM)*len(STEPS)==len(rec)
    for mi,m in enumerate(MM):
        flags=defaultdict(list);stats=[]
        for i,t in enumerate(range(24,216)):
            code=('r',rr[RS.index(m),t]) if m in RS else ('n',nt[NT.index(m),t]) if m in NT else ('x',0)
            d=state_map[code][1];axes,active,n,nz,planted,both,raised,ideal=details[code]
            pp=rotate(b[i],d) if m in RS else 1/(1+np.exp(-d)) if m in NT else b[i] if m=='bank' else truth[i] if m=='truth' else np.full(len(XX),p[mi,t,0])
            dd=abs(pp-truth[i]);ferr=float(np.max(abs(pp[MAP[mask[t]]]-p[mi,t])))
            assert ferr<2e-13;err['cube_vs_issued']=max(err['cube_vs_issued'],ferr)
            wanted=lookup(l,t)
            fs=dict(nominal_xz=axes=={0,1},planted_partition=planted,both_true_edges=both,raised_middle=raised,
                    equal_outer_raised=ideal,false_nominal=bool(axes-wanted),false_active=bool(active-wanted),correct_active=active==wanted,
                    irreversible_wrong_pair=len(axes)==2 and bool(axes-wanted),contains_x=0 in axes,contains_z=1 in axes,
                    effective_x=0 in active,effective_z=1 in active,any_nonzero=nz>0,whole_function_exact=dd.max()<=1e-12)
            for z in range(5):fs['nonneutral_'+str(z)]=nz==z
            for z in range(1,5):fs['reachable_'+str(z)]=n==z
            for k,hit in fs.items():flags[k].append(bool(hit))
            stats.append((nz,n,dd.mean(),dd.max()))
        for win,(lo,hi) in STEPS.items():
            q=indexed[m,win];s=slice(lo-24,hi-24);ck(q['issues'],hi-lo)
            for k,fs in flags.items():
                matches=np.flatnonzero(fs[s]);assert int(q[k+'_issues'])==len(matches),(m,win,k,q[k+'_issues'],len(matches));ck(q['first_'+k],lo+matches[0] if len(matches) else None)
                ck(q[k+'_censored'],not len(matches))
            nz,n,avg,top=np.asarray(stats[s]).T
            ck(q['nonzero_leaf_issues'],int(nz.sum()));ck(q['reachable_leaf_issues'],int(n.sum()))
            ck(q['mean_domain_absolute_probability_error'],avg.mean());ck(q['mean_domain_max_probability_error'],top.mean())


def scope_charges(q,a,r):
    for col,v in q.items():
        for p in ('own','shared_bank'):
            if not col.startswith(p+'_'):continue
            ck(v,(a[p].get(col[len(p)+1:],0) if a else None))


def historical_selection(rank,cert,tag):
    eligible=[]
    for v in rank['candidates']:
        axes=tuple(v['features']);reach=cert[axes]['reachable_cells']
        if tag=='four' and len(axes)==2 and len(reach)!=4:continue
        if not v['eligible']:continue
        eligible.append((v['objective'],len(reach),axes,v['state']))
    return min(eligible,key=lambda z:z[:3])[-1] if eligible else None


def hypothetical(r,nom,b,x,y,h,truth,start,gate):
    # Independent forward pricing on the four new, originally issued bank panels.
    if not gate:
        if nom:return 'immediate',nom,{},[]
        block=np.array(r['history_block_ids']);mask=~h[block];bb=b[block][mask];yy=y[block][mask]
        if start==24:pass
        options=[]
        for i,d in enumerate(DS):
            p=rotate(bb,d);v=float(np.where(yy,-np.log(p),-np.log1p(-p)).sum()+d*d/2)
            options.append((v,abs(d),d,i))
        return 'global_fallback',[[],[min(options)[-1]]],{},[]
    frozen={'I':r['incumbent_state'],'R':r['refit_state']}
    if nom is not None:
        frozen['T']=nom
        if len(nom[0])==2 and not frozen['I'][0]:
            by={tuple(c['features']):c['state'] for c in r['candidates']}
            frozen['S0']=by[(nom[0][0],)];frozen['S1']=by[(nom[0][1],)]
    vals=defaultdict(dict);ids=list(range(start,min(start+4,216)));mask=h[ids]
    for role,state in frozen.items():
        pp=np.array([rotate(b[i],shape(state,x[i])[1]) for i in ids])
        neg=-np.log1p(-pp);pos=-np.log(pp);obs=np.where(y[ids],pos,neg)
        vals['released'][role]=obs[~mask].sum();vals['held'][role]=obs[mask].sum()
        vals['expected'][role]=((1-truth[ids])*neg+truth[ids]*pos)[mask].sum()
    if len(ids)<4:return 'censored',None,vals,[]
    z=vals['released'];veto=[k for k,(aa,bb) in PAIRS.items() if k!='ri' and aa in z and bb in z and z[aa]-z[bb]<math.log(20 if k=='ti' else 10)]
    choice='T' if 'T' in z and not veto else 'R' if z['I']-z['R']>=math.log(20) else 'I'
    return choice,frozen[choice],vals,veto


def events(csvs,src,read,l,d,err):
    y=read('labels')[...,0];h=read('assessment_mask');truth=read('true_a');b=read('bank_a');p=read('a_probabilities')
    x=((read('feature_masks')[...,None]>>np.arange(12))&1).astype(int)
    meta={tuple(v['features']):v for v in src['domain_catalog']};target=meta[0,1]['partition_id']
    by={k:{(r['policy'],int(r['opening'])):r for r in csvs[k]} for k in ('reviews','openings','displacements')}
    allsteps={};ranks={};reviews={};comparisons={}
    stidx=read('residual_state_ids');catalog=src['residual_states']
    for mi,m in enumerate(RS):
        es=src['policies'][m];rankmap={r['block_id']:r for r in es['openings']}
        audits={r['ranking']['block_id']:r['ranking'] for r in es.get('same_history_audits',[])}
        closes={r['origin']:r for r in es['reviews']};svc={r['review_origin']:r for r in es['first_service']}
        work={(r['kind'],r['opening']):r for r in es['milestone_work']};dates=defaultdict(list)
        for t,rank in rankmap.items():
            own=by['openings'].pop((m,t));assert json.loads(own['incumbent'])==rank['incumbent_state'] and json.loads(own['nominee'])==rank['challenger_state']
            ek=[];rawp=[];per=Counter();sup=Counter()
            for c in rank['candidates']:
                v=meta[tuple(c['features'])];n=v['reachable_leaves'];per[n]+=1;rawp.append(v['partition_id'])
                if c['eligible']:sup[n]+=1;ek.append(v['partition_id'])
            for k,val in [('raw',len(rawp)),('distinct',len(set(rawp))),('eligible',len(ek)),('eligible_distinct',len(set(ek))),
                          ('raw_three',per[3]),('raw_four',per[4]),('eligible_three',sup[3]),('eligible_four',sup[4])]:ck(own[k],val)
            n=rank['challenger_state'];cc=None if n is None else meta[tuple(n[0])]
            ck(own['nominee_planted'],cc is not None and cc['partition_id']==target)
            ck(own['nominee_wrong'],n is not None and bool(set(n[0])-lookup(l,t)))
            ck(own['nominee_nonneutral'],sum(n[1][j]!=5 for j in cc['reachable_cells']) if cc else None)
            if n:dates['nomination'].append((t,t,n,'opening'))
            if t in svc:
                sr=svc[t];i=sr['effective_issue'];state=catalog[stidx[mi,i]]
                assert state==sr['state']
                dates['service'].append((i,t,state,'first_service' if m in GG else 'opening'))
            if t in closes:
                original=closes[t];cur=by['reviews'].pop((m,t))
                r,choice,v,veto=hypothetical(rank,n,b,x,y,h,truth,t,True)
                ck(cur['role'],r);ck(cur['installed_role'],original['installed_role']);ck(cur['effective_issue'],original['effective_issue'])
                assert r==original['decision_role'] and list(veto)==original['vetoes']
                for role,val in v['released'].items():
                    e=abs(val-original['role_losses'][role]);assert e<1e-10;err['replayed_role_losses']=max(err['replayed_role_losses'],e)
                for k,(left,right) in PAIRS.items():
                    for frame,loss in v.items():ck(cur[frame+'_'+k],loss[left]-loss[right] if left in loss and right in loss else None)
                if original['installed_role']=='T':dates['confirmation'].append((original['effective_issue'],t,original['post_state'],'closure'))
            ranked=audits.get(t,rank)
            if 'comparison' not in ranked:continue
            r=by['displacements'].pop((m,t));four=historical_selection(ranked,meta,'four');dom=historical_selection(ranked,meta,'new')
            assert four==json.loads(r['four_nominee']) and dom==json.loads(r['domain_nominee'])
            origin=rank['incumbent_state']
            ck(r['nominee_changed'],four!=dom);ck(r['displaces_present'],four is not None and four!=dom)
            ck(r['originally_absent'],four is None);ck(r['domain_three'],dom is not None and meta[tuple(dom[0])]['reachable_leaves']==3)
            ck(r['same_partition'],(None if four is None else meta[tuple(four[0])]['partition_id'])==(None if dom is None else meta[tuple(dom[0])]['partition_id']))
            states=[]
            for tag,proposal in [('four',four),('domain',dom)]:
                decision,chosen,values,veto=hypothetical(ranked,proposal,b,x,y,h,truth,t,m in GG)
                ck(r[tag+'_decision'],decision);assert json.loads(r[tag+'_chosen'])==chosen and json.loads(r[tag+'_vetoes'])==veto
                states.append(chosen)
                if m in GG:
                    for k,(left,right) in PAIRS.items():
                        for frame,dd in values.items():ck(r[tag+'_'+frame+'_'+k],dd[left]-dd[right] if left in dd and right in dd else None)
            when=closes[t]['effective_issue'] if m in GG else t
            ck(r['effective_issue'],when);ck(r['decided_state_changed'],states[0]!=states[1]);ck(r['issued_state_changed'],when is not None and states[0]!=states[1])
            if when is not None:
                a0,a1=(rotate(b[when],shape(s,x[when])[1]) for s in states)
                # Numeric equality is checked on original issue-style arithmetic to distinguish exact copied zeros.
                def issued(s):
                    off=shape(s,x[when])[1];v=b[when]*np.exp(off);return np.where(off==0,b[when],v/(1-b[when]+v))
                xx0,xx1=map(issued,states);ck(r['next_changed_rows'],np.count_nonzero(xx0!=xx1));ck(r['next_a_changed'],np.any(xx0!=xx1))
                deltas=np.stack((np.log1p(-a1)-np.log1p(-a0),np.log(a1)-np.log(a0)),axis=1)
                correct=deltas[np.arange(len(a0)),y[when]];ex=(1-truth[when])*deltas[:,0]+truth[when]*deltas[:,1]
                ck(r['next_held_n'],int(h[when].sum()));ck(r['next_held_gain'],correct[h[when]].sum());ck(r['next_expected_gain'],ex[h[when]].sum())
            comparisons[m,t]=(four,dom,states)
        for r in [v for v in csvs['firsts'] if v['policy']==m]:
            lo,hi=int(r['lo']),int(r['hi']);term=r['criterion'];all_events=dates[r['event']]
            def qualifies(s,t):
                if term=='wrong_feature':return bool(set(s[0])-lookup(l,t))
                if meta[tuple(s[0])]['partition_id']!=target:return False
                return term=='planted_partition' or DS[s[1][2]]>max(DS[s[1][0]],DS[s[1][3]])
            hit=next((q for q in all_events if lo<=q[0]<hi and qualifies(q[2],q[0])),None)
            if r['event']=='service':
                live=catalog[stidx[mi,lo]]
                if qualifies(live,lo) and not (hit and hit[0]==lo):
                    pre=[q for q in all_events if q[0]<lo]
                    if pre and pre[-1][2]==live:
                        _,o,s,k=pre[-1];hit=(lo,o,s,k)
            ck(r['censored'],hit is None);ck(r['first_issue'],hit[0] if hit else None)
            ck(r['lag'],hit[0]-lo if hit else None);ck(r['originating_opening'],hit[1] if hit else None)
            scope_charges(r,work[hit[3],hit[1]] if hit else None,None)
        ranks[m]=rankmap;reviews[m]=closes;allsteps[m]=dates
    assert not any(by.values())
    for r in csvs['synchronized']:
        o,n=r['original'],r['certified'];t=int(r['opening']);states0,states1=ranks[o][t],ranks[n][t]
        old,new=states0['challenger_state'],states1['challenger_state'];i0,i1=states0['incumbent_state'],states1['incumbent_state']
        samei=i0==i1;shift=old!=new
        f0,c0,_=comparisons[o,t];f1,c1,_=comparisons[n,t]
        for k,v in dict(same_incumbent=samei,same_nominee=not shift,original_history_displaced=f0!=c0,
             domain_history_displaced=f1!=c1,different_on_shared_incumbent=samei and shift,
             different_nominees_without_either_local_displacement=shift and f0==c0 and f1==c1,
             different_nominees_with_inherited_state_and_local_displacement=shift and not samei and (f0!=c0 or f1!=c1)).items():ck(r[k],v)
        when=t if o=='fixed_pair' else reviews[o][t]['effective_issue']
        ck(r['effective_issue'],when)
        if when is not None:
            a0,a1=p[MM.index(o),when],p[MM.index(n),when]
            ck(r['first_rows'],len(a0));ck(r['first_changed_rows'],(a0!=a1).sum());ck(r['first_equal_rows'],(a0==a1).sum())
            ck(r['first_changed_held_rows'],((a0!=a1)&h[when]).sum());ck(r['first_held_rows'],h[when].sum())
            s0,s1=(catalog[stidx[RS.index(pol),when]] for pol in (o,n))
            ck(r['next_state_differs'],s0!=s1);ck(r['different_state_equal_first_forecast'],s0!=s1 and np.array_equal(a0,a1))
    for r in csvs['cases']:
        o,n=r['original'],r['certified'];p0,p1=p[MM.index(o),24:],p[MM.index(n),24:];mask=h[24:]
        gain=np.where(y[24:],np.log(p1/p0),np.log((1-p1)/(1-p0)))[mask].sum()
        ck(r['held_gain'],gain);ck(r['negative'],gain< -1e-8);ck(r['tied'],abs(gain)<=1e-8)
        changes=np.flatnonzero((p0!=p1).any(axis=1));ck(r['changed_issues'],len(changes));ck(r['first_forecast_difference'],24+changes[0] if len(changes) else None)
        for name,m in [('old',o),('new',n)]:
            for prefix,lo in [('initial',24),('post',56)]:
                rr=next(rr for t,rr in ranks[m].items() if t>=lo)
                ck(r[name+'_'+prefix+'_opening'],rr['block_id']);assert json.loads(r[name+'_'+prefix+'_nominee'])==rr['challenger_state']
    for r in csvs['actions']:
        lo,hi=STEPS[r['window']];m=r['policy']
        def scope(table):return [q for q in csvs[table] if q['policy']==m and lo<=int(q['opening'])<hi]
        op,rv,cmp=(scope(n) for n in ('openings','reviews','displacements'))
        ck(r['openings'],len(op));ck(r['reviews'],len(rv));ck(r['paired_choices'],len(cmp))
        for n in ('raw','eligible','distinct','eligible_distinct','raw_three','eligible_three','eligible_three_partitions','raw_four','eligible_four','nominee_planted','nominee_wrong'):
            ck(r[n],sum(int(q[n]) for q in op))
        for n in ('terminal','installed_planted','installed_wrong','initial_global_to_pair'):ck(r[n],sum(int(q[n]) for q in rv))
        for n in ('nominee_changed','displaces_present','same_partition','originally_absent','either_search_opportunity','domain_three','domain_planted','decided_state_changed',
                  'decided_function_changed','issued_state_changed','next_a_changed','next_changed_rows','next_held_n','next_held_gain','next_expected_gain'):
            ck(r[n],sum(float(q[n]) for q in cmp))


def run_case(args):
    law,d,s,source,tmp=args
    with gzip.open(tmp,'rt') as f:tab=json.load(f)
    err=Counter();src=json.loads(source)
    with np.load(OUT/f'{law}_d{d}.npz') as archive:
        get=lambda n:archive[f'seed_{s}_{n}']
        service_stats(tab['service'],src,get,law,err);events(tab,src,get,law,d,err)
    return err


def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def display():
    def get(name):
        p=OUT/FIELDS[name]
        with (gzip.open if p.name.endswith('.gz') else open)(p,'rt',newline='') as f:return list(csv.DictReader(f))
    def grouped(rows,key):
        ret=defaultdict(list)
        for r in rows:ret[key(r)].append(r)
        return ret
    service=grouped([r for r in get('service') if r['window']=='changed'],lambda r:(r['law'],int(r['delay']),r['policy']))
    first=grouped([r for r in get('firsts') if r['window']=='changed' and r['criterion']=='planted_partition'],lambda r:(r['law'],int(r['delay']),r['policy'],r['event']))
    syn=grouped(get('synchronized'),lambda r:(r['law'],int(r['delay']),r['original']))
    audit=grouped(get('displacements'),lambda r:(r['law'],int(r['delay']),r['policy']))
    cases=grouped(get('cases'),lambda r:(r['law'],int(r['delay']),r['original']))
    times=json.loads((OUT/'runtime.json').read_text())['streams']
    measured={(v['law'],v['delay'],v['seed'],p,t['kind'],t['opening']):(t['own_call_ns'],t['bank_call_ns']) for v in times for p in RS for t in v['policies'][p]['milestone_times']}
    averages=defaultdict(list);cnt=0
    with (OUT/'structure_milestone_timing.csv').open(newline='') as f:
        for r in csv.DictReader(f):
            cnt+=1;m=r['policy'];event=r['event'];ls=r['originating_opening']
            kind='opening' if event=='nomination' or m not in GG else 'closure' if event=='confirmation' else 'first_service'
            numbers=None if not ls else measured[r['law'],int(r['delay']),int(r['seed']),m,kind,int(ls)]
            for k,n in [('residual_cumulative_call_ns',None if numbers is None else numbers[0]),
                        ('bank_cumulative_call_ns',None if numbers is None else numbers[1]),('standalone_cumulative_call_ns',None if numbers is None else sum(numbers))]:ck(r[k],n)
            if r['law']=='band' and r['delay']=='2' and r['window']=='changed' and r['criterion']=='planted_partition' and numbers:
                averages[m,event].append(sum(numbers)/1e6)
    exp=[[] for _ in range(6)]
    count=lambda seq,k:sum(float(r[k]) if r[k] else 0 for r in seq)
    for l,d in CASES:
        for m in ('staged','direct','domain_staged','domain_direct','domain_pair','band'):
            items=service[l,d,m];seen=[int(r['lag']) for r in first[l,d,m,'service'] if r['lag']]
            exp[0].append([l,d,m,f'{len(seen)}/24',f'{np.mean(seen):.2f}' if seen else '—',
                          *[int(count(items,k)) for k in ('planted_partition_issues','raised_middle_issues','false_active_issues','nonzero_leaf_issues','whole_function_exact_issues')]])
        for m in ('staged','direct','fixed_pair'):
            q=syn[l,d,m]
            exp[1].append([l,d,m,len(q),len(q)-int(count(q,'same_nominee')),
                    *[int(count(q,k)) for k in ('different_on_shared_incumbent','different_nominees_without_either_local_displacement',
                       'different_nominees_with_inherited_state_and_local_displacement','certified_nominee_three','first_equal_rows',
                       'first_changed_rows','different_state_equal_first_forecast')]])
        for m in ('direct','domain_direct'):
            q=audit[l,d,m];exp[2].append([l,d,m,len(q),
              *[int(count(q,k)) for k in ('nominee_changed','displaces_present','decided_state_changed','issued_state_changed','next_a_changed','next_changed_rows','next_held_n')],
              f"{count(q,'next_held_gain'):+.2f}"])
        q=cases[l,d,'direct'];low=min(q,key=lambda r:float(r['held_gain']));inv=sum(int(r['negative']) for r in q);ties=sum(int(r['tied']) for r in q)
        exp[5].append([l,d,24-inv-ties,ties,inv,low['seed'],f"{float(low['held_gain']):+.2f}",low['first_forecast_difference'] or '—',
                       low['old_first_growth_state'],low['new_first_growth_state']])
    for m in ('direct','staged','domain_staged','domain_direct','domain_pair','band'):
        for e in ('nomination','confirmation','service'):
            subset=[r for r in first['band',2,m,e] if not int(r['censored'])];n=len(subset)
            exp[3].append([m,e,f'{n}/24',*[f'{count(subset,k)/n:,.1f}' if n else '—' for k in ('lag','own_structural_candidates','own_historical_grid_values','shared_bank_bank_expert_rows_issued')],
                           f'{np.mean(averages[m,e]):.2f}' if n else '—'])
    for m in ('truth','bank','root','guarded','unguarded','global','direct','domain_direct','domain_staged','fixed_pair','domain_pair','band'):
        q=service['band',2,m];exp[4].append([m,int(count(q,'whole_function_exact_issues')),
          *[f'{count(q,k)/len(q):.5f}' for k in ('mean_domain_absolute_probability_error','mean_domain_max_probability_error')]])
    lines=(OUT/'structure.md').read_text().splitlines()
    got=[];active=False
    for s in lines:
        if s.startswith('| ---'):got.append([]);active=True
        elif not s.startswith('|'):active=False
        elif active:got[-1].append([q.strip() for q in s.strip('|').split('|')])
    assert len(got)==len(exp)
    for aa,bb in zip(got,exp):assert aa==[[str(v) for v in row] for row in bb],(aa,bb)
    return sum(map(len,got)),cnt


def main():
    begin=time.perf_counter();err=Counter();n=Counter()
    with tempfile.TemporaryDirectory(dir=OUT) as temp,ExitStack() as stack,ProcessPoolExecutor(max_workers=3) as pool:
        readers={}
        for k,name in FIELDS.items():
            f=(gzip.open if name.endswith('.gz') else open)(OUT/name,'rt',newline='')
            readers[k]=itertools.groupby(csv.DictReader(stack.enter_context(f)),lambda r:(r['law'],int(r['delay']),int(r['seed'])))
        for law,d in CASES:
            with gzip.open(OUT/f'{law}_d{d}.jsonl.gz','rt') as source:
                seeds=iter(zip(range(92500,92524),source,strict=True))
                while batch:=list(itertools.islice(seeds,3)):
                    tasks=[]
                    for seed,line in batch:
                        results={}
                        for k,items in readers.items():
                            group,rows=next(items);assert group==(law,d,seed)
                            results[k]=list(rows);n[k]+=len(results[k])
                        fname=Path(temp)/f'{seed}.gz'
                        with gzip.open(fname,'wt',compresslevel=1) as fp:json.dump(results,fp,separators=(',',':'))
                        tasks.append((law,d,seed,line,fname))
                    for result in pool.map(run_case,tasks):
                        for k,v in result.items():err[k]=max(err[k],v)
            print(law,d,'independently verified',flush=True)
        for v in readers.values():assert next(v,None) is None
    displays,times=display()
    names=[*FIELDS.values(),'structure.md','structure_milestone_timing.csv']
    report=dict(status='PASS',streams=96,rows=dict(n),display_rows=displays,milestone_timing_rows=times,max_abs_error=dict(err),
                controlled_sha256=sha(OUT/'controlled.json'),source_sha256={v:sha(HERE/v) for v in ('structure.py','verify_structure.py')},
                exports_sha256={v:sha(OUT/v) for v in names},
                scope='Independent 3072-input function and reachable/nonzero-leaf reconstruction, same-history forward decisions and actual next service, threshold and component gates, displacement, synchronized original versus certified paths, rare/identical/adverse cases, clock and timing milestones, all phase counts and displayed rows.')
    (OUT/'structure_verification.json').write_text(json.dumps(report,indent=2)+'\n')
    print('PASS',dict(n),displays,times,time.perf_counter()-begin,flush=True)


if __name__=='__main__':main()
