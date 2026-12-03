"""Independent check of the published synthetic scores, gains, schedules, exposures and funding."""
import csv
from collections import Counter,defaultdict
from functools import lru_cache
from itertools import combinations,groupby
import gzip
import hashlib
import json
import math
from pathlib import Path
import statistics

import numpy as np

HERE=Path(__file__).resolve().parent;OUT=HERE/'results'
LAWS=('replace','persist','reverse','pulse','weak')
ARMS=('base','warm_anchor','bank','empty_h8','reference','proposal','half','protected_small','protected','protected_large','no_reinvest','bayes','truth')
PRIORITY=('protected','reference','proposal','half','protected_small','protected_large','no_reinvest','bayes','empty_h8','bank','warm_anchor','base','truth')
WRAPS=ARMS[6:12];BUDGETS={'protected_small':.64,'protected':3.2,'protected_large':12.8,'no_reinvest':3.2}
WINDOWS={'full':(24,216),'stable':(24,56),'changed':(56,216),'early':(56,72),'late':(72,216)}
PAIRS=(((),0.),*((t,d) for t in combinations(range(12),2) for d in (-1.,-.5,.5,1.)))
KEYS={'seed_scores':('law','seed','delay','window','policy'),'seed_contrasts':('law','seed','delay','window','left','right'),
    'paired_intervals':('law','delay','window','left','right','metric'),'endpoint_service':('law','seed','delay','window','policy'),
    'gain_support':('law','seed','delay','window','policy','partition'),'seed_shifts':('law','seed','clock','window','policy'),
    'shift_intervals':('law','clock','window','policy','metric')}


ROWS=64
KEYS.update(seed_reviews=('law','seed','delay','window','policy'),exposure=('law','seed','delay','window','policy'),seed_frontier=('law','seed','delay','policy'),bayesian_lanes=('law','seed','delay','lane'))


def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def risk(p,y):return -y*np.log(p)-(1-y)*np.log1p(-p)


class Audit:
    def __init__(self):
        self.tables={};self.files={};self.errors=Counter();self.counts=Counter();self.present=defaultdict(list);self.paired={};self.cards={}
        for name,key in KEYS.items():
            with (OUT/(name+'.csv')).open(newline='') as f:rr=list(csv.DictReader(f))
            self.tables[name]={tuple(r[k] for k in key):r for r in rr};assert len(self.tables[name])==len(rr)
    def stream(self,name):
        f=gzip.open(OUT/(name+'.csv.gz'),'rt',newline='') if name=='capital_prefixes' else (OUT/(name+'.csv')).open(newline='');self.files[name]=(f,csv.DictReader(f))
    def row(self,name,x):
        if name in self.files:r=next(self.files[name][1]);key={k:r.get(k) for k in ('law','clock','seed','policy','issue')}
        else:
            key=tuple(str(x[k]) for k in KEYS[name]);r=self.tables[name].pop(key)
        assert set(r)==set(x),(name,set(r)^set(x))
        for k,v in x.items():
            if isinstance(v,(float,np.floating)):
                err=abs(float(v)-float(r[k]));assert err<3e-9,(name,key,k,r[k],v);self.errors[name]=max(self.errors[name],err)
            elif isinstance(v,(int,np.integer)):assert float(r[k])==int(v),(name,key,k,r[k],v)
            else:assert r[k]==('' if v is None else str(v)),(name,key,k,r[k],v)
        self.counts[name]+=1
        if name in ('seed_scores','exposure','seed_frontier','endpoint_service','seed_reviews','gain_support'):
            if name!='gain_support' or (x['law']=='replace' and x['window']=='full' and x['policy']=='protected'):
                if x.get('window') in (None,'full','changed'):self.present[name,x['law'],x['delay'],x['policy'],x.get('window'),x.get('partition')].append(x)
        if name=='paired_intervals' and x['left']=='protected' and x['right']=='reference':self.paired[x['law'],x['delay'],x['window'],x['left'],x['right'],x['metric']]=x
        if name=='shift_intervals' and x['window']=='full':self.cards[x['law'],x['clock'],x['window'],x['policy'],x['metric']]=x
    def finish(self):
        assert all(not t for t in self.tables.values())
        for f,r in self.files.values():assert next(r,None) is None;f.close()


