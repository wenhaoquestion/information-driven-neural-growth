"""Independent generator, convex grouped fit, original-forecast and sequential-gate replay."""
from collections import Counter
import gzip
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3];OUT=HERE/'results'
PRIOR=HERE.parents[1]/'round_16/prototype/check_ledgers.py'
spec=importlib.util.spec_from_file_location('independent_r16',PRIOR)
prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
near,same,digest=prior.near,prior.same,prior.digest
SEEDS=tuple(range(91700,91724));LAWS=('weak','medium','strong','pulse','stationary')
MODES=('base','warm_anchor','warm_fitted','immediate_fitted','bank','coarse_h1','coarse_h8','fitted_h1','fitted_h8','fine_h8','pair_fitted_h8','named_h1','named_h8')
GATED=MODES[5:]; DELAYS=(2,1);N,B,W,ON=64,216,24,56
PHYS=(None,*prior.PRIMS);D=len(PHYS)-1
FINE=np.asarray((-1.,-.5,-.25,-.125,.125,.25,.5,1.));COARSE=np.array([0,1,6,7])
ZERO=(0,0.);TH=math.log(10);PER={'full':slice(W,None),'stable':slice(W,ON),'changed':slice(ON,None),'early':slice(ON,ON+16),'late':slice(ON+16,None)}


def true_stream(gen,law):
    _,a,b,c,_,_=gen[0];U=prior.CAT.index((*sorted((a,b)),1.));T=PHYS.index(tuple(sorted((a,b,c))))
    coeff=np.zeros(B);amp={'weak':-.25,'medium':-.625,'strong':-1.,'pulse':-.625,'stationary':0.}[law]
    coeff[ON:ON+16 if law=='pulse' else None]=amp
    phi=gen[7];eta=gen[3]+prior.delta(phi,U)+coeff[:,None]*phi[:,:,T-1]
    theta=1/(1+np.exp(-eta))
    return U,T,coeff,theta,(gen[6]<theta).astype('u1')


def sigmoid(v):return 1/(1+np.exp(-v))


def history_sum(v):
    r=v.copy()
    for j in range(1,4):r[j:]+=v[:-j]
    return r


