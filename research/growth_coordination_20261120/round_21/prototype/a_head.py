"""Trees for the directly reported A outcome with an auxiliary four-state lift."""
from dataclasses import dataclass
import hashlib
from pathlib import Path
import sys
from time import perf_counter_ns

import numpy as np

if not (Path(__file__).resolve().parent/'tree_head.py').is_file():
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'round_19/prototype'))
import tree_head as old

OFFSETS=old.OFFSETS;ZERO=old.ZERO
MODES=('base','warm_root','warm_tree','topology','immediate','a_support','legacy','root','bank')
PRIOR=dict(base='base',warm_root='warm_root',warm_tree='warm_tree',topology='topology',immediate='immediate',
           a_support='conditional',legacy='conditional',root='root',bank='bank')
EXTRA=('known_a_rows a_only_rows b_only_rows neither_rows a_zero_rows a_one_rows feedback_digest_bytes direct_input_rows '
       'direct_probability_construction_rows joint_lift_rows joint_conditional_ratios joint_identity_rows '
       'original_a_score_rows original_joint_score_rows diagnostic_support_predicate_rows eligible_a_splits eligible_legacy_splits '
       'legal_split_locations blocked_by_legacy_locations ineligible_split_candidates fit_a_rows bank_a_score_rows '
       'bank_a_offset_probability_rows service_known_a_comparison_rows').split()


def _tilt(m,k):
    m,k=np.broadcast_arrays(m,k)
    b=old.GRID[k]
    out=np.empty_like(m,dtype=float);zero=k==5;out[zero]=m[zero]
    nz=~zero
    if np.any(nz):
        v=m[nz];scale=np.exp(b[nz]);num=v*scale
        out[nz]=num/((1.-v)+num)
        np.clip(out,np.nextafter(0.,1.),np.nextafter(1.,0.),out=out)
    return out


def _input_m(q,m):
    if m is None:return np.clip(q[:,1]+q[:,3],np.nextafter(0.,1.),np.nextafter(1.,0.))
    a=np.asarray(m,float)
    if a.shape!=(len(q),) or not np.all((a>0)&(a<1)):raise ValueError('expected one interior direct A probability per original row')
    return a


def lift_joint(q,m):
    """Preserve B conditionals within each possible A value."""
    q=np.asarray(q,float);v=np.asarray(m,float)
    out=q.copy();different=(q[:,1]+q[:,3])!=v
    if np.any(different):
        x=q[different];a=v[different];g0=x[:,0]+x[:,2];g1=x[:,1]+x[:,3]
        out[different,0]=(1.-a)*(x[:,0]/g0);out[different,2]=(1.-a)*(x[:,2]/g0)
        out[different,1]=a*(x[:,1]/g1);out[different,3]=a*(x[:,3]/g1)
        np.maximum(out,np.nextafter(0.,1.),out=out)
    return old._ro(out)


def predict_a(tree,m,features):
    k,_=old._route(tree,np.asarray(features));return old._ro(_tilt(np.asarray(m,float),k))


def predict(tree,q,features,*,m=None):
    q=np.asarray(q,float)
    return lift_joint(q,predict_a(tree,_input_m(q,m),features))


def _loss_grid(m,y):
    p=_tilt(m[:,None],np.arange(old.K)[None,:])
    return np.where(y[:,None]==1,-np.log(p),-np.log1p(-p))


def _mask(y):
    a=y[:,0]>=0;b=y[:,1]>=0;complete=a&b;dis=complete&(y[:,0]!=y[:,1])
    return a,complete,dis,dict(complete_count=int(complete.sum()),discordant_count=int(dis.sum()),known_a_count=int(a.sum()),
        a_only_count=int((a&~b).sum()),b_only_count=int((b&~a).sum()),neither_count=int((~(a|b)).sum()),
        a_zero_count=int((y[:,0]==0).sum()),a_one_count=int((y[:,0]==1).sum()))


def _binary_cost(p,y):
    return float(-np.log1p(-p[y==0]).sum()),float(-np.log(p[y==1]).sum())


@dataclass(frozen=True,slots=True)
class Panel:
    block_id:int
    probabilities:np.ndarray
    tree:tuple|None
    a_probabilities:np.ndarray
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
    shadow_a_probabilities:np.ndarray|None=None
    parent_a_probabilities:np.ndarray|None=None


