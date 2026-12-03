"""Prequential finite trees for the direction of a two-outcome discordance."""
from collections import Counter, deque
from dataclasses import dataclass
from itertools import product
import math
import sys
from time import perf_counter_ns
import numpy as np

OFFSETS=(-1.5,-1.,-.5,-.25,-.125,0.,.125,.25,.5,1.,1.5)
GRID=np.array(OFFSETS)
K=len(GRID); ZERO=(0,5); BARRIER=math.log(10.)
MODES=('base','warm_root','warm_tree','topology','immediate','conditional','root','marginal','marginal_root','bank','named')
EDITING=('topology','immediate','conditional','root','marginal','marginal_root','named')
GATED=tuple(m for m in EDITING if m!='immediate')
WORK=('issue_blocks issued_rows release_blocks released_rows complete_rows discordant_rows terminal_releases validated_features base_read_values '
      'warm_archive_blocks warm_archive_rows warm_archive_bytes cut_reread_blocks cut_reread_rows cut_reread_bytes warm_archive_released_bytes '
      'history_blocks_appended history_blocks_evicted history_bytes_written history_reread_blocks history_reread_rows history_reread_bytes '
      'rankings ranked_candidates candidate_score_rows refit_candidates split_candidates merge_candidates eligible_splits ineligible_splits '
      'distinct_partitions distinct_score_partitions split_support_predicate_rows split_score_projection_cells score_offset_rows bank_score_offset_rows '
      'warm_fit_builds warm_greedy_searches warm_splits nominations immediate_edits confirmations installs '
      'upper_crossings lower_crossings horizon_stops terminal_censored terminal_qualified_uninstalled '
      'shadow_panels shadow_rows used_shadow_panels discarded_shadow_panels discarded_shadow_rows cap_waits '
      'comparison_loss_rows parent_comparison_loss_rows service_comparisons service_comparison_loss_rows '
      'bank_scores_appended bank_scores_evicted bank_expert_rows_scored bank_expert_rows_issued bank_weights_normalized bank_weight_reads '
      'bank_row_offset_probabilities bank_probability_contraction_cells routed_forecast_rows routed_predicate_tests '
      'pending_payload_bytes_written served_nonbase_leaf_rows served_nonzero_offset_rows').split()


def _int(v):
    return isinstance(v,(int,np.integer)) and not isinstance(v,(bool,np.bool_))


def _ro(a):
    a.setflags(write=False)
    return a


def _leaves(tree,path=()):
    if tree[0]==0:
        yield path,tree
    else:
        yield from _leaves(tree[2],path+(0,))
        yield from _leaves(tree[3],path+(1,))


def _replace(tree,path,new):
    if not path:return new
    if path[0]==0:return (1,tree[1],_replace(tree[2],path[1:],new),tree[3])
    return (1,tree[1],tree[2],_replace(tree[3],path[1:],new))


def _leaves_count(tree):
    return 1 if tree[0]==0 else _leaves_count(tree[2])+_leaves_count(tree[3])


def _dir(q,offset):
    # Form one side directly from the smaller numerator to preserve rare direction mass.
    a=q[:,1,None];b=q[:,2,None];e=np.exp(np.asarray(offset,float).reshape(1,-1))
    scale=np.maximum(a,b);a=a/scale;b=b/scale
    num=a*e;den=num+b
    return num/den,b/den


def _route(tree,x):
    off=np.empty(len(x),np.int8);tests=0
    def visit(t,ids):
        nonlocal tests
        if t[0]==0:off[ids]=t[1];return
        tests+=len(ids);high=x[ids,t[1]].astype(bool,copy=False)
        visit(t[2],ids[~high]);visit(t[3],ids[high])
    visit(tree,np.arange(len(x)))
    return off,tests


def predict(tree,q,features):
    q=np.asarray(q,float);x=np.asarray(features)
    offsets,_=_route(tree,x)
    return _issued(q,offsets)