def interval(audit,name,keys,vals):
    assert len(vals)==24
    mu=float(statistics.mean(vals));h=1.96*statistics.stdev(vals)/math.sqrt(24)
    audit.row(name,dict(**keys,n=24,mean=mu,lo=mu-h,hi=mu+h,lower=sum(x< -1e-8 for x in vals),tied=sum(abs(x)<=1e-8 for x in vals),higher=sum(x>1e-8 for x in vals)))


def endpoint(meta,states,weights,anchors,truth,btrue,n,lo,hi):
    hits=[];activehits=miss=false=wrong=0;cube=[];ea=[];ed=[]
    for t in range(lo,hi):
        g,b=int(truth[t]),btrue[t];s,c=int(states[t]),weights[t];a=int(anchors[t]);nn=int(n[t])
        hit=s==g;hits.append(hit);activehits+=nn*(hit and g!=0);miss+=nn*(not hit and g!=0)
        false+=nn*(s!=0 and not hit);wrong+=nn*(g!=0 and hit and np.sign(b)!=np.sign(c))
        delta=defaultdict(float)
        if a>0:delta[('pair',PAIRS[a][0])]+=PAIRS[a][1]
        delta['pair',PAIRS[meta['U']][0]]-=1;delta['triple',s]+=c;delta['triple',g]-=b
        cube.append(sum(v*v for v in delta.values()));ea.append(abs(delta['triple',meta['ABC']]));ed.append(abs(delta['triple',meta['DEF']]))
    lengths=[len(list(y)) for v,y in groupby(hits) if v];lag=next((j for j,x in enumerate(hits) if x),None)
    ns=n[lo:hi];return dict(denominator=int(ns.sum()),anchor_id=int(anchors[lo]),warm_anchor_correct=int(anchors[lo]==meta['U']),
        initial_issue_tuple=int(states[24]),initial_issue_coef=float(weights[24]),target_matched_cases=int(ns[hits].sum()),
        true_nonempty_served_cases=activehits,missed_nonempty_target_cases=miss,false_residual_cases=false,wrong_sign_cases=wrong,first_match_lag=lag,
        censored=int(lag is None),end_matched=int(hits[-1]),match_episodes=len(lengths),first_match_duration=lengths[0] if lengths else 0,
        longest_match_duration=max(lengths,default=0),mean_abs_ABC_error=float(np.average(ea,weights=ns)),mean_abs_DEF_error=float(np.average(ed,weights=ns)),
        mean_squared_full_cube_logit_error=float(np.average(cube,weights=ns)))


@lru_cache(maxsize=24)
def priorities(seed):
    out=np.empty((192,64),int)
    for j in range(192):
        ranks=sorted(range(64),key=lambda i:(hashlib.sha256(f'R18-synthetic-allocation-v1|{seed}|{24+j}|{i}'.encode()).digest(),i))
        out[j,ranks]=np.arange(64)
    return out


