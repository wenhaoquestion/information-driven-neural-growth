"""Frozen warm anchor and one signed residual, using generated or complete physical dictionaries."""
from collections import deque
from dataclasses import dataclass
from itertools import combinations
from math import log
from numbers import Integral
import sys
from time import perf_counter_ns

import numpy as np

MODES=('base','warm_anchor','warm_two','warm_child','warm_flat','immediate','served_parent','flat',
       'shifted_parent','ranked_generator','pair_residual')
FIXED=('warm_two','warm_child','warm_flat')
ACTIVE=('immediate','served_parent','flat','shifted_parent','ranked_generator','pair_residual','named')
OFFSETS=np.array([-1.,-.5,.5,1.]); OFFSETS.setflags(write=False)
RETAIN=2.**(-.25)
THRESHOLD=log(10.)


def _integer(value):
    return isinstance(value,Integral) and not isinstance(value,(bool,np.bool_))


def _term(values,width,order):
    raw=tuple(values)
    if len(raw)!=order or not all(_integer(i) and 0<=i<width for i in raw) or len(set(raw))!=order:
        raise ValueError('expected distinct in-range physical coordinates')
    return tuple(sorted(int(i) for i in raw))


def _catalog(values,width,order):
    if values is None:
        return tuple(combinations(range(width),order))
    return tuple(sorted({_term(v,width,order) for v in values}))


def _graph_bytes(root):
    seen=set()
    def visit(obj):
        if id(obj) in seen:
            return 0
        seen.add(id(obj))
        size=sys.getsizeof(obj)
        if isinstance(obj,(tuple,list)):
            size+=sum(visit(x) for x in obj)
        elif isinstance(obj,dict):
            size+=sum(visit(k)+visit(v) for k,v in obj.items())
        return size
    return visit(root)


def _freeze(x):
    x.setflags(write=False)
    return x


def _sigmoid(eta):
    e=np.exp(-np.abs(eta))
    return np.where(eta>=0,1./(1.+e),e/(1.+e))


def _action(current,candidate):
    return 'fill' if not current else 'delete' if not candidate else 'swap'


@dataclass(frozen=True,slots=True)
class Panel:
    block_id:int
    probabilities:np.ndarray
    anchor_id:int|None
    ranked_parent_id:int|None
    incumbent_id:int
    nominee_id:int|None
    served_state:tuple
    challenger_state:tuple|None
    shadow_probabilities:np.ndarray|None
    pending_review_block:int|None
    ranking:dict|None
    immediate_edit:dict|None


@dataclass(slots=True)
class Pending:
    n:int
    q:np.ndarray|None=None
    z:np.ndarray|None=None
    test:tuple|None=None

    @property
    def nbytes(self):
        arrays=(self.q,self.z) if self.test is None else (self.q,self.z,*self.test[-2:])
        return sum(a.nbytes for a in arrays if a is not None)


BASIC=('issue_blocks','issued_rows','base_probability_reads','validated_input_signs','release_blocks','released_rows',
       'valid_rows','missing_rows','terminal_releases','pending_payload_bytes_written','warm_archive_blocks',
       'warm_archive_rows','warm_archive_bytes','window_appended_blocks','window_appended_rows','window_appended_bytes',
       'window_evicted_blocks','window_evicted_bytes','raw_score_blocks','residual_score_blocks','score_decay_entries',
       'original_ranking_entries','residual_ranking_entries','archive_reread_blocks','archive_reread_rows',
       'archive_reread_bytes','archive_reread_valid','archive_released_bytes','catalog_physical_examined',
       'generated_physical_terms','generated_signed_ids','history_searches','history_reread_blocks','history_reread_rows',
       'history_reread_bytes','history_reread_valid_rows','ranked_entries','nominations','reviews','installations',
       'qualified_reviews','terminal_qualified_uninstalled','zero_valid_reviews','review_loss_rows','immediate_edits',
       'served_nonempty_term_rows','served_anchor_products','served_residual_products','shadow_residual_products',
       'shadow_rows','forecast_sign_multiplications','fills','swaps','deletions')
KERNEL=('candidate_rows','pair_products','sign_multiplications','generator_products','base_losses','offset_losses',
        'contraction_terms','anchor_products')