class _Engine(old.JointTreeHead):
    def __init__(self,width,mode,delay,warm_blocks,allowed_predicates):
        self.policy=mode;self.support_rule='complete_discordant' if mode=='legacy' else 'known_a'
        super().__init__(width,PRIOR[mode],delay,warm_blocks,allowed_predicates=allowed_predicates)
        for w in (self._warm,self._cut,self._scored):w.update(dict.fromkeys(EXTRA,0))

    def _training(self,rows,kind,discount,w):
        xs=[];ms=[];ys=[];ww=[];ds=[];counts=dict(complete_count=0,discordant_count=0,known_a_count=0,a_only_count=0,b_only_count=0,neither_count=0,a_zero_count=0,a_one_count=0)
        for i,(_,input5,x,y) in enumerate(rows):
            known,_,dis,one=_mask(y)
            for k,v in one.items():counts[k]+=v
            xs.append(x[known]);ms.append(input5[known,4]);ys.append(y[known,0]);ds.append(dis[known])
            if discount:ww.append(np.full(one['known_a_count'],2**(-(len(rows)-1-i)/4)))
        cat=lambda z,shape,dtype:np.concatenate(z) if z else np.empty(shape,dtype=dtype)
        x=cat(xs,(0,self.width),bool);m=cat(ms,(0,),float);y=cat(ys,(0,),np.int8);dis=cat(ds,(0,),bool)
        tab=_loss_grid(m,y)
        if discount:tab*=cat(ww,(0,),float)[:,None]
        ones=np.ones(len(m),bool);active,alt=(dis,ones) if self.policy=='legacy' else (ones,dis)
        w['fit_a_rows']+=len(m);w['score_offset_rows']+=tab.size
        self._scratch=max(self._scratch,x.nbytes+m.nbytes+y.nbytes+ones.nbytes+dis.nbytes+tab.nbytes*2+len(y)*8*int(discount))
        return x,tab,active,counts['complete_count'],counts['discordant_count'],alt,counts

    def _rank(self,t,tree,rows,data,edits,w):
        r=super()._rank(t,tree,rows,data[:5],edits,w);x,alt,counts=data[0],data[5],data[6]
        def locations(node,ids,used):
            if len(used)>=2:return 0,0
            if node[0]==0:
                js=[j for j in self.predicates if j not in used]
                if not js:return 0,0
                values=x[ids][:,js].sum(axis=0);w['diagnostic_support_predicate_rows']+=len(js)*len(ids)
                return len(js),int(((values>0)&(values<len(ids))).sum())
            high=x[ids,node[1]];used=used+(node[1],);a,b=locations(node[2],ids[~high],used);c,d=locations(node[3],ids[high],used)
            return a+c,b+d
        legal,alternative=locations(tree,np.flatnonzero(alt),()) if 'split' in edits else (0,0)
        assert legal==r['eligible_splits']+r['ineligible_splits']
        a,legacy=(alternative,r['eligible_splits']) if self.policy=='legacy' else (r['eligible_splits'],alternative)
        fields=dict(legal_split_locations=legal,eligible_a_splits=a,eligible_legacy_splits=legacy,blocked_by_legacy_locations=a-legacy,
                    ineligible_split_candidates=r['ineligible_splits']*old.K**2)
        r.update(fields);w.update(fields);r.update(support_rule=self.support_rule,
            **{k.removesuffix('_count')+'_rows':v for k,v in counts.items()})
        return r

    def _lift(self,q,a,w):
        n=len(q);change=int(np.count_nonzero((q[:,1]+q[:,3])!=a))
        w['joint_lift_rows']+=n;w['joint_identity_rows']+=n-change;w['joint_conditional_ratios']+=4*change
        return lift_joint(q,a)

    def _tree_out(self,tree,q,m,x,w,actual=False):
        idx,visits=old._route(tree,x);a=old._ro(_tilt(m,idx))
        w['routed_forecast_rows']+=len(q);w['routed_predicate_tests']+=visits;w['direct_probability_construction_rows']+=len(q)
        if actual:
            w['served_nonbase_leaf_rows']+=len(q)*int(tree!=ZERO);w['served_nonzero_offset_rows']+=int((idx!=5).sum())
        return self._lift(q,a,w),a

    def _bank_add_a(self,m,x,y,w):
        known=y[:,0]>=0;tab=_loss_grid(m[known],y[known,0]);v=tab.sum(axis=0)
        chunks=[v[[5,*[i for i in range(old.K) if i!=5]]]]
        if self.predicates:
            xx=x[known][:,self.predicates].T.astype(float);right=xx@tab;left=v-right;l,h=self._ab
            chunks.append((left[:,l]+right[:,h]).ravel());w['split_score_projection_cells']+=xx.size*old.K
            self._scratch=max(self._scratch,tab.nbytes+xx.nbytes+left.nbytes+right.nbytes+chunks[-1].nbytes)
        costs=np.concatenate(chunks);self._bank.append(costs);self._ba+=costs.nbytes
        w['bank_score_offset_rows']+=tab.size;w['bank_a_score_rows']+=len(tab);w['bank_scores_appended']+=1;w['bank_expert_rows_scored']+=len(tab)*len(costs)
        if len(self._bank)>4:self._ba-=self._bank.popleft().nbytes;w['bank_scores_evicted']+=1

    def _bank_out(self,q,m,x,w):
        lg=self._prior.copy()
        for scores in self._bank:lg-=scores
        weights=np.exp(lg-lg.max());weights/=weights.sum();coeff=np.zeros((len(q),old.K));perm=[5,*[j for j in range(old.K) if j!=5]]
        coeff[:,perm]=weights[:old.K]
        if self.predicates:
            l,h=self._ab;mat=np.zeros((len(self.predicates),old.K,old.K));mat[:,l,h]=weights[old.K:].reshape(len(self.predicates),-1)
            low=mat.sum(axis=2);high=mat.sum(axis=1);xx=x[:,self.predicates].astype(float)
            coeff+=low.sum(axis=0)+xx@(high-low);w['bank_probability_contraction_cells']+=xx.size*old.K
            self._scratch=max(self._scratch,coeff.nbytes*2+xx.nbytes+mat.nbytes+low.nbytes+high.nbytes)
        probs=_tilt(m[:,None],np.arange(old.K)[None,:]);a=old._ro(np.clip((coeff*probs).sum(axis=1),probs.min(axis=1),probs.max(axis=1)))
        w['bank_weight_reads']+=len(weights)*len(self._bank);w['bank_weights_normalized']+=len(weights)
        w['bank_expert_rows_issued']+=len(q)*len(weights);w['bank_row_offset_probabilities']+=probs.size;w['bank_a_offset_probability_rows']+=probs.size
        return self._lift(q,a,w),a,old._ro(weights)

    def issue(self,block_id,q,features,*,m=None):
        if not old._int(block_id) or block_id!=self._next or self._terminal or self._next_release<=block_id-self.delay:raise ValueError('issue must be consecutive and follow its due release')
        q=np.asarray(q,float);x=np.asarray(features)
        if q.ndim!=2 or q.shape[1]!=4 or x.shape!=(len(q),self.width) or not np.all((q>0)&(q<1)) or np.any(abs(q.sum(axis=1)-1)>1e-12) or not np.all((x==0)|(x==1)):
            raise ValueError('expected matching interior joint probability rows and binary predictors')
        m=_input_m(q,m);x=x.astype(bool,copy=False);t=int(block_id);n=len(q);warm=t<self.warm_blocks;w=self._warm if warm else self._scored
        if t==self.warm_blocks:
            start=perf_counter_ns();self._commission(t);self.commission_elapsed_ns=perf_counter_ns()-start
        w['issue_blocks']+=1;w['issued_rows']+=n;w['validated_features']+=x.size;w['base_read_values']+=q.size;w['direct_input_rows']+=n
        rank=nom=shadow=sp=sa=origin=idx=immediate=weights=parent=pp=pa=None;service=[]
        if not warm and self.mode in old.EDITING and self._review is None:
            hist=list(self._history);w['history_reread_blocks']+=len(hist);w['history_reread_rows']+=sum(len(r[1]) for r in hist);w['history_reread_bytes']+=self._ha
            data=self._training(hist,'a',False,w);edits=('refit',) if self.mode in ('root','topology') else ('refit','split','merge')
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
                        predicate=rank['predicate'],issued=[],panels_used=0,cumulative_gain=0.,cumulative_known_a=0,cumulative_complete=0,cumulative_discordant=0,
                        incumbent_loss=0.,nominee_loss=0.,parent_loss=0. if rank['parent_tree'] is not None else None)
        if warm or self.mode=='base':
            a=old._ro(m.copy());prob=self._lift(q,a,w);w['direct_probability_construction_rows']+=n
        elif self.mode=='bank':prob,a,weights=self._bank_out(q,m,x,w)
        else:prob,a=self._tree_out(self.tree,q,m,x,w,actual=True)
        rr=self._review
        if rr is not None:
            if len(rr['issued'])<4:
                origin=rr['origin'];rr['issued'].append(t);idx=len(rr['issued']);shadow=rr['nominee_tree'];sp,sa=self._tree_out(shadow,q,m,x,w)
                parent=rr['parent_tree']
                if parent is not None:pp,pa=(prob,a) if parent==self.tree else self._tree_out(parent,q,m,x,w)
                w['shadow_panels']+=1;w['shadow_rows']+=n
            else:w['cap_waits']+=1
        for sy,source,st,pt in self._service:
            p1,a1=(prob,a) if st==self.tree else self._tree_out(st,q,m,x,w)
            p0,a0=(prob,a) if pt==self.tree else self._tree_out(pt,q,m,x,w)
            service.append(dict(origin=sy,block_id=t,source=source,tree=st,parent_tree=pt,probabilities=p1,parent_probabilities=p0,
                                a_probabilities=a1,parent_a_probabilities=a0));w['service_comparisons']+=1
        self._service=[]
        raw=(warm and self.mode!='base') or self.mode in (*old.EDITING,'bank')
        item=dict(rows=n,q=np.column_stack((q,m)) if raw else None,x=x.copy() if raw else None,p=prob,s=sp,p0=pp,
                  a=a,sa=sa,pa=pa,origin=origin,index=idx,service=tuple(dict(v) for v in service))
        arrays=[item[k] for k in ('q','x','p','s','p0','a','sa','pa') if item[k] is not None]
        for rec in item['service']:arrays.extend(rec[k] for k in ('probabilities','parent_probabilities','a_probabilities','parent_a_probabilities'))
        item['bytes']=sum(v.nbytes for v in {id(z):z for z in arrays}.values())
        self._pending[t]=item;self._pa+=item['bytes'];w['pending_payload_bytes_written']+=item['bytes'];self._next+=1;self._peaks()
        return Panel(t,prob,self.tree,a,rank,nom,shadow,sp,origin,idx,rr['origin'] if rr is not None else None,
                     immediate,weights,parent,pp,tuple(service),sa,pa)

    def _settle(self,t,e,counts,score,terminal,w):
        if e['origin'] is None:return None,None
        r=self._review;used=r is not None and r['origin']==e['origin']
        stage=dict(block_id=t,origin=e['origin'],shadow_index=e['index'],used=used,discarded=not used,terminal=terminal,**counts)
        stage.update(dict.fromkeys(('gain','incumbent_loss','nominee_loss','parent_loss','cumulative_gain','panels_used',
                                    'cumulative_known_a','cumulative_complete','cumulative_discordant')))
        if not used:
            w['discarded_shadow_panels']+=1;w['discarded_shadow_rows']+=e['rows'];return stage,None
        known=counts['known_a_count'];w['used_shadow_panels']+=1;w['comparison_loss_rows']+=2*known
        i,j=score(e['a']),score(e['sa']);a=score(e['pa']) if e['pa'] is not None else None
        w['parent_comparison_loss_rows']+=known*int(a is not None)
        r['panels_used']+=1;r['incumbent_loss']+=i;r['nominee_loss']+=j;r['cumulative_gain']+=i-j
        for k in ('complete','discordant','known_a'):r['cumulative_'+k]+=counts[k+'_count']
        if a is not None:r['parent_loss']+=a
        stage.update(incumbent_loss=i,nominee_loss=j,parent_loss=a,gain=i-j,panels_used=r['panels_used'])
        stage.update({k:v for k,v in r.items() if k.startswith('cumulative_')})
        info=r['cumulative_known_a'];gain=r['cumulative_gain'];reason=None
        if info and gain>=old.BARRIER:reason='upper'
        elif info and gain<=-old.BARRIER:reason='lower'
        elif r['panels_used']==4:reason='horizon'
        elif terminal and r['panels_used']==len(r['issued']):reason='terminal_censored'
        if reason is None:return stage,None
        install=reason=='upper' and not terminal
        rev={k:v for k,v in r.items() if k!='issued'}
        rev.update(block_id=t,issued_issue_ids=list(r['issued']),discarded_issue_ids=list(r['issued'][r['panels_used']:]),reason=reason,qualified=reason=='upper',
            installed=install,effective_issue_id=self._next if install else None,terminal=terminal,split_gain_over_parent=r['parent_loss']-r['nominee_loss'] if a is not None else None)
        w['confirmations']+=1;w[dict(upper='upper_crossings',lower='lower_crossings',horizon='horizon_stops',terminal_censored='terminal_censored')[reason]]+=1
        if install:
            self.tree=r['nominee_tree'];w['installs']+=1
            if r['edit']=='split':self._service.append((r['origin'],'confirmed',self.tree,r['parent_tree']))
        w['terminal_qualified_uninstalled']+=int(terminal and reason=='upper');self._review=None
        return stage,rev

    def release(self,block_id,labels,*,terminal=False):
        if not old._int(block_id) or not isinstance(terminal,(bool,np.bool_)) or block_id!=self._next_release or block_id not in self._pending or (not terminal and (self._terminal or block_id!=self._next-self.delay)):
            raise ValueError('release must consume the earliest due original issue')
        t=int(block_id);e=self._pending[t];vals=np.asarray(labels,float)
        if vals.shape!=(e['rows'],2) or not np.all((vals==0)|(vals==1)|(vals==-1)|np.isnan(vals)):raise ValueError('expected A/B binary or missing readings')
        y=np.ascontiguousarray(np.where(np.isnan(vals),-1,vals),dtype=np.int8);terminal=bool(terminal)
        known,complete,dis,counts=_mask(y);yc=y[complete];pc=e['p'][complete];ac=e['a'][complete]
        w=self._warm if t<self.warm_blocks else self._scored;w['release_blocks']+=1;w['released_rows']+=len(y);w['terminal_releases']+=int(terminal)
        for k,v in counts.items():w[k.removesuffix('_count')+'_rows']+=v
        digest=hashlib.sha256(y).hexdigest();w['feedback_digest_bytes']+=y.nbytes
        zero,one=_binary_cost(e['a'],y[:,0]);actual=zero+one;cache={id(e['a']):actual}
        ca=sum(_binary_cost(ac,yc[:,0]));cj=-float(np.log(pc[np.arange(len(pc)),yc[:,0]+2*yc[:,1]]).sum())
        w['original_a_score_rows']+=counts['known_a_count']+len(yc);w['original_joint_score_rows']+=len(yc)
        def score(probs):
            if id(probs) not in cache:
                cache[id(probs)]=sum(_binary_cost(probs,y[:,0]));w['original_a_score_rows']+=counts['known_a_count']
            return cache[id(probs)]
        prog,rev=self._settle(t,e,counts,score,terminal,w);serviced=[]
        for rec in e['service']:
            i=score(rec['a_probabilities']);j=score(rec['parent_a_probabilities'])
            serviced.append({**{k:v for k,v in rec.items() if not k.endswith('probabilities')},'tree_loss':i,'parent_loss':j,'gain_over_parent':j-i,**counts,'terminal':terminal})
            w['service_comparison_loss_rows']+=2*counts['known_a_count'];w['service_known_a_comparison_rows']+=2*counts['known_a_count']
        self._pa-=e['bytes'];del self._pending[t]
        if self.commission_receipt is None:self._arrived.append(t)
        if self.mode=='bank':self._bank_add_a(e['q'][:,4],e['x'],y,w)
        elif self.commission_receipt is None and self.mode!='base':
            b=(t,e['q'],e['x'],y);self._archive.append(b);size=old._block_bytes(b);self._aa+=size
            w['warm_archive_blocks']+=1;w['warm_archive_rows']+=len(y);w['warm_archive_bytes']+=size
        elif self.mode in old.EDITING:self._append((t,e['q'],e['x'],y),w)
        self._next_release+=1;self._terminal=terminal;self._peaks()
        return dict(block_id=t,row_count=len(y),**counts,terminal=terminal,progress=prog,review=rev,split_service=serviced,feedback_sha256=digest,
                    served_scores=dict(a_loss=actual,a_zero_loss=zero,a_one_loss=one,complete_a_loss=ca,complete_joint_loss=cj))

    def accounting(self):
        out=super().accounting();out.update(mode=self.policy,support_rule=self.support_rule);return out


class ATreeHead:
    def __init__(self,width,mode,delay,warm_blocks,*,allowed_predicates=None):
        if mode not in MODES:raise ValueError('unsupported A-meter policy')
        self.mode=mode;self._engine=_Engine(width,mode,delay,warm_blocks,allowed_predicates)

    def issue(self,block_id,q,features,*,m=None):return self._engine.issue(block_id,q,features,m=m)
    def release(self,block_id,labels,*,terminal=False):return self._engine.release(block_id,labels,terminal=terminal)
    def accounting(self):return self._engine.accounting()
    def __getattr__(self,name):return getattr(object.__getattribute__(self,'_engine'),name)