def _issued(q,idx):
    out=q.copy();nz=idx!=5
    if np.any(nz):
        a=q[nz,1];b=q[nz,2];scale=np.maximum(a,b);aa=a/scale*np.exp(GRID[idx[nz]]);bb=b/scale
        d=a+b;den=aa+bb
        out[nz,1]=np.maximum(np.nextafter(0.,1.),d*(aa/den))
        out[nz,2]=np.maximum(np.nextafter(0.,1.),d*(bb/den))
    return _ro(out)


def _score(q,y,kind):
    """Rows already complete; conditional returns zeros on concordant rows."""
    if not len(q):return 0.
    n=y[:,0].astype(bool);s=y[:,1].astype(bool)
    if kind=='conditional':
        u=n!=s;qq=q[u];return float((np.log(qq[:,1]+qq[:,2])-np.log(np.where(n[u],qq[:,1],qq[:,2]))).sum())
    pn=np.where(n,q[:,1]+q[:,3],q[:,0]+q[:,2]);ps=np.where(s,q[:,2]+q[:,3],q[:,0]+q[:,1])
    return float(-.5*(np.log(pn)+np.log(ps)).sum())


def _rowloss(q,y,kind):
    a,b=_dir(q,GRID);n=y[:,0,None].astype(bool);s=y[:,1,None].astype(bool)
    if kind=='conditional':
        # Logit-space row loss stays finite even if the direction ratio underflows.
        eta=np.log(q[:,1,None])-np.log(q[:,2,None])+GRID
        return np.logaddexp(0.,np.where(n,-eta,eta))
    d=(q[:,1]+q[:,2])[:,None];a=d*a;b=d*b
    return -.5*(np.log(np.where(n,q[:,3,None]+a,q[:,0,None]+b))+
                np.log(np.where(s,q[:,3,None]+b,q[:,0,None]+a)))


@dataclass(frozen=True,slots=True)
class Panel:
    block_id:int
    probabilities:np.ndarray
    tree:tuple|None
    ranking:dict|None=None
    nominee_tree:tuple|None=None
    shadow_tree:tuple|None=None
    shadow_probabilities:np.ndarray|None=None
    review_origin:int|None=None
    shadow_index:int|None=None
    pending_review_block:int|None=None
    immediate_edit:dict|None=None
    bank_weights:np.ndarray|None=None
    parent_tree:tuple|None=None
    parent_probabilities:np.ndarray|None=None
    service_comparisons:tuple=()