COUNTERS=(*BASIC,*(scope+'_'+k for scope in ('raw','residual','history') for k in KERNEL))


class GeneratorHead:
    def __init__(self,width,mode,delay,warm_blocks,*,allowed_pairs=None,allowed_triples=None,axes=None,named_residual=None):
        if not _integer(width) or width<2 or mode not in (*MODES,'named') or not _integer(delay) or delay not in (1,2):
            raise ValueError('invalid width, policy or delay')
        if not _integer(warm_blocks) or warm_blocks<0:
            raise ValueError('expected nonnegative warm block count')
        self.width,self.mode,self.delay,self.warm_blocks=int(width),mode,int(delay),int(warm_blocks)
        self.pairs=_catalog(allowed_pairs,self.width,2)
        self.triples=_catalog(allowed_triples,self.width,3)
        self.entries=(None,*(t+(float(d),) for terms in (self.pairs,self.triples) for t in terms for d in OFFSETS))
        self._pair_indices=np.asarray(self.pairs,dtype=np.intp).reshape(-1,2)
        cycles=(tuple(range(width)),) if axes is None else tuple(tuple(g) for g in axes)
        coords=[i for group in cycles for i in group]
        if any(not g for g in cycles) or any(not _integer(i) for i in coords) or sorted(coords)!=list(range(width)):
            raise ValueError('axes must partition all features into nonempty ordered cycles')
        self._rotate={int(i):int(group[(k+1)%len(group)]) for group in cycles for k,i in enumerate(group)}
        self._named=None
        if named_residual is not None:
            if mode!='named':
                raise ValueError('named_residual requires the named diagnostic mode')
            raw=tuple(named_residual)
            if len(raw) not in (2,3):
                raise ValueError('named term must be a physical pair or triple')
            self._named=_term(raw,width,len(raw))
            if self._named not in (self.pairs if len(raw)==2 else self.triples):
                raise ValueError('named term must be admissible')
        self.original_scores=None if mode=='base' else np.zeros(1+len(self.pairs)*4)
        self.residual_scores=None
        self.residual_ids=(0,)
        self._terms=np.empty((0,3),dtype=np.intp)
        self._extensions=None
        self.generator_pair=self.anchor_id=self.ranked_parent_id=None
        self.incumbent_id=0
        self._next_issue=self._next_release=0
        self._terminal=False
        self._pending={}; self._window=deque(); self._archive=[]; self._arrived=[]; self._warm_valid=0
        self.pending_review_block=self.last_review=self.last_installation=None
        self.commission_receipt=None; self.commission_elapsed_ns=0
        self._warm=dict.fromkeys(COUNTERS,0); self._scored=dict.fromkeys(COUNTERS,0); self._cut=dict.fromkeys(COUNTERS,0)
        self._history_bytes=self._archive_bytes=self._pending_bytes=0
        self._peak_archive=self._peak_history=self._peak_pending=self._peak_pending_rows=self._peak_cut=0
        self._catalog_py=_graph_bytes((self.entries,self.pairs,self.triples,self._rotate))
        self._receipt_py=0; self._ids_py=_graph_bytes(self.residual_ids)
        self._peak_kernel=0; self._peak_state=self._state_bytes()

    @property
    def history_block_ids(self):
        return tuple(v[0] for v in self._window)

    def _static(self):
        return sum(a.nbytes for a in (self._pair_indices,self.original_scores,self.residual_scores,self._terms,self._extensions) if a is not None)

    def _state_bytes(self):
        return self._static()+self._history_bytes+self._archive_bytes+self._pending_bytes

    def _peak(self):
        self._peak_state=max(self._peak_state,self._state_bytes())
        self._peak_pending=max(self._peak_pending,self._pending_bytes)
        self._peak_pending_rows=max(self._peak_pending_rows,sum(x.n for x in self._pending.values()))
        self._peak_archive=max(self._peak_archive,self._archive_bytes)
        self._peak_history=max(self._peak_history,self._history_bytes)

    def _library(self):
        mode=self.mode; a=self.entries[self.anchor_id][:-1] if self.anchor_id else None
        best=self.entries[self.ranked_parent_id][:-1] if self.ranked_parent_id else None
        parent=None
        if mode in ('served_parent','warm_child'):
            parent=a
        elif mode=='ranked_generator':
            parent=best
        elif mode=='shifted_parent' and a:
            parent=tuple(sorted(self._rotate[i] for i in a))
        self.generator_pair=parent
        use_pairs=mode in ('pair_residual','warm_two') or (mode=='named' and self._named and len(self._named)==2)
        seq=self.pairs if use_pairs else self.triples
        selected=[]
        if mode!='warm_anchor':
            for i,t in enumerate(seq):
                if mode=='named':
                    keep=t==self._named and t!=a
                elif use_pairs:
                    keep=t!=a
                elif mode in ('flat','warm_flat','immediate'):
                    keep=True
                else:
                    keep=parent is not None and all(c in t for c in parent)
                if keep:
                    selected.append((i,t))
            self._cut['catalog_physical_examined']=len(seq)
        start=1 if use_pairs else 1+len(self.pairs)*4
        self.residual_ids=(0,*(start+4*i+k for i,_ in selected for k in range(4)))
        self._terms=np.asarray([t for _,t in selected],dtype=np.intp).reshape(-1,2 if use_pairs else 3)
        if parent is not None:
            self._extensions=np.asarray([next(i for i in t if i not in parent) for _,t in selected],dtype=np.intp)
        self._ids_py=_graph_bytes(self.residual_ids)
        self._cut['generated_physical_terms']=len(selected)
        self._cut['generated_signed_ids']=len(self.residual_ids)-1

    def _kernel(self,q,z,y,terms,anchor,scope,w,*,gains=False,generated=False):
        n=len(q); m=len(terms); extent=terms.shape[1]
        if w is not None:
            w[scope+'_candidate_rows']+=n*(4*m+1)
        if (gains and not m) or not n:
            return np.zeros(4*m+1)
        eta=np.log(q)-np.log1p(-q)
        anchor_product=None
        if anchor:
            i,j,d=self.entries[anchor]; anchor_product=z[:,i]*z[:,j]; eta+=d*anchor_product
        sign=1.-2.*y
        baseline=np.logaddexp(0.,sign*eta)
        base=float(baseline.sum())
        if w is not None:
            w[scope+'_base_losses']+=n
            w[scope+'_anchor_products']+=int(bool(anchor))*n
        workspace=q.nbytes+z.nbytes+y.nbytes+eta.nbytes+sign.nbytes+baseline.nbytes+(0 if anchor_product is None else anchor_product.nbytes)
        if not m:
            if w is not None:
                self._peak_kernel=max(self._peak_kernel,workspace+8)
            return np.array([base])
        extra_parent=0
        if generated and self.generator_pair is not None:
            g=self.generator_pair
            if anchor and self.entries[anchor][:-1]==g:
                parent_product=anchor_product
            else:
                parent_product=z[:,g[0]]*z[:,g[1]]; extra_parent=n
                workspace+=parent_product.nbytes
            phi=z[:,self._extensions]; phi*=parent_product[:,None]
            multiplies=n*m+extra_parent
        else:
            phi=z[:,terms[:,0]]
            for k in range(1,extent):
                phi*=z[:,terms[:,k]]
            multiplies=n*m*(extent-1)
        shifted=np.logaddexp(0.,sign[:,None]*(eta[:,None]+OFFSETS))
        if gains:
            np.subtract(baseline[:,None],shifted,out=shifted)
        even=.5*(shifted[:,:2]+shifted[:,3:1:-1]).sum(axis=0)
        odd=.5*(shifted[:,:2]-shifted[:,3:1:-1])
        projected=np.einsum('np,nk->pk',phi,odd,optimize=False)
        out=np.empty(4*m+1); out[0]=0. if gains else base
        signed=out[1:].reshape(-1,4)
        signed[:,:2]=even+projected; signed[:,3:1:-1]=even-projected
        if w is not None:
            w[scope+'_pair_products']+=n*m
            w[scope+'_sign_multiplications']+=multiplies
            w[scope+'_generator_products']+=extra_parent
            w[scope+'_offset_losses']+=4*n
            w[scope+'_contraction_terms']+=2*n*m
            self._peak_kernel=max(self._peak_kernel,workspace+sum(a.nbytes for a in (phi,shifted,even,odd,projected,out)))
        return out

    def _fit(self,block,residual,w):
        _,q,z,y=block; mask=y>=0
        scope='residual' if residual else 'raw'
        scores=self.residual_scores if residual else self.original_scores
        terms=self._terms if residual else self._pair_indices
        scores*=RETAIN
        scores+=self._kernel(q[mask],z[mask],y[mask],terms,self.anchor_id if residual else 0,scope,w,gains=True,generated=residual)
        w[scope+'_score_blocks']+=1; w['score_decay_entries']+=len(scores)

    def _commission(self):
        start=perf_counter_ns()
        scores=np.round(self.original_scores,12)
        self.anchor_id=int(np.argmax(scores))
        self.ranked_parent_id=1+int(np.argmax(scores[1:])) if len(scores)>1 else 0
        self._cut['original_ranking_entries']=len(scores)
        self._library()
        winner=None
        if self.mode in FIXED:
            self.residual_scores=np.zeros(len(self.residual_ids))
            self._peak()
            self._peak_cut=self._state_bytes()
            for block in self._archive:
                _,q,z,y=block
                self._cut['archive_reread_blocks']+=1; self._cut['archive_reread_rows']+=len(q)
                self._cut['archive_reread_valid']+=int((y>=0).sum()); self._cut['archive_reread_bytes']+=q.nbytes+z.nbytes+y.nbytes
                self._fit(block,True,self._cut)
            self.incumbent_id=winner=self.residual_ids[int(np.argmax(np.round(self.residual_scores,12)))]
            self._cut['residual_ranking_entries']=len(self.residual_ids)
            self._cut['archive_released_bytes']=self._archive_bytes
            self._archive.clear(); self._archive_bytes=0
        else:
            self._peak_cut=self._state_bytes()
        self.commission_receipt=dict(anchor_id=self.anchor_id,ranked_parent_id=self.ranked_parent_id,generator_pair=self.generator_pair,
            eligible_residual_ids=list(self.residual_ids),selected_residual_id=winner,arrived_warm_block_ids=list(self._arrived),
            pending_warm_block_ids=list(self._pending),arrived_warm_valid_rows=self._warm_valid,
            original_scores_at_cut=self.original_scores.tolist(),residual_scores_at_cut=None if self.residual_scores is None else self.residual_scores.tolist())
        self._receipt_py=_graph_bytes(self.commission_receipt); self.commission_elapsed_ns=perf_counter_ns()-start

    def _losses(self,w):
        indices=[v[3]>=0 for v in self._window]
        if indices:
            q,z,y=(np.concatenate([v[k][good] for v,good in zip(self._window,indices)]) for k in (1,2,3))
        else:
            q=np.empty(0); z=np.empty((0,self.width),np.int8); y=np.empty(0,np.int8)
        if w is not None:
            w['history_searches']+=1; w['history_reread_blocks']+=len(self._window)
            w['history_reread_rows']+=sum(len(v[1]) for v in self._window); w['history_reread_valid_rows']+=len(q)
            w['history_reread_bytes']+=self._history_bytes; w['ranked_entries']+=len(self.residual_ids)
        return self._kernel(q,z,y,self._terms,self.anchor_id,'history',w,generated=True),len(q)

    def neighborhood_losses(self):
        if self.anchor_id is None or self.mode not in ACTIVE:
            raise ValueError('a commissioned adaptive residual is required')
        losses,_=self._losses(None)
        return dict(zip(self.residual_ids,losses.tolist(),strict=True))

    def _rank(self,t,w):
        losses,n=self._losses(w); ranked=np.round(losses,10); best=int(np.argmin(ranked)); now=self.residual_ids.index(self.incumbent_id)
        return dict(block_id=t,history_block_ids=self.history_block_ids,history_valid_rows=n,incumbent_id=self.incumbent_id,
            winner_id=self.residual_ids[best],incumbent_loss=float(losses[now]),winner_loss=float(losses[best]),
            incumbent_rounded_loss=float(ranked[now]),winner_rounded_loss=float(ranked[best]),
            neighborhood_size=len(self.residual_ids),strict=bool(ranked[best]<ranked[now]))

    def _state(self,residual):
        return tuple(i for i in (self.anchor_id,residual) if i)

    def _complete(self,q,z,eta,idx,w,shadow=False):
        if idx:
            entry=self.entries[idx]; product=z[:,entry[0]]*z[:,entry[1]]
            if len(entry)==4:
                product*=z[:,entry[2]]
            eta=eta+entry[-1]*product
            w['shadow_residual_products' if shadow else 'served_residual_products']+=len(q)
            w['forecast_sign_multiplications']+=len(q)*(len(entry)-2)
        return (_sigmoid(eta) if self.anchor_id or idx else q),eta

    def issue(self,block_id,base,signs):
        if not _integer(block_id) or block_id!=self._next_issue or self._terminal or self._next_release<=block_id-self.delay:
            raise ValueError('issue must be consecutive and follow the due release')
        q=np.asarray(base,dtype=float); z=np.asarray(signs)
        if q.ndim!=1 or z.shape!=(len(q),self.width) or np.any(~((q>0)&(q<1))) or np.any((z!=1)&(z!=-1)):
            raise ValueError('expected matching interior probabilities and signed rows')
        t=int(block_id); n=len(q); warm=t<self.warm_blocks; q=q.copy(); z=z.astype(np.int8,copy=False)
        if t==self.warm_blocks and self.mode!='base':
            self._commission()
        w=self._warm if warm else self._scored
        data=Pending(n)
        if (warm and self.mode!='base') or self.mode in ACTIVE:
            data.q=q; data.z=z.copy()
        rank=immediate=nominee=shadow=None
        idx=0 if warm else self.incumbent_id
        if warm or self.mode=='base':
            p=q
        else:
            if self.mode in ACTIVE and self.pending_review_block is None:
                rank=self._rank(t,w)
                if rank['strict']:
                    candidate=rank['winner_id']
                    if self.mode=='immediate':
                        immediate=dict(block_id=t,old_id=idx,new_id=candidate,action=_action(idx,candidate),effective_issue_id=t)
                        self.incumbent_id=idx=candidate; w['immediate_edits']+=1
                    else:
                        nominee=candidate; self.pending_review_block=t; w['nominations']+=1
            eta=np.log(q)-np.log1p(-q)
            if self.anchor_id:
                i,j,d=self.entries[self.anchor_id]; eta+=d*(z[:,i]*z[:,j]); w['served_anchor_products']+=n; w['forecast_sign_multiplications']+=n
            p,e0=self._complete(q,z,eta,idx,w)
            if nominee is not None:
                shadow,e1=self._complete(q,z,eta,nominee,w,True); _freeze(shadow)
                data.test=(idx,nominee,e0,e1); w['shadow_rows']+=n
        self._pending[t]=data; self._pending_bytes+=data.nbytes; self._peak(); self._next_issue+=1
        w['issue_blocks']+=1; w['issued_rows']+=n; w['base_probability_reads']+=n; w['validated_input_signs']+=n*self.width
        w['served_nonempty_term_rows']+=n*len(self._state(idx)); w['pending_payload_bytes_written']+=data.nbytes
        return Panel(t,_freeze(p),self.anchor_id,self.ranked_parent_id,idx,nominee,self._state(idx),
                     self._state(nominee) if nominee is not None else None,shadow,self.pending_review_block,rank,immediate)

    def release(self,block_id,labels,*,terminal=False):
        if (not _integer(block_id) or not isinstance(terminal,(bool,np.bool_)) or block_id!=self._next_release or block_id not in self._pending
                or (not terminal and (self._terminal or block_id!=self._next_issue-self.delay))):
            raise ValueError('release must consume the earliest due issue')
        t=int(block_id); data=self._pending[t]; vals=np.asarray(labels,dtype=float)
        if vals.shape!=(data.n,) or np.any((vals!=0)&(vals!=1)&(vals!=-1)&~np.isnan(vals)):
            raise ValueError('expected matching binary outcomes with None, NaN or -1 for missing')
        mask=(vals==0)|(vals==1); valid=int(mask.sum()); y=np.where(mask,vals,-1).astype(np.int8)
        w=self._warm if t<self.warm_blocks else self._scored
        review=None
        if data.test is not None:
            current,candidate,e0,e1=data.test; sign=1.-2.*y[mask]
            l0=float(np.logaddexp(0.,sign*e0[mask]).sum()); l1=float(np.logaddexp(0.,sign*e1[mask]).sum()); gain=l0-l1
            qualified=bool(valid and gain>=THRESHOLD); installed=qualified and not terminal
            action=_action(current,candidate) if installed else None
            review=dict(block_id=t,anchor_id=self.anchor_id,incumbent_id=current,nominee_id=candidate,incumbent_loss=l0,
                challenger_loss=l1,gain=gain,threshold=THRESHOLD,valid_count=valid,terminal=bool(terminal),qualified=qualified,
                installed=installed,action=action,effective_issue_id=self._next_issue if installed else None)
            if installed:
                self.incumbent_id=candidate; self.last_installation=review.copy(); w['installations']+=1
                w[{'fill':'fills','swap':'swaps','delete':'deletions'}[action]]+=1
            self.last_review=review.copy(); self.pending_review_block=None; w['reviews']+=1; w['review_loss_rows']+=2*valid
            w['qualified_reviews']+=int(qualified); w['terminal_qualified_uninstalled']+=int(qualified and terminal); w['zero_valid_reviews']+=int(not valid)
        if data.q is not None:
            block=(t,data.q,data.z,y); size=data.q.nbytes+data.z.nbytes+y.nbytes
            if self.anchor_id is None:
                self._arrived.append(t); self._warm_valid+=valid; self._fit(block,False,w)
                if self.mode in FIXED:
                    self._archive.append(block); self._archive_bytes+=size; w['warm_archive_blocks']+=1
                    w['warm_archive_rows']+=data.n; w['warm_archive_bytes']+=size
            if self.mode in ACTIVE:
                if len(self._window)==4:
                    _,q,z,old_y=self._window.popleft(); drop=q.nbytes+z.nbytes+old_y.nbytes
                    self._history_bytes-=drop; w['window_evicted_blocks']+=1; w['window_evicted_bytes']+=drop
                self._window.append(block); self._history_bytes+=size; w['window_appended_blocks']+=1
                w['window_appended_rows']+=data.n; w['window_appended_bytes']+=size
        self._pending_bytes-=data.nbytes; del self._pending[t]; self._next_release+=1; self._terminal=bool(terminal); self._peak()
        w['release_blocks']+=1; w['released_rows']+=data.n; w['valid_rows']+=valid; w['missing_rows']+=data.n-valid; w['terminal_releases']+=int(terminal)
        return dict(block_id=t,row_count=data.n,valid_count=valid,terminal=bool(terminal),review=review)

    def accounting(self):
        return dict(mode=self.mode,width=self.width,delay=self.delay,warm_blocks=self.warm_blocks,anchor_id=self.anchor_id,
            ranked_parent_id=self.ranked_parent_id,generator_pair=self.generator_pair,incumbent_id=self.incumbent_id,
            pair_count=len(self.pairs),triple_count=len(self.triples),full_entries=len(self.entries),eligible_ids=list(self.residual_ids),
            residual_physical_count=len(self._terms),residual_signed_count=len(self.residual_ids)-1,
            warm=dict(self._warm),cut_work=dict(self._cut),scored=dict(self._scored),commission_receipt=self.commission_receipt,
            pending_review_block=self.pending_review_block,pending_blocks=list(self._pending),pending_rows=sum(p.n for p in self._pending.values()),
            pending_payload_bytes=self._pending_bytes,peak_pending_payload_bytes=self._peak_pending,peak_pending_rows=self._peak_pending_rows,
            history_block_ids=self.history_block_ids,history_numeric_bytes=self._history_bytes,peak_history_numeric_bytes=self._peak_history,
            archive_bytes=self._archive_bytes,peak_archive_bytes=self._peak_archive,static_array_bytes=self._static(),
            state_array_bytes=self._state_bytes(),peak_state_array_bytes=self._peak_state,peak_cut_numeric_bytes=self._peak_cut,
            peak_group_workspace_bytes=self._peak_kernel,entry_metadata_bytes=self._catalog_py,residual_id_metadata_bytes=self._ids_py,
            commission_receipt_metadata_bytes=self._receipt_py,terminal=self._terminal)
