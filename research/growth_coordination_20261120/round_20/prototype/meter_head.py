"""Four-state directional trees fitted and tested under complete or coarsened feedback."""
from pathlib import Path
import hashlib
import sys
import numpy as np

if not (Path(__file__).resolve().parent/'tree_head.py').is_file():
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'round_19/prototype'))
import tree_head as old

OFFSETS=old.OFFSETS
predict=old.predict
ZERO=old.ZERO
MODES=('base','warm_root','warm_tree','cc','co','oc','oo','root_cc','root_oo','bank_cc','bank_oo','immediate_oo')
NATIVE=dict(base='base',warm_root='warm_root',warm_tree='warm_tree',cc='conditional',co='conditional',oc='conditional',
            oo='conditional',root_cc='root',root_oo='root',bank_cc='bank',bank_oo='bank',immediate_oo='immediate')
RANK_O={'oc','oo','root_oo','bank_oo','immediate_oo'}
CONF_O={'co','oo','root_oo','bank_oo','immediate_oo'}
EXTRA=('north_only_rows south_only_rows neither_rows reading_zero_cells reading_one_cells feedback_digest_bytes '
       'served_score_panels score_stream_evaluations score_stream_complete_joint_rows score_stream_discordant_rows score_stream_single_marginalizations '
       'observed_fit_single_rows observed_fit_single_marginalizations observed_fit_compatible_state_terms '
       'observed_bank_single_rows observed_bank_single_marginalizations bank_dense_single_expert_rows '
       'active_comparison_single_rows active_parent_single_rows active_service_single_rows '
       'ineligible_split_candidates fit_constant_complete_rows pending_served_bytes_added').split()


def _mask(y):
    v=y>=0
    c=v[:,0]&v[:,1];n=v[:,0]&~v[:,1];s=v[:,1]&~v[:,0]
    return c,c&(y[:,0]!=y[:,1]),n,s


def _counts(y):
    c,d,n,s=_mask(y)
    return dict(complete_count=int(c.sum()),discordant_count=int(d.sum()),north_only_count=int(n.sum()),
                south_only_count=int(s.sum()),neither_count=int((~(c|n|s)).sum()))


def _single_mass(p,y,mask,col):
    # 1,0 each map to two admissible original joint states.
    a,b=(1,2) if col==0 else (2,1)
    pp=p[mask]
    return np.where(y[mask,col]==1,pp[:,3]+pp[:,a],pp[:,0]+pp[:,b])


def _losses(p,y,w):
    c,d,n,s=_mask(y);yc=y[c];pc=p[c];state=yc[:,0]+2*yc[:,1]
    comp=old._score(pc,yc,'conditional')
    joint=float(-np.log(pc[np.arange(len(pc)),state]).sum())
    one=float(-np.log(_single_mass(p,y,n,0)).sum()-np.log(_single_mass(p,y,s,1)).sum())
    w['score_stream_evaluations']+=1;w['score_stream_complete_joint_rows']+=len(yc)
    w['score_stream_discordant_rows']+=int(d.sum());w['score_stream_single_marginalizations']+=int(n.sum()+s.sum())
    return dict(complete_loss=comp,complete_joint_loss=joint,single_loss=one,observed_loss=joint+one)


def _constant(q,y):
    a,b,n,s=_mask(y);quiet=a&(y[:,0]==0)&(y[:,1]==0);busy=a&(y[:,0]==1)&(y[:,1]==1)
    return -float(np.log(q[b,1]+q[b,2]).sum()+np.log(q[quiet,0]).sum()+np.log(q[busy,3]).sum())


def _grid(q,y):
    c,d,n,s=_mask(y);keep=d|n|s;q=q[keep];y=y[keep];dis=d[keep]
    values=np.empty((len(y),old.K))
    if np.any(dis):values[dis]=old._rowloss(q[dis],y[dis],'conditional')
    partial=~dis
    if np.any(partial):
        qp=q[partial];yp=y[partial]
        a,b=old._dir(qp,old.GRID);vol=(qp[:,1]+qp[:,2])[:,None];a*=vol;b*=vol
        a[:,5]=qp[:,1];b[:,5]=qp[:,2]
        north=yp[:,0]>=0
        high=np.where(north[:,None],a,b);low=np.where(north[:,None],b,a)
        value=np.where(north,yp[:,0],yp[:,1])
        values[partial]=-np.log(np.where(value[:,None],qp[:,3,None]+high,qp[:,0,None]+low))
    return keep,dis,values


