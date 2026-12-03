"""Causal, fixed-cadence residuals on an externally issued binary bank probability."""
from collections import Counter, deque
from dataclasses import dataclass
from itertools import combinations
import hashlib
import math
import sys

import numpy as np

MODES=('bank','global','staged','direct','immediate_stump','immediate_pair')
GATED=('global','staged','direct')
OFFSETS=(-1.5,-1.,-.5,-.25,-.125,0.,.125,.25,.5,1.,1.5)
GRID=np.asarray(OFFSETS);PENALTY=GRID**2/2
PREFERRED=tuple(sorted(range(len(GRID)),key=lambda k:(abs(OFFSETS[k]),OFFSETS[k])))
ZERO=((),(5,));WHOLE=math.log(20.);INCREMENT=math.log(10.);SUPPORT=8
KEYS=('issue_blocks issued_rows release_blocks released_rows terminal_releases known_a_rows a_zero_rows a_one_rows complete_rows '
      'bank_probability_rows_read reference_joint_values_read validated_features openings history_blocks_added history_blocks_evicted '
      'history_bytes_written history_blocks_read history_rows_read history_bytes_read history_known_a_rows historical_grid_rows '
      'historical_grid_values structural_candidates eligible_candidates ineligible_candidates candidate_cells support_rows '
      'global_fits stump_fits pair_fits scored_leaf_offset_options grouped_loss_row_offsets exact_leaf_score_rows '
      'candidate_objective_rows penalty_terms reused_fits rankings served_nonzero_offset_rows '
      'review_blocks_opened review_stage_issues review_stage_rows pending_wait_issues '
      'unique_role_states_issued distinct_a_forecast_rows routed_feature_tests nonzero_tilt_rows '
      'joint_lift_rows joint_changed_rows role_reference_rows shadow_role_rows unique_a_arrays_emitted a_array_bytes_emitted unique_joint_arrays_emitted joint_array_bytes_emitted assessor_only_joint_bytes_emitted '
      'served_a_score_rows served_complete_a_score_rows served_joint_score_rows distinct_shadow_score_rows '
      'review_loss_slots used_review_blocks completed_reviews terminal_censored terminal_qualified_uninstalled '
      'structural_installs refit_installs retained_decisions immediate_selections immediate_global_fallbacks '
      'ti_vetoes tr_vetoes ts0_vetoes ts1_vetoes pending_payload_bytes_written').split()


def _integer(x):
    return isinstance(x,(int,np.integer)) and not isinstance(x,(bool,np.bool_))


def _ro(x):
    x.setflags(write=False);return x


def _tilt(b,index):
    b,k=np.broadcast_arrays(b,index)
    out=np.array(b,dtype=float,copy=True)
    nz=k!=5
    if nz.any():
        num=b[nz]*np.exp(GRID[k[nz]])
        out[nz]=np.clip(num/((1.-b[nz])+num),np.nextafter(0.,1.),np.nextafter(1.,0.))
    return out


def _cells(features,x):
    if not features:return np.zeros(len(x),np.intp)
    if len(features)==1:return x[:,features[0]].astype(np.intp)
    return x[:,features[0]].astype(np.intp)*2+x[:,features[1]]


def predict_a(state,b,features):
    b=np.asarray(b,float);x=np.asarray(features)
    return _ro(_tilt(b,np.asarray(state[1])[_cells(state[0],x)]))


def lift_joint(joint,a):
    q=np.asarray(joint,float);a=np.asarray(a,float);out=q.copy()
    change=q[:,1]+q[:,3]!=a
    if change.any():
        x=q[change];v=a[change];g0=x[:,0]+x[:,2];g1=x[:,1]+x[:,3]
        out[change,0]=(1-v)*(x[:,0]/g0);out[change,2]=(1-v)*(x[:,2]/g0)
        out[change,1]=v*(x[:,1]/g1);out[change,3]=v*(x[:,3]/g1)
        np.maximum(out,np.nextafter(0.,1.),out=out)
    return _ro(out)