class Grouped:
    """Sufficient stats by eight or fewer distinct original base-plus-anchor logits.

    The linear label term needs only sum(y*phi) for each possible residual. Positive
    sign counts by base category determine every nonlinear term and its derivatives.
    """
    def __init__(self,gen,y,A):
        self.gen=gen;self.y=y;self.A=A;self.q=gen[4];self.phi=gen[7]
        raw_eta=np.log(self.q)-np.log1p(-self.q)+prior.delta(self.phi,A)
        eta,loc=np.unique(raw_eta,return_inverse=True);self.eta=eta;self.loc=loc.reshape(B,N)
        n=np.stack([(self.loc==j).sum(axis=1) for j in range(len(eta))],axis=1)
        p=np.stack([np.einsum('bn,bnd->bd',(self.loc==j).astype(float),self.phi) for j in range(len(eta))],axis=2)
        plus=.5*(n[:,None,:]+p);minus=n[:,None,:]-plus;target=np.einsum('bn,bnd->bd',y.astype(float),self.phi)
        linear=(raw_eta*y).sum(axis=1)
        self.raw=(plus,minus,target,linear);self.win=tuple(history_sum(v) for v in self.raw)
        self.fit,self.fitted_loss=self.solve(*self.win)
        xp,xm,yy,yl=self.win
        self.grid=np.einsum('bdg,gc->bdc',xp,np.logaddexp(0.,eta[:,None]+FINE))+np.einsum('bdg,gc->bdc',xm,np.logaddexp(0.,eta[:,None]-FINE))-yy[:,:,None]*FINE-yl[:,None,None]
        self.empty=((xp[:,0]+xm[:,0])@np.logaddexp(0.,eta))-yl

    def solve(self,xp,xm,yy,yl):
        e=self.eta
        def calc(b):
            p=sigmoid(e+b[...,None]);m=sigmoid(e-b[...,None])
            g=np.sum(xp*p-xm*m,axis=-1)-yy
            curv=np.sum(xp*p*(1-p)+xm*m*(1-m),axis=-1)
            return g,curv
        neg=np.sum(xp*sigmoid(e-1)-xm*sigmoid(e+1),axis=-1)>=yy
        pos=np.sum(xp*sigmoid(e+1)-xm*sigmoid(e-1),axis=-1)<=yy
        b=np.zeros_like(yy,dtype=float)
        for _ in range(7):
            g,v=calc(b);trial=np.clip(b-g/np.maximum(v,1e-150),-1.,1.)
            if np.max(abs(trial-b))<5e-15:b=trial;break
            b=trial
        # Native stores midpoint at the last width-2^-40 bracket; round the
        # independent Newton root to that grid only after convergence.
        width=2.**-40
        quantized=(np.floor((b+1)/width)+.5)*width-1
        out=np.where(neg,-1.,np.where(pos,1.,quantized))
        cost=np.sum(xp*np.logaddexp(0.,e+out[...,None])+xm*np.logaddexp(0.,e-out[...,None]),axis=-1)-yy*out-yl[...,None]
        return out,cost

    def warm_fit(self,d,ids):
        n=W-d+1;weights=2.**(-.25*np.arange(n-1,-1,-1))
        xp,xm,yy,yl=(np.einsum('t,t...->...',weights,v[:n]) for v in self.raw)
        b,cost=self.solve(xp,xm,yy,yl)
        l0=float(np.sum((xp[0]+xm[0])*np.logaddexp(0.,self.eta))-yl)
        best=int(ids[np.argmin(np.round(cost[ids],10))])
        return ZERO if round(l0,10)<=np.round(cost[best],10) else (best+1,float(b[best]))

    def state_loss(self,t,S):
        i,b=S
        if i==0:return self.empty[t]
        xp,xm,yy,yl=self.win
        return float(xp[t,i-1]@np.logaddexp(0.,self.eta+b)+xm[t,i-1]@np.logaddexp(0.,self.eta-b)-yy[t,i-1]*b-yl[t])

    def rank(self,t,mode,ids,S):
        old=self.state_loss(t,S);ec=self.empty[t]
        if mode.startswith('coarse') or mode=='fine_h8':
            coeff=COARSE if mode.startswith('coarse') else np.arange(len(FINE))
            # A grid incumbent is the same hypothesis and the same matrix entry.
            # Re-evaluating it through a different summation order can manufacture
            # a last-decimal improvement over itself exactly at a rounding boundary.
            if S[0]:old=self.grid[t,S[0]-1,int(np.searchsorted(FINE,S[1]))]
            cost=self.grid[t,ids][:,coeff];rounded=np.round(cost,10)
            i,j=np.unravel_index(int(np.argmin(rounded)),cost.shape);best=(int(ids[i])+1,float(FINE[coeff[j]]));lc=cost[i,j]
        else:
            cost=self.fitted_loss[t,ids];i=int(np.argmin(np.round(cost,10)))
            best=(int(ids[i])+1,float(self.fit[t,ids[i]]));lc=cost[i]
        if np.round(ec,10)<=np.round(lc,10):best,lc=ZERO,ec
        if S==best or np.round(old,10)<=np.round(lc,10):return S,old,old,False
        return best,old,lc,True

    def p(self,t,S):
        i,b=S;diff=prior.delta(self.phi[t],self.A)
        if i:diff=diff+b*self.phi[t,:,i-1]
        return prior.odds(self.q[t],diff)

    def bank(self,t,last,ids):
        losses=np.r_[self.empty[last],self.grid[last,ids].ravel()]
        w=np.exp(losses.min()-losses);w[1:]/=(len(w)-1);w/=w.sum()
        # Two possible signs, common original base categories. Average each
        # amplitude separately using a signed projection of the weights.
        e=self.eta[self.loc[t]];wp=w[1:].reshape(len(ids),8)
        plus=sigmoid(e[:,None]+FINE);minus=sigmoid(e[:,None]-FINE)
        signed=self.phi[t][:,ids]@wp
        p=w[0]*sigmoid(e)+.5*np.sum((plus+minus)*wp.sum(axis=0)+(plus-minus)*signed,axis=1)
        return p,w


class Context:
    def __init__(self,gen,law):
        self.gen=gen;self.U,self.T,self.coef,self.theta,self.y=true_stream(gen,law)
        single=prior.direct_tables(gen[4],gen[7],self.y,0)
        self.pair_scores={d:prior.warm_scores(single[:,:prior.E0],d) for d in DELAYS}
        self.group={};self.A={d:int(np.argmax(np.round(self.pair_scores[d],12))) for d in DELAYS}
    def grouped(self,A):
        if A not in self.group:self.group[A]=Grouped(self.gen,self.y,A)
        return self.group[A]