class JointTreeHead:
    def __init__(self,width,mode,delay,warm_blocks,*,allowed_predicates=None):
        if not _int(width) or width<0 or mode not in MODES or not _int(delay) or delay not in (1,2) or not _int(warm_blocks) or warm_blocks<0:
            raise ValueError('invalid dimensions, release delay, warm cut or policy')
        self.width=int(width); self.mode=mode; self.delay=int(delay); self.warm_blocks=int(warm_blocks)
        js=tuple(range(width)) if allowed_predicates is None else tuple(allowed_predicates)
        if any(not _int(j) or j<0 or j>=width for j in js) or len(js)!=len(set(js)):raise ValueError('invalid predicate list')
        self.predicates=tuple(sorted(map(int,js))); self.kind='marginal' if mode in ('marginal','marginal_root') else 'conditional'
        self.tree=ZERO if mode!='bank' else None
        self.bank_entries=()
        if mode=='bank':
            self.bank_entries=(ZERO,*((0,k) for k in range(K) if k!=5),
                *((1,j,(0,l),(0,h)) for j in self.predicates for l,h in product(range(K),repeat=2) if l!=h))
        self._ab=tuple(zip(*[(l,h) for l,h in product(range(K),repeat=2) if l!=h],strict=True)) if mode=='bank' else ()
        self._prior=None if mode!='bank' else np.log(np.r_[.5,np.full(len(self.bank_entries)-1,.5/(len(self.bank_entries)-1))])
        self._archive=[];self._history=deque();self._bank=deque();self._pending={};self._arrived=[]
        self._review=None;self._service=[];self._next=self._next_release=0;self._terminal=False;self.commission_receipt=None;self.commission_elapsed_ns=0
        self._warm=Counter(dict.fromkeys(WORK,0));self._cut=self._warm.copy();self._scored=self._warm.copy()
        self._pa=self._ha=self._aa=self._ba=0;self._peak=self._peak_pending=self._peak_history=self._peak_archive=self._peak_bank=self._scratch=0
        self._peak_rows=0;self._peak_cut=0;self._peaks()
        self._bank_metadata=_size((self.bank_entries,self._ab)) if mode=='bank' else 0

    def _state(self):
        return self._pa+self._aa+self._ha+self._ba+(self._prior.nbytes if self._prior is not None else 0)

    def _peaks(self):
        self._peak=max(self._peak,self._state());self._peak_pending=max(self._peak_pending,self._pa)
        self._peak_history=max(self._peak_history,self._ha);self._peak_archive=max(self._peak_archive,self._aa)
        self._peak_bank=max(self._peak_bank,self._ba);self._peak_rows=max(self._peak_rows,sum(x['rows'] for x in self._pending.values()))

    def _serve(self,tree,q,x,w,actual=False):
        idx,tests=_route(tree,x);w['routed_forecast_rows']+=len(x);w['routed_predicate_tests']+=tests
        if actual:
            w['served_nonbase_leaf_rows']+=len(x)*int(tree!=ZERO)
            w['served_nonzero_offset_rows']+=int(np.count_nonzero(idx!=5))
        return _issued(q,idx)

    def _training(self,rows,kind,discount,w):
        xx=[];yy=[];qq=[];ww=[];nc=nd=0
        for i,(t,q,x,y) in enumerate(rows):
            ok=(y>=0).all(axis=1);dis=ok&(y[:,0]!=y[:,1]);nc+=int(ok.sum());nd+=int(dis.sum())
            keep=dis if kind=='conditional' else ok
            xx.append(x[keep]);yy.append(y[keep]);qq.append(q[keep])
            if discount:ww.append(np.full(int(keep.sum()),2**(-(len(rows)-1-i)/4)))
        cat=lambda z,shape,dtype:np.concatenate(z) if z else np.empty(shape,dtype=dtype)
        x=cat(xx,(0,self.width),bool);y=cat(yy,(0,2),np.int8);q=cat(qq,(0,4),float)
        costs=_rowloss(q,y,kind)
        if discount:costs*=cat(ww,(0,),float)[:,None]
        w['score_offset_rows']+=costs.size
        self._scratch=max(self._scratch,costs.nbytes+q.nbytes+x.nbytes+y.nbytes+len(q)*8*int(discount))
        return x,costs,(y[:,0]!=y[:,1]),nc,nd

    def _rank(self,t,tree,rows,data,edits,w):
        x,loss,dis,nc,nd=data; leaves={}; merges={}; total=0.
        def walk(node,ids,path,used):
            nonlocal total
            if node[0]==0:
                c=loss[ids].sum(axis=0);leaves[path]=(node,ids,used,c);total+=float(c[node[1]]);return
            col=x[ids,node[1]];walk(node[2],ids[~col],path+(0,),used+(node[1],));walk(node[3],ids[col],path+(1,),used+(node[1],))
            if node[2][0]==node[3][0]==0:merges[path]=node
        walk(tree,np.arange(len(x)),(),())
        nleaf=len(leaves);best=(float(np.round(total,10)),0,nleaf,tree)
        winner=tree; bestloss=total; action=path0=pred0=parent0=ploss0=None
        counts=Counter();counts['ranked_candidates']=1
        def consider(costs,make,path,name,pred=None,parent=None,ploss=None):
            nonlocal best,winner,bestloss,action,path0,pred0,parent0,ploss0
            rr=np.round(costs,10);pos=int(rr.argmin());value=float(rr.flat[pos])
            if value>best[0] or (value==best[0] and best[1]==0):return
            sub=make(pos);cand=_replace(tree,path,sub);key=(value,1,nleaf+int(name=='split')-int(name=='merge'),cand)
            if key<best:
                best,winner,bestloss=key,cand,float(costs.flat[pos]);action,path0,pred0,parent0,ploss0=name,path,pred,parent,ploss
        for path,(leaf,ids,used,values) in leaves.items():
            other=total-float(values[leaf[1]])
            costs=other+values
            if 'refit' in edits:
                counts['refit_candidates']+=K-1;counts['ranked_candidates']+=K-1
                consider(costs,lambda k:(0,k),path,'refit')
            if 'split' not in edits or len(path)>=2:continue
            allowed=[j for j in self.predicates if j not in used]
            if not allowed:continue
            features=x[ids][:,allowed];support=features[dis[ids]]
            sup=support.sum(axis=0);eligible=(sup>0)&(sup<len(support));ne=int(eligible.sum())
            counts['split_support_predicate_rows']+=support.size
            counts['eligible_splits']+=ne;counts['ineligible_splits']+=len(allowed)-ne
            if not ne:continue
            js=[j for j,yes in zip(allowed,eligible) if yes];ee=features[:,eligible]
            sig=np.packbits(support[:,eligible]!=support[0,eligible],axis=0)
            distinct=len(set(row.tobytes() for row in sig.T))
            counts['distinct_partitions']+=distinct
            if not dis[ids].all():
                score_sig=np.packbits(ee!=ee[0],axis=0)
                distinct=len(set(row.tobytes() for row in score_sig.T))
            counts['distinct_score_partitions']+=distinct
            high=ee.T.astype(float)@loss[ids];low=values[None,:]-high
            counts['split_score_projection_cells']+=ee.size*K
            scores=other+low[:,:,None]+high[:,None,:]
            scores[:,np.arange(K),np.arange(K)]=costs
            self._scratch=max(self._scratch,loss.nbytes+x.nbytes+features.nbytes+support.nbytes+sig.nbytes+ee.size*8+high.nbytes+low.nbytes+scores.nbytes)
            counts['split_candidates']+=ne*K*K;counts['ranked_candidates']+=ne*K*K
            ir=leaf[1] if np.round(costs[leaf[1]],10)==np.round(costs,10).min() else int(np.round(costs,10).argmin())
            parent=_replace(tree,path,(0,ir))
            # Predicate order, then increasing two child coefficients is subtree lexicographic order.
            bestidx=np.unravel_index(np.round(scores,10).argmin(),scores.shape);j=js[bestidx[0]]
            consider(scores,lambda p:(1,j,(0,bestidx[1].item()),(0,bestidx[2].item())),path,'split',j,parent,float(costs[ir]))
        if 'merge' in edits:
            for path,node in merges.items():
                a=leaves[path+(0,)][3];b=leaves[path+(1,)][3];costs=total-a[node[2][1]]-b[node[3][1]]+a+b
                counts['merge_candidates']+=K;counts['ranked_candidates']+=K
                consider(costs,lambda k:(0,k),path,'merge')
        counts['candidate_score_rows']=counts['ranked_candidates']*len(x);counts['rankings']=1;w.update(counts)
        return dict(block_id=t,history_block_ids=[r[0] for r in rows],incumbent_tree=tree,winner_tree=winner,incumbent_loss=total,
            winner_loss=bestloss,strict=winner!=tree,edit=action,path=path0,predicate=pred0,parent_tree=parent0,parent_history_loss=ploss0,
            candidate_count=counts['ranked_candidates'],eligible_splits=counts['eligible_splits'],ineligible_splits=counts['ineligible_splits'],
            distinct_partitions=counts['distinct_partitions'],distinct_score_partitions=counts['distinct_score_partitions'],complete_rows=nc,discordant_rows=nd)

    def _bank_add(self,q,x,y,w):
        valid=(y>=0).all(axis=1)&(y[:,0]!=y[:,1])
        costs=_rowloss(q[valid],y[valid],'conditional');values=costs.sum(axis=0)
        pieces=[values[[5,*[i for i in range(K) if i!=5]]]]
        if self.predicates:
            xx=x[valid][:,self.predicates].T.astype(float);hi=xx@costs;lo=values-hi;l,h=self._ab
            pieces.append((lo[:,l]+hi[:,h]).ravel())
            w['split_score_projection_cells']+=xx.size*K
            self._scratch=max(self._scratch,costs.nbytes+xx.nbytes+lo.nbytes+hi.nbytes+pieces[-1].nbytes)
        scores=np.concatenate(pieces);self._bank.append(scores);self._ba+=scores.nbytes
        w['bank_score_offset_rows']+=costs.size;w['bank_scores_appended']+=1;w['bank_expert_rows_scored']+=len(costs)*len(scores)
        if len(self._bank)>4:self._ba-=self._bank.popleft().nbytes;w['bank_scores_evicted']+=1

    def _bank_issue(self,q,x,w):
        lg=self._prior.copy()
        for v in self._bank:lg-=v
        weights=np.exp(lg-lg.max());weights/=weights.sum()
        n=len(q);a,b=_dir(q,GRID);L=[5,*[i for i in range(K) if i!=5]]
        coeff=np.zeros((n,K));coeff[:,L]=weights[:K]
        if self.predicates:
            # Sum expert weights by left/right coefficient choice per physical split.
            l,h=self._ab
            mat=np.zeros((len(self.predicates),K,K));mat[:,l,h]=weights[K:].reshape(len(self.predicates),-1)
            low=mat.sum(axis=2);high=mat.sum(axis=1);xx=x[:,self.predicates].astype(float)
            coeff+=low.sum(axis=0)+xx@(high-low);w['bank_probability_contraction_cells']+=xx.size*K
            self._scratch=max(self._scratch,coeff.nbytes+a.nbytes+b.nbytes+mat.nbytes+xx.nbytes+low.nbytes+high.nbytes)
        d=q[:,1]+q[:,2];out=q.copy()
        out[:,1]=np.maximum(np.nextafter(0.,1.),d*(coeff*a).sum(axis=1))
        out[:,2]=np.maximum(np.nextafter(0.,1.),d*(coeff*b).sum(axis=1))
        w['bank_weight_reads']+=len(weights)*len(self._bank);w['bank_weights_normalized']+=len(weights);w['bank_expert_rows_issued']+=n*len(weights)
        w['bank_row_offset_probabilities']+=n*K
        return _ro(out),_ro(weights)

    def _append(self,block,w):
        if len(self._history)==4:self._ha-=_block_bytes(self._history.popleft());w['history_blocks_evicted']+=1
        self._history.append(block);s=_block_bytes(block);self._ha+=s;w['history_blocks_appended']+=1;w['history_bytes_written']+=s

    def _commission(self,t):
        rows=self._archive;w=self._cut;fit=self.mode not in ('base','bank')
        self.commission_receipt=dict(arrived_warm_block_ids=list(self._arrived),pending_warm_block_ids=list(self._pending),root_tree=None,tree=self.tree,
                                    root_ranking=None,warm_rankings=[])
        if fit:
            w['cut_reread_blocks']=len(rows);w['cut_reread_rows']=sum(len(r[1]) for r in rows);w['cut_reread_bytes']=self._aa
            data=self._training(rows,'conditional',True,w);root=self._rank(t,ZERO,rows,data,('refit',),w)
            self.tree=root['winner_tree'];self.commission_receipt.update(root_tree=self.tree,root_ranking=root);w['warm_fit_builds']+=1
            if self.mode in ('warm_tree','topology'):
                for _ in range(3):
                    # A greedy step may compare the relative value of splitting any remaining leaf.
                    rank=self._rank(t,self.tree,rows,data,('split',),w);self.commission_receipt['warm_rankings'].append(rank);w['warm_greedy_searches']+=1
                    if not rank['strict']:break
                    self.tree=rank['winner_tree'];w['warm_splits']+=1
                    self._service.append((t,'warm',self.tree,rank['parent_tree']))
            self.commission_receipt['tree']=self.tree
        self._peak_cut=self._state();w['warm_archive_released_bytes']=self._aa
        tail=rows[-4:] if self.mode in EDITING else []
        self._archive=[];self._aa=0
        for r in tail:self._append(r,w)
        self._peaks()

    def issue(self,block_id,q,features):
        if not _int(block_id) or block_id!=self._next or self._terminal or self._next_release<=block_id-self.delay:
            raise ValueError('issue must be consecutive and follow its due release')
        q=np.asarray(q,float); x=np.asarray(features)
        if q.ndim!=2 or q.shape[1]!=4 or x.shape!=(len(q),self.width) or not np.all((q>0)&(q<1)) or np.any(np.abs(q.sum(axis=1)-1)>1e-12) or not np.all((x==0)|(x==1)):
            raise ValueError('expected interior normalized joint rows and binary features')
        t=int(block_id);n=len(q);x=x.astype(bool,copy=False);warm=t<self.warm_blocks;w=self._warm if warm else self._scored
        if t==self.warm_blocks:
            tic=perf_counter_ns();self._commission(t);self.commission_elapsed_ns=perf_counter_ns()-tic
        w['issue_blocks']+=1;w['issued_rows']+=n;w['validated_features']+=x.size;w['base_read_values']+=q.size
        rank=nom=shadow=sp=origin=idx=immediate=weights=parent=pp=None;service=[]
        if not warm and self.mode in EDITING and self._review is None:
            hist=list(self._history);w['history_reread_blocks']+=len(hist);w['history_reread_rows']+=sum(len(r[1]) for r in hist);w['history_reread_bytes']+=self._ha
            data=self._training(hist,self.kind,False,w)
            edits=('refit',) if self.mode in ('root','marginal_root','topology') else ('refit','split','merge')
            rank=self._rank(t,self.tree,hist,data,edits,w)
            if rank['strict']:
                if self.mode=='immediate':
                    self.tree=rank['winner_tree'];immediate=dict(origin=t,block_id=t,edit=rank['edit'],path=rank['path'],predicate=rank['predicate'],
                        incumbent_tree=rank['incumbent_tree'],nominee_tree=self.tree,parent_tree=rank['parent_tree'],effective_issue_id=t)
                    w['immediate_edits']+=1
                    if rank['edit']=='split':self._service.append((t,'immediate',self.tree,rank['parent_tree']))
                else:
                    nom=rank['winner_tree'];w['nominations']+=1
                    self._review=dict(origin=t,incumbent_tree=self.tree,nominee_tree=nom,parent_tree=rank['parent_tree'],edit=rank['edit'],path=rank['path'],
                        predicate=rank['predicate'],issued=[],panels_used=0,cumulative_gain=0.,cumulative_complete=0,cumulative_discordant=0,
                        incumbent_loss=0.,nominee_loss=0.,parent_loss=0. if rank['parent_tree'] is not None else None)
        if warm or self.mode=='base':prob=_ro(q.copy())
        elif self.mode=='bank':prob,weights=self._bank_issue(q,x,w)
        else:prob=self._serve(self.tree,q,x,w,actual=True)
        rr=self._review
        if rr is not None:
            if len(rr['issued'])<4:
                origin=rr['origin'];rr['issued'].append(t);idx=len(rr['issued']);shadow=rr['nominee_tree'];sp=self._serve(shadow,q,x,w)
                parent=rr['parent_tree']
                if parent is not None:pp=prob if parent==self.tree else self._serve(parent,q,x,w)
                w['shadow_panels']+=1;w['shadow_rows']+=n
            else:w['cap_waits']+=1
        for sy,source,st,pt in self._service:
            aa=prob if st==self.tree else self._serve(st,q,x,w);bb=prob if pt==self.tree else self._serve(pt,q,x,w)
            service.append(dict(origin=sy,block_id=t,source=source,tree=st,parent_tree=pt,probabilities=aa,parent_probabilities=bb));w['service_comparisons']+=1
        self._service=[]
        raw=(warm and self.mode!='base') or self.mode in (*EDITING,'bank')
        pending=dict(rows=n,q=q.copy() if raw else None,x=x.copy() if raw else None,p=prob if sp is not None else None,s=sp,p0=pp,origin=origin,index=idx,service=tuple(dict(v) for v in service))
        pending['bytes']=_payload_bytes(pending);self._pending[t]=pending;self._pa+=pending['bytes']
        w['pending_payload_bytes_written']+=pending['bytes'];self._next+=1;self._peaks()
        return Panel(t,prob,self.tree,rank,nom,shadow,sp,origin,idx,rr['origin'] if rr is not None else None,immediate,weights,parent,pp,tuple(service))

    def _settle_review(self,t,e,y,ok,nc,nd,terminal,w):
        if e['origin'] is None:return None,None
        r=self._review;authority=r is not None and r['origin']==e['origin']
        stage=dict(gain=None,incumbent_loss=None,nominee_loss=None,parent_loss=None,cumulative_gain=None,panels_used=None,cumulative_complete=None,cumulative_discordant=None,block_id=t,origin=e['origin'],shadow_index=e['index'],used=authority,discarded=not authority,terminal=terminal,complete_count=nc,discordant_count=nd)
        if not authority:
            w['discarded_shadow_panels']+=1;w['discarded_shadow_rows']+=len(y);return stage,None
        score=lambda p:_score(p[ok],y[ok],self.kind)
        i,j=score(e['p']),score(e['s']);a=score(e['p0']) if e['p0'] is not None else None
        w['used_shadow_panels']+=1;evidence=nd if self.kind=='conditional' else nc
        w['comparison_loss_rows']+=2*evidence;w['parent_comparison_loss_rows']+=evidence*(a is not None)
        r['panels_used']+=1;r['incumbent_loss']+=i;r['nominee_loss']+=j;r['cumulative_gain']+=i-j
        r['cumulative_complete']+=nc;r['cumulative_discordant']+=nd
        if a is not None:r['parent_loss']+=a
        stage.update(incumbent_loss=i,nominee_loss=j,parent_loss=a,gain=i-j,**{k:r[k] for k in ('cumulative_gain','cumulative_complete','cumulative_discordant','panels_used')})
        info=r['cumulative_discordant'] if self.kind=='conditional' else r['cumulative_complete'];g=r['cumulative_gain'];reason=None
        if info and g>=BARRIER:reason='upper'
        elif info and g<=-BARRIER:reason='lower'
        elif r['panels_used']==4:reason='horizon'
        elif terminal and r['panels_used']==len(r['issued']):reason='terminal_censored'
        if reason is None:return stage,None
        install=reason=='upper' and not terminal
        review={k:v for k,v in r.items() if k!='issued'}
        review.update(block_id=t,issued_issue_ids=list(r['issued']),discarded_issue_ids=list(r['issued'][r['panels_used']:]),reason=reason,
                      qualified=reason=='upper',installed=install,effective_issue_id=self._next if install else None,terminal=terminal,
                      split_gain_over_parent=r['parent_loss']-r['nominee_loss'] if a is not None else None)
        w['confirmations']+=1;w[dict(upper='upper_crossings',lower='lower_crossings',horizon='horizon_stops',terminal_censored='terminal_censored')[reason]]+=1
        if install:
            self.tree=r['nominee_tree'];w['installs']+=1
            if r['edit']=='split':self._service.append((r['origin'],'confirmed',self.tree,r['parent_tree']))
        w['terminal_qualified_uninstalled']+=int(terminal and reason=='upper');self._review=None
        return stage,review

    def release(self,block_id,labels,*,terminal=False):
        if not _int(block_id) or not isinstance(terminal,(bool,np.bool_)) or block_id!=self._next_release or block_id not in self._pending or (not terminal and (self._terminal or block_id!=self._next-self.delay)):
            raise ValueError('release must consume the earliest due original issue')
        t=int(block_id);e=self._pending[t];vals=np.asarray(labels,float)
        if vals.shape!=(e['rows'],2) or not np.all((vals==0)|(vals==1)|(vals==-1)|np.isnan(vals)):raise ValueError('expected original two-direction binary or missing outcomes')
        y=np.where(np.isnan(vals),-1,vals).astype(np.int8);ok=(y>=0).all(axis=1);nc=int(ok.sum());nd=int((ok&(y[:,0]!=y[:,1])).sum());terminal=bool(terminal)
        w=self._warm if t<self.warm_blocks else self._scored;w['release_blocks']+=1;w['released_rows']+=len(y);w['complete_rows']+=nc;w['discordant_rows']+=nd
        w['terminal_releases']+=int(terminal);progress,review=self._settle_review(t,e,y,ok,nc,nd,terminal,w)
        serviced=[]
        for rec in e['service']:
            i=_score(rec['probabilities'][ok],y[ok],self.kind);j=_score(rec['parent_probabilities'][ok],y[ok],self.kind)
            serviced.append({**{k:v for k,v in rec.items() if k not in ('probabilities','parent_probabilities')},'tree_loss':i,'parent_loss':j,
                             'gain_over_parent':j-i,'complete_count':nc,'discordant_count':nd,'terminal':terminal})
            w['service_comparison_loss_rows']+=2*(nd if self.kind=='conditional' else nc)
        self._pa-=e['bytes'];del self._pending[t]
        if self.commission_receipt is None:self._arrived.append(t)
        if self.mode=='bank':self._bank_add(e['q'],e['x'],y,w)
        elif self.commission_receipt is None and self.mode!='base':
            b=(t,e['q'],e['x'],y);self._archive.append(b);self._aa+=_block_bytes(b)
            w['warm_archive_blocks']+=1;w['warm_archive_rows']+=len(y);w['warm_archive_bytes']+=_block_bytes(b)
        elif self.mode in EDITING:self._append((t,e['q'],e['x'],y),w)
        self._next_release+=1;self._terminal=terminal;self._peaks()
        return dict(block_id=t,row_count=len(y),complete_count=nc,discordant_count=nd,terminal=terminal,progress=progress,review=review,split_service=serviced)

    def accounting(self):
        P=len(self.predicates);E=len(self.bank_entries)
        return dict(mode=self.mode,width=self.width,delay=self.delay,warm_blocks=self.warm_blocks,allowed_predicates=self.predicates,
            tree=self.tree,pending_review_block=None if self._review is None else self._review['origin'],pending_blocks=list(self._pending),
            pending_rows=sum(x['rows'] for x in self._pending.values()),peak_pending_rows=self._peak_rows,history_block_ids=[b[0] for b in self._history],
            pending_payload_bytes=self._pa,peak_pending_payload_bytes=self._peak_pending,archive_bytes=self._aa,peak_archive_bytes=self._peak_archive,
            history_bytes=self._ha,peak_history_bytes=self._peak_history,bank_score_vector_bytes=self._ba,peak_bank_score_vector_bytes=self._peak_bank,
            bank_prior_bytes=self._prior.nbytes if self._prior is not None else 0,bank_entries=E,bank_raw_stump_options=P*K*K if E else 0,
            bank_unique_stump_functions=E,bank_stump_duplicates=(P*K*K-E) if E and P else 0,bank_metadata_bytes=self._bank_metadata,
            state_array_bytes=self._state(),peak_state_array_bytes=self._peak,peak_cut_numeric_bytes=self._peak_cut,peak_group_workspace_bytes=self._scratch,
            terminal=self._terminal,warm=dict(self._warm),cut_work=dict(self._cut),scored=dict(self._scored))


def _block_bytes(b):
    return sum(a.nbytes for a in b[1:])


def _payload_bytes(e):
    arrays=[e[k] for k in ('q','x','p','s','p0') if e[k] is not None]
    for r in e['service']:arrays.extend((r['probabilities'],r['parent_probabilities']))
    return sum(v.nbytes for v in {id(a):a for a in arrays}.values())


def _size(obj):
    seen=set()
    def visit(x):
        if id(x) in seen:return 0
        seen.add(id(x));return sys.getsizeof(x)+(sum(visit(y) for y in x) if isinstance(x,tuple) else 0)
    return visit(obj)