def disposition(gains):
    vetoes=tuple(k for k in ('ti','tr','ts0','ts1') if gains.get(k) is not None and
                 gains[k]<(WHOLE if k=='ti' else INCREMENT))
    if gains.get('ti') is not None and not vetoes:return 'T',vetoes
    return ('R' if gains['ri']>=WHOLE else 'I'),vetoes


def _gains(losses):
    pairs=dict(ti=('I','T'),tr=('R','T'),ts0=('S0','T'),ts1=('S1','T'),ri=('I','R'))
    return {n:losses[a]-losses[b] if a in losses and b in losses else None for n,(a,b) in pairs.items()}


def _binloss(p,y):
    return float(-np.log1p(-p[y==0]).sum()),float(-np.log(p[y==1]).sum())


def _nbytes(arrays):
    return sum(a.nbytes for a in {id(v):v for v in arrays if v is not None}.values())


def _metadata_bytes(obj):
    seen=set()
    def size(v):
        if id(v) in seen:return 0
        seen.add(id(v));n=sys.getsizeof(v)
        if isinstance(v,dict):return n+sum(size(k)+size(val) for k,val in v.items())
        if isinstance(v,(list,tuple)):return n+sum(size(x) for x in v)
        return n
    return size(obj)


@dataclass(frozen=True,slots=True)
class Panel:
    block_id:int
    state:tuple
    a_probabilities:np.ndarray
    probabilities:np.ndarray|None
    role_states:dict
    role_a_probabilities:dict
    role_probabilities:dict
    ranking:dict|None
    review_origin:int|None
    shadow_index:int|None
    pending_review_block:int|None


class _Fit:
    def __init__(self,history,width,w):
        self.w=w;self.cache={}
        ids=[r[0] for r in history];n=sum(len(r[1]) for r in history)
        if history:
            mask=[r[3]>=0 for r in history]
            x=np.concatenate([r[2][a] for r,a in zip(history,mask)])
            b=np.concatenate([r[1][a] for r,a in zip(history,mask)])
            y=np.concatenate([r[3][a] for r,a in zip(history,mask)])
        else:x=np.empty((0,width),bool);b=np.empty(0);y=np.empty(0,np.int8)
        p=_tilt(b[:,None],np.arange(len(GRID))[None,:])
        self.x=x;self.loss=np.where(y[:,None]==1,-np.log(p),-np.log1p(-p))
        self.rows=np.arange(len(y));self.max_temp=x.nbytes+b.nbytes+y.nbytes+4*p.nbytes+self.rows.nbytes
        self.info=dict(history_block_ids=ids,history_rows=n,known_a_count=len(y),a_zero_count=int((y==0).sum()),a_one_count=int((y==1).sum()))
        w['history_blocks_read']+=len(history);w['history_rows_read']+=n
        w['history_bytes_read']+=sum(sum(a.nbytes for a in r[1:]) for r in history)
        w['history_known_a_rows']+=len(y);w['historical_grid_rows']+=len(y);w['historical_grid_values']+=p.size

    def fit(self,features,*,require_support):
        if features in self.cache:
            self.w['reused_fits']+=1;return self.cache[features]
        cells=_cells(features,self.x);nc=2**len(features);counts=np.bincount(cells,minlength=nc)
        supported=bool(np.all(counts>=SUPPORT))
        record=dict(features=features,cell_counts=tuple(map(int,counts)),eligible=supported if require_support else True,
                    state=None,data_loss=None,penalty=None,objective=None)
        self.w['support_rows']+=len(cells)*len(features)
        if require_support:
            self.w['structural_candidates']+=1;self.w['candidate_cells']+=nc
            self.w['eligible_candidates' if supported else 'ineligible_candidates']+=1
            if not supported:
                self.cache[features]=record;return record
        tab=self.loss;rough=np.stack([np.bincount(cells,weights=tab[:,k],minlength=nc) for k in range(len(GRID))],axis=1)+PENALTY
        self.w[('global_fits','stump_fits','pair_fits')[len(features)]]+=1
        self.w['grouped_loss_row_offsets']+=tab.size;self.w['scored_leaf_offset_options']+=nc*len(GRID)
        chosen=[]
        for cell,cnt in enumerate(counts):
            if not cnt:chosen.append(5);continue
            # Bounds for accumulation of nonnegative finite binary64 losses retain
            # every offset that could beat the preliminary sum. Reprice them using
            # order-independent accurate summation, including exact ties.
            row=rough[cell];margin=(8.*float(cnt)+16.)*np.finfo(float).eps*max(1.,float(row.max()))
            shortlist=[k for k in PREFERRED if row[k]<=row.min()+margin]
            members=cells==cell
            k=min(shortlist,key=lambda z:math.fsum(tab[members,z])+float(PENALTY[z]))
            self.w['exact_leaf_score_rows']+=int(cnt)*len(shortlist);chosen.append(k)
        which=np.asarray(chosen)[cells]
        value=math.fsum(tab[self.rows,which]);pen=math.fsum(float(PENALTY[k]) for k in chosen)
        record.update(state=(features,tuple(chosen)),data_loss=value,penalty=pen,objective=value+pen)
        self.w['candidate_objective_rows']+=len(cells);self.w['penalty_terms']+=nc
        self.max_temp=max(self.max_temp,self.x.nbytes+tab.nbytes+self.rows.nbytes+cells.nbytes+counts.nbytes+
                          rough.nbytes*2+which.nbytes+len(cells)*17)
        self.cache[features]=record;return record