def schedules(audit,original,ar,p,y,theta,law,seed,d,ci,groups):
    scores=p[:,24:];ranking=np.lexsort((np.broadcast_to(priorities(seed),scores.shape),-scores),axis=-1)
    # The globally ranked first three distinct slots maximize the separable panel sum.
    picked=np.empty(scores.shape[:-1]+(3,),int);allowed=np.ones(ranking.shape,bool)
    for k in range(3):
        next_idx=np.argmax(allowed,axis=-1)[...,None];chosen=np.take_along_axis(ranking,next_idx,axis=-1)
        picked[...,k]=chosen[...,0];allowed&=ranking//2!=chosen//2
    expected=np.take_along_axis(np.broadcast_to(theta[24:],scores.shape),picked,axis=-1)
    labels=np.take_along_axis(np.broadcast_to(y[24:],scores.shape),picked,axis=-1)
    probs=np.take_along_axis(scores,picked,axis=-1)
    for key,v in [('rows',picked),('generating_probabilities',expected),('labels',labels),('probabilities',probs)]:
        assert np.array_equal(ar[f'{law}_{seed}_{key}'][ci],v),(law,seed,d,key)
    ref=picked[4]
    for w,(lo,hi) in WINDOWS.items():
        sl=slice(lo-24,hi-24);cost=(hi-lo)*3
        for i,m in enumerate(ARMS):
            equality=(picked[i,sl,:,None]==ref[sl,None,:]).any(axis=-1)
            slots=(picked[i,sl,:,None]//2==ref[sl,None,:]//2).any(axis=-1)
            act=int(labels[i,sl].sum());theory=float(expected[i,sl].sum());changed=int((~equality.all(axis=-1)).sum())
            diff=act-int(labels[4,sl].sum());delta=theory-float(expected[4,sl].sum())
            audit.row('seed_shifts',dict(law=law,seed=seed,clock=d,window=w,policy=m,selected=cost,reference_rows_in_common=int(equality.sum()),
                reference_slots_in_common=int(slots.sum()),different_schedules=changed,covered=act,expected_covered=theory,
                covered_minus_reference=diff,expected_minus_reference=delta))
            groups[law,d,w,m].append((diff,delta,changed))


def first(mask,lo):return next((j+lo for j,b in enumerate(mask) if b),None)


def budget_audit(c,meta,law,seed,d,ci,m,p,r,prop,theta,labels,v,ids,coef,A,lam,charge,original):
    wi=WRAPS.index(m);tup=(ids[ci,4]==ids[ci,5])&(coef[ci,4]==coef[ci,5])&(A[ci,4]==A[ci,5]);od=np.max(abs(prop-r),axis=1)
    eq=(prop==r).all(axis=1);material=od>1e-10;out=p[ARMS.index(m)];moved=np.max(abs(out-r),axis=1)>1e-10
    l=lam[ci,wi];pol=meta['clocks'][str(d)]['policies'][m];key=dict(law=law,seed=seed,delay=d,policy=m)
    for w,(lo,hi) in WINDOWS.items():
        x=l[lo:hi];div=material[lo:hi];mr=moved[lo:hi];s=x[div]
        c.row('exposure',dict(**key,window=w,issues=len(x),bit_equal=int(eq[lo:hi].sum()),equal_full_function=int(tup[lo:hi].sum()),
            divergent=int(div.sum()),materially_moved=int(mr.sum()),lambda_mean=float(statistics.mean(x)),lambda_sum_divergent=float(sum(s)),
            lambda_mean_divergent=float(statistics.mean(s)) if len(s) else None,lambda_min=float(min(x)),lambda_max=float(max(x)),zero=int((x==0).sum()),
            near_zero=int(((x>0)&(x<=1e-6)).sum()),interior=int(((x>1e-6)&(x<1-1e-6)).sum()),near_one=int(((x>=1-1e-6)&(x<1)).sum()),
            one=int((x==1).sum()),first_divergent_issue=first(div,lo),first_material_output_change=first(mr,lo),
            first_material_above_zero_on_difference=first(div&(x>1e-6),lo),first_material_below_one_on_difference=first(div&(x<1-1e-6),lo),
            first_near_zero_on_difference=first(div&(x<=1e-6),lo)))
    if m=='bayes':
        for lane in range(d):
            vals=[-np.log(np.where(labels,x,1-x))[lane::d].sum(axis=1).cumsum() for x in (r,prop,out)]
            e=vals[2]-np.minimum(vals[0],vals[1]);assert max(e)<ROWS*math.log(2)+1e-9
            c.row('bayesian_lanes',dict(law=law,seed=seed,delay=d,lane=lane,issues=len(e),max_prefix_excess=float(max(e)),
                terminal_excess=float(e[-1]),bound=ROWS*math.log(2),terminal_proposal_log_odds=float((vals[0][-1]-vals[1][-1])/64)))
    if m not in BUDGETS:return
    pi=list(BUDGETS).index(m);B=BUDGETS[m]
    worst=np.maximum(np.log(r)-np.log(out),np.log1p(-r)-np.log1p(-out))
    raw=(np.where(labels,np.log(out),np.log1p(-out))-np.where(labels,np.log(r),np.log1p(-r)))*v
    raw=raw.sum(axis=1);dvec=np.where(prop>=r,(prop-r)/(1-r),(r-prop)/r)
    ch=charge[ci,pi];res=original[ci,pi]
    assert np.max(abs(ch+np.log1p(-l[:,None]*dvec)))<2e-13 and np.max(worst-ch)<2e-13
    issued={};open_cash={};earned=lost=removed=0.;sum_price=0.;high_loss=0.;min_free=B;max_open=0.;pg=ng=None;hist=[]
    queue=[(t-d,False) if t>=d else None for t in range(216)]
    chrono=[k for t,early in enumerate(queue) for k in (early,(t,True)) if k is not None]+[(x,False) for x in range(216-d,216)]
    for j,(t,issue) in enumerate(chrono):
        rec=pol['issues' if issue else 'releases'][t];stage='issue' if issue else 'release'
        assert rec['stage']==stage and rec['block_id']==t
        before=B+earned-lost-removed-sum(open_cash.values());assert abs(before-rec['free_before'])<5e-9
        value=float(res[t])
        if issue:
            issued[t]=float(worst[t].sum());open_cash[t]=value;sum_price+=value
            assert value<=before/2+5e-9
        else:
            del issued[t];del open_cash[t];earned+=float(raw[t]);lost+=float(worst[t,~v[t]].sum())
            if m=='no_reinvest':removed+=max(0.,rec['pessimistic_gain'])
            if raw[t]>1e-12 and pg is None:pg=t
            if raw[t]<-1e-12 and ng is None:ng=t
        liability=sum(issued.values());margin=B+earned-lost-liability;cash=B+earned-lost-removed;owed=sum(open_cash.values())
        assert margin>=-1e-8 and abs(rec['free_after']-(cash-owed))<5e-9
        min_free=min(min_free,rec['free_after']);max_open=max(max_open,owed);high_loss=max(high_loss,-earned)
        hist.append((margin,j,t,stage))
        c.row('capital_prefixes',dict(**key,event=j,stage=stage,origin=t,terminal=int(not issue and t+d>=216),exposure=l[t],maximum_full_charge=float(-np.log1p(-dvec[t]).sum()),
            original_charge=value,capacity=rec['capacity'],released_valid_gain=rec['realized_gain'],released_missing_charge=rec['missing_charge'],
            cumulative_valid_gain=earned,cumulative_missing_charge=lost,cumulative_discarded_gain=removed,open_issues=len(issued),emitted_open_liability=liability,
            capital_after=cash,outstanding_after=owed,free_after=cash-owed,all_completion_margin=margin))
    smallest=min(vv[0] for vv in hist)
    # Multiple adjacent prefixes can differ below machine precision. Check the reported index's
    # actual margin as well as the global minimum using the independently computed gains.
    report_key=tuple(str(key[k]) for k in KEYS['seed_frontier']);reported=c.tables['seed_frontier'][report_key];idx=int(reported['minimum_margin_event'])
    selected,j,t,stage=hist[idx];assert abs(selected-smallest)<1e-9
    c.row('seed_frontier',dict(**key,budget=B,minimum_guarantee_margin=smallest,minimum_margin_event=j,minimum_margin_origin=t,minimum_margin_stage=stage,
        maximum_prefix_observed_loss=high_loss,minimum_free_capital=min_free,maximum_outstanding=max_open,total_charged=sum_price,cumulative_valid_gain=earned,
        cumulative_pessimistic_gain=earned-lost,terminal_capital=B+earned-lost-removed,discarded_gains=removed,first_profitable_origin=pg,first_adverse_origin=ng))


PHYSICAL=(None,*combinations(range(12),2),*combinations(range(12),3))
COUNTERS=('reviews','rankings','history_valid_rows','historical_gain','issued_shadows','used_shadows','discarded_shadows','valid_used','valid_discarded',
    'fresh_gain','fresh_expected_gain','discarded_diagnostic_gain','discarded_diagnostic_expected_gain','upper','lower','horizon','terminal_censored',
    'terminal_decisions','terminal_qualified','installed','fill','refit','swap','delete','nominee_matches_origin_target','installed_matching_origin_target','installed_false','service_cases',
    'true_tuple_service_cases','completed_wait_blocks')
FLOATS={'historical_gain','fresh_gain','fresh_expected_gain','discarded_diagnostic_gain','discarded_diagnostic_expected_gain'}


def dot_term(z,i,b):
    if not i or not b:return 0.
    js=PHYSICAL[i];h=z[...,js[0]]*z[...,js[1]]
    if len(js)==3:h=h*z[...,js[2]]
    return b*h


def review_check(audit,meta,law,seed,d,j,mode,path,base,z,q,y,v,theta,target,truth,tu,co,orig,ind,shadow_id,shadow_b,inc,nom):
    key=dict(law=law,seed=seed,delay=d,policy=mode);counts=v.sum(axis=1);horizon=1 if mode.endswith('_h1') else 8
    group={w:Counter({k:(0. if k in FLOATS else 0) for k in COUNTERS}) for w in WINDOWS}
    events={e['origin']:e for e in path['reviews']};rank={r['block_id']:r for r in path['rankings']}
    for w,(lo,hi) in WINDOWS.items():group[w]['rankings']=sum(lo<=t<hi for t in rank)
    changes=list((np.flatnonzero((tu[25:]!=tu[24:-1])|(co[25:]!=co[24:-1]))+25))
    is_open=np.flatnonzero(ind==1)
    assert list(events)==is_open.tolist()
    for t in is_open:
        t=int(t);blocks=np.flatnonzero(orig==t)
        sid,sc,nid,nc=int(tu[t]),float(co[t]),int(shadow_id[t]),float(shadow_b[t])
        hist=np.arange(max(0,t-d-3),t-d+1);hmask=v[hist]
        ls=base[hist]+dot_term(z[hist],sid,sc);lt=base[hist]+dot_term(z[hist],nid,nc)
        hg=float((np.logaddexp(0.,ls)-np.logaddexp(0.,lt)-y[hist]*(ls-lt))[hmask].sum());hn=int(hmask.sum())
        used=discarded=nu=nd=0;gain=expected=dg=de=0.;reason=None;decisive=None
        for stage,k in enumerate(blocks,1):
            k=int(k);mask=v[k];n=int(mask.sum());pp=inc[k][mask];pt=nom[k][mask];yy=y[k][mask]
            rg=float(np.log(np.where(yy,pt/pp,(1-pt)/(1-pp))).sum())
            eg=float((risk(pp,theta[k][mask])-risk(pt,theta[k][mask])).sum())
            assert (shadow_id[k],shadow_b[k])==(nid,nc) and (tu[k],co[k])==(sid,sc)
            authority=reason is None
            if authority:
                used+=1;nu+=n;gain+=rg;expected+=eg
                if nu and gain>=math.log(10):reason='upper'
                elif nu and gain<=-math.log(10):reason='lower'
                elif used==horizon:reason='horizon'
                elif k+d>=216 and k==blocks[-1]:reason='terminal_censored'
                if reason:decisive=k
            else:discarded+=1;nd+=n;dg+=rg;de+=eg
            audit.row('stages',dict(**key,origin=t,issue=k,stage=stage,used=int(authority),discarded=int(not authority),valid=n,terminal=int(k+d>=216),
                stage_gain_used=rg if authority else None,cumulative_gain_used=gain if authority else None,original_panel_observed_gain=rg,
                original_panel_expected_gain=eg,incumbent_tuple=sid,incumbent_coef=sc,nominee_tuple=nid,nominee_coef=nc))
        assert reason is not None and decisive is not None
        terminal=decisive+d>=216;ok=reason=='upper';installed=ok and not terminal;effective=decisive+d if installed else None
        assert (decisive+d in changes)==installed and events[t]['reason']==reason
        end=next((int(x) for x in changes if x>effective),216) if installed else None
        ns=int(counts[effective:end].sum()) if installed else 0
        active=int(counts[effective:end][(truth[effective:end]!=0)&(nid==target[effective:end])].sum()) if installed else 0
        wrong=int(nid!=0 and (nid!=target[effective] or truth[effective]==0)) if installed else None
        action=('fill' if sid==0 else 'delete' if nid==0 else 'refit' if sid==nid else 'swap') if installed else None
        delay=decisive+d-t;ph='stable' if t<56 else 'early' if t<72 else 'late'
        audit.row('reviews',dict(**key,origin=t,origin_phase=ph,incumbent_tuple=sid,incumbent_coef=sc,nominee_tuple=nid,nominee_coef=nc,
            nominee_matches_origin_target=int(nid==target[t]),producing_tuple_on_origin=int(target[t]),producing_coef_on_origin=truth[t],historical_rows=hn,historical_gain=hg,used_stages=used,
            discarded_stages=discarded,used_valid=nu,discarded_valid=nd,cumulative_gain=gain,fresh_expected_gain=expected,
            discarded_diagnostic_gain=dg,discarded_diagnostic_expected_gain=de,last_evidence_issue=decisive,decision_wait_blocks=delay,
            reason=reason,qualified=int(ok),installed=int(installed),terminal=int(terminal),action=action,effective_issue=effective,
            producing_coef_on_install=truth[effective] if installed else None,false_on_install=wrong,service_end_exclusive=end,
            subsequent_installed_cases=ns,subsequent_true_tuple_service_cases=active))
        vals=dict(reviews=1,history_valid_rows=hn,historical_gain=hg,issued_shadows=len(blocks),used_shadows=used,discarded_shadows=discarded,
            valid_used=nu,valid_discarded=nd,fresh_gain=gain,fresh_expected_gain=expected,discarded_diagnostic_gain=dg,discarded_diagnostic_expected_gain=de,
            terminal_decisions=int(terminal),terminal_qualified=int(terminal and ok),installed=int(installed),nominee_matches_origin_target=int(nid==target[t]),
            installed_matching_origin_target=int(installed and nid==target[t]),installed_false=wrong or 0,service_cases=ns,true_tuple_service_cases=active,completed_wait_blocks=delay)
        vals[reason]=1
        if action:vals[action]=1
        for w,(lo,hi) in WINDOWS.items():
            if lo<=t<hi:group[w].update(vals)
    for w,g in group.items():audit.row('seed_reviews',dict(**key,window=w,**g))


LABELS=('Base q','Fixed warm pair','Fixed structural bank','Empty-start fitted H=8','Fixed warm fitted reference','Unrestricted warm-start proposal',
    'Fixed half mixture','Protected B=0.64','Protected B=3.2','Protected B=12.8','B=3.2, gains discarded','Bayesian lane mixture','Generating probability')
TITLES=('Replacement','Persistent','Sign reversal','16-block replacement','Weak emergence')


def markdown(c):
    mode=dict(zip(LABELS,ARMS,strict=True));laws=dict(zip(TITLES,LAWS,strict=True));rows=0;cells=0;d=what=kind=None
    num=lambda x:f'{x:,.2f}'
    def interval(r):return f"{r['mean']:+.2f} [{r['lo']:+.2f}, {r['hi']:+.2f}]"
    def avg(tab,l,delay,m,phase,k,part=None):
        src=c.present[tab,l,delay,m,phase,part];assert len(src)==24,(tab,l,delay,m,phase,k)
        return statistics.mean(v[k] for v in src)
    for ln in (OUT/'tables.md').read_text().splitlines():
        if ln.startswith('### '):
            if 'Delay ' in ln:d=int(ln.split('Delay ')[1][0])
            elif 'delay ' in ln:d=int(ln.split('delay ')[1][0])
            if 'cumulative log loss' in ln:what='observed_loss' if 'realized' in ln else 'expected_loss'
        if not ln.startswith('|'):continue
        vals=[x.strip() for x in ln.strip('|').split('|')]
        if vals[0]=='---':continue
        if vals[0] in ('Model','Law','Scored phase','Delay'):
            kind=tuple(vals);continue
        if kind[0]=='Model':
            m=mode[vals[0]];exp=[num(avg('seed_scores',l,d,m,'full',what)) for l in LAWS];v=vals[1:]
        elif kind[0]=='Law' and kind[2].startswith('Realized difference'):
            l,dl=laws[vals[0]],int(vals[1]);a,b=[c.paired[l,dl,'full','protected','reference',k] for k in ('observed','expected')]
            exp=[interval(a),f"{a['lower']}/{a['tied']}/{a['higher']}",interval(b)];v=vals[2:]
        elif kind[0]=='Scored phase':
            exp=[interval(c.paired['replace',d,vals[0],'protected','reference',k]) for k in ('observed','expected')];v=vals[1:]
        elif kind[1]=='Policy':
            l,m=laws[vals[0]],mode[vals[1]];es=c.present['exposure',l,d,m,'full',None];cs=c.present['seed_frontier',l,d,m,None,None]
            den=sum(r['divergent'] for r in es);x=sum(r['lambda_sum_divergent'] for r in es)/den if den else 1.
            exp=[f'{x:.4f}',num(statistics.mean(r['cumulative_valid_gain'] for r in cs)),f"{min(r['minimum_free_capital'] for r in cs):.3g}",
                num(max(BUDGETS[m]-r['minimum_guarantee_margin'] for r in cs)),num(statistics.mean(r['discarded_gains'] for r in cs))];v=vals[2:]
        elif kind[2].startswith('Fixed match'):
            l,dl=laws[vals[0]],int(vals[1]);g=c.present['seed_reviews',l,dl,'proposal','full',None]
            exp=[f"{avg('endpoint_service',l,dl,m,'changed','target_matched_cases')/10240:.1%}" for m in ('reference','proposal')]
            exp.extend(str(sum(r[k] for r in g)) for k in ('reviews','installed','installed_false','terminal_qualified','discarded_shadows'));v=vals[2:]
        elif kind[0]=='Delay':
            dl,part=int(vals[0]),vals[1].replace(' ','_');exp=[num(avg('gain_support','replace',dl,'protected','full',k,part)) for k in ('cases','observed_gain','expected_gain')];v=vals[2:]
        elif kind[3]=='Panels with changed selections':
            l,dl,m=laws[vals[0]],int(vals[1]),mode[vals[2]]
            exp=[interval(c.cards[l,dl,'full',m,k]) for k in ('different_schedules','covered_minus_reference','expected_minus_reference')];v=vals[3:]
        else:raise AssertionError(kind)
        assert exp==v,(kind,vals,exp)
        rows+=1;cells+=len(v)
    assert rows==170 and cells==724,(rows,cells)
    return rows,cells


def main():
    c=Audit();c.stream('capital_prefixes');c.stream('reviews');c.stream('stages');pairs=defaultdict(list);shifts=defaultdict(list);ref={}
    meta=json.loads((OUT/'controlled.json').read_text())
    assert meta['freeze_sha256']==sha(HERE/'freeze.json')
    with np.load(OUT/'shift_schedules.npz',allow_pickle=False) as sched:
        for law in LAWS:
            ap,el=OUT/(law+'.npz'),OUT/(law+'.jsonl.gz');ref[law]=[sha(ap),sha(el)]
            assert ref[law]==[meta['ledgers'][ap.name],meta['event_ledgers'][el.name]]
            with np.load(ap,allow_pickle=False) as ar,gzip.open(el,'rt') as evts:
                for seed,line in zip(range(91800,91824),evts,strict=True):
                    x=json.loads(line);assert x['seed']==seed
                    get=lambda k:ar[f'seed_{seed}_{k}']
                    p0,er0=get('probabilities'),get('expected_losses');theta,v,y=(get(k) for k in ('true_probabilities','valid','labels'))
                    ids,coef,asid,tru,beta=(get(k) for k in ('residual_tuple_ids','residual_coefficients','anchor_ids','true_residual_tuple_ids','true_residual_coefficients'))
                    lam,charge,orig=get('exposures'),get('protected_row_charges'),get('issue_reservations')
                    n=v.sum(axis=1);led={}
                    sh_orig,sh_index,sh_id,sh_coef,sh_inc,sh_nom=(get(k) for k in ('review_origins','shadow_indices','shadow_tuple_ids','shadow_coefficients','shadow_incumbent_probabilities','shadow_probabilities'))
                    z=np.where(get('feature_masks')[:,:,None]&(1<<np.arange(12)),1,-1).astype(np.int8);q=get('bases')
                    for ci,d in enumerate((2,1)):
                        pp=np.concatenate((p0[ci],theta[None]),axis=0);r,prop=pp[4:6]
                        obs=-np.log(np.where(y,pp,1-pp))*v;expected=risk(pp,theta)*v
                        assert np.max(abs(expected[:-1]-er0[ci]))<2e-14
                        same=(ids[ci,4]==ids[ci,5])&(coef[ci,4]==coef[ci,5])&(asid[ci,4]==asid[ci,5])
                        match_r,match_p=ids[ci,4]==tru,ids[ci,5]==tru
                        masks=dict(proposal_above=prop>r,proposal_below=prop<r,equal_probability=prop==r,equal_function=same[:,None],different_function=~same[:,None],
                            both_match_target=(match_r&match_p)[:,None],reference_only_matches=(match_r&~match_p)[:,None],
                            proposal_only_matches=(match_p&~match_r)[:,None],neither_matches=(~match_r&~match_p)[:,None])
                        for w,(lo,hi) in WINDOWS.items():
                            den=int(n[lo:hi].sum());xx=obs[:,lo:hi].sum(axis=(1,2));ee=expected[:,lo:hi].sum(axis=(1,2))
                            for i,m in enumerate(ARMS):
                                key=dict(law=law,seed=seed,delay=d,window=w,policy=m)
                                c.row('seed_scores',dict(**key,cases=den,observed_loss=xx[i],expected_loss=ee[i],observed_per_case=xx[i]/den,expected_per_case=ee[i]/den,
                                    realized_regret=xx[i]-xx[-1],expected_regret=ee[i]-ee[-1]))
                                led[d,w,m]=xx[i],ee[i]
                                if i<6 and m!='bank':c.row('endpoint_service',dict(**key,**endpoint(x,ids[ci,i],coef[ci,i],asid[ci,i],tru,beta,n,lo,hi)))
                                if not 5<=i<12:continue
                                for label,mask in masks.items():
                                    g=v[lo:hi]&mask[lo:hi]
                                    c.row('gain_support',dict(**key,partition=label,cases=int(g.sum()),observed_gain=float((obs[4,lo:hi]-obs[i,lo:hi])[g].sum()),
                                        expected_gain=float((expected[4,lo:hi]-expected[i,lo:hi])[g].sum())))
                            for a,b in combinations(PRIORITY,2):
                                vls=np.subtract(led[d,w,a],led[d,w,b]);pairs[law,d,w,a,b].append(vls)
                                c.row('seed_contrasts',dict(law=law,seed=seed,delay=d,window=w,left=a,right=b,observed=vls[0],expected=vls[1]))
                        schedules(c,ar,sched,pp,y,theta,law,seed,d,ci,shifts)
                        anchor=int(asid[ci,1,24]);offset=np.log(q)-np.log1p(-q)
                        if anchor:offset+=dot_term(z,1+(anchor-1)//4,PAIRS[anchor][1])
                        for j,model in enumerate(('empty_h8','proposal')):
                            mi=ARMS.index(model)
                            review_check(c,x,law,seed,d,j,model,x['clocks'][str(d)]['policies'][model],offset,z,q,y,v,theta,tru,beta,ids[ci,mi],coef[ci,mi],
                                sh_orig[ci,j],sh_index[ci,j],sh_id[ci,j],sh_coef[ci,j],sh_inc[ci,j],sh_nom[ci,j])
                        for m in WRAPS:budget_audit(c,x,law,seed,d,ci,m,pp,r,prop,theta,y,v,ids,coef,asid,lam,charge,orig)
                    for w in WINDOWS:
                        for m in ARMS:
                            vals=np.subtract(led[2,w,m],led[1,w,m]);pairs[law,'2-minus-1',w,m,m].append(vals)
                            c.row('seed_contrasts',dict(law=law,seed=seed,delay='2-minus-1',window=w,left=m,right=m,observed=vals[0],expected=vals[1]))
    for (law,d,w,a,b),rows in pairs.items():
        for j,metric in enumerate(('observed','expected')):interval(c,'paired_intervals',dict(law=law,delay=d,window=w,left=a,right=b,metric=metric),[float(v[j]) for v in rows])
    for (law,d,w,m),rows in shifts.items():
        for j,metric in enumerate(('covered_minus_reference','expected_minus_reference','different_schedules')):interval(c,'shift_intervals',dict(law=law,clock=d,window=w,policy=m,metric=metric),[float(v[j]) for v in rows])
    report_rows,report_cells=markdown(c);c.finish()
    names=sorted([*(n+'.csv' for n in KEYS),*(n+('.csv.gz' if n=='capital_prefixes' else '.csv') for n in c.files),'shift_schedules.npz','tables.md'])
    receipt=dict(status='PASS',source_sha256=sha(Path(__file__)),controlled_sha256=sha(OUT/'controlled.json'),freeze_sha256=meta['freeze_sha256'],
        source_ledgers_sha256=ref,export_sha256={n:sha(OUT/n) for n in names},checked_rows=dict(c.counts),max_error=dict(c.errors),
        paired_seeds=24,markdown_rows=report_rows,markdown_numeric_cells=report_cells,case_schedules_checked=120*2*192*len(ARMS),selected_row_ids_checked=120*2*192*len(ARMS)*3)
    (OUT/'exports_verification.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n');print('PASS',dict(c.counts))


if __name__=='__main__':main()
