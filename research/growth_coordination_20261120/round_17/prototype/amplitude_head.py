"""Bounded residual amplitude, fixed experts and delayed first-crossing confirmation."""
from collections import deque
from dataclasses import dataclass
from pathlib import Path
import sys
from time import perf_counter_ns

import numpy as np

if not (Path(__file__).resolve().parent/'generator_head.py').is_file():
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'round_16/prototype'))
import generator_head as old

MODES=('base','warm_anchor','warm_fitted','immediate_fitted','bank','coarse_h1','coarse_h8','fitted_h1','fitted_h8','fine_h8','pair_fitted_h8')
DIAGNOSTICS=('named_h1','named_h8')
GATED=(*MODES[5:],*DIAGNOSTICS)
SEARCH=(*GATED,'immediate_fitted')
FINE=np.array([-1.,-.5,-.25,-.125,.125,.25,.5,1.]); FINE.setflags(write=False)
TOL=1e-12
EXTRA=('fit_calls','fit_valid_rows','fit_physical_tuples','fit_grouped_logits','fit_column_groups','fit_group_tuple_cells',
       'fit_weighted_signed_reductions','fit_y_sign_products','fit_derivative_evaluations','fit_derivative_group_cells','fit_bisect_steps',
       'fit_interior_terms','fit_lower_terms','fit_upper_terms','fit_objective_cells','fit_incumbent_loss_rows','fit_sign_multiplications',
       'fit_anchor_products','fit_base_losses','ranked_representations','fine_grid_valid_entries','fine_offset_losses','fine_base_losses','fine_projection_terms',
       'fine_case_products','fine_sign_multiplications','fine_anchor_products','bank_score_blocks','bank_score_valid_rows','bank_vectors_appended',
       'bank_vectors_evicted','bank_weight_rebuilds','bank_history_weight_reads','bank_weights_normalized','bank_expert_case_rows','bank_offset_probability_rows',
       'bank_weight_contractions','bank_issue_sign_multiplications','shadow_panels','shadow_issues_rejected_at_cap','shadow_rows_issued','used_shadow_panels',
       'used_shadow_rows','used_shadow_valid_rows','discarded_shadow_panels','discarded_shadow_rows','discarded_shadow_valid_rows',
       'upper_crossings','lower_crossings','horizon_stops','terminal_censored','refits','archived_fit_rows','history_reread_fit_bytes')


@dataclass(frozen=True,slots=True)
class Panel:
    block_id:int
    probabilities:np.ndarray
    anchor_id:int|None
    incumbent_id:int|None
    incumbent_coef:float|None
    nominee_id:int|None=None
    nominee_coef:float|None=None
    shadow_id:int|None=None
    shadow_coef:float|None=None
    shadow_probabilities:np.ndarray|None=None
    review_origin:int|None=None
    shadow_index:int|None=None
    pending_review_block:int|None=None
    ranking:dict|None=None
    immediate_edit:dict|None=None
    bank_weights:np.ndarray|None=None


def _action(s,t):
    if not s[0]:return 'fill'
    if not t[0]:return 'delete'
    return 'refit' if s[0]==t[0] else 'swap'


def _products(z,terms):
    phi=z[:,terms[:,0]]
    for i in range(1,terms.shape[1]):phi*=z[:,terms[:,i]]
    return phi


def _finish_term(eta,z,term,coef):
    phi=z[:,term[0]]*z[:,term[1]]
    if len(term)==3:phi*=z[:,term[2]]
    return eta+coef*phi


