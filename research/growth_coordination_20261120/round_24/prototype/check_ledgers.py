"""Independent source generator, full stump bank, historical residual fits and prospective evidence audit."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import argparse
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
import random
import resource
import struct
import sys
import time
import numpy as np
import residual_fixture as f
from test_residual import targets
HERE=f.HERE;ROOT=HERE.parents[3];OUT=HERE/'results';R22=HERE.parents[1]/'round_22/prototype';sys.path.insert(0,str(R22))
from gate_head import GateHead
W,B,N,J=24,216,64,12;SEEDS=range(92400,92424);STRATA=(('interaction',2),('interaction',1),('main_effect',2),('stationary',2))
MODES=('base','root','immediate','guarded','unguarded','bank','pooled','rolling','global','staged','direct','fixed_stump','fixed_pair','truth')
NATIVE=('root','immediate','guarded','unguarded','base');RES=('global','staged','direct','fixed_stump','fixed_pair');RN=f.MODES[1:]
def file_sha(path):
    with path.open('rb') as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
def blob(v):return hashlib.sha256(np.ascontiguousarray(v).view('u1')).hexdigest()
def stamp(tag,t,*vals):
    h=hashlib.sha256(tag.encode()+b'\0'+struct.pack('<i',t))
    for z in vals:h.update(np.ascontiguousarray(z.astype(z.dtype.newbyteorder('<'),copy=False)).view('u1'))
    return np.frombuffer(h.digest(),np.uint8)
def eq(a,b,tag=''):assert a==b,(tag,a,b)
def near(x,y,tag,err,tol=5e-10):
    p,q=np.asarray(x),np.asarray(y);eq(p.shape,q.shape,tag);assert np.array_equal(np.isnan(p),np.isnan(q)),tag
    d=float(np.nanmax(abs(p-q),initial=0.));assert d<=tol,(tag,d,tol);err[tag]=max(err[tag],d)
def as_state(s):return None if s is None else (tuple(s[0]),tuple(s[1]))
def check_state(s,v,tag=''):eq(as_state(s),f.index_state(v),tag)
def clock_origins(t,d):return list(range(max(0,t-d-3),t-d+1))
def generator(seed,law,a,err):
    r=random.Random(seed);x=np.empty((B,N,J),np.uint8);ua=np.empty((B,N));ub=ua.copy()
    for t in range(B):
        balanced=[i//16 for i in range(N)];r.shuffle(balanced)
        for j,n in enumerate(balanced):
            x[t,j,:2]=[n//2,n%2];x[t,j,2:]=[r.randrange(2) for _ in range(J-2)]
            ua[t,j]=r.random();ub[t,j]=r.random()
    sx=2*x[...,0].astype(int)-1;sz=2*x[...,1].astype(int)-1;logits=np.zeros((B,N))
    if law in ('interaction','main_effect'):logits[56:]=.5*sx[56:]
    if law=='interaction':logits[56:]+=sx[56:]*sz[56:]
    theta=1/(1+np.exp(-logits));p=np.stack(((1-theta)/2,theta/2,(1-theta)/2,theta/2),axis=-1)
    y=np.stack((ua<theta,ub<.5),axis=-1).astype(np.int8)
    hold=np.zeros((B,N),bool)
    for t in range(W,B):hold[t]=[hashlib.sha256(f'R24-A|{seed}|{t}|{j}'.encode()).digest()[0]<64 for j in range(N)]
    mask=np.ones(y.shape,bool);mask[...,0]=~hold;mask[W:,:,1]=False;feedback=np.where(mask,y,-1).astype(np.int8)
    for name,v in dict(assessment_mask=hold,labels=y,native_valid=np.ones_like(mask),experiment_mask=mask,released_labels=feedback,
                       feature_masks=x.astype(int)@(2**np.arange(J)),a_uniforms=ua,b_uniforms=ub).items():assert np.array_equal(a[name],v),name
    assert (a['bases']==.25).all() and (a['base_a']==.5).all()
    near(a['true_a'],theta,'known_A_generator',err,2e-16);near(a['true_probabilities'],p,'known_joint_generator',err,2e-16)
    for t in range(B):
        for field,tag,parts in [('input_hash','input',(a['bases'][t],a['base_a'][t],x[t])),('release_hash','release',(feedback[t],)),
            ('latent_hash','latent',(y[t],a['true_a'][t],a['true_probabilities'][t],ua[t],ub[t],hold[t]))]:
            assert np.array_equal(a[field][t],stamp(tag,t,*parts)),field
    return x,feedback

def bank(t,d,x,y):
    if t<W:return np.full(N,.5),None
    ids=clock_origins(t,d);xhist=x[ids].reshape(-1,J);yy=y[ids,:,0].ravel();valid=yy>=0;xhist=xhist[valid];yy=yy[valid];rates=f.sigmoid_bank(.5,np.asarray(f.GRID))
    zero=-np.log1p(-rates);one=-np.log(rates);n1=yy.sum();whole=(len(yy)-n1)*zero+n1*one
    keep=np.where(~np.eye(11,dtype=bool));cost=[whole[5],*np.delete(whole,5)]
    for j in range(J):
        on=xhist[:,j]!=0;p=yy[on].sum();n=on.sum();high=(n-p)*zero+p*one;low=whole-high
        cost.extend((low[:,None]+high[None,:])[keep])
    cost=np.asarray(cost);weights=np.exp(cost.min()-cost);weights[1:]/=len(weights)-1;weights/=weights.sum()
    agg=np.empty((N,11));agg[:,5]=weights[0];agg[:,np.arange(11)!=5]=weights[1:11]
    for j,z in enumerate(weights[11:].reshape(J,110)):
        table=np.zeros((11,11));table[keep]=z;agg+=np.where(x[t,:,j,None],table.sum(axis=0),table.sum(axis=1))
    return agg@rates,weights

def audit_controls(a,x,y,pol,d,err,c):
    """Frozen original R22 public call refit plus independent direct bank/catalogue and count rates."""
    heads={m:GateHead(J,m,d,W) for m in NATIVE};cats=pol['native_trees'];pos={m:Counter() for m in NATIVE}
    serial=lambda v:json.loads(json.dumps(v,default=lambda q:q.item() if isinstance(q,np.generic) else q.tolist()))
    for op,t,tail in f.clock(B,d):
        if op=='release':
            for m,head in heads.items():
                rec=head.release(t,y[t],terminal=tail);ev=pol['policies'][m]
                for prop,field in [('progress','stages'),('review','reviews')]:
                    val=rec[prop]
                    if val:
                        z=ev[field][pos[m][field]];pos[m][field]+=1
                        for k,v in val.items():eq(z[k],serial(v),(m,field,t,k))
            continue
        q=a['bases'][t];mi=a['base_a'][t]
        for m,head in heads.items():
            p=head.issue(t,q,x[t],m=mi);idx=MODES.index(m)
            assert np.array_equal(a['a_probabilities'][idx,t],p.a_probabilities);assert np.array_equal(a['probabilities'][idx,t],p.probabilities)
            eq(cats[a['native_tree_ids'][NATIVE.index(m),t]],serial(p.tree));ev=pol['policies'][m]
            for raw in p.service_comparisons:
                z=ev['first_service'][pos[m]['first_service']];pos[m]['first_service']+=1
                expected={k:serial(v) for k,v in raw.items() if not k.endswith('probabilities')}
                for role in ('incumbent','parent','nominee'):
                    pj=raw.get(role+'_probabilities')
                    if pj is not None:expected[role+'_forecast_sha256']=stamp('forecast',t,pj,raw[role+'_a_probabilities']).tobytes().hex()
                eq(z,expected,(m,t,'original native first service'))
            if p.ranking is not None:
                rr=ev['openings'][pos[m]['openings']];pos[m]['openings']+=1;eq(rr,serial(p.ranking),(m,t,'native ranking'))
            if p.shadow_tree is not None:
                z=ev['shadow_issues'][pos[m]['shadow_issues']];pos[m]['shadow_issues']+=1
                eq(z['nominee_hash'],stamp('forecast',t,p.shadow_probabilities,p.shadow_a_probabilities).tobytes().hex())
                if p.parent_tree is not None:eq(z['parent_hash'],stamp('forecast',t,p.parent_probabilities,p.parent_a_probabilities).tobytes().hex())
        bp,w=bank(t,d,x,y);near(bp,a['bank_a'][t],'independent_bank_rate',err,3e-13)
        assert np.array_equal(a['bank_a'][t],a['a_probabilities'][MODES.index('bank'),t])
        if w is not None:
            native=a['bank_weights'][t-W];near(w,native,'independent_bank_weight',err,2e-12)
            eq(blob(native),a['bank_weight_hash'][t-W].tobytes().hex());c['bank_vectors']+=1
        for nm,ids in [('pooled',list(range(t-d+1))),('rolling',clock_origins(t,d))]:
            yy=y[ids,:,0] if ids else np.empty(0);rate=(1+int((yy==1).sum()))/(2+int((yy>=0).sum()))
            assert np.all(a['a_probabilities'][MODES.index(nm),t]==rate)
    for m in heads:
        for k in ('openings','stages','reviews','shadow_issues','first_service'):eq(pos[m][k],len(pol['policies'][m].get(k,[])),(m,k))
    c['inherited_native_trajectories']+=len(heads)

def gains(v):
    return {k:v[a]-v[b] if a in v and b in v else None for k,a,b in
            [('ti','I','T'),('ri','I','R'),('tr','R','T'),('ts0','S0','T'),('ts1','S1','T')]}

def verify_losses(actual,expected,tag,err):
    eq(set(actual),set(expected),tag)
    for k,v in expected.items():
        if v is None:eq(actual[k],None,tag)
        else:near(actual[k],v,tag,err,4e-10)

class SharedSearch(f.Oracle):
    def fit(self):
        if self.last not in self.cache:self.cache[self.last]=f.fit_table(self.history[-4:],self.width)
        return self.cache[self.last]

def audit_residual(a,x,y,rec,d,err,c):
    cache={};cat=rec['residual_states'];bank_idx=MODES.index('bank')
    for ri,(nm,mode) in enumerate(zip(RES,RN)):
        o=SharedSearch(J,mode,d,W);o.cache=cache;ev=rec['policies'][nm];idx=MODES.index(nm);pos=Counter();work=Counter();next_service=None
        def pop(key):
            j=pos[key];pos[key]+=1;return ev[key][j]
        for op,t,tail in f.clock(B,d):
            if op=='release':
                st,e=o.release(t,y[t,:,0],tail)
                if st:
                    z=pop('stages');eq((z['origin'],z['block_id'],z['shadow_index'],z['release_before_issue'],z['terminal']),
                        (st['origin'],t,st['used'],None if tail else t+d,tail),'stage chronology')
                    eq(z['known_a_count'],st['known']);verify_losses(z['role_losses'],st['loss'],'stage_loss',err)
                    verify_losses(z['gains'],gains(st['loss']),'stage_gain',err)
                    verify_losses(z['cumulative_role_losses'],st['cumulative'],'cum_loss',err)
                    verify_losses(z['cumulative_gains'],gains(st['cumulative']),'cum_gain',err)
                    for role,state in o.opens[st['origin']]['roles'].items():check_state(z['role_states'][role],state)
                    work['used_review_blocks']+=1;work['review_loss_slots']+=st['known']*len(st['loss']);c['priced_prospective_panels']+=1
                if e:
                    z=pop('reviews');eq(z['issued_issue_ids'],list(range(e['origin'],t+1)));eq(z['reason'],'four_releases' if e['full'] else 'terminal_censored')
                    eq((z['origin'],z['block_id'],z['decision_role'],z['installed_role'],z['terminal'],z['effective_issue_id'],z['cumulative_known_a']),
                       (e['origin'],t,e['role'],e['installed'],tail,e['effective'],e['known']),'closure and first effective clock')
                    vetoes=[k for k,n in [('ti',f.U20),('tr',f.U10),('ts0',f.U10),('ts1',f.U10)] if e['full'] and e['gains'][k] is not None and e['gains'][k]<n]
                    eq(list(z['vetoes']),vetoes);eq(z['qualified'],e['role'] in ('T','R'));eq(z['installed'],bool(e['installed']))
                    verify_losses(z['gains'],e['gains'],'closure_gains',err);verify_losses(z['role_losses'],e['loss'],'closure_losses',err);check_state(z['post_state'],e['post'])
                    eq(z['effective_issue'],None if tail else t+d)
                    if not tail:next_service=e
                    if e['installed']:work['structural_installs' if e['installed']=='T' else 'refit_installs']+=1
                    work['completed_reviews' if e['full'] else 'terminal_censored']+=1
                    work['retained_decisions']+=int(e['full'] and not tail and e['role']=='I')
                    work['terminal_qualified_uninstalled']+=int(tail and e['role'] in ('T','R'))
                    for k in vetoes:work[k+'_vetoes']+=1
                    c['closure_'+e['role']]+=1
                continue
            old=o.state;b=a['bank_a'][t];q=a['probabilities'][bank_idx,t]
            p=o.issue(t,q,b,x[t]);check_state(cat[int(a['residual_state_ids'][ri,t])],o.state)
            near(a['a_probabilities'][idx,t],p['a'],'residual_a',err,2e-15);near(a['probabilities'][idx,t],p['q'],'residual_joint',err,2e-15)
            if o.fit_at_open is not None:
                z=pop('openings');table=o.fit_at_open;wanted=targets(mode,old,table);best=f.choose(table,wanted);ids=clock_origins(t,d)
                eq(z['block_id'],t);eq(z['history_block_ids'],ids);eq(z['history_rows'],len(ids)*N)
                hist=y[ids,:,0];cnt=int((hist>=0).sum());eq((z['known_a_count'],z['a_zero_count'],z['a_one_count']),(cnt,int((hist==0).sum()),int((hist==1).sum())))
                check_state(z['incumbent_state'],old);check_state(z['selected_state'],o.state);check_state(z['challenger_state'],best.state if best else None)
                eq({tuple(v['features']) for v in z['candidates']},wanted);eq(z['attempted_candidates'],len(wanted))
                nr=sum(table[ax].eligible() for ax in wanted);eq((z['eligible_candidates'],z['ineligible_candidates']),(nr,len(wanted)-nr))
                for row,required in [(v,True) for v in z['candidates']]+[(v,False) for v in [z['refit'],*z['nested'].values()] if v is not None]:
                    fit=table[tuple(row['features'])];eq(tuple(row['cell_counts']),fit.counts);eq(row['eligible'],fit.eligible() if required else True)
                    if required and not fit.eligible():
                        assert all(row[k] is None for k in ('state','objective','data_loss','penalty'))
                    else:
                        pen=math.fsum(v*v/2 for v in fit.state[1])
                        check_state(row['state'],fit.state,(nm,t,fit.state));near(row['objective'],fit.value,'historical_objective',err,8e-12)
                        near(row['penalty'],pen,'historical_penalty',err,0);near(row['data_loss'],fit.value-pen,'historical_data_loss',err,8e-12)
                    c['candidate_fit_records']+=1
                work.update(openings=1,rankings=1,structural_candidates=len(wanted),eligible_candidates=nr,ineligible_candidates=len(wanted)-nr,
                    candidate_cells=sum(2**len(ax) for ax in wanted),history_blocks_read=len(ids),history_rows_read=len(ids)*N,history_known_a_rows=cnt,historical_grid_values=cnt*len(f.GRID))
                c['historical_openings']+=1
            if t>=W:
                dedup=set(p['roles'].values())
                work['unique_role_states_issued']+=len(dedup);work['role_reference_rows']+=N*len(p['roles'])
                work['shadow_role_rows']+=N*(len(p['roles'])-1);work['distinct_a_forecast_rows']+=N*len(dedup)
                work['joint_lift_rows']+=N*len(dedup);work['routed_feature_tests']+=N*sum(len(st[0]) for st in dedup)
                work['bank_probability_rows_read']+=N;work['reference_joint_values_read']+=4*N
                work['validated_features']+=J*N;work['unique_joint_arrays_emitted']+=len(dedup)
                work['joint_array_bytes_emitted']+=N*4*8*len(dedup);work['assessor_only_joint_bytes_emitted']+=N*4*8*(len(dedup)-1)
                if mode in f.GATED:
                    work['review_stage_issues']+=int(o.ticket is not None and t-o.ticket['origin']<4)
                    work['pending_wait_issues']+=int(o.ticket is not None and t-o.ticket['origin']>=4)
                work['served_nonzero_offset_rows']+=int(np.count_nonzero(np.asarray(o.state[1])[f.cells(x[t],o.state[0])]))
            if ri<3:
                if o.ticket and t-o.ticket['origin']<4:
                    z=pop('shadow_issues');eq((z['block_id'],z['review_origin'],z['shadow_index'],z['pending_review_block']),
                        (t,o.ticket['origin'],t-o.ticket['origin']+1,o.ticket['origin']))
                    eq(z['role_state_ids'],a['role_state_ids'][ri,:,t].tolist())
                for i,k in enumerate(f.ROLES):
                    ix=ri,i,t;rid=int(a['role_state_ids'][ix]);pa=a['role_a_probabilities'][ix];pj=a['role_probabilities'][ix];h=a['role_hash'][ix]
                    if k in p['roles']:
                        assert rid>=0;check_state(cat[rid],p['roles'][k]);near(pa,p['prob'][k],'issued_role_a',err,2e-15);near(pj,f.lift(q,p['prob'][k]),'issued_role_joint',err,2e-15)
                        assert np.array_equal(h,stamp('forecast',t,pj,pa));c['role_forecasts']+=1
                    else:assert rid==-1 and np.isnan(pa).all() and np.isnan(pj).all() and not h.any()
            if next_service is not None or ri>=3 and o.fit_at_open is not None:
                z=pop('first_service');eq(z['effective_issue'],t);check_state(z['state'],o.state);check_state(cat[z['state_id']],o.state)
                eq(z['forecast_hash'],a['forecast_hash'][idx,t].tobytes().hex());c['actual_first_services']+=1
                if next_service:
                    eq((z['source'],z['review_origin'],z['decision_role'],z['installed_role']),('closure',next_service['origin'],next_service['role'],next_service['installed']));next_service=None
                else:eq((z['source'],z['review_origin']),('immediate',t))
        for key in ('openings','stages','reviews','first_service','shadow_issues'):eq(pos[key],len(ev.get(key,[])),(nm,key))
        totals=ev['work'];eq(totals['pending_blocks'],[]);eq(totals['history_block_ids'],list(range(B-4,B)));eq(totals['peak_pending_rows'],N*d)
        for part,lo,hi in [('warm',0,W),('scored',W,B)]:
            z=totals[part];kn=int((y[lo:hi,:,0]>=0).sum())
            for k,v in dict(issue_blocks=hi-lo,release_blocks=hi-lo,issued_rows=(hi-lo)*N,released_rows=(hi-lo)*N,known_a_rows=kn,
                a_zero_rows=int((y[lo:hi,:,0]==0).sum()),a_one_rows=int((y[lo:hi,:,0]==1).sum()),served_a_score_rows=kn,
                bank_probability_rows_read=(hi-lo)*N,history_blocks_added=hi-lo,terminal_releases=0 if lo==0 else d).items():eq(z[k],v,(nm,part,k));c['work_counters']+=1
        for k,v in work.items():eq(totals['scored'][k],v,(nm,k));c['work_counters']+=1
        c['independent_residual_trajectories']+=1

WINDOWS={'full':(W,B),'stable':(W,56),'changed':(56,B),'early_changed':(56,72),'post_early':(72,B),'late':(120,B)}
def score(a):
    """Assessor-only pass. No generated label/rate enters the bank, historical fits, or tickets."""
    actual=a['labels'];truth=a['true_a'];hold=a['assessment_mask'];p=a['a_probabilities'];joint=a['probabilities'];law=a['true_probabilities']
    y=actual[...,0].astype(bool);state=actual[...,0].astype(int)+2*actual[...,1]
    scores={}
    for mi,nm in enumerate(MODES):
        rate=p[mi];lp=-np.log(rate);lq=-np.log1p(-rate);jg=-np.log(joint[mi]);jl=np.take_along_axis(jg,state[...,None],axis=-1)[...,0]
        for frame,mask in [('held',hold),('released_a',~hold),('all',np.ones_like(hold))]:
            for win,(lo,hi) in WINDOWS.items():
                sl=slice(lo,hi);keep=mask[sl];tar=y[sl][keep];theta=truth[sl][keep];u=rate[sl][keep];pp=lp[sl][keep];qq=lq[sl][keep]
                n=len(tar);busy=int(tar.sum());z=float(qq[~tar].sum());one=float(pp[tar].sum());ez=float(((1-theta)*qq).sum());eo=float((theta*pp).sum())
                bin_no=np.searchsorted(np.arange(1,10)/10,u,side='right')
                bcal=lambda values:float(abs(np.bincount(bin_no,weights=values,minlength=10)).sum()/n)
                result=dict(n=n,busy=busy,quiet=n-busy,zero_loss=z,one_loss=one,a_loss=z+one,expected_zero_loss=ez,expected_one_loss=eo,
                    expected_a_loss=ez+eo,joint_loss=float(jl[sl][keep].sum()),expected_joint_loss=float((jg[sl][keep]*law[sl][keep]).sum()),
                    brier=float(((u-tar)**2).mean()),expected_brier=float(((u-theta)**2+theta*(1-theta)).mean()),mean_loss=(z+one)/n,
                    absolute_probability_error=float(np.abs(u-theta).mean()),binned_absolute_error=bcal(tar-u),true_binned_absolute_error=bcal(theta-u))
                scores['|'.join((nm,frame,win))]=result
    return scores

def verify(a,rec,law,d,seed):
    c=Counter();err=Counter();x,y=generator(seed,law,a,err)
    for t in range(B):
        ids=clock_origins(t,d);eq(a['history_block_ids'][t].tolist(),[-1]*(4-len(ids))+ids)
        eq(int(a['release_before_issue'][t]),t+d if t+d<B else -1)
    for i,nm in enumerate(MODES):
        for t in range(B):
            pp=a['a_probabilities'][i,t];pj=a['probabilities'][i,t]
            assert np.array_equal(a['forecast_hash'][i,t],stamp('forecast',t,pj,pp))
            assert np.all((pp>0)&(pp<1));near(pj[:,1]+pj[:,3],pp,'marginal',err,2e-15)
            near(pj,f.lift(a['bases'][t],pp),'joint_conditional',err,2e-15)
            if nm=='truth':assert np.array_equal(pp,a['true_a'][t]) and np.array_equal(pj,a['true_probabilities'][t])
            else:
                z=rec['policies'][nm]['release_receipts'][t];eq(z['feedback_hash'],a['release_hash'][t].tobytes().hex())
                yy=y[t,:,0];zero=yy==0;one=yy==1
                eq((z['block_id'],z['release_before_issue'],z['terminal'],z['known_a_count'],z['a_zero_count'],z['a_one_count']),
                   (t,t+d if t+d<B else None,t+d>=B,int((zero|one).sum()),int(zero.sum()),int(one.sum())))
                if 'served_scores' in z:
                    zz=z['served_scores'];l0=math.fsum(-np.log1p(-pp[zero]));l1=math.fsum(-np.log(pp[one]))
                    both=(yy>=0)&(y[t,:,1]>=0);li=yy[both]+2*y[t,both,1]
                    ll=dict(a_loss=l0+l1,a_zero_loss=l0,a_one_loss=l1,complete_a_loss=math.fsum(f.raw_loss(pp[both],yy[both])),
                            complete_joint_loss=math.fsum(-np.log(pj[both,li])))
                    for k,v in ll.items():
                        if k in zz:near(v,zz[k],'released_scores',err,2e-12)
                c['settlement_tapes']+=1
            c['original_forecast_panels']+=1
    audit_controls(a,x,y,rec,d,err,c);audit_residual(a,x,y,rec,d,err,c)
    return dict(seed=seed,law=law,delay=d,counts=dict(c),max_abs_error=dict(err),scores=score(a))

def stem_job(args):
    stem,metadata=args;rows=[];law=metadata['law'];d=metadata['delay']
    with np.load(OUT/metadata['archive'],allow_pickle=False) as z,gzip.open(OUT/metadata['events'],'rt') as records:
        for sample,line in zip(metadata['seeds'],records,strict=True):
            rec=json.loads(line);seed=sample['seed'];eq((rec['seed'],rec['law'],rec['delay']),(seed,law,d))
            eq(rec['array_sha256'],sample['array_sha256']);a={field:z[f'seed_{seed}_{field}'] for field in sample['array_sha256']}
            for field,v in a.items():eq(blob(v),sample['array_sha256'][field],field)
            result=verify(a,rec,law,d,seed);rows.append(result)
        eq([r['seed'] for r in rows],list(SEEDS));eq(len(z.files),len(SEEDS)*len(a))
    return rows

def compare_scores(rows):
    lookup={(r['law'],r['delay'],r['seed']):r['scores'] for r in rows};seen=set();errors=Counter()
    with (OUT/'seed_scores.csv').open() as fi:
        for r in csv.DictReader(fi):
            s=(r['law'],int(r['delay']),int(r['seed']));k='|'.join((r['policy'],r['frame'],r['window']))
            assert (s,k) not in seen;seen.add((s,k))
            for m,v in lookup[s][k].items():near(float(r[m]),v,m,errors,2e-10)
    eq(len(seen),sum(map(len,lookup.values())))
    pairs=0;keys=set()
    with (OUT/'paired_intervals.csv').open() as fi:
        for r in csv.DictReader(fi):
            key=(r['law'],int(r['delay']),r['frame'],r['window'],r['policy'],r['reference'],r['metric'])
            if r['policy']!='direct':continue
            assert key not in keys;keys.add(key)
            law,d,frame,win,pol,reference,metric=key
            k='|'.join((pol,frame,win));q='|'.join((reference,frame,win))
            v=np.asarray([lookup[(law,d,seed)][q][metric]-lookup[(law,d,seed)][k][metric] for seed in SEEDS])
            mu=v.mean();rad=1.96*v.std(ddof=1)/np.sqrt(len(v))
            for m,x in [('mean',mu),('low',mu-rad),('high',mu+rad)]:near(float(r[m]),x,'paired_'+m,errors,2e-10)
            eq((int(r['wins']),int(r['ties']),int(r['losses'])),(int((v>1e-8).sum()),int((abs(v)<=1e-8).sum()),int((v< -1e-8).sum())))
            pairs+=1
    assert pairs;return dict(seed_endpoint_rows=len(seen),direct_paired_rows=pairs,max_abs_error=errors,
        seed_file_sha256=file_sha(OUT/'seed_scores.csv'),paired_file_sha256=file_sha(OUT/'paired_intervals.csv'))

def summarize(rows):
    result={}
    for law,d in STRATA:
        group=sorted((r for r in rows if (r['law'],r['delay'])==(law,d)),key=lambda x:x['seed']);assert len(group)==24
        comparisons={}
        for nm in MODES:
            if nm=='direct':continue
            v=np.asarray([r['scores'][nm+'|held|full']['a_loss']-r['scores']['direct|held|full']['a_loss'] for r in group])
            mu=float(v.mean());rad=1.96*float(v.std(ddof=1))/len(v)**.5
            comparisons[nm]=dict(mean=mu,low=mu-rad,high=mu+rad,wins=int((v>1e-8).sum()),ties=int((np.abs(v)<=1e-8).sum()),losses=int((v< -1e-8).sum()),
                                 per_seed=v.tolist())
        result[f'{law}_d{d}']=comparisons
    return result

def cpu_seconds():
    z=[resource.getrusage(k) for k in (resource.RUSAGE_SELF,resource.RUSAGE_CHILDREN)];return sum(t.ru_utime+t.ru_stime for t in z)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--workers',type=int,default=3);ap.add_argument('--tables',action='store_true');args=ap.parse_args()
    start=time.monotonic();cpu=cpu_seconds();manifest=json.loads((OUT/'controlled.json').read_bytes());freeze=json.loads((HERE/'freeze.json').read_bytes())
    for name,h in freeze['sha256'].items():eq(file_sha(ROOT/name),h)
    for k in ('ledgers','event_ledgers'):
        for name,h in manifest[k].items():eq(file_sha(OUT/name),h)
    eq(tuple(manifest['policies']),MODES);eq(set(manifest['conditions']),{f'{l}_d{d}' for l,d in STRATA})
    with ProcessPoolExecutor(max_workers=args.workers) as pool:groups=list(pool.map(stem_job,manifest['conditions'].items()))
    rows=[r for group in groups for r in group];counts=Counter();errors=Counter()
    for r in rows:
        counts.update(r['counts'])
        for k,v in r['max_abs_error'].items():errors[k]=max(errors[k],v)
    report=dict(status='PASS',streams=len(rows),freeze_sha256=file_sha(HERE/'freeze.json'),manifest_sha256=file_sha(OUT/'controlled.json'),verifier_sha256=file_sha(Path(__file__)),counts=counts,max_abs_error=errors,
        comparator_minus_direct_held=summarize(rows),pricing='Causal masked first releases only for refit, explicit prior-weighted stump catalogue; full assessor scoring separately after all releases.',
        inherited_method='Unmodified frozen R22 API re-execution for five inherited tree paths. The shared R22 bank is separately reconstructed from independent catalogue counts. Every R24 topology/grid fit, review and service uses the independent residual oracle.',
        tables=compare_scores(rows) if args.tables else None)
    report['audit_cost']=dict(workers=args.workers,wall_seconds=time.monotonic()-start,cpu_seconds_self_plus_workers=cpu_seconds()-cpu,peak_worker_rss_bytes=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss*(1 if sys.platform=='darwin' else 1024),scope='successful full verifier invocation including archive integrity, scoring, and any requested table audit; excludes development fixture and any earlier runs')
    (HERE/'ledger_verification.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    print(report['counts'],report['audit_cost'],flush=True)
if __name__=='__main__':main()