class ResidualHead:
    def __init__(self,width,mode,delay,warm_blocks,*,allowed_predicates=None):
        if not _integer(width) or width<0 or mode not in MODES or not _integer(delay) or delay not in (1,2) or not _integer(warm_blocks) or warm_blocks<0:
            raise ValueError('invalid width, mode, delay or warm cut')
        js=tuple(range(width)) if allowed_predicates is None else tuple(allowed_predicates)
        if any(not _integer(j) or not 0<=j<width for j in js) or len(set(js))!=len(js):raise ValueError('invalid predicate dictionary')
        self.width=int(width);self.mode=mode;self.delay=int(delay);self.warm_blocks=int(warm_blocks);self.predicates=tuple(sorted(map(int,js)))
        self.state=ZERO;self._next=self._due=0;self._terminal=False;self._pending={};self._history=deque();self._review=None
        self._warm=Counter(dict.fromkeys(KEYS,0));self._scored=self._warm.copy()
        self._pending_bytes=self._history_bytes=self._peak_pending=self._peak_history=self._peak_state=self._peak_rows=0
        self._scratch=self._ranking_metadata=self._peak_returned_forecast=0

    def _peaks(self):
        self._peak_pending=max(self._peak_pending,self._pending_bytes);self._peak_history=max(self._peak_history,self._history_bytes)
        self._peak_state=max(self._peak_state,self._history_bytes+self._pending_bytes)
        self._peak_rows=max(self._peak_rows,sum(b['rows'] for b in self._pending.values()))

    def _families(self):
        fs=self.state[0];js=self.predicates;m=self.mode
        if m=='immediate_stump':return [(j,) for j in js]
        if m=='immediate_pair':return list(combinations(js,2))
        if m=='global' or len(fs)==2:return []
        if fs:return [p for p in combinations(js,2) if fs[0] in p]
        return [(j,) for j in js]+(list(combinations(js,2)) if m=='direct' else [])

    def _open(self,t,w):
        fit=_Fit(self._history,self.width,w);prior=self.state;gated=self.mode in GATED
        refit=fit.fit(prior[0],require_support=False) if gated else None
        candidates=[fit.fit(fs,require_support=True) for fs in self._families()]
        eleg=[r for r in candidates if r['eligible']]
        best=min(eleg,key=lambda v:(v['objective'],len(v['features']),v['features'])) if eleg else None
        nested={}
        if gated:
            roles={'I':prior,'R':refit['state']}
            if best is not None:
                roles['T']=best['state']
                if not prior[0] and len(best['features'])==2:
                    for i,j in enumerate(best['features']):
                        name='S'+str(i);r=fit.fit((j,),require_support=False);nested[name]=r;roles[name]=r['state']
            self._review=dict(origin=t,role_states=roles,issued=[],panels_used=0,cumulative_known_a=0,cumulative_a_zero=0,
                              cumulative_a_one=0,role_losses=dict.fromkeys(roles,0.))
            w['review_blocks_opened']+=1
        else:
            if best is None:refit=fit.fit((),require_support=False);w['immediate_global_fallbacks']+=1
            self.state=(best or refit)['state'];roles={'I':self.state};w['immediate_selections']+=1
        r=dict(block_id=t,**fit.info,incumbent_state=prior,refit_state=refit['state'] if refit else None,
               challenger_state=best['state'] if best else None,selected_state=self.state,role_states=dict(roles),
               refit=refit,candidates=candidates,nested=nested,attempted_candidates=len(candidates),
               eligible_candidates=len(eleg),ineligible_candidates=len(candidates)-len(eleg))
        w['openings']+=1;w['rankings']+=1;self._scratch=max(self._scratch,fit.max_temp)
        self._ranking_metadata=max(self._ranking_metadata,_metadata_bytes(r))
        return r

    def issue(self,block_id,b,features,*,joint=None):
        if not _integer(block_id) or block_id!=self._next or self._terminal or self._due<=block_id-self.delay:
            raise ValueError('issue consecutively after the original due release')
        raw=np.asarray(b,float);x=np.asarray(features)
        if raw.ndim!=1 or not np.all((raw>0)&(raw<1)) or x.shape!=(len(raw),self.width) or not np.all((x==0)|(x==1)):
            raise ValueError('expected matching interior bank probabilities and binary feature rows')
        q=None if joint is None else np.asarray(joint,float)
        if q is not None and (q.shape!=(len(raw),4) or not np.all((q>0)&(q<1)) or np.any(abs(q.sum(axis=1)-1)>1e-12)):
            raise ValueError('expected original positive normalized joint rows in order 00,10,01,11')
        t=int(block_id);n=len(raw);warm=t<self.warm_blocks;w=self._warm if warm else self._scored
        b=_ro(raw.copy());x=x.astype(bool,copy=True) if self.mode!='bank' else x
        rank=None
        if not warm and self.mode!='bank' and (t-self.warm_blocks)%(3+self.delay)==0:
            if self._review is not None:raise RuntimeError('previous review was not settled by its opening')
            rank=self._open(t,w)
        r=self._review;origin=idx=None;roles={'I':self.state}
        if r is not None:
            if len(r['issued'])<4:
                r['issued'].append(t);origin=r['origin'];idx=len(r['issued']);roles=r['role_states']
                w['review_stage_issues']+=1;w['review_stage_rows']+=n
            else:w['pending_wait_issues']+=1
        scalars={};joints={};outputs={}
        for role,st in roles.items():
            if st not in outputs:
                if st[0]:
                    cell=_cells(st[0],x);offset=np.asarray(st[1])[cell]
                    w['routed_feature_tests']+=len(st[0])*n
                else:offset=np.full(n,st[1][0],np.int8)
                nz=int(np.count_nonzero(offset!=5))
                a=_ro(_tilt(b,offset)) if nz else b
                p=lift_joint(q,a) if q is not None else None
                if role=='I':w['served_nonzero_offset_rows']+=nz
                if q is not None:
                    w['joint_lift_rows']+=n;w['joint_changed_rows']+=int(np.count_nonzero(q[:,1]+q[:,3]!=a))
                w['distinct_a_forecast_rows']+=n;w['nonzero_tilt_rows']+=nz;w['unique_role_states_issued']+=1
                outputs[st]=a,p
            scalars[role],joints[role]=outputs[st]
        a_bytes=_nbytes(scalars.values());joint_bytes=_nbytes(joints.values())
        w['unique_a_arrays_emitted']+=len({id(v) for v in scalars.values()})
        w['unique_joint_arrays_emitted']+=len({id(v) for v in joints.values() if v is not None})
        w['a_array_bytes_emitted']+=a_bytes;w['joint_array_bytes_emitted']+=joint_bytes
        w['assessor_only_joint_bytes_emitted']+=joint_bytes-(joints['I'].nbytes if joints['I'] is not None else 0)
        self._peak_returned_forecast=max(self._peak_returned_forecast,a_bytes+joint_bytes)
        hist_b=b if self.mode!='bank' else None;hist_x=x if self.mode!='bank' else None
        # Only I joint is needed at future release. The other joints are original
        # assessor outputs; prospective evidence exclusively prices retained direct A.
        item=dict(rows=n,b=hist_b,x=hist_x,a=dict(scalars),joint=joints['I'],origin=origin,index=idx)
        item['bytes']=_nbytes([hist_b,hist_x,joints['I'],*scalars.values()])
        w['issue_blocks']+=1;w['issued_rows']+=n;w['validated_features']+=x.size;w['bank_probability_rows_read']+=n
        w['reference_joint_values_read']+=q.size if q is not None else 0
        w['role_reference_rows']+=n*len(roles);w['shadow_role_rows']+=n*(len(roles)-1)
        self._pending[t]=item;self._pending_bytes+=item['bytes'];w['pending_payload_bytes_written']+=item['bytes']
        self._next+=1;self._peaks()
        return Panel(t,self.state,scalars['I'],joints['I'],dict(roles),scalars,joints,rank,origin,idx,r['origin'] if r else None)

    def release(self,block_id,labels,*,terminal=False):
        if not _integer(block_id) or not isinstance(terminal,(bool,np.bool_)) or block_id!=self._due or block_id not in self._pending or (not terminal and (self._terminal or block_id!=self._next-self.delay)):
            raise ValueError('release must use the earliest original due issue')
        t=int(block_id);e=self._pending[t];v=np.asarray(labels,float);n=e['rows']
        if v.shape not in ((n,),(n,2)) or not np.all((v==0)|(v==1)|(v==-1)|np.isnan(v)):
            raise ValueError('expected A vector or A/B columns with binary or missing readings')
        y=np.asarray(np.where(np.isnan(v),-1,v),np.int8);a=np.ascontiguousarray(y if y.ndim==1 else y[:,0])
        terminal=bool(terminal);w=self._warm if t<self.warm_blocks else self._scored
        known=a>=0;kn=int(known.sum());ones=int((a==1).sum());zeros=kn-ones
        both=np.zeros(n,bool) if y.ndim==1 else known&(y[:,1]>=0);complete=int(both.sum())
        q=e['joint'];p=e['a']['I'];z,o=_binloss(p,a);score=z+o
        ca=sum(_binloss(p[both],a[both])) if complete else 0.
        cj=(-float(np.log(q[both,a[both]+2*y[both,1]]).sum()) if complete else 0.) if q is not None else None
        w['release_blocks']+=1;w['released_rows']+=n;w['known_a_rows']+=kn;w['a_zero_rows']+=zeros;w['a_one_rows']+=ones
        w['complete_rows']+=complete;w['terminal_releases']+=int(terminal);w['served_a_score_rows']+=kn
        w['served_complete_a_score_rows']+=complete;w['served_joint_score_rows']+=complete if q is not None else 0
        stage=review=None
        if e['origin'] is not None:
            r=self._review
            if r is None or r['origin']!=e['origin'] or e['index']!=r['panels_used']+1:raise RuntimeError('mismatched original stage')
            costs={id(p):score};losses={}
            for role,vec in e['a'].items():
                if id(vec) not in costs:costs[id(vec)]=sum(_binloss(vec,a));w['distinct_shadow_score_rows']+=kn
                losses[role]=costs[id(vec)];r['role_losses'][role]+=losses[role]
            r['panels_used']+=1;r['cumulative_known_a']+=kn;r['cumulative_a_zero']+=zeros;r['cumulative_a_one']+=ones
            cumulative={k:r[k] for k in ('panels_used','cumulative_known_a','cumulative_a_zero','cumulative_a_one')}
            gains=_gains(r['role_losses'])
            stage=dict(origin=r['origin'],block_id=t,shadow_index=e['index'],role_states=dict(r['role_states']),role_losses=losses,gains=_gains(losses),
                       cumulative_role_losses=dict(r['role_losses']),cumulative_gains=gains,known_a_count=kn,terminal=terminal,**cumulative)
            w['used_review_blocks']+=1;w['review_loss_slots']+=kn*len(losses)
            full=r['panels_used']==4
            if full or (terminal and r['panels_used']==len(r['issued'])):
                choice,veto=disposition(gains) if full else ('censored',())
                qualified=choice in ('T','R');install=qualified and not terminal
                if install:
                    self.state=r['role_states'][choice];w['structural_installs' if choice=='T' else 'refit_installs']+=1
                for name in veto:w[name+'_vetoes']+=1
                w['retained_decisions']+=int(full and not terminal and choice=='I')
                w['completed_reviews' if full else 'terminal_censored']+=1
                w['terminal_qualified_uninstalled']+=int(terminal and qualified)
                review=dict(origin=r['origin'],block_id=t,issued_issue_ids=list(r['issued']),role_states=dict(r['role_states']),
                            role_losses=dict(r['role_losses']),gains=gains,reason='four_releases' if full else 'terminal_censored',
                            decision_role=choice,installed_role=choice if install else None,qualified=qualified,installed=install,post_state=self.state,
                            effective_issue_id=self._next if install else None,vetoes=veto,terminal=terminal,**cumulative)
                self._review=None
        self._pending_bytes-=e['bytes'];del self._pending[t]
        if self.mode!='bank':
            if len(self._history)==4:
                ev=self._history.popleft();self._history_bytes-=sum(s.nbytes for s in ev[1:]);w['history_blocks_evicted']+=1
            row=(t,e['b'],e['x'],a.copy());size=sum(s.nbytes for s in row[1:]);self._history.append(row)
            self._history_bytes+=size;w['history_bytes_written']+=size;w['history_blocks_added']+=1
        self._due+=1;self._terminal=terminal;self._peaks()
        return dict(block_id=t,row_count=n,known_a_count=kn,a_zero_count=zeros,a_one_count=ones,complete_count=complete,terminal=terminal,
                    feedback_sha256=hashlib.sha256(a.tobytes()).hexdigest(),served_scores=dict(a_loss=score,a_zero_loss=z,a_one_loss=o,
                    complete_a_loss=ca,complete_joint_loss=cj),progress=stage,review=review)

    def accounting(self):
        return dict(mode=self.mode,width=self.width,delay=self.delay,warm_blocks=self.warm_blocks,allowed_predicates=self.predicates,state=self.state,
                    pending_blocks=list(self._pending),history_block_ids=[r[0] for r in self._history],pending_review_block=self._review['origin'] if self._review else None,
                    terminal=self._terminal,pending_payload_bytes=self._pending_bytes,history_bytes=self._history_bytes,peak_pending_rows=self._peak_rows,
                    peak_pending_payload_bytes=self._peak_pending,peak_history_bytes=self._peak_history,state_array_bytes=self._pending_bytes+self._history_bytes,
                    peak_state_array_bytes=self._peak_state,peak_group_workspace_bytes=self._scratch,peak_returned_ranking_metadata_bytes=self._ranking_metadata,
                    peak_returned_forecast_array_bytes=self._peak_returned_forecast,
                    warm=dict(self._warm),scored=dict(self._scored))