class AmplitudeHead(old.GeneratorHead):
    def __init__(self,width,mode,delay,warm_blocks,*,allowed_pairs=None,allowed_triples=None,named_residual=None):
        if mode not in (*MODES,*DIAGNOSTICS):raise ValueError('unknown amplitude policy')
        super().__init__(width,'base' if mode=='base' else 'flat',delay,warm_blocks,allowed_pairs=allowed_pairs,allowed_triples=allowed_triples)
        self.mode=mode;self.physical_terms=(None,*self.pairs,*self.triples)
        self.physical_ids=();self._named=None
        if mode in DIAGNOSTICS:
            if named_residual is None:raise ValueError('provide the named physical triple')
            self._named=old._term(named_residual,width,3)
            if self._named not in self.triples:raise ValueError('named triple must be admissible')
        elif named_residual is not None:raise ValueError('named_residual requires named_h1 or named_h8')
        self.horizon=1 if mode.endswith('_h1') else 8 if mode in GATED else 0
        self.incumbent_coef=0.;self._review=None;self._bank=deque();self._logprior=None
        self._bank_bytes=0;self._peak_bank_bytes=0
        self._catalog_py=old._graph_bytes((self.entries,self.physical_terms,self.pairs,self.triples))
        for w in (self._warm,self._cut,self._scored):w.update(dict.fromkeys(EXTRA,0))

    def _state_bytes(self):
        return super()._state_bytes()+getattr(self,'_bank_bytes',0)+(self._logprior.nbytes if getattr(self,'_logprior',None) is not None else 0)

    def _choose_terms(self):
        if self.mode in ('base','warm_anchor'): ids=()
        elif self.mode=='pair_fitted_h8':ids=tuple(i for i in range(1,len(self.pairs)+1) if not self.anchor_id or i!=1+(self.anchor_id-1)//4)
        elif self.mode in DIAGNOSTICS:ids=(self.physical_terms.index(self._named),)
        else:ids=tuple(range(1+len(self.pairs),len(self.physical_terms)))
        self.physical_ids=ids
        self._terms=np.asarray([self.physical_terms[i] for i in ids],np.intp).reshape(-1,2 if self.mode=='pair_fitted_h8' else 3)
        self._ids_py=old._graph_bytes(ids)

    def _eta(self,q,z):
        a=np.log(q)-np.log1p(-q)
        if self.anchor_id:
            i,j,d=self.entries[self.anchor_id];a+=d*(z[:,i]*z[:,j])
        return a

    def _rows(self,blocks,discount,w):
        masks=[b[3]>=0 for b in blocks]
        if not masks:return np.empty(0),np.empty((0,self.width),np.int8),np.empty(0,np.int8),None
        q,z,y=(np.concatenate([b[k][mask] for b,mask in zip(blocks,masks)]) for k in (1,2,3))
        weight=None
        if discount:weight=np.concatenate([np.full(int(mask.sum()),old.RETAIN**(len(blocks)-1-i)) for i,mask in enumerate(masks)])
        return q,z,y,weight

    def _fit_options(self,q,z,y,wt,w):
        n=len(y);m=len(self._terms);w['fit_calls']+=1;w['fit_valid_rows']+=n;w['fit_physical_tuples']+=m
        beta=np.zeros(m);losses=np.zeros(m)
        if not n:return 0.,beta,losses,0.
        eta=self._eta(q,z);w['fit_anchor_products']+=n*bool(self.anchor_id)
        signs=1.-2.*y;baserows=np.logaddexp(0.,signs*eta);base=float(baserows.sum() if wt is None else wt@baserows);w['fit_base_losses']+=n
        cur=base
        if self.incumbent_id:
            lc=np.logaddexp(0.,signs*_finish_term(eta,z,self.physical_terms[self.incumbent_id],self.incumbent_coef))
            cur=float(lc.sum() if wt is None else wt@lc);w['fit_incumbent_loss_rows']+=n
        if not m:return base,beta,losses,cur
        order=np.argsort(eta,kind='stable'); values=eta[order]; start=np.r_[0,1+np.flatnonzero(values[1:]!=values[:-1])]
        h=values[start]; G=len(h);w['fit_grouped_logits']+=G
        if wt is None:ng=np.diff(np.r_[start,n]).astype(float);weighted_y=y
        else:ng=np.add.reduceat(wt[order],start);weighted_y=wt*y
        # u/v = exp(h); the chosen positive scaling also works for extreme interior input probabilities.
        u=np.exp(np.minimum(h,0.))[:,None];v=np.exp(np.minimum(-h,0.))[:,None];anchor_prob=u/(u+v)
        chunks=max(1,min(m,262144//max(n,G)))
        for j in range(0,m,chunks):
            k=min(m,j+chunks);sub=self._terms[j:k];M=len(sub);phi=_products(z,sub)
            sy=np.einsum('n,nm->m',weighted_y,phi,dtype=np.float64,optimize=False)
            if wt is None:sc=np.add.reduceat(phi[order],start,axis=0,dtype=np.int64)
            else:sc=np.add.reduceat(phi[order]*wt[order,None],start,axis=0)
            pos=.5*(ng[:,None]+sc);neg=.5*(ng[:,None]-sc)
            w['fit_sign_multiplications']+=n*M*(sub.shape[1]-1);w['fit_y_sign_products']+=n*M
            w['fit_weighted_signed_reductions']+=n*M;w['fit_group_tuple_cells']+=G*M;w['fit_column_groups']+=1
            def derivative(b,pp,nn,ys):
                e=np.exp(b);up=u*e;ve=v*e
                return (pp*(up/(up+v))-nn*(u/(u+ve))).sum(axis=0)-ys
            low=derivative(-1.,pos,neg,sy)>=0;high=(~low)&(derivative(1.,pos,neg,sy)<=0);inside=~(low|high)
            out=np.where(low,-1.,1.);num=int(inside.sum());steps=0
            if num:
                pp=pos[:,inside];nn=neg[:,inside];ys=sy[inside];lo=np.full(num,-1.);hi=np.ones(num)
                while 2.**(1-steps)>TOL:
                    mid=.5*(lo+hi);right=derivative(mid,pp,nn,ys)<0
                    lo=np.where(right,mid,lo);hi=np.where(right,hi,mid);steps+=1
                out[inside]=.5*(lo+hi)
            evaluations=2*M+num*steps
            w['fit_lower_terms']+=int(low.sum());w['fit_upper_terms']+=int(high.sum());w['fit_interior_terms']+=num
            w['fit_derivative_evaluations']+=evaluations;w['fit_derivative_group_cells']+=G*evaluations;w['fit_bisect_steps']+=num*steps
            # log(1+exp(h±b))−log(1+exp(h)) = log1p(sigmoid(h)*expm1(±b)).
            inc=(pos*np.log1p(anchor_prob*np.expm1(out))+neg*np.log1p(anchor_prob*np.expm1(-out))).sum(axis=0)-sy*out
            beta[j:k]=out;losses[j:k]=base+inc;w['fit_objective_cells']+=G*M
            workspace=sum(a.nbytes for a in (q,z,y,eta,baserows,order,values,start,h,ng,phi,sy,sc,pos,neg,beta,losses,u,v))
            if wt is not None:workspace+=wt.nbytes
            self._peak_kernel=max(self._peak_kernel,workspace)
        return base,beta,losses,cur

    def _fine(self,q,z,y,w):
        n=len(q);m=len(self._terms);w['fine_grid_valid_entries']+=n*(8*m+1)
        if not n:return np.zeros(8*m+1)
        eta=self._eta(q,z);s=1.-2.*y;baseline=np.logaddexp(0.,s*eta).sum();w['fine_base_losses']+=n;w['fine_anchor_products']+=n*bool(self.anchor_id)
        if not m:return np.array([baseline])
        phi=_products(z,self._terms);shift=np.logaddexp(0.,s[:,None]*(eta[:,None]+FINE))
        plus=shift[:,:4];minus=shift[:,7:3:-1];even=.5*(plus+minus).sum(axis=0);odd=.5*(plus-minus)
        projected=np.einsum('nm,nk->mk',phi,odd,optimize=False);cost=np.empty(1+8*m);cost[0]=baseline
        mat=cost[1:].reshape(-1,8);mat[:,:4]=even+projected;mat[:,7:3:-1]=even-projected
        w['fine_case_products']+=n*m;w['fine_sign_multiplications']+=n*m*(self._terms.shape[1]-1);w['fine_offset_losses']+=8*n;w['fine_projection_terms']+=4*m*n
        self._peak_kernel=max(self._peak_kernel,sum(a.nbytes for a in (q,z,y,eta,s,phi,shift,even,odd,projected,cost)))
        return cost

    def _rank_amplitude(self,t,w,*,discount=False):
        blocks=self._archive if discount else self._window
        q,z,y,weight=self._rows(blocks,discount,w);m=len(self.physical_ids)
        if not discount:
            w['history_searches']+=1;w['history_reread_blocks']+=len(blocks);w['history_reread_rows']+=sum(len(b[1]) for b in blocks)
            w['history_reread_valid_rows']+=len(y);w['history_reread_bytes']+=self._history_bytes
        state=self.incumbent_id,self.incumbent_coef
        grid=old.OFFSETS if self.mode.startswith('coarse') else FINE if self.mode=='fine_h8' else None
        if grid is not None:
            allcost=self._kernel(q,z,y,self._terms,self.anchor_id,'history',w) if self.mode.startswith('coarse') else self._fine(q,z,y,w)
            counts=len(allcost);rnd=np.round(allcost,10);at=0 if not state[0] else 1+self.physical_ids.index(state[0])*len(grid)+int(np.searchsorted(grid,state[1]))
            bi=int(np.argmin(rnd));strict=bool(rnd[bi]<rnd[at]);bi=bi if strict else at
            winner=(self.physical_ids[(bi-1)//len(grid)],float(grid[(bi-1)%len(grid)])) if bi else (0,0.)
            cost=float(allcost[bi]);current=float(allcost[at])
        else:
            base,betas,losses,current=self._fit_options(q,z,y,weight,w)
            allcost=np.r_[base,losses];bi=int(np.argmin(np.round(allcost,10)));cost=float(allcost[bi]);strict=bool(np.round(cost,10)<np.round(current,10))
            winner=(self.physical_ids[bi-1],float(betas[bi-1])) if bi and betas[bi-1]!=0 else (0,0.)
            counts=1+int(np.count_nonzero(betas))
            if state[0] and betas[self.physical_ids.index(state[0])]!=state[1]:counts+=1
            if not strict:winner=state;cost=current
        w['ranked_representations']+=counts;w['ranked_entries']+=counts
        return dict(block_id=t,history_block_ids=tuple(b[0] for b in blocks),history_valid_rows=len(y),incumbent_id=state[0],incumbent_coef=state[1],
            winner_id=winner[0],winner_coef=winner[1],incumbent_loss=float(current),winner_loss=cost,incumbent_rounded_loss=float(np.round(current,10)),
            winner_rounded_loss=float(np.round(cost,10)),neighborhood_size=counts,strict=strict)

    def _bank_add(self,b,w):
        mask=b[3]>=0;loss=self._fine(b[1][mask],b[2][mask],b[3][mask],w)
        if len(self._bank)==4:self._bank_bytes-=self._bank.popleft()[1].nbytes;w['bank_vectors_evicted']+=1
        self._bank.append((b[0],loss));self._bank_bytes+=loss.nbytes;self._peak_bank_bytes=max(self._peak_bank_bytes,self._bank_bytes)
        w['bank_score_blocks']+=1;w['bank_score_valid_rows']+=int(mask.sum());w['bank_vectors_appended']+=1

    def _bank_issue(self,q,z,eta,w):
        logits=self._logprior.copy()
        for _,loss in self._bank:logits-=loss
        weights=np.exp(logits-logits.max());weights/=weights.sum()
        n=len(q);m=len(self._terms);p=weights[0]*(old._sigmoid(eta) if self.anchor_id else q)
        if m:
            phi=_products(z,self._terms);ps=old._sigmoid(eta[:,None]+FINE);ww=weights[1:].reshape(m,8)
            plus=np.einsum('nm,mk->nk',phi>0,ww,optimize=False);minus=np.einsum('nm,mk->nk',phi<0,ww,optimize=False)
            p+=(plus*ps+minus*ps[:,::-1]).sum(axis=1);np.clip(p,0.,1.,out=p)
        w['bank_weight_rebuilds']+=1;w['bank_history_weight_reads']+=len(weights)*len(self._bank);w['bank_weights_normalized']+=len(weights)
        w['bank_expert_case_rows']+=n*len(weights);w['bank_offset_probability_rows']+=8*n*bool(m);w['bank_weight_contractions']+=16*n*m
        w['bank_issue_sign_multiplications']+=n*m*(self._terms.shape[1]-1)
        return p,old._freeze(weights)

    def _commission_amplitude(self,t):
        start=perf_counter_ns();w=self._cut;rounded=np.round(self.original_scores,12)
        self.anchor_id=int(np.argmax(rounded));self.ranked_parent_id=int(np.argmax(rounded[1:]))+1 if len(rounded)>1 else 0
        w['original_ranking_entries']=len(rounded);self._choose_terms();selection=None
        if self.mode=='warm_fitted':
            w['archive_reread_blocks']=len(self._archive);w['archive_reread_rows']=sum(len(b[1]) for b in self._archive)
            w['archive_reread_valid']=sum(int((b[3]>=0).sum()) for b in self._archive);w['archive_reread_bytes']=self._archive_bytes
            selection=self._rank_amplitude(t,w,discount=True);self.incumbent_id=selection['winner_id'];self.incumbent_coef=selection['winner_coef']
            w['archive_released_bytes']=self._archive_bytes;self._peak();self._peak_cut=self._state_bytes();self._archive.clear();self._archive_bytes=0
        elif self.mode=='bank':
            m=len(self._terms);self._logprior=np.array([0.]) if not m else np.log(np.r_[.5,np.full(8*m,.5/(8*m))])
            for b in self._window:self._bank_add(b,w)
            self._peak();self._peak_cut=self._state_bytes();self._window.clear();self._history_bytes=0
        else:self._peak_cut=self._state_bytes()
        self.commission_receipt=dict(anchor_id=self.anchor_id,ranked_parent_id=self.ranked_parent_id,original_scores_at_cut=self.original_scores.tolist(),
            arrived_warm_block_ids=list(self._arrived),pending_warm_block_ids=list(self._pending),arrived_warm_valid_rows=self._warm_valid,
            eligible_physical_ids=list(self.physical_ids),selected_residual_id=self.incumbent_id if selection else None,
            selected_residual_coef=self.incumbent_coef if selection else None,selection=selection)
        self._receipt_py=old._graph_bytes(self.commission_receipt);self.commission_elapsed_ns=perf_counter_ns()-start

    def _serve(self,q,z,eta,state,w,shadow=False):
        idx,coef=state
        if idx:
            term=self.physical_terms[idx];eta=_finish_term(eta,z,term,coef)
            w['forecast_sign_multiplications']+=len(q)*(len(term)-1);w['shadow_residual_products' if shadow else 'served_residual_products']+=len(q)
        return (old._sigmoid(eta) if self.anchor_id or idx else q),eta

    def issue(self,block_id,base,signs):
        if not old._integer(block_id) or block_id!=self._next_issue or self._terminal or self._next_release<=block_id-self.delay:
            raise ValueError('issue must be consecutive and follow the due release')
        q=np.asarray(base,dtype=float);z=np.asarray(signs)
        if q.ndim!=1 or z.shape!=(len(q),self.width) or np.any(~((q>0)&(q<1))) or np.any((z!=1)&(z!=-1)):
            raise ValueError('expected matching interior probabilities and signed rows')
        t=int(block_id);n=len(q);warm=t<self.warm_blocks;q=q.copy();z=z.astype(np.int8,copy=False)
        if t==self.warm_blocks and self.mode!='base':self._commission_amplitude(t)
        w=self._warm if warm else self._scored;data=old.Pending(n)
        if (warm and self.mode!='base') or self.mode in SEARCH or self.mode=='bank':data.q=q;data.z=z.copy()
        rank=edit=nominee=shadow=sp=origin=index=weights=None;state=self.incumbent_id,self.incumbent_coef
        if warm or self.mode=='base':p=q
        else:
            if self.mode in SEARCH and self._review is None:
                rank=self._rank_amplitude(t,w)
                if rank['strict']:
                    new=(rank['winner_id'],rank['winner_coef'])
                    if self.mode=='immediate_fitted':
                        edit=dict(block_id=t,old_id=state[0],old_coef=state[1],new_id=new[0],new_coef=new[1],action=_action(state,new),effective_issue_id=t)
                        state=new;self.incumbent_id,self.incumbent_coef=new;w['immediate_edits']+=1
                    else:
                        nominee=new;self._review=dict(origin=t,current=state,candidate=new,issued=[],steps=0,valid=0,gain=0.);self.pending_review_block=t;w['nominations']+=1
            eta=self._eta(q,z);w['served_anchor_products']+=n*bool(self.anchor_id);w['forecast_sign_multiplications']+=n*bool(self.anchor_id)
            if self.mode=='bank':p,weights=self._bank_issue(q,z,eta,w);state=(None,None)
            else:
                p,e0=self._serve(q,z,eta,state,w)
                if self._review is not None:
                    r=self._review
                    if len(r['issued'])<self.horizon:
                        shadow=r['candidate'];sp,e1=self._serve(q,z,eta,shadow,w,True);old._freeze(sp)
                        r['issued'].append(t);origin=r['origin'];index=len(r['issued']);data.test=(origin,index,state,shadow,e0,e1)
                        w['shadow_panels']+=1;w['shadow_rows']+=n;w['shadow_rows_issued']+=n
                    else:w['shadow_issues_rejected_at_cap']+=1
        w['issue_blocks']+=1;w['issued_rows']+=n;w['base_probability_reads']+=n;w['validated_input_signs']+=n*self.width
        if not warm and self.mode!='bank':w['served_nonempty_term_rows']+=n*(bool(self.anchor_id)+bool(state[0]))
        w['pending_payload_bytes_written']+=data.nbytes;self._pending[t]=data;self._pending_bytes+=data.nbytes;self._peak();self._next_issue+=1
        return Panel(t,old._freeze(p),self.anchor_id,*state,*(nominee if nominee is not None else (None,None)),*(shadow if shadow is not None else (None,None)),
                     sp,origin,index,self.pending_review_block,rank,edit,weights)

    def _evidence(self,t,data,y,valid,terminal,w):
        origin,index,current,candidate,e0,e1=data.test;r=self._review
        common=dict(origin=origin,block_id=t,incumbent_id=current[0],incumbent_coef=current[1],nominee_id=candidate[0],nominee_coef=candidate[1])
        if r is None or r['origin']!=origin:
            w['discarded_shadow_panels']+=1;w['discarded_shadow_rows']+=data.n;w['discarded_shadow_valid_rows']+=valid
            return dict(**common,shadow_index=index,used=False,discarded=True,incumbent_loss=None,challenger_loss=None,gain=None,
                        cumulative_gain=None,cumulative_valid=None,panels_used=None),None
        good=y>=0;sgn=1.-2.*y[good];ls=float(np.logaddexp(0.,sgn*e0[good]).sum());lt=float(np.logaddexp(0.,sgn*e1[good]).sum());gain=ls-lt
        r['gain']+=gain;r['valid']+=valid;r['steps']+=1
        w['used_shadow_panels']+=1;w['used_shadow_rows']+=data.n;w['used_shadow_valid_rows']+=valid;w['review_loss_rows']+=2*valid;w['zero_valid_reviews']+=int(not valid)
        cumulative=dict(cumulative_gain=r['gain'],cumulative_valid=r['valid'],panels_used=r['steps'])
        progress=dict(**common,**cumulative,shadow_index=index,used=True,discarded=False,incumbent_loss=ls,challenger_loss=lt,gain=gain)
        reason=None
        if r['valid'] and r['gain']>=old.THRESHOLD:reason='upper'
        elif r['valid'] and r['gain']<=-old.THRESHOLD:reason='lower'
        elif r['steps']==self.horizon:reason='horizon'
        elif terminal and index==len(r['issued']):reason='terminal_censored'
        if reason is None:return progress,None
        qualified=reason=='upper';installed=qualified and not terminal;action=_action(current,candidate) if installed else None
        if installed:self.incumbent_id,self.incumbent_coef=candidate;w[{'fill':'fills','delete':'deletions','swap':'swaps','refit':'refits'}[action]]+=1
        discarded=list(r['issued'][index:]);review=dict(**common,**cumulative,shadow_issues=len(r['issued']),issued_issue_ids=list(r['issued']),discarded_issue_ids=discarded,
            reason=reason,qualified=qualified,installed=installed,action=action,effective_issue_id=self._next_issue if installed else None,terminal=bool(terminal),threshold=old.THRESHOLD)
        w['reviews']+=1;w['qualified_reviews']+=int(qualified);w['installations']+=int(installed);w['terminal_qualified_uninstalled']+=int(qualified and terminal)
        w[{'upper':'upper_crossings','lower':'lower_crossings','horizon':'horizon_stops','terminal_censored':'terminal_censored'}[reason]]+=1
        self._review=None;self.pending_review_block=None;self.last_review=review.copy()
        if installed:self.last_installation=review.copy()
        return progress,review

    def release(self,block_id,labels,*,terminal=False):
        if (not old._integer(block_id) or not isinstance(terminal,(bool,np.bool_)) or block_id!=self._next_release or block_id not in self._pending
                or (not terminal and (self._terminal or block_id!=self._next_issue-self.delay))):raise ValueError('release must consume earliest due issue')
        t=int(block_id);data=self._pending[t];vals=np.asarray(labels,dtype=float)
        if vals.shape!=(data.n,) or np.any((vals!=0)&(vals!=1)&(vals!=-1)&~np.isnan(vals)):raise ValueError('expected matching binary or missing outcomes')
        mask=(vals==0)|(vals==1);valid=int(mask.sum());y=np.where(mask,vals,-1).astype(np.int8);w=self._warm if t<self.warm_blocks else self._scored
        progress,review=self._evidence(t,data,y,valid,terminal,w) if data.test is not None else (None,None)
        if data.q is not None:
            block=(t,data.q,data.z,y);size=data.q.nbytes+data.z.nbytes+y.nbytes
            if self.anchor_id is None:
                self._arrived.append(t);self._warm_valid+=valid;self._fit(block,False,w)
                if self.mode=='warm_fitted':
                    self._archive.append(block);self._archive_bytes+=size;w['warm_archive_blocks']+=1;w['warm_archive_rows']+=data.n;w['warm_archive_bytes']+=size
            if self.mode=='bank' and self.anchor_id is not None:self._bank_add(block,w)
            elif self.mode in SEARCH or self.mode=='bank':
                if len(self._window)==4:
                    _,q,z,yy=self._window.popleft();drop=q.nbytes+z.nbytes+yy.nbytes;self._history_bytes-=drop;w['window_evicted_blocks']+=1;w['window_evicted_bytes']+=drop
                self._window.append(block);self._history_bytes+=size;w['window_appended_blocks']+=1;w['window_appended_rows']+=data.n;w['window_appended_bytes']+=size
        self._pending_bytes-=data.nbytes;del self._pending[t];self._next_release+=1;self._terminal=bool(terminal);self._peak()
        w['release_blocks']+=1;w['released_rows']+=data.n;w['valid_rows']+=valid;w['missing_rows']+=data.n-valid;w['terminal_releases']+=int(terminal)
        return dict(block_id=t,row_count=data.n,valid_count=valid,terminal=bool(terminal),progress=progress,review=review)

    def accounting(self):
        a=super().accounting();a.pop('eligible_ids');a.pop('residual_signed_count');a.pop('generator_pair')
        a.update(eligible_physical_ids=list(self.physical_ids),incumbent_coef=self.incumbent_coef,horizon=self.horizon,
                 bank_entries=0 if self._logprior is None else len(self._logprior),bank_vector_bytes=self._bank_bytes,peak_bank_vector_bytes=self._peak_bank_bytes,
                 bank_history_ids=tuple(b[0] for b in self._bank),static_array_bytes=self._static()+(self._logprior.nbytes if self._logprior is not None else 0))
        return a