def _objective(parts,kind):
    return parts['complete_loss']+(parts['single_loss'] if kind=='observed' else 0.)


class _Engine(old.JointTreeHead):
    def __init__(self,width,mode,delay,warm_blocks,allowed_predicates):
        self.policy=mode;self.rank_objective='observed' if mode in RANK_O else 'complete'
        self.confirm_objective='observed' if mode in CONF_O else 'complete'
        super().__init__(width,NATIVE[mode],delay,warm_blocks,allowed_predicates=allowed_predicates)
        self.kind='observed' if self.rank_objective=='observed' else 'conditional'
        for w in (self._warm,self._cut,self._scored):w.update(dict.fromkeys(EXTRA,0))
        self._fit_meta=None

    def _training(self,rows,kind,discount,w):
        counts=[0,0,0];constant=0.;complete_rows=0
        for i,(_,q,x,y) in enumerate(rows):
            c,_,n,s=_mask(y);counts[0]+=int(n.sum());counts[1]+=int(s.sum());counts[2]+=int((~(c|n|s)).sum())
            weight=2**(-(len(rows)-1-i)/4) if discount else 1.
            constant+=weight*_constant(q,y);complete_rows+=int(c.sum())
        w['fit_constant_complete_rows']+=complete_rows
        obj='observed' if kind=='observed' else 'complete'
        self._fit_meta=dict(rank_objective=obj,confirm_objective=self.confirm_objective,north_only_rows=counts[0],south_only_rows=counts[1],
                            neither_rows=counts[2],complete_constant_loss=constant)
        ns=counts[0]+counts[1]
        if obj=='complete' or not ns:return super()._training(rows,'conditional',discount,w)
        xx=[];cost=[];flags=[];nd=0
        for i,(_,q,x,y) in enumerate(rows):
            keep,dis,loss=_grid(q,y);nd+=int(dis.sum());xx.append(x[keep]);flags.append(dis)
            if discount:loss*=2**(-(len(rows)-1-i)/4)
            cost.append(loss)
        x=np.concatenate(xx);v=np.concatenate(cost);dis=np.concatenate(flags)
        w['score_offset_rows']+=v.size;w['observed_fit_single_rows']+=ns;w['observed_fit_single_marginalizations']+=ns*old.K
        w['observed_fit_compatible_state_terms']+=2*ns*old.K
        self._scratch=max(self._scratch,2*(v.nbytes+x.nbytes+dis.nbytes))
        return x,v,dis,complete_rows,nd

    def _rank(self,t,tree,rows,data,edits,w):
        r=super()._rank(t,tree,rows,data,edits,w);r.update(self._fit_meta)
        r['score_rows']=len(data[0]);r['ineligible_split_candidates']=old.K**2*r['ineligible_splits']
        w['ineligible_split_candidates']+=r['ineligible_split_candidates']
        if r['rank_objective']=='observed':
            for key,base in [('incumbent','incumbent_loss'),('winner','winner_loss'),('parent','parent_history_loss')]:
                r['raw_observed_'+key+'_loss']=None if r[base] is None else r[base]+r['complete_constant_loss']
        return r

    def _bank_add(self,q,x,y,w):
        _,_,n,s=_mask(y);ns=int(n.sum()+s.sum())
        if not ns or self.policy=='bank_cc':return super()._bank_add(q,x,y,w)
        keep,dis,lc=_grid(q,y);vals=lc.sum(axis=0);pieces=[vals[[5,*[i for i in range(old.K) if i!=5]]]]
        if self.predicates:
            xx=x[keep][:,self.predicates].T.astype(float);hi=xx@lc;lo=vals-hi;l,h=self._ab
            pieces.append((lo[:,l]+hi[:,h]).ravel());w['split_score_projection_cells']+=xx.size*old.K
            self._scratch=max(self._scratch,lc.nbytes+xx.nbytes+lo.nbytes+hi.nbytes+pieces[-1].nbytes)
        scores=np.concatenate(pieces);self._bank.append(scores);self._ba+=scores.nbytes
        w['bank_score_offset_rows']+=lc.size;w['bank_scores_appended']+=1;w['bank_expert_rows_scored']+=len(lc)*len(scores)
        w['observed_bank_single_rows']+=ns;w['observed_bank_single_marginalizations']+=ns*old.K;w['bank_dense_single_expert_rows']+=ns*len(scores)
        if len(self._bank)>4:self._ba-=self._bank.popleft().nbytes;w['bank_scores_evicted']+=1

    def issue(self,t,q,x):
        panel=super().issue(t,q,x);e=self._pending[int(t)];old_bytes=e['bytes']
        e['p']=panel.probabilities;e['bytes']=old._payload_bytes(e);extra=e['bytes']-old_bytes
        w=self._warm if t<self.warm_blocks else self._scored;self._pa+=extra;w['pending_payload_bytes_written']+=extra;w['pending_served_bytes_added']+=extra
        self._peaks()
        return panel

    def _settle(self,t,e,counts,score,terminal,w):
        if e['origin'] is None:return None,None
        r=self._review;used=r is not None and r['origin']==e['origin']
        stage=dict(block_id=t,origin=e['origin'],shadow_index=e['index'],used=used,discarded=not used,terminal=terminal,
            rank_objective=self.rank_objective,confirm_objective=self.confirm_objective,**counts)
        keys=('gain','incumbent_loss','nominee_loss','parent_loss','incumbent_observed_loss','nominee_observed_loss','parent_observed_loss','cumulative_gain',
              'panels_used','cumulative_complete','cumulative_discordant','cumulative_north_only','cumulative_south_only','cumulative_neither')
        stage.update(dict.fromkeys(keys))
        if not used:
            w['discarded_shadow_panels']+=1;w['discarded_shadow_rows']+=e['rows'];return stage,None
        ns=counts['north_only_count']+counts['south_only_count'];nd=counts['discordant_count'];obs=self.confirm_objective=='observed'
        w['used_shadow_panels']+=1;ev=nd+ns*obs;parent=e['p0'] is not None
        w['comparison_loss_rows']+=2*ev;w['parent_comparison_loss_rows']+=ev*parent
        w['active_comparison_single_rows']+=2*ns*obs;w['active_parent_single_rows']+=ns*int(obs and parent)
        original=score(e['p']);nom=score(e['s']);pp=score(e['p0']) if parent else None
        i=_objective(original,self.confirm_objective);j=_objective(nom,self.confirm_objective);a=_objective(pp,self.confirm_objective) if parent else None
        values=dict(incumbent_loss=i,nominee_loss=j,parent_loss=a,incumbent_observed_loss=original['observed_loss'],
                    nominee_observed_loss=nom['observed_loss'],parent_observed_loss=pp['observed_loss'] if parent else None)
        for key,v in values.items():
            if v is None:r[key]=None
            else:r[key]=r.get(key,0.)+v
        for key,value in counts.items():
            k='cumulative_'+key.removesuffix('_count');r[k]=r.get(k,0)+value
        r['panels_used']+=1;r['cumulative_gain']+=i-j
        stage.update(values);stage.update({k:v for k,v in r.items() if k.startswith('cumulative_')});stage.update(panels_used=r['panels_used'],gain=i-j)
        info=r['cumulative_discordant']+int(obs)*(r['cumulative_north_only']+r['cumulative_south_only'])
        g=r['cumulative_gain'];reason=None
        if info and g>=old.BARRIER:reason='upper'
        elif info and g<=-old.BARRIER:reason='lower'
        elif r['panels_used']==4:reason='horizon'
        elif terminal and r['panels_used']==len(r['issued']):reason='terminal_censored'
        if reason is None:return stage,None
        install=reason=='upper' and not terminal
        rev={k:v for k,v in r.items() if k!='issued'}
        rev.update(block_id=t,issued_issue_ids=list(r['issued']),discarded_issue_ids=list(r['issued'][r['panels_used']:]),reason=reason,
            qualified=reason=='upper',installed=install,effective_issue_id=self._next if install else None,terminal=terminal,
            split_gain_over_parent=r['parent_loss']-r['nominee_loss'] if parent else None,rank_objective=self.rank_objective,confirm_objective=self.confirm_objective)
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
        if vals.shape!=(e['rows'],2) or not np.all((vals==0)|(vals==1)|(vals==-1)|np.isnan(vals)):raise ValueError('expected original two-direction binary or missing outcomes')
        y=np.ascontiguousarray(np.where(np.isnan(vals),-1,vals),dtype=np.int8);terminal=bool(terminal)
        counts=_counts(y);nc=counts['complete_count'];nd=counts['discordant_count'];ns=counts['north_only_count']+counts['south_only_count']
        w=self._warm if t<self.warm_blocks else self._scored
        w['release_blocks']+=1;w['released_rows']+=len(y);w['terminal_releases']+=int(terminal)
        for k,v in counts.items():w[k.removesuffix('_count')+'_rows']+=v
        nz=int(np.count_nonzero(y==0));no=int(np.count_nonzero(y==1));digest=hashlib.sha256(y).hexdigest()
        w['reading_zero_cells']+=nz;w['reading_one_cells']+=no;w['feedback_digest_bytes']+=y.nbytes
        cache={}
        def score(p):
            if id(p) not in cache:cache[id(p)]=_losses(p,y,w)
            return cache[id(p)]
        actual=score(e['p']);w['served_score_panels']+=1
        prog,review=self._settle(t,e,counts,score,terminal,w)
        serviced=[]
        for rec in e['service']:
            first=score(rec['probabilities']);second=score(rec['parent_probabilities']);obj=self.confirm_objective
            i=_objective(first,obj);j=_objective(second,obj)
            serviced.append({**{k:v for k,v in rec.items() if k not in ('probabilities','parent_probabilities')},'tree_loss':i,'parent_loss':j,'gain_over_parent':j-i,
                'tree_observed_loss':first['observed_loss'],'parent_observed_loss':second['observed_loss'],'confirm_objective':obj,**counts,'terminal':terminal})
            w['service_comparison_loss_rows']+=2*(nd+int(obj=='observed')*ns);w['active_service_single_rows']+=2*ns*int(obj=='observed')
        self._pa-=e['bytes'];del self._pending[t]
        if self.commission_receipt is None:self._arrived.append(t)
        if self.mode=='bank':self._bank_add(e['q'],e['x'],y,w)
        elif self.commission_receipt is None and self.mode!='base':
            b=(t,e['q'],e['x'],y);self._archive.append(b);self._aa+=old._block_bytes(b)
            w['warm_archive_blocks']+=1;w['warm_archive_rows']+=len(y);w['warm_archive_bytes']+=old._block_bytes(b)
        elif self.mode in old.EDITING:self._append((t,e['q'],e['x'],y),w)
        self._next_release+=1;self._terminal=terminal;self._peaks()
        return dict(block_id=t,row_count=len(y),**counts,reading_zero_count=nz,reading_one_count=no,feedback_sha256=digest,served_scores=actual,
                    terminal=terminal,progress=prog,review=review,split_service=serviced)

    def accounting(self):
        a=super().accounting();a.update(mode=self.policy,rank_objective=self.rank_objective,confirm_objective=self.confirm_objective)
        return a


class MeterTreeHead:
    def __init__(self,width,mode,delay,warm_blocks,*,allowed_predicates=None):
        if mode not in MODES:raise ValueError('unknown meter tree policy')
        self.mode=mode;self._engine=_Engine(width,mode,delay,warm_blocks,allowed_predicates)

    def issue(self,block_id,q,features):
        return self._engine.issue(block_id,q,features)

    def release(self,block_id,labels,*,terminal=False):
        return self._engine.release(block_id,labels,terminal=terminal)

    def accounting(self):
        return self._engine.accounting()

    def __getattr__(self,name):
        return getattr(object.__getattribute__(self,'_engine'),name)