def eligible(m,A,T):
    if m.startswith('named'):return np.array([T-1])
    if m=='pair_fitted_h8':return np.array([a for a in range(66) if not A or a!=(A-1)//4])
    return np.arange(66,D)


def simulate(ctx,m,d):
    A=ctx.A[d];g=ctx.grouped(A);ids=eligible(m,A,ctx.T)
    H=8 if m.endswith('h8') else 1
    S=ZERO;pending=None;inflight={};progress=[];events=[];rankings=[];imm=[]
    p=ctx.gen[4].copy();shadow=np.full_like(p,np.nan);incshadow=shadow.copy();res=np.zeros((B,2));new=np.full((B,2),np.nan);shstate=new.copy()
    review_origin=np.full(B,-1);shadow_idx=np.full(B,-1);pending_ids=np.full(B,-1)
    weights=[];warm=g.warm_fit(d,ids) if m=='warm_fitted' else ZERO
    for t in range(W,B+d):
        orig=t-d
        if orig in inflight:
            ticket,k,old,S0,T0=inflight.pop(orig)
            cur=pending is ticket
            v=dict(o=ticket['o'],t=orig,k=k,S=S0,T=T0,used=cur,discarded=not cur)
            if cur:
                y=ctx.y[orig]
                l0=float(-np.log(np.where(y,incshadow[orig],1-incshadow[orig])).sum());l1=float(-np.log(np.where(y,shadow[orig],1-shadow[orig])).sum())
                gain=l0-l1;ticket['g']+=gain;ticket['u'].append(orig);n=len(ticket['u'])
                v.update(l0=l0,l1=l1,gain=gain,cg=ticket['g'],n=n,valid=n*N)
                reason=('upper' if ticket['g']>=TH else 'lower' if ticket['g']<=-TH else 'horizon' if n==H else
                        'terminal_censored' if t>=B and n==len(ticket['issued']) else None)
                if reason:
                    qualified=reason=='upper';apply=qualified and t<B
                    e=dict(**v,reason=reason,qualified=qualified,installed=apply,tail=t>=B,effective=t if apply else None,
                           issued=ticket['issued'][:],discard=ticket['issued'][n:])
                    events.append(e);pending=None
                    if apply:S=T0
            progress.append(v)
        if t>=B:continue
        if t==W and m=='warm_fitted':S=warm
        if (m in GATED or m=='immediate_fitted') and pending is None:
            T,l0,lt,strict=g.rank(t-d,m,ids,S)
            rankings.append(dict(t=t,S=S,T=T,l0=l0,lt=lt,strict=strict))
            if strict:
                if m=='immediate_fitted':imm.append((t,S,T));S=T
                else:
                    pending=dict(o=t,S=S,T=T,g=0.,u=[],issued=[]);new[t]=T
        if m=='bank':p[t],w=g.bank(t,t-d,ids);weights.append(w);res[t]=(-1,np.nan)
        else:
            if m!='base':p[t]=g.p(t,S)
            res[t]=S
        if pending:
            pending_ids[t]=pending['o']
            if len(pending['issued'])<H:
                pending['issued'].append(t);k=len(pending['issued']);T=pending['T']
                review_origin[t]=pending['o'];shadow_idx[t]=k;shstate[t]=T;incshadow[t]=p[t];shadow[t]=g.p(t,T)
                inflight[t]=(pending,k,t,S,T)
    return dict(p=p,shadow=shadow,incshadow=incshadow,res=res,new=new,shstate=shstate,origins=review_origin,idx=shadow_idx,
                pending=pending_ids,progress=progress,events=events,ranks=rankings,imm=imm,weights=np.asarray(weights),warm=warm)


def state(rec,prefix,own,err):
    i,c=own;assert rec[prefix+'_id']==i,(prefix,rec[prefix+'_id'],own)
    near(rec[prefix+'_coef'],c,'coefficient',err,1.5e-12)


def action(S,T):
    return 'fill' if not S[0] else 'delete' if not T[0] else 'refit' if S[0]==T[0] else 'swap'


def validate_journal(rec,tr,ctx,m,d,errors):
    A=ctx.A[d];g=ctx.grouped(A);ids=eligible(m,A,ctx.T);s=rec['commission']
    if m=='base':assert s is None
    else:
        orig=ctx.pair_scores[d];P=1+int(np.argmax(np.round(orig[1:],12)))
        expect_ids=[] if m in ('base','warm_anchor') else (ids+1).tolist()
        same(s,dict(anchor_id=A,ranked_parent_id=P,arrived_warm_valid_rows=(W-d+1)*N,
                arrived_warm_block_ids=list(range(W-d+1)),pending_warm_block_ids=list(range(W-d+1,W)),eligible_physical_ids=expect_ids))
        near(s['original_scores_at_cut'],orig,'warm_pair_scores',errors,2e-11)
        if m=='warm_fitted':
            state(s,'selected_residual',tr['warm'],errors)
            n=W-d+1;w=2**(-.25*np.arange(n-1,-1,-1))
            def objective(S):
                p=np.stack([g.p(t,S) for t in range(n)])
                return float(w@(-np.log(np.where(ctx.y[:n],p,1-p))).sum(axis=1))
            for k,S in (('incumbent_loss',ZERO),('winner_loss',tr['warm'])):
                near(s['selection'][k],objective(S),'weighted_commission_loss',errors,1e-10)
        else:assert s['selected_residual_id'] is None and s['selected_residual_coef'] is None
    totals=Counter(); sizes=np.zeros(B,int)
    for t,r in zip(tr['ranks'],rec['rankings'],strict=True):
        origin=t['t']-d
        same(r,dict(block_id=t['t'],history_block_ids=list(range(origin-3,origin+1)),history_valid_rows=4*N,strict=t['strict']))
        state(r,'incumbent',t['S'],errors);state(r,'winner',t['T'],errors)
        for k,v in (('incumbent',t['l0']),('winner',t['lt'])):
            near(r[k+'_loss'],v,'history_loss',errors,5e-11)
            near(r[k+'_rounded_loss'],np.round(v,10),'history_rounded',errors,1.1e-10)
        if m.startswith('coarse') or m=='fine_h8':size=1+len(ids)*(4 if m.startswith('coarse') else 8)
        else:
            size=1+np.count_nonzero(g.fit[origin,ids])
            j,b=t['S']
            if j and g.fit[origin,j-1]!=b:size+=1
        assert size==r['neighborhood_size'],(m,t['t'],size,r['neighborhood_size'])
        sizes[t['t']]=size;totals['ranked_states']+=int(size);totals['ranked_issues']+=1
    for (t,a,b),r in zip(tr['imm'],rec['immediate_edits'],strict=True):
        same(r,dict(block_id=t,effective_issue_id=t,action=action(a,b)))
        state(r,'old',a,errors);state(r,'new',b,errors);totals['immediate_edits']+=1
    for v,r in zip(tr['progress'],rec['progress'],strict=True):
        t=v['t'];same(r,dict(origin=v['o'],block_id=t,shadow_index=v['k'],used=v['used'],discarded=v['discarded'],
                 release_before_issue=t+d if t+d<B else None))
        state(r,'incumbent',v['S'],errors);state(r,'nominee',v['T'],errors);totals['issued_shadows']+=1
        for k,n in (('incumbent_loss','l0'),('challenger_loss','l1'),('gain','gain'),('cumulative_gain','cg'),('cumulative_valid','valid'),('panels_used','n')):
            if v['used']:near(r[k],v[n],'stage_'+k,errors,4e-10)
            else:assert r[k] is None
        totals['used_shadow_panels']+=v['used'];totals['discarded_shadows']+=v['discarded']
    for v,r in zip(tr['events'],rec['reviews'],strict=True):
        t=v['t'];reason=v['reason'];same(r,dict(origin=v['o'],block_id=t,terminal=v['tail'],qualified=v['qualified'],
            installed=v['installed'],reason=reason,effective_issue_id=v['effective'],release_before_issue=None if v['tail'] else t+d,
            cumulative_valid=v['valid'],panels_used=v['n'],shadow_issues=len(v['issued']),discarded_issue_ids=v['discard'],
            issued_issue_ids=v['issued'],action=action(v['S'],v['T']) if v['installed'] else None))
        state(r,'incumbent',v['S'],errors);state(r,'nominee',v['T'],errors)
        near(r['cumulative_gain'],v['cg'],'closing_gain',errors,4e-10)
        totals['reviews']+=1;totals[reason]+=1;totals['installs']+=v['installed'];totals['qualified_terminal']+=v['qualified'] and v['tail']
        if v['installed'] and action(v['S'],v['T'])=='refit':totals['installed_refits']+=1
    w=rec['work']['scored']
    if m in GATED:
        same(w,dict(shadow_panels=totals['issued_shadows'],used_shadow_panels=totals['used_shadow_panels'],
                discarded_shadow_panels=totals['discarded_shadows'],used_shadow_valid_rows=N*totals['used_shadow_panels'],
                discarded_shadow_valid_rows=N*totals['discarded_shadows'],upper_crossings=totals['upper'],lower_crossings=totals['lower'],
                horizon_stops=totals['horizon'],terminal_censored=totals['terminal_censored'],installations=totals['installs']))
    if m=='bank':same(w,dict(bank_weight_rebuilds=B-W,bank_expert_case_rows=(B-W)*N*(1+8*len(ids))))
    return totals,sizes


def parity(gen,y,d,tr,errors):
    # Verify against the actual unchanged R16 flat engine as a separate caller.
    import sys
    module_dir=PRIOR.parent.as_posix()
    if module_dir not in sys.path:sys.path.insert(0,module_dir)
    from generator_head import GeneratorHead
    h=GeneratorHead(12,'flat',d,W);q,z=gen[4],gen[2];rs=[]
    def release(t,tail):
        a=h.release(t,y[t],terminal=tail)['review']
        if a:rs.append(a)
    for t in range(B):
        if t>=d:release(t-d,False)
        p=h.issue(t,q[t],z[t]);near(p.probabilities,tr['p'][t],'R16_coarse_probability',errors,1e-13)
        i=int(tr['res'][t,0]);b=tr['res'][t,1]
        assert p.incumbent_id==(0 if not i else 1+(i-1)*4+prior.OFF.index(b))
        n,c=tr['new'][t]
        assert p.nominee_id==(None if np.isnan(n) else 0 if not n else 1+(int(n)-1)*4+prior.OFF.index(c))
    for t in range(B-d,B):release(t,True)
    for old,new in zip(rs,tr['events'],strict=True):
        same(old,dict(block_id=new['o'],qualified=new['qualified'],installed=new['installed'],effective_issue_id=new['effective']))
        near(old['gain'],new['cg'],'R16_coarse_gain',errors,1e-12)


def verify(seed,law,arr,row,errors):
    gen=prior.raw(seed);ctx=Context(gen,law)
    coords,bits,z,h,q,mask,u,phi,_=gen
    assert list(row['coordinates'].values())!=[] and row['coordinates']==dict(zip(('main','A','B','C','D','E'),coords)) and row['U']==ctx.U and row['named_tuple_id']==ctx.T
    same(row,dict(named_tuple=list(PHYS[ctx.T]),seed=seed,law=law))
    packet=np.column_stack((q.astype('>f8').view('u1').reshape(-1,8),bits.reshape(-1,12),ctx.y.ravel())).astype('u1')
    for key,payload in (('warm_sha256',packet[:W*N].tobytes()),('through_pre_sha256',packet[:ON*N].tobytes()),
                        ('input_sha256',packet.tobytes()),('features_base_sha256',bits.tobytes()+q.astype('>f8').tobytes()),
                        ('uniforms_sha256',u.astype('>f8').tobytes())):assert row[key]==hashlib.sha256(payload).hexdigest()
    for key,a in (('feature_masks',mask),('exogenous_signs',np.sign(h-.65*z[:,:,coords[0]])),('bases',q),('labels',ctx.y),('label_uniforms',u),
                  ('true_residual_coefficients',ctx.coef),('true_anchor_ids',np.full(B,ctx.U)),('true_residual_tuple_ids',np.where(ctx.coef!=0,ctx.T,0))):
        assert np.array_equal(arr[key],a),key
    assert arr['valid'].all();near(arr['true_probabilities'],ctx.theta,'true_probability',errors,2e-15)
    totals=Counter();scores={};gradmax=0.
    for ci,d in enumerate(DELAYS):
        due=np.arange(B)+d;due[due>=B]=-1;history=np.full((B,4),-1)
        for t in range(d,B):
            hids=list(range(max(0,t-d-3),t-d+1));history[t,-len(hids):]=hids
        assert np.array_equal(arr['release_before_issue'][ci],due) and np.array_equal(arr['history_block_ids'][ci],history)
        numerical_checks(ctx,d,errors)
        for mi,m in enumerate(MODES):
            tr=simulate(ctx,m,d);record=row['clocks'][str(d)]['policies'][m]
            co=lambda key:arr[key][ci,mi]
            counts,sizes=validate_journal(record,tr,ctx,m,d,errors);totals.update(counts)
            assert np.array_equal(co('neighbor_counts'),sizes)
            anchor=np.full(B,-1);anchor[W:]=-1 if m=='base' else ctx.A[d]
            assert np.array_equal(co('anchor_ids'),anchor)
            assert np.array_equal(co('residual_tuple_ids'),tr['res'][:,0])
            near(co('residual_coefficients'),tr['res'][:,1],'served_coef_'+m,errors,1.5e-12)
            near(co('probabilities'),tr['p'],'served_p_'+m,errors,4e-13)
            assert record['forecast_sha256']==hashlib.sha256(co('probabilities').astype('>f8').tobytes()).hexdigest()
            if m in GATED:
                si=GATED.index(m);gate=lambda key:arr[key][ci,si]
                for key,v in (('nominee',tr['new']),('shadow',tr['shstate'])):
                    assert np.array_equal(gate(key+'_tuple_ids'),np.nan_to_num(v[:,0],nan=-1))
                    near(gate(key+'_coefficients'),v[:,1],key+'_coefficient',errors,1.5e-12)
                for key,v in (('review_origins',tr['origins']),('shadow_indices',tr['idx']),('pending_review_blocks',tr['pending'])):
                    assert np.array_equal(gate(key),v),key
                near(gate('shadow_probabilities'),tr['shadow'],'shadow_p',errors,4e-13)
                near(gate('shadow_incumbent_probabilities'),tr['incshadow'],'shadow_incumbent_p',errors,4e-13)
            if m=='bank':near(arr['bank_weights'][ci],tr['weights'],'bank_weight',errors,3e-13)
            if m=='coarse_h1':parity(gen,ctx.y,d,tr,errors)
            # Recompute the risk and realized scores from the independently issued path.
            p=tr['p'];risk=-ctx.theta*np.log(p)-(1-ctx.theta)*np.log1p(-p);loss=-np.log(np.where(ctx.y,p,1-p))
            near(co('expected_losses'),risk,'casewise_risk',errors,2e-12)
            for phase,span in PER.items():scores[d,m,phase]=(float(loss[span].sum()),float(risk[span].sum()),structural(ctx,d,m,tr,span))
        loss=-np.log(np.where(ctx.y,ctx.theta,1-ctx.theta));risk=-ctx.theta*np.log(ctx.theta)-(1-ctx.theta)*np.log1p(-ctx.theta)
        bayes_path=dict(res=np.column_stack((np.where(ctx.coef!=0,ctx.T,0),ctx.coef)))
        for phase,span in PER.items():scores[d,'bayes',phase]=(float(loss[span].sum()),float(risk[span].sum()),structural(ctx,d,'bayes',bayes_path,span))
    return totals,scores


def numerical_checks(ctx,delay,err):
    g=ctx.grouped(ctx.A[delay])
    for t in (W,W+31,ON+14,B-1):
        end=t-delay;sl=slice(end-3,end+1)
        q=g.q[sl].ravel();y=g.y[sl].ravel();x=g.phi[sl].reshape(-1,D)
        alpha=prior.delta(x,g.A);beta=g.fit[end]
        p=prior.odds(q[:,None],np.asarray(alpha).reshape(-1,1)+x*beta)
        loss=-np.sum(np.log(np.where(y[:,None],p,1-p)),axis=0)
        near(g.fitted_loss[end],loss,'direct_all_candidate_optimum_loss',err,2e-12)
        grad=(x*(p-y[:,None])).sum(axis=0)
        stationary=np.where(beta==-1,np.minimum(grad,0),np.where(beta==1,np.maximum(grad,0),grad))
        near(stationary,np.zeros(D),'direct_KKT_residual',err,8e-11)
        bp,w=g.bank(t,end,np.arange(66,D));base=g.p(t,ZERO)
        mixture=base*w[0]
        for j,c in enumerate(FINE):
            pp=prior.odds(base[:,None],g.phi[t,:,66:]*c)
            mixture+=pp@w[1+j::8]
        near(bp,mixture,'explicit_expert_bank',err,1e-13)


def structural(ctx,d,m,tr,span):
    lo,hi,_=span.indices(B);T=ctx.T;target=ctx.coef[span];active=target!=0
    row=dict(denominator=(hi-lo)*N,active_signal_cases=int(active.sum()*N))
    if m=='bank':
        w=tr['weights'][lo-W:hi-W];block=w[:,1+8*(T-67):1+8*(T-66)]
        row.update(mean_bank_weight_ABC=block.sum(axis=1).mean(),mean_bank_weight_empty=w[:,0].mean(),bank_mass_weighted_ABC_coefficient=(block@FINE).mean())
        return row
    ss=tr['res'];A=0 if m=='base' else ctx.U if m=='bayes' else ctx.A[d]
    ids=ss[span,0].astype(int);b=ss[span,1];named=(ids==T)&(b!=0);occupied=(ids!=0)&(b!=0)
    right=named&active;false=occupied&(~active|~named);effect=b*named;abs_err=abs(effect-target)
    changes=np.logical_or(np.diff(ss[lo-1:hi,0])!=0,np.diff(ss[lo-1:hi,1])!=0)
    cube=0.
    for i,c,h in zip(ids,b,target,strict=True):
        terms=Counter({(ctx.U-1)//4+1:-1.})
        if A:terms[(A-1)//4+1]+=prior.CAT[A][-1]
        if i:terms[i]+=c
        terms[T]-=h
        cube+=sum(v*v for v in terms.values())
    mark=np.flatnonzero(named);runs=np.flatnonzero(np.diff(np.r_[False,named,False])).reshape(-1,2)
    lens=np.diff(runs,axis=1).ravel()
    row.update(named_cases=int(named.sum()*N),true_active_tuple_served_cases=int(right.sum()*N),missed_active_cases=int((active&~named).sum()*N),
           false_physical_cases=int(false.sum()*N),obsolete_named_cases=int((named&~active).sum()*N),active_right_sign_cases=int((right&(np.sign(b)==np.sign(target))).sum()*N),
           exact_amplitude_and_tuple_cases=int((right&(b==target)).sum()*N),mean_abs_ABC_error=float(abs_err.mean()),mean_squared_ABC_error=float(np.mean(abs_err**2)),
           conditional_mean_abs_ABC_error_on_active_hits=float(abs_err[right].mean()) if right.any() else None,
           mean_squared_full_cube_logit_error=cube/(hi-lo),false_entries_introduced=int((changes&false).sum()),first_named_lag=int(mark[0]) if len(mark) else None,
           censored=int(not len(mark)),end_named=int(named[-1]),named_service_episodes=len(lens),first_named_duration=int(lens[0]) if len(lens) else 0,
           longest_named_duration=int(max(lens,default=0)))
    return row


def tables(scores,errors):
    import csv
    def rows(name):
        with (OUT/name).open(newline='') as f:yield from csv.DictReader(f)
    n=Counter();groups={}
    for r in rows('seed_scores.csv'):
        m=r['policy'];i=int(r['seed']);d=int(r['delay']);law=r['law'];phase=r['window']
        l,e,sv=scores[law,i,d,m,phase];bl,be,_=scores[law,i,d,'bayes',phase];num=sv['denominator']
        assert num==int(r['cases'])
        for key,v in (('observed_nats',l),('expected_nats',e),('observed_per_case',l/num),('expected_per_case',e/num),
                      ('realized_regret',l-bl),('expected_regret',e-be)):
            near(v,float(r[key]),'export_'+key,errors,6e-10)
        n['seed_scores']+=1
    for r in rows('seed_service.csv'):
        sv=scores[r['law'],int(r['seed']),int(r['delay']),r['policy'],r['window']][2]
        for k,v in sv.items():
            if v is None:assert not r[k]
            elif isinstance(v,(int,np.integer)):assert int(r[k])==v,(k,r[k],v)
            else:near(float(r[k]),v,'export_'+k,errors,4e-12)
        n['seed_service']+=1
    for r in rows('seed_contrasts.csv'):
        seed=int(r['seed']);law=r['law'];clock=r['delay'];phase=r['window']
        a,b=r['left'],r['right'];d1,d2=(2,1) if clock=='2-minus-1' else (int(clock),int(clock))
        f=scores[law,seed,d1,a,phase];g=scores[law,seed,d2,b,phase]
        for j,k in enumerate(('observed','expected')):
            v=f[j]-g[j];near(float(r[k]),v,'export_'+k,errors,6e-10)
            group=groups.setdefault((law,clock,phase,a,b,k),{});assert seed not in group;group[seed]=v
        n['seed_contrasts']+=1
    for r in rows('paired_intervals.csv'):
        v=groups.pop(tuple(r[k] for k in ('law','delay','window','left','right','metric')))
        assert set(v)==set(SEEDS)
        for k,val in prior.difference_stats(list(v.values())).items():
            field={'negative':'lower','positive':'higher'}.get(k,k)
            near(float(r[field]),val,'pooled_'+k,errors,6e-10)
        n['paired_intervals']+=1
    assert not groups and n['seed_scores']==n['seed_service']==len(scores)
    return n


def law_audit(args):
    law,data=args
    errors=Counter();totals=Counter();scores={};prefix={}
    info=data['conditions'][law];arc=info['archive'];journal=info['events']
    assert digest(OUT/arc)==data['ledgers'][arc] and digest(OUT/journal)==data['event_ledgers'][journal]
    with np.load(OUT/arc,allow_pickle=False) as pack,gzip.open(OUT/journal,'rt') as events:
        assert set(pack.files)=={f'seed_{s}_{k}' for s in SEEDS for k in data['fields']}
        for i,(s,meta,line) in enumerate(zip(SEEDS,info['seeds'],events,strict=True)):
            row=json.loads(line);same(row,meta)
            arr={k:pack[f'seed_{s}_{k}'] for k in data['fields']}
            for k,a in arr.items():
                same(data['fields'][k],dict(shape=list(a.shape),bytes=a.nbytes,dtype=a.dtype.str))
                assert row['array_sha256'][k]==hashlib.sha256(np.ascontiguousarray(a).view('u1')).hexdigest()
            shared=tuple(row[k] for k in ('warm_sha256','through_pre_sha256','features_base_sha256','uniforms_sha256'))+(hashlib.sha256(arr['probabilities'][:,:,:ON].copy().tobytes()).hexdigest(),)
            assert prefix.setdefault(s,shared)==shared
            cc,ss=verify(s,law,arr,row,errors);totals.update(cc)
            for (d,m,phase),val in ss.items():scores[law,s,d,m,phase]=val
            if (i+1)%6==0:print(law,i+1,'of',len(SEEDS),'continuous fits, sequential shadows, bank, R16 and original rows checked',flush=True)
    return totals,scores,prefix,errors


def main(check_tables=False,wait_for_tables=False):
    freeze='19317007cb58630f555fe60fcbbda451190bcba66917597ce805a0c660626ee7';lock=HERE/'freeze.json'
    assert digest(lock)==freeze
    for src,h in json.loads(lock.read_text())['sha256'].items():assert digest(ROOT/src)==h,src
    data=json.loads((OUT/'controlled.json').read_text())
    same(data,dict(seeds=list(SEEDS),laws=list(LAWS),policies=list(MODES),search_policies=list(GATED),delays=list(DELAYS),freeze_sha256=freeze,
             physical_terms=[list(x) if x else None for x in PHYS],bank_coefficients=FINE.tolist(),width=12,warm_blocks=W,scored_blocks=B-W,block_rows=N))
    from concurrent.futures import ProcessPoolExecutor
    errors=Counter();totals=Counter();scores={};prefix={}
    with ProcessPoolExecutor(max_workers=3) as pool:
        for cc,ss,pp,ee in pool.map(law_audit,[(law,data) for law in LAWS]):
            totals.update(cc);scores.update(ss)
            for seed,digests in pp.items():assert prefix.setdefault(seed,digests)==digests
            for key,maximum in ee.items():errors[key]=max(errors[key],maximum)
    primary={l:{str(d):prior.difference_stats([scores[l,s,d,'fitted_h8','full'][0]-scores[l,s,d,'coarse_h8','full'][0] for s in SEEDS]) for d in DELAYS} for l in LAWS}
    refs=[Path(__file__),PRIOR,prior.PREVIOUS,prior.pr.HELPER,prior.pr.prev.HELPER,PRIOR.parent/'generator_head.py']
    receipt=dict(status='PASS',freeze_sha256=freeze,controlled_sha256=digest(OUT/'controlled.json'),case_archives=data['ledgers'],event_archives=data['event_ledgers'],
        verification_sources={p.relative_to(ROOT).as_posix():digest(p) for p in refs},independent_streams=120,clock_streams=240,all_model_paths=3120,
        actual_probability_and_casewise_risk_values_per_quantity=240*len(MODES)*B*N,scored_probability_values=240*len(MODES)*(B-W)*N,
        probability_bank_weights=240*(B-W)*1761,R16_coarse_numerical_parity_paths=240,
        direct_gradient_and_optimum_cases=240*4*D,direct_expert_mixture_issue_checks=240*4,operations=totals,primary=primary,
        maximum_absolute_errors=errors)
    original=HERE/'ledger_verification.json'
    original.write_text(json.dumps(receipt,indent=2,allow_nan=False)+'\n')
    print('Original ledger PASS',totals,flush=True)
    if check_tables:
        if wait_for_tables:
            from time import sleep
            while not (OUT/'service.png').exists():sleep(2)
        receipt['export_rows']=tables(scores,errors)
        receipt['export_sha256']={n:digest(OUT/n) for n in ('seed_scores.csv','seed_service.csv','seed_contrasts.csv','paired_intervals.csv')}
        (HERE/'ledger_table_verification.json').write_text(json.dumps(receipt,indent=2,allow_nan=False)+'\n')
    print('PASS',totals,flush=True)


if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('--tables',action='store_true');main(ap.parse_args().tables)
