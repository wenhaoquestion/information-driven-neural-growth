"""Independent exhaustive single-edit replay from original release buffers, direct A rates and tree grammar."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import time
import resource
import sys
import numpy as np
import a_fixture as f
old=f.old;HERE=f.HERE;OUT=HERE/'results';ROOT=HERE.parents[3]
R19=f.PRIOR.parent/'check_ledgers.py';sys.path.insert(0,str(R19.parent))
spec=importlib.util.spec_from_file_location('r19_numerical_ledger',R19);r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
W,B,N,J=r.W,r.B,r.N,r.J;CLOCKS=(2,1);SEEDS=range(92100,92124)
LAWS=('subgroup','uniform','second_only','interaction','stationary');SCENARIOS=('permanent','recovery','available')
MODES=(*f.MODES,'truth');eq,near,digest=r.eq,r.near,r.digest
TIMING_SCOPE='The reported wall and CPU times cover one complete successful replay of all 360 original streams. An earlier exploratory replay stopped at a grouped rounding disagreement. Its cost, the separate targeted tie investigation, and fixture preparation were not timed.'

def stamp(tag,t,*parts):
    h=hashlib.sha256(tag.encode()+b'\0'+struct.pack('<i',t))
    for v in parts:h.update(v if isinstance(v,bytes) else np.ascontiguousarray(v.astype(v.dtype.newbyteorder('<'),copy=False)).view('u1'))
    return np.frombuffer(h.digest(),np.uint8)
def origins(t,d):return list(range(max(0,t-d-3),t-d+1))
def history_hash(t,ids,a):
    return stamp('history',t,*(v for j in ids for v in (struct.pack('<i',j),a['input_hash'][j],a['release_hash'][j])))
def check_raw(seed,law,scenario,a,row,errors):
    order,x,exo,ua,ub,q,*_=r.generator(seed,'stationary');eq(row['feature_order'],order)
    x=x.astype(np.uint8);m=q[...,1]+q[...,3];kx=2*x[:,:,order[1]].astype(int)-1;kz=2*x[:,:,order[2]].astype(int)-1
    da=np.zeros_like(m);db=np.zeros_like(m)
    if law=='subgroup':da[56:]=kx[56:]
    if law=='interaction':da[56:]=kx[56:]*kz[56:]
    if law=='uniform':da[56:]=1
    if law=='second_only':db[56:]=kx[56:]
    def shifted(p,b):return np.where(b==0,p,p/(p+(1-p)*np.exp(-b)))
    ta=shifted(m,da);b0=shifted(q[...,2]/(q[...,0]+q[...,2]),db);b1=shifted(q[...,3]/m,db)
    theta=np.stack(((1-ta)*(1-b0),ta*(1-b1),(1-ta)*b0,ta*b1),axis=-1)
    ya=ua<ta;yb=ub<np.where(ya,b1,b0);labels=np.stack((ya,yb),axis=-1).astype(np.uint8);st=ya.astype(np.uint8)+2*yb.astype(np.uint8)
    held=np.zeros((B,N),bool);held[W:]=[[hashlib.sha256(f'R21-A|{seed}|{t}|{i}'.encode()).digest()[0]<64 for i in range(N)] for t in range(W,B)]
    mask=np.ones(labels.shape,bool);mask[...,0]=~held
    if scenario!='available':mask[W:(W+96 if scenario=='recovery' else B),:,1]=False
    y=np.where(mask,labels.astype(np.int8),-1).astype(np.int8)
    for k,v in dict(labels=labels,label_states=st,a_uniforms=ua,b_uniforms=ub,exogenous_signs=exo,feature_masks=(x.astype(int)@(2**np.arange(J))),true_offsets=da,true_b_offsets=db,
                    assessment_mask=held,native_valid=np.ones_like(mask),visible_mask=mask,valid=mask,experiment_mask=mask,complete=mask.all(axis=-1),released_labels=y).items():
        assert np.array_equal(a[k],v),k
    for k,v in [('bases',q),('base_a',m),('true_a',ta),('true_probabilities',theta)]:near(a[k],v,k,errors,5e-16)
    for t in range(B):
        for field,tag,parts in [('input_hash','input',[a['bases'][t],a['base_a'][t],x[t]]),('latent_hash','latent',[st[t],a['true_probabilities'][t],a['true_a'][t],ua[t],ub[t]]),
            ('release_hash','release',[y[t]]),('native_mask_hash','native',[a['native_valid'][t]]),('experiment_mask_hash','experiment',[mask[t]])]:
            assert np.array_equal(a[field][t],stamp(tag,t,*parts)),field
        for ci,d in enumerate(CLOCKS):
            ids=origins(t,d);rh=a['history_block_ids'][ci,t]
            eq(rh.tolist(),[-1]*(4-len(ids))+ids);eq(int(a['release_before_issue'][ci,t]),t+d if t+d<B else -1)
            assert np.array_equal(a['fit_history_hash'][ci,t],history_hash(t,ids,a))
            for mi in range(len(MODES)):
                assert np.array_equal(a['forecast_hash'][ci,mi,t],stamp('forecast',t,a['probabilities'][ci,mi,t],a['a_probabilities'][ci,mi,t]))
            for gi,mode in enumerate(f.GATED):
                has=a['shadow_tree_ids'][ci,gi,t]>=0;par=a['parent_tree_ids'][ci,gi,t]>=0;idx=ci,gi,t;mi=MODES.index(mode)
                src=[a['probabilities'][ci,mi,t],a['a_probabilities'][ci,mi,t],a['shadow_probabilities'][idx],a['shadow_a_probabilities'][idx]] if has else []
                if par:src.extend([a['parent_probabilities'][idx],a['parent_a_probabilities'][idx]])
                assert np.array_equal(a['shadow_hash'][idx],stamp('shadow',t,bytes([int(has)+int(par)]),*src))
    return x,y

class Table(r.BlockTable):
    def __init__(self,ctx,last,warm,legacy):
        self.ctx=ctx;start=0 if warm else max(last-3,0);self.rowids=list(range(start,last+1));i=slice(start,last+1)
        w=np.exp2(np.arange(start-last,1)/4) if warm else np.ones(last-start+1)
        self.v=np.einsum('t,trk->rk',w,ctx.raw[i]);self.dc=ctx.nd[i].sum(axis=0);self.ac=ctx.na[i].sum(axis=0);self.dis=self.dc if legacy else self.ac
        self.x=ctx.x[i].reshape(-1,J);self.complete=ctx.complete[i].ravel();self.known=ctx.known[i].ravel();self.actual_discord=ctx.discord[i].ravel()
        self.discord=self.actual_discord if legacy else self.known;self.support={};self.n=len(self.x)
class Hist:
    def __init__(self,q,m,x,y):
        self.q=q;self.m=m;self.x=x;self.y=y;self.known=y[...,0]>=0;self.complete=(y>=0).all(axis=-1)
        self.discord=self.complete&(y[...,0]!=y[...,1]);self.cache={};self.pgrid=np.stack([f.rate(m,k) for k in range(11)],axis=-1)
        rows=np.where(self.known[...,None],-np.log(np.where(y[...,0,None]==1,self.pgrid,1-self.pgrid)),0.)
        proj=np.ones((B,N,len(r.REGIONS)))
        for j,region in enumerate(r.REGIONS):
            for axis,s in region:proj[:,:,j]*=x[:,:,axis]==s
        self.raw=proj.transpose(0,2,1)@rows;self.na=np.einsum('thr,th->tr',proj,self.known).astype(int);self.nd=np.einsum('thr,th->tr',proj,self.discord).astype(int)
    def table(self,last,warm=False,legacy=False):
        k=(last,warm,legacy)
        if k not in self.cache:self.cache[k]=Table(self,*k)
        return self.cache[k]
    def bank(self,t,d):
        h=self.table(t-d);ix=np.where(~np.eye(11,dtype=bool));ll=[h.v[0,5],*np.delete(h.v[0],5)]
        for j in range(J):
            l=h.region(((j,0),))[1];rr=h.region(((j,1),))[1];ll.extend((l[:,None]+rr[None,:])[ix])
        ll=np.array(ll);w=np.exp(ll.min()-ll);w[1:]/=(len(w)-1);w/=w.sum()
        agg=np.empty((N,11));agg[:,5]=w[0];agg[:,np.arange(11)!=5]=w[1:11]
        for j,u in enumerate(w[11:].reshape(J,110)):
            matr=np.zeros((11,11));matr[ix]=u;agg+=np.where(self.x[t,:,j,None],matr.sum(axis=0),matr.sum(axis=1))
        return np.sum(agg*self.pgrid[t],axis=1),w
class PathOracle(f.Oracle):
    def __init__(self,mode,ctx):super().__init__(mode,range(J),J,W);self.ctx=ctx
    def table(self,warm=False,marginal=False):return self.ctx.table(self.history[-1][0],warm,self.mode=='legacy')
    def edit(self,table,only=None):
        v=super().edit(table,only)
        if only is not None or v['action'] is None:return v
        # The exact representation of a constant split must inherit its direct leaf score.
        # Grouped row sums can round to opposite sides of a half unit in the tenth decimal.
        for path,_,node in old.walk(v['T']):
            if not node[0] or node[2]!=node[3] or node[2][0]:continue
            smaller=old.change(v['T'],path,node[2]);inc=v['S']
            reachable=None
            if smaller!=inc:
                for ip,_,current in old.walk(inc):
                    if current[0] and (current[2][0] or current[3][0]):continue
                    for k in range(11):
                        if old.change(inc,ip,(0,k))==smaller:reachable='merge' if current[0] else 'refit'
                if reachable is None:continue
            # This diagnostic consults the frozen numerical kernel only after the independent
            # grammar, double sums and whole-cube equivalence have located the alternative.
            import itertools, math
            from a_head import ATreeHead
            cube=np.asarray(list(itertools.product((0,1),repeat=J)),dtype='u1');big=v['T']
            assert np.array_equal(old.choose(big,cube),old.choose(smaller,cube))
            h=self.ctx;ids=table.rowids;M=h.m[ids].reshape(-1);X=h.x[ids].reshape(-1,J);Y=h.y[ids].reshape(-1,2)
            direct=lambda tr:math.fsum(f.loss(f.rate(M,old.choose(tr,X)),Y))
            vs=direct(smaller);vb=direct(big);eq(vs,vb)
            rawrows=[(i,np.column_stack((h.q[i],h.m[i])),h.x[i].astype(bool),h.y[i]) for i in ids]
            kernel=ATreeHead(J,self.mode,self.delay,W)._engine;data=kernel._training(rawrows,kernel.kind,False,Counter())
            kr=kernel._rank(self.last,inc,rawrows,data,('refit','split','merge'),Counter())
            ex=old.canonical(kr['winner_tree'])
            if ex not in (smaller,big):raise AssertionError(('unresolved non-equivalent winner',self.last,kr,v))
            # Frozen tree score on each equivalent candidate, with the prescribed exact diagonal.
            xx,co=data[:2];leaves={};total=0.
            for ip,terms,tr in old.walk(inc):
                if tr[0]:continue
                mask=np.ones(len(xx),bool)
                for j,side in terms:mask&=xx[:,j]==side
                sums=co[mask].sum(axis=0);leaves[ip]=(tr[1],sums);total+=sums[tr[1]]
            def reduced(tree):
                if tree==inc:return float(total)
                for ip,_,node0 in old.walk(inc):
                    target=tree
                    for b in ip:target=target[b+2]
                    if old.change(inc,ip,target)!=tree:continue
                    if not node0[0] and (not target[0] or target[2]==target[3] and not target[2][0]):
                        k=target[1] if not target[0] else target[2][1];i,ar=leaves[ip];return float((total-ar[i])+ar[k])
                    if node0[0] and not target[0] and not node0[2][0] and not node0[3][0]:
                        i,l=leaves[ip+(0,)];j,r=leaves[ip+(1,)];return float((((total-l[i])-r[j])+l+r)[target[1]])
                raise AssertionError(('unreachable',tree,inc))
            large,small=reduced(big),reduced(smaller);eq(reduced(ex),kr['winner_loss'],'frozen kernel raw winner')
            self.ctx.ties.append(dict(issue=self.last,mode=self.mode,delay=self.delay,history_block_ids=ids,incumbent=inc,
                independent_winner=big,alternative=smaller,native_winner=ex,independent_winner_raw=v['lt'],
                independent_smaller_raw=float(table.loss(smaller)),independent_incumbent_raw=v['ls'],
                exact_row_fsum=vs,cube_patterns=len(cube),different_cube_outputs=0,
                original_incumbent_loss=kr['incumbent_loss'],original_winner_loss=kr['winner_loss'],
                frozen_larger_raw=large,frozen_smaller_raw=small,frozen_larger_10dp=float(np.round(large,10)),
                frozen_smaller_10dp=float(np.round(small,10)),independent_action=v['action'],native_action=kr['edit']))
            if ex!=big:return dict(v,T=ex,action=reachable,lt=vs,parent=None)
        return v
def check_rank(z,e,h,errors,c):
    for k,j in [('incumbent_tree','S'),('winner_tree','T'),('parent_tree','parent')]:eq(old.canonical(z[k]),e[j],(k,z.get('block_id')))
    for k,j in [('edit','action'),('candidate_count','count'),('eligible_splits','eligible'),('ineligible_splits','ineligible'),('distinct_partitions','partitions')]:eq(z[k],e[j],k)
    eq(z['history_block_ids'],h.rowids);eq(z['complete_rows'],int(h.complete.sum()));eq(z['discordant_rows'],int(h.actual_discord.sum()));eq(z['known_a_rows'],int(h.known.sum()))
    for k,j in [('incumbent_loss','ls'),('winner_loss','lt')]:near(z[k],e[j],k,errors,2e-9)
    if e['parent'] is not None:near(z['parent_history_loss'],h.loss(e['parent']),'history_parent',errors,2e-9)
    ac=dc=score_partitions=0
    if e['eligible']+e['ineligible']:
        for path,used,node in old.walk(e['S']):
            if node[0] or len(path)>=2:continue
            chosen=[]
            for j in range(J):
                if j in (d for d,_ in used):continue
                ix=[r.INDEX[tuple(sorted(used+((j,s),)))] for s in (0,1)]
                ac+=bool(min(h.ac[ix]));dc+=bool(min(h.dc[ix]))
                if min(h.dis[ix]):chosen.append(j)
            if chosen:
                good=h.known.copy()
                for j,side in used:good&=h.x[:,j]==side
                X=h.x[good][:,chosen]
                score_partitions+=len({np.packbits(v!=v[0]).tobytes() for v in X.T})
    eq(z['distinct_score_partitions'],score_partitions,'distinct_score_partitions')
    for k,v in [('eligible_a_splits',ac),('eligible_legacy_splits',dc),('blocked_by_legacy_locations',ac-dc),('legal_split_locations',e['eligible']+e['ineligible'])]:eq(z[k],v,k)
    c['exhaustively_ranked_events']+=1;c['historical_candidate_representations']+=e['count'];c['blocked_locations_compared']+=ac-dc
def check_path(mode,ctx,a,ci,cat,rec,errors,c):
    d=CLOCKS[ci];mi=MODES.index(mode);gi=f.GATED.index(mode) if mode in f.GATED else None
    o=PathOracle(mode,ctx);o.delay=d;ri=pi=ei=ii=si=0;service=[]
    y=ctx.y;known=ctx.known;complete=ctx.complete;valid=y>=0
    all_a=a['a_probabilities'][ci,mi];all_p=a['probabilities'][ci,mi]
    def tree_at(k,index,t):
        n=int(a[k][ci,index,t]);return None if n<0 else cat[n]
    def optional_forecast(key,expected,t):
        got=a[key][ci,gi,t]
        if expected is None:assert np.isnan(got).all(),key
        else:near(got,expected,key,errors,3e-15)
    def project(tr,t):return None if tr is None else f.rate(ctx.m[t],old.choose(tr,ctx.x[t]))
    def service_check(t,org,source,tr,pt):
        nonlocal si
        z=rec['service_comparisons'][si];si+=1
        eq((z['block_id'],z['origin'],z['source'],old.canonical(z['tree']),old.canonical(z['parent_tree'])),(t,org,source,tr,pt))
        ca=project(tr,t);pa=project(pt,t)
        for k,v in [('probabilities',f.lift(ctx.q[t],ca)),('a_probabilities',ca),('parent_probabilities',f.lift(ctx.q[t],pa)),('parent_a_probabilities',pa)]:near(z[k],v,'first_service_'+k,errors,3e-15)
        service.append((t,org,source,f.loss(ca,y[t]).sum(),f.loss(pa,y[t]).sum()))
        c['first_service_'+source]+=1
    for op,t,tail in old.clock(B,d):
        q,m,x,yt=ctx.q[t],ctx.m[t],ctx.x[t],ctx.y[t]
        if op=='issue':
            rank=None
            if mode=='bank':
                ap,w=ctx.bank(t,d) if t>=W else (m,None);p=f.lift(q,ap)
                eq(tree_at('tree_ids',mi,t),None)
                if w is not None:
                    near(a['_full_weights'][ci,t-W],w,'bank_posterior',errors,2e-12)
                    verify_hash=hashlib.sha256(a['_full_weights'][ci,t-W].astype('<f8',copy=False).tobytes()).digest()
                    eq(a['bank_weight_hash'][ci,t-W].tobytes(),verify_hash)
            else:
                v=o.issue(t,q,m,x);p,ap,rank=v['p'],v['a'],v['rank'];eq(tree_at('tree_ids',mi,t),v['tree'],(mode,d,t))
                if t==W and mode!='base':
                    cut=rec['commission'];eq(old.canonical(cut['root_tree']),o.root);eq(old.canonical(cut['tree']),o.start)
                    eq(cut['arrived_warm_block_ids'],list(range(W-d+1)));eq(cut['pending_warm_block_ids'],list(range(W-d+1,W)));tab=o.table(True)
                    check_rank(cut['root_ranking'],o.root_rank,tab,errors,c)
                    for rr,e in zip(cut['warm_rankings'],o.warm_ranks,strict=True):check_rank(rr,e,tab,errors,c)
                    for e in o.initial_splits:service_check(t,t,'warm',e['T'],e['parent'])
                if rank:
                    rr=rec['rankings'][ri];ri+=1;eq(rr['block_id'],t);check_rank(rr,rank,o.table(),errors,c)
                    eq(rr['history_sha256'],a['fit_history_hash'][ci,t].tobytes().hex())
                if mode=='immediate' and rank and rank['action']:
                    im=rec['immediate_edits'][ii];ii+=1;eq((im['block_id'],im['edit']),(t,rank['action']))
                    if rank['action']=='split':service_check(t,t,'immediate',rank['T'],rank['parent'])
                if v['service']:service_check(t,v['service']['origin'],'confirmed',v['tree'],v['service']['parent'])
                if gi is not None:
                    parent=o.pending['parent'] if v['T'] is not None else None;first=v['service']['parent'] if v['service'] else None
                    for k,val in [('nominee_tree_ids',v['new']),('shadow_tree_ids',v['T']),('parent_tree_ids',parent),('split_service_parent_tree_ids',first)]:eq(tree_at(k,gi,t),val,(k,t))
                    for k,val in [('shadow_indices',v['idx']),('review_origins',v['pending'] if v['idx'] else None),('pending_review_blocks',v['pending'])]:eq(int(a[k][ci,gi,t]),-1 if val is None else val,k)
                    for name,val in [('shadow',v['sh']),('parent',v['parent_a']),('split_service_parent',project(first,t))]:
                        optional_forecast(name+'_a_probabilities',val,t);optional_forecast(name+'_probabilities',None if val is None else f.lift(q,val),t)
            tol=2e-13 if mode=='bank' else 3e-15
            near(all_a[t],ap,'issued_a_'+mode,errors,tol);near(all_p[t],p,'issued_joint_'+mode,errors,tol)
            eq(a['neighbor_counts'][ci,mi,t],rank['count'] if rank else 0)
        elif mode!='bank':
            orig=o.queue[t];st,ev=o.release(t,yt,tail)
            if st:
                z=rec['progress'][pi];pi+=1
                eq((z['origin'],z['block_id'],z['shadow_index'],z['used'],z['discarded'],z['release_before_issue']),
                   (st['origin'],t,st['idx'],st['used'],not st['used'],None if tail else t+d))
                if st['used']:
                    for k,j in [('incumbent_loss',3),('nominee_loss',4),('parent_loss',5)]:
                        if orig[j] is None:eq(z[k],None)
                        else:near(z[k],f.loss(orig[j],yt).sum(),'stage_'+k,errors,5e-12)
                    eq(z['cumulative_known_a'],st['info']);near(z['gain'],st['gain'],'stage_gain',errors,2e-12);near(z['cumulative_gain'],st['cg'],'stage_cumulative',errors,1e-11)
                    c['used_stages']+=1
                else:eq(z['gain'],None);c['discarded_stages']+=1
            if ev:
                z=rec['reviews'][ei];ei+=1
                for k,j in [('origin','origin'),('block_id','t'),('edit','action'),('reason','reason'),('qualified','qualified'),('installed','installed'),('cumulative_known_a','info'),
                            ('terminal','tail'),('issued_issue_ids','sent'),('discarded_issue_ids','discard'),('effective_issue_id','effective')]:eq(z[k],ev[j],k)
                for k,j in [('parent_tree','parent'),('nominee_tree','T'),('incumbent_tree','S')]:eq(old.canonical(z[k]),ev[j])
                near(z['cumulative_gain'],ev['gain'],'review_gain',errors,1e-11)
                if ev['parent'] is not None:near(z['split_gain_over_parent'],ev['pg'],'review_parent_gain',errors,1e-11)
                c['reviews']+=1;c['installed_'+ev['action']]+=int(ev['installed']);c['terminal_upper']+=int(tail and ev['qualified'])
    eq((ri,pi,ei,ii,si),tuple(len(rec[k]) for k in ('rankings','progress','reviews','immediate_edits','service_comparisons')))
    for (t,org,src,lc,lp),z in zip(service,rec['split_service'],strict=True):
        eq((z['block_id'],z['origin'],z['source'],z['release_before_issue']),(t,org,src,t+d if t+d<B else None))
        for k,val in [('tree_loss',lc),('parent_loss',lp),('gain_over_parent',lp-lc)]:near(z[k],val,'service_'+k,errors,1e-11)
    rel=rec['first_releases'];eq(len(rel),B)
    cells=np.where(y[...,0]==1,all_a,1-all_a);ll=np.where(known,-np.log(cells),0.)
    classes=np.where(complete,y[...,0]+2*y[...,1],0)
    jl=np.where(complete,-np.log(np.take_along_axis(all_p,classes[...,None],axis=2)[...,0]),0.)
    scores=dict(a_loss=ll,a_zero_loss=ll*(y[...,0]==0),a_one_loss=ll*(y[...,0]==1),complete_a_loss=ll*complete,complete_joint_loss=jl)
    census=dict(complete_count=complete,known_a_count=known,a_only_count=known&~valid[:,:,1],b_only_count=~known&valid[:,:,1],neither_count=~valid.any(axis=-1),
                a_zero_count=y[...,0]==0,a_one_count=y[...,0]==1,discordant_count=ctx.discord)
    for k,vals in scores.items():near([v['served_scores'][k] for v in rel],vals.sum(axis=1),'first_release_'+k,errors,3e-12)
    for k,vals in census.items():assert np.array_equal([v[k] for v in rel],vals.sum(axis=1)),k
    for t,z in enumerate(rel):
        eq((z['block_id'],z['release_before_issue'],z['terminal']),(t,t+d if t+d<B else None,t+d>=B));eq(z['feedback_sha256'],hashlib.sha256(y[t].tobytes()).hexdigest())
    c['first_release_feedback_and_losses']+=B
    sw=rec['work']['scored'];rankings=rec['rankings'];reviews=rec['reviews']
    expected=dict(ranked_candidates=sum(z['candidate_count'] for z in rankings),eligible_splits=sum(z['eligible_splits'] for z in rankings),
                  confirmations=len(reviews),installs=sum(z['installed'] for z in reviews),shadow_panels=pi,used_shadow_panels=sum(z['used'] for z in rec['progress']))
    for k in ('eligible_a_splits','eligible_legacy_splits','legal_split_locations','blocked_by_legacy_locations'):
        expected[k]=sum(z[k] for z in rankings)
    if mode=='bank':expected.update(bank_expert_rows_issued=(B-W)*N*1331,bank_expert_rows_scored=int(known[W:].sum())*1331)
    for k,v in expected.items():eq(sw[k],v,(mode,k))
    cut=rec['commission']
    if cut is not None:eq(cut['history_sha256'],history_hash(W,cut['arrived_warm_block_ids'],a).tobytes().hex())
def verify(seed,law,scenario,a,row,errors):
    x,y=check_raw(seed,law,scenario,a,row,errors);ctx=Hist(a['bases'],a['base_a'],x,y)
    ctx.ties=[];cat=list(map(old.canonical,row['tree_catalog']));eq(len(cat),len(set(cat)));eq(cat[0],old.ZERO);c=Counter()
    for ci,d in enumerate(CLOCKS):
        for mode in f.MODES:
            try:check_path(mode,ctx,a,ci,cat,row['clocks'][str(d)]['policies'][mode],errors,c)
            except Exception as ex:ex.add_note(f'{seed} {law} {scenario} delay={d} mode={mode}');raise
        eq(a['a_probabilities'][ci,-1].tobytes(),a['true_a'].tobytes());eq(a['probabilities'][ci,-1].tobytes(),a['true_probabilities'].tobytes())
        oth=a['probabilities'][ci,:-1];qq=a['bases']
        near(oth[...,1]+oth[...,3],a['a_probabilities'][ci,:-1],'joint_first_margin',errors,1e-15)
        for i,j in [(0,2),(1,3)]:near(oth[...,i]*qq[...,j],oth[...,j]*qq[...,i],'conserved_b_given_a',errors,4e-16)
        ex=-np.sum(a['true_probabilities']*np.log(a['probabilities'][ci]),axis=-1)
        near(a['expected_losses'][ci],ex,'casewise_cross_entropy',errors,2e-15)
    for z in ctx.ties:
        z.update(law=law,scenario=scenario,seed=seed)
        rec=row['clocks'][str(z['delay'])]['policies'][z['mode']]
        z['review']=next(({k:e[k] for k in ('block_id','reason','qualified','installed','effective_issue_id','cumulative_gain','issued_issue_ids')} for e in rec['reviews'] if e['origin']==z['issue']),None)
    return c,ctx.ties

def by_stem(task):
    law,sc,manifest=task;name=law+'_'+sc;fn=manifest['conditions'][name];total=Counter();errors=Counter();shared={};primary={};ties=[]
    base=fn['archive'];events=fn['events'];eq(digest(OUT/base),manifest['ledgers'][base]);eq(digest(OUT/events),manifest['event_ledgers'][events])
    h=lambda v:hashlib.sha256(np.ascontiguousarray(v).view('u1')).hexdigest()
    with np.load(OUT/base) as z,np.load(OUT/(law+'_permanent.npz')) as banks,gzip.open(OUT/events,'rt') as ev:
        for seed,meta,line in zip(SEEDS,fn['seeds'],ev,strict=True):
            row=json.loads(line);eq(row['seed'],seed);eq(row['law'],law);eq(row['scenario'],sc)
            for k,v in meta.items():eq(row[k],v,k)
            a={k:z[f'seed_{seed}_{k}'] for k in fn['fields']}
            for k,val in a.items():eq(h(val),meta['array_sha256'][k],k);eq(manifest['fields'][k],dict(dtype=val.dtype.str,shape=list(val.shape),bytes=val.nbytes),k)
            a['_full_weights']=a.get('bank_weights') if sc=='permanent' else banks[f'seed_{seed}_bank_weights']
            cc,tt=verify(seed,law,sc,a,row,errors);total.update(cc);ties.extend(tt)
            unaffected=[i for i,m in enumerate(MODES) if m!='legacy']
            shared[seed]=(h(a['latent_hash']),h(a['input_hash']),h(a['assessment_mask']),h(a['released_labels'][...,0]),h(a['forecast_hash'][:,unaffected]),h(a['bank_weight_hash']),h(a['probabilities'][:,:,:W+1]),h(a['forecast_hash'][:,:,:56]))
            if law=='subgroup' and sc=='permanent':
                held=a['assessment_mask'][W:];y=a['labels'][W:,:,0].astype(bool);rates=a['a_probabilities'][0,:,W:]
                primary[seed]=dict(held=int(held.sum()),positive=int(np.sum(held&y)),negative=int(np.sum(held&~y)))
                for mode in ('a_support','legacy','root'):
                    p=rates[MODES.index(mode)]
                    lp=float(-np.log(p[held&y]).sum());ln=float(-np.log1p(-p[held&~y]).sum())
                    primary[seed][mode]=dict(loss=lp+ln,positive_loss=lp,negative_loss=ln)
            if (seed-SEEDS.start+1)%8==0:print('Independent A-marginal replay',name,seed-SEEDS.start+1,flush=True)
    return total,errors,shared,primary,ties

def main():
    wall0=time.perf_counter();self0=resource.getrusage(resource.RUSAGE_SELF);child0=resource.getrusage(resource.RUSAGE_CHILDREN)
    pa=argparse.ArgumentParser();pa.add_argument('--freeze',required=True);pa.add_argument('--workers',default=4,type=int);arg=pa.parse_args()
    eq(digest(HERE/'freeze.json'),arg.freeze);lock=json.loads((HERE/'freeze.json').read_text())
    for src,val in lock['sha256'].items():eq(digest(ROOT/src),val,src)
    manifest=json.loads((OUT/'controlled.json').read_text())
    for k,v in dict(freeze_sha256=arg.freeze,seeds=list(SEEDS),laws=list(LAWS),scenarios=list(SCENARIOS),delays=list(CLOCKS),policies=list(MODES),native_policies=list(f.MODES),search_policies=list(f.GATED)).items():eq(manifest[k],v,k)
    eq(list(map(old.canonical,manifest['bank_entries'])),old.bank_entries(range(J)))
    tasks=[(law,sc,manifest) for law in LAWS for sc in SCENARIOS];c=Counter();errors=Counter();shared={};prim={};ties=[]
    with ProcessPoolExecutor(max_workers=arg.workers) as pool:
        for (cc,ee,ss,pp,tt),(law,sc,_) in zip(pool.map(by_stem,tasks),tasks,strict=True):
            c.update(cc);prim.update(pp);ties.extend(tt)
            for k,val in ee.items():errors[k]=max(errors[k],val)
            for seed,v in ss.items():
                eq(shared.setdefault((law,seed),v[:7]),v[:7],'with/without B integrity')
                eq(shared.setdefault(('all',seed),v[1:3]+v[6:7]),v[1:3]+v[6:7],'common seed masks and warm origins')
                eq(shared.setdefault((sc,seed),v[7]),v[7],'pre-change prefix')
    primary={}
    for mode in ('legacy','root'):
        gain=lambda s,k:prim[s][mode][k]-prim[s]['a_support'][k]
        vals=np.array([gain(s,'loss') for s in SEEDS]);se=vals.std(ddof=1)/np.sqrt(len(vals));mean=vals.mean();half=1.96*se
        primary[mode]=dict(mean=mean,sum=vals.sum(),paired_95=[mean-half,mean+half],pooled_per_held=vals.sum()/sum(x['held'] for x in prim.values()),
            positive_sum=sum(gain(s,'positive_loss') for s in SEEDS),negative_sum=sum(gain(s,'negative_loss') for s in SEEDS),
            wins=int((vals>1e-8).sum()),ties=int((abs(vals)<=1e-8).sum()),losses=int((vals < -1e-8).sum()))
    src=[Path(__file__),HERE/'a_fixture.py',f.PRIOR,R19,HERE/'a_head.py',f.PRIOR.parent/'tree_head.py']
    self1=resource.getrusage(resource.RUSAGE_SELF);child1=resource.getrusage(resource.RUSAGE_CHILDREN)
    timed=dict(scope=TIMING_SCOPE,workers=arg.workers,wall_seconds=time.perf_counter()-wall0,user_cpu_seconds=self1.ru_utime+child1.ru_utime-self0.ru_utime-child0.ru_utime,
               system_cpu_seconds=self1.ru_stime+child1.ru_stime-self0.ru_stime-child0.ru_stime)
    c['bank_vectors_reconstructed']=len(SEEDS)*len(tasks)*2*(B-W);c['bank_weight_values_reconstructed']=c['bank_vectors_reconstructed']*1331
    c['raw_latent_physical_hours']=len(SEEDS)*len(tasks)*B*N;c['shadow_issued_and_settled']=c['used_stages']+c['discarded_stages']
    c['original_joint_cells']=len(SEEDS)*len(tasks)*2*len(MODES)*B*N*4
    receipt=dict(status='PASS',verification_execution=timed,equivalent_representation_numerical_diagnostics=ties,freeze_sha256=arg.freeze,controlled_sha256=digest(OUT/'controlled.json'),sources={p.relative_to(ROOT).as_posix():digest(p) for p in src},
        archives=manifest['ledgers'],events=manifest['event_ledgers'],masked_streams=len(SEEDS)*len(tasks),clock_streams=len(SEEDS)*len(tasks)*2,
        all_issued_direct_and_joint_forecasts=len(SEEDS)*len(tasks)*2*len(MODES)*B*N,clock_counts=c,maximum_absolute_errors=errors,
        subgroup_permanent_delay_two_all_scored={'reference_minus_a_support':primary,'seeds':prim})
    (HERE/'ledger_verification.json').write_text(json.dumps(receipt,indent=2,allow_nan=False)+'\n');print('All direct-A and joint original-ledger checks passed',flush=True)
if __name__=='__main__':main()
