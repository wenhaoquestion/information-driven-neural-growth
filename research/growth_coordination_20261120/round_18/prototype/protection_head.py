"""Lifetime benchmark-relative protection of a warm-start fitted H8 proposal."""
from dataclasses import dataclass, replace
import math
from pathlib import Path
import struct
import sys

import numpy as np

if not (Path(__file__).resolve().parent/'amplitude_head.py').is_file():
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'round_17/prototype'))
import amplitude_head as amp

WRAPPERS=('half','protected_small','protected','protected_large','no_reinvest','bayes')
RATES=dict(protected_small=.01,protected=.05,protected_large=.20,no_reinvest=.05)
MODES=('base','warm_anchor','bank','empty_h8','reference','proposal',*WRAPPERS)
BASEMODES=dict(base='base',warm_anchor='warm_anchor',bank='bank',empty_h8='fitted_h8',reference='warm_fitted')


class WarmStartHead(amp.AmplitudeHead):
    def __init__(self,width,delay,warm_blocks,*,allowed_pairs=None,allowed_triples=None):
        super().__init__(width,'fitted_h8',delay,warm_blocks,allowed_pairs=allowed_pairs,allowed_triples=allowed_triples)
        self._cut.update(history_seed_blocks=0,history_seed_rows=0,history_seed_bytes=0)

    def release(self,block_id,labels,*,terminal=False):
        if self.anchor_id is not None:return super().release(block_id,labels,terminal=terminal)
        self.mode='warm_fitted'
        try:return super().release(block_id,labels,terminal=terminal)
        finally:self.mode='fitted_h8'

    def _commission_amplitude(self,t):
        # The final four records move from the commissioning archive into the live search window.
        # Both holders briefly refer to the same original arrays; no additional numeric copy.
        last=self._archive[-4:]
        self.mode='warm_fitted'
        try:super()._commission_amplitude(t)
        finally:self.mode='fitted_h8'
        self._window.extend(last);self._history_bytes=sum(q.nbytes+z.nbytes+y.nbytes for _,q,z,y in last)
        self._cut.update(history_seed_blocks=len(last),history_seed_rows=sum(len(q) for _,q,_,_ in last),history_seed_bytes=self._history_bytes)
        self._peak()

    def accounting(self):
        a=super().accounting();a['mode']='proposal';return a


@dataclass(frozen=True,slots=True)
class PairPanel:
    block_id:int
    reference:amp.Panel
    proposal:amp.Panel


def _interior_panel(panel):
    # A finite logistic function is strictly interior; its binary64 computation can round to 0 or 1.
    prob=panel.probabilities
    if np.any((prob==0)|(prob==1)):
        safe=np.clip(prob,np.nextafter(0.,1.),np.nextafter(1.,0.));return replace(panel,probabilities=amp.old._freeze(safe))
    return panel


class GrowthPair:
    def __init__(self,width,delay,warm_blocks,*,allowed_pairs=None,allowed_triples=None):
        options=dict(allowed_pairs=None if allowed_pairs is None else tuple(allowed_pairs),allowed_triples=None if allowed_triples is None else tuple(allowed_triples))
        self.reference=amp.AmplitudeHead(width,'warm_fitted',delay,warm_blocks,**options);self.proposal=WarmStartHead(width,delay,warm_blocks,**options)
        self._peak=self._last_peak=self._state()

    def _state(self):return self.reference._state_bytes()+self.proposal._state_bytes()

    def issue(self,t,q,signs):
        before=self.proposal._state_bytes();ref=_interior_panel(self.reference.issue(t,q,signs));after=self.reference._state_bytes()
        self._last_peak=max(self._state(),(self.reference._peak_cut+before) if t==self.reference.warm_blocks else 0)
        prop=_interior_panel(self.proposal.issue(t,q,signs));self._last_peak=max(self._last_peak,self._state(),(after+self.proposal._peak_cut) if t==self.reference.warm_blocks else 0);self._peak=max(self._peak,self._last_peak)
        return PairPanel(int(t),ref,prop)

    def release(self,t,y,*,terminal=False):
        ref=self.reference.release(t,y,terminal=terminal);self._last_peak=self._state()
        prop=self.proposal.release(t,y,terminal=terminal);self._last_peak=max(self._last_peak,self._state());self._peak=max(self._peak,self._last_peak);return dict(reference=ref,proposal=prop)

    def accounting(self):
        return dict(reference=self.reference.accounting(),proposal=self.proposal.accounting(),state_array_bytes=self._state(),peak_state_array_bytes=self._peak)


def _ratios(r,p):
    up=p>=r;den=np.where(up,1.-r,r);num=np.where(up,1.-p,p)
    return np.minimum(1.,np.abs(p-r)/den),num/den


def _prices(lam,d,complement):
    if lam==0:return np.zeros_like(d)
    frac=lam*d;high=frac>.5
    # Avoid log1p(-1) when a strictly positive adverse probability ratio rounds d to one.
    out=np.empty_like(d);out[~high]=-np.log1p(-frac[~high]);out[high]=-np.log((1.-lam)+lam*complement[high]);return out


def _gain(r,m,valid_y):
    # Divide only a smaller difference by a comparable reference likelihood. Far-apart
    # probabilities use their finite original logs, including subnormal / near-one inputs.
    a=np.where(valid_y==1,r,1.-r);b=np.where(valid_y==1,m,1.-m)
    # For y=0 and tiny original p, computing (1-m)-(1-r) would discard the signal.
    diff=np.where(valid_y==1,m-r,r-m);close=np.abs(diff)<=.5*a
    out=np.empty_like(a);out[close]=np.log1p(diff[close]/a[close]);out[~close]=np.log(b[~close])-np.log(a[~close]);return out


def _mix(r,p,lam):
    if lam==0:return r.copy()
    if lam==1:return p.copy()
    if lam==.5:return .5*(r+p)
    if lam<.5:return r+lam*(p-r)
    return p+(1.-lam)*(r-p)


def _bits(x):return struct.unpack('>Q',struct.pack('>d',x))[0]


def _number(x):return struct.unpack('>d',struct.pack('>Q',x))[0]


@dataclass(frozen=True,slots=True)
class BlendPanel:
    block_id:int
    probabilities:np.ndarray
    exposure:float
    d:np.ndarray
    row_reserves:np.ndarray
    receipt:dict


@dataclass(slots=True)
class _Pending:
    reference:np.ndarray
    mixed:np.ndarray
    proposal:np.ndarray|None
    charges:np.ndarray|None
    exposure:float
    reservation:float
    capacity:float|None
    full:float|None
    groups:int
    iterations:int

    @property
    def nbytes(self):return sum(x.nbytes for x in (self.reference,self.mixed,self.proposal,self.charges) if x is not None)


WORK=('issue_blocks','issued_rows','release_blocks','released_rows','valid_rows','missing_rows','terminal_releases','input_probability_reads',
      'd_rows','price_calls','compressed_price_evaluations','dense_equivalent_price_rows','dense_sum_checks','dense_sum_rows','bisection_steps',
      'rounded_mixture_steps','actual_row_bound_checks','blend_rows','nontrivial_blend_rows','issued_divergent_rows','emitted_nonreference_rows',
      'settled_benchmark_gain_rows','missing_debits','bayes_eligible_expert_rows','bayes_updates','pending_bytes_written','pending_bytes_returned')


class WrapperHead:
    def __init__(self,mode,delay,warm_blocks,max_cases,*,budget=None):
        if mode not in WRAPPERS or not amp.old._integer(delay) or delay not in (1,2) or not amp.old._integer(max_cases) or max_cases<=0:
            raise ValueError('expected a wrapper, delay 1/2 and positive integer maximum panel size')
        if not amp.old._integer(warm_blocks) or warm_blocks<0:raise ValueError('invalid warm block count')
        self.mode,self.delay,self.warm_blocks,self.max_cases=mode,int(delay),int(warm_blocks),int(max_cases)
        if budget is not None and mode not in RATES:raise ValueError('budget is only used by protected policies')
        self.budget=(float(budget) if budget is not None else self.max_cases*RATES[mode]) if mode in RATES else None
        if self.budget is not None and (not math.isfinite(self.budget) or self.budget<0):raise ValueError('budget must be finite and nonnegative')
        self.free=self.budget;self._min=self.free;self._pending={};self._next_issue=self._next_release=0;self._terminal=False
        self._lane_odds=np.zeros(self.delay) if mode=='bayes' else None
        self._realized=self._pess=self._delta=0.;self._pbytes=self._peak_pending=self._peak_pending_rows=0
        self._warm=dict.fromkeys(WORK,0);self._scored=dict.fromkeys(WORK,0)

    def _cash(self):
        if self.budget is None:return None,None,None
        outstanding=math.fsum(v.reservation for v in self._pending.values())
        return math.fsum((self.free,outstanding)),outstanding,self.free

    def _quote(self,d,rem,cap,w):
        n=len(d)
        if not np.any(d):
            return 1.,np.zeros(n),0.,0,1 if n else 0
        groups,inv,cnt=np.unique(np.column_stack((d,rem)),axis=0,return_inverse=True,return_counts=True)
        inv=inv.reshape(-1);dd=groups[:,0];cc=groups[:,1];g=len(dd);steps=0
        def price(lam,dense):
            z=_prices(lam,dd,cc);w['price_calls']+=1;w['compressed_price_evaluations']+=g;w['dense_equivalent_price_rows']+=n
            if dense:
                w['dense_sum_checks']+=1;w['dense_sum_rows']+=n
                return math.fsum(z[inv]),z
            return float(cnt@z),z
        full,z=price(1.,True)
        if full<=cap:return 1.,z[inv],full,steps,g
        if cap==0.:return 0.,np.zeros(n),full,steps,g
        # Binary64 bit order is the order of nonnegative real values. This also handles
        # tiny capital where a tolerance on interval width would stop prematurely at zero.
        def boundary(dense):
            nonlocal steps
            lo=0;hi=_bits(1.)
            while hi-lo>1:
                mid=(lo+hi)//2;cost,_=price(_number(mid),dense);steps+=1
                if cost<=cap:lo=mid
                else:hi=mid
            return lo
        best=boundary(False);chosen=_number(best);charge,z=price(chosen,True);next_charge,_=price(_number(best+1),True)
        if not charge<=cap<next_charge:
            best=boundary(True);chosen=_number(best);charge,z=price(chosen,True);next_charge,_=price(_number(best+1),True)
        if not charge<=cap<next_charge:raise ArithmeticError('failed dense maximality check')
        w['bisection_steps']+=steps
        return chosen,z[inv],full,steps,g

    def _record(self,t,stage,before,after,lam,cost,cap,full,steps,groups,realized,pess,missing,delta,lane,od0,od1,**fields):
        return dict(stage=stage,block_id=int(t),exposure=lam,budget=self.budget,capital_before=before[0],capital_after=after[0],
            outstanding_before=before[1],outstanding_after=after[1],free_before=before[2],free_after=after[2],capacity=cap,
            reservation=cost if self.budget is not None else None,worst_full_charge=full,price_iterations=steps,unique_prices=groups,
            realized_gain=realized,pessimistic_gain=pess,missing_charge=missing,capital_delta=delta,lane=lane,
            log_odds_before=od0,log_odds_after=od1,cumulative_realized_gain=self._realized,cumulative_pessimistic_gain=self._pess if self.budget is not None else None,
            cumulative_capital_delta=self._delta if self.budget is not None else None,min_free_capital=self._min,**fields)

    def issue(self,block_id,reference,proposal):
        if not amp.old._integer(block_id) or block_id!=self._next_issue or self._terminal or self._next_release<=block_id-self.delay:
            raise ValueError('issue must be consecutive and follow the due release')
        r=np.asarray(reference,float);p=np.asarray(proposal,float)
        if r.ndim!=1 or r.shape!=p.shape or len(r)>self.max_cases or np.any(~((r>0)&(r<1)&(p>0)&(p<1))):raise ValueError('invalid matched interior probability arrays or panel above maximum size')
        t=int(block_id);n=len(r);w=self._warm if t<self.warm_blocks else self._scored;before=self._cash();d,rem=_ratios(r,p);w['d_rows']+=n
        cost=0.;cap=full=lane=odds=None;steps=groups=0
        if self.budget is not None:
            cap=self.free*.5;lam,rows,full,steps,groups=self._quote(d,rem,cap,w);cost=math.fsum(rows);m=_mix(r,p,lam)
            np.clip(m,np.minimum(r,p),np.maximum(r,p),out=m)
            if 0.<lam<1.:
                # If binary64 interpolation rounded against the reference beyond the funded
                # row charge, choose the adjacent representable probability on the safe side.
                while True:
                    dm,rm=_ratios(r,m);bad=_prices(1.,dm,rm)>rows;w['actual_row_bound_checks']+=n
                    if not np.any(bad):break
                    m[bad]=np.nextafter(m[bad],r[bad]);w['rounded_mixture_steps']+=int(bad.sum())
            if cost>cap:raise ArithmeticError('reservation exceeded available allowance')
            self.free-=cost;self._min=min(self._min,self.free)
        else:
            rows=np.zeros(n)
            if self.mode=='half':lam=.5
            else:
                lane=t%self.delay;odds=float(self._lane_odds[lane]);exp=math.exp(-abs(odds));lam=1./(1.+exp) if odds>=0 else exp/(1.+exp)
            m=_mix(r,p,lam)
        # Exact endpoints of an interior convex mixture cannot be zero or one; underflow
        # in individual half-weight products is avoided by clamping only outside the convex hull.
        np.clip(m,np.minimum(r,p),np.maximum(r,p),out=m)
        m=amp.old._freeze(m);rows=amp.old._freeze(rows);d=amp.old._freeze(d)
        data=_Pending(r.copy(),m,p.copy() if self.mode=='bayes' else None,rows if self.budget is not None else None,lam,cost,cap,full,groups,steps)
        self._pending[t]=data;self._pbytes+=data.nbytes;self._peak_pending=max(self._peak_pending,self._pbytes)
        self._peak_pending_rows=max(self._peak_pending_rows,sum(len(v.reference) for v in self._pending.values()));self._next_issue+=1
        w['issue_blocks']+=1;w['issued_rows']+=n;w['input_probability_reads']+=2*n;w['blend_rows']+=n;w['nontrivial_blend_rows']+=n*int(0.<lam<1.)
        w['issued_divergent_rows']+=int(np.count_nonzero(p!=r));w['emitted_nonreference_rows']+=int(np.count_nonzero(m!=r));w['pending_bytes_written']+=data.nbytes
        receipt=self._record(t,'issue',before,self._cash(),lam,cost,cap,full,steps,groups,None,None,None,None,lane,odds,odds,row_count=n)
        return BlendPanel(t,m,lam,d,rows,receipt)

    def release(self,block_id,labels,*,terminal=False):
        if (not amp.old._integer(block_id) or not isinstance(terminal,(bool,np.bool_)) or block_id!=self._next_release or block_id not in self._pending
                or (not terminal and (self._terminal or block_id!=self._next_issue-self.delay))):raise ValueError('release must consume earliest due issue')
        t=int(block_id);data=self._pending[t];vals=np.asarray(labels,dtype=float);n=len(data.reference)
        if vals.shape!=(n,) or np.any((vals!=0)&(vals!=1)&(vals!=-1)&~np.isnan(vals)):raise ValueError('expected matching binary or missing outcomes')
        w=self._warm if t<self.warm_blocks else self._scored;before=self._cash();ok=(vals==0)|(vals==1);y=vals[ok];valid=len(y);r=data.reference[ok];m=data.mixed[ok];g=_gain(r,m,y)
        realized=math.fsum(g);pess=missing=delta=lane=od0=od1=None
        if self.budget is not None:
            missing=math.fsum(data.charges[~ok]);pess=math.fsum((realized,-missing));delta=min(0.,pess) if self.mode=='no_reinvest' else pess
            # For an adverse outcome debit the same stable numerical loss used in pricing.
            # Keep favorable release credits and cash separately so depleted capital remains usable.
            adverse=((m>r)&(y==0))|((m<r)&(y==1))
            if np.any(adverse):
                dm,rm=_ratios(r[adverse],m[adverse]);g[adverse]=-_prices(1.,dm,rm)
                realized=math.fsum(g);pess=math.fsum((realized,-missing));delta=min(0.,pess) if self.mode=='no_reinvest' else pess
            row_credits=data.charges[ok]+g
            if np.any(row_credits<0):raise ArithmeticError('issued adverse loss exceeds original reservation')
            credit=math.fsum(row_credits)
            if self.mode=='no_reinvest':credit=min(credit,data.reservation)
            self.free=math.fsum((self.free,credit));self._min=min(self._min,self.free)
            self._pess=math.fsum((self._pess,pess));self._delta=math.fsum((self._delta,delta));w['missing_debits']+=n-valid
        elif self.mode=='bayes':
            lane=t%self.delay;od0=float(self._lane_odds[lane]);od1=math.fsum((od0,math.fsum(_gain(r,data.proposal[ok],y))/self.max_cases))
            self._lane_odds[lane]=od1;w['bayes_updates']+=1;w['bayes_eligible_expert_rows']+=2*valid
        self._realized=math.fsum((self._realized,realized));self._pbytes-=data.nbytes;del self._pending[t];self._next_release+=1;self._terminal=bool(terminal)
        w['release_blocks']+=1;w['released_rows']+=n;w['valid_rows']+=valid;w['missing_rows']+=n-valid;w['terminal_releases']+=int(terminal)
        w['settled_benchmark_gain_rows']+=valid;w['pending_bytes_returned']+=data.nbytes
        return self._record(t,'release',before,self._cash(),data.exposure,data.reservation,data.capacity,data.full,data.iterations,data.groups,
            realized,pess,missing,delta,lane,od0,od1,row_count=n,valid_count=valid,missing_count=n-valid,terminal=bool(terminal))

    def accounting(self):
        c,e,f=self._cash();static=0 if self._lane_odds is None else self._lane_odds.nbytes
        return dict(mode=self.mode,delay=self.delay,warm_blocks=self.warm_blocks,max_cases=self.max_cases,budget=self.budget,capital=c,outstanding=e,free=f,
            min_free_capital=self._min,cumulative_realized_gain=self._realized,cumulative_pessimistic_gain=self._pess if self.budget is not None else None,
            cumulative_capital_delta=self._delta if self.budget is not None else None,lane_log_odds=None if self._lane_odds is None else self._lane_odds.tolist(),
            pending_blocks=list(self._pending),pending_rows=sum(len(v.reference) for v in self._pending.values()),peak_pending_rows=self._peak_pending_rows,
            pending_payload_bytes=self._pbytes,peak_pending_payload_bytes=self._peak_pending,state_array_bytes=self._pbytes+static,peak_state_array_bytes=self._peak_pending+static,
            warm=dict(self._warm),scored=dict(self._scored),terminal=self._terminal)


@dataclass(frozen=True,slots=True)
class StandalonePanel:
    block_id:int
    probabilities:np.ndarray
    reference:amp.Panel|None=None
    proposal:amp.Panel|None=None
    native:amp.Panel|None=None
    exposure:float|None=None
    receipt:dict|None=None
    row_reserves:np.ndarray|None=None
    d:np.ndarray|None=None


class ProtectionHead:
    def __init__(self,width,mode,delay,warm_blocks,max_cases,*,allowed_pairs=None,allowed_triples=None,budget=None):
        if mode not in MODES or not amp.old._integer(max_cases) or max_cases<1:raise ValueError('invalid standalone policy or maximum panel size')
        options=dict(allowed_pairs=allowed_pairs,allowed_triples=allowed_triples);self.mode=mode;self.max_cases=int(max_cases)
        self.pair=self.wrap=self.native=None
        if mode in WRAPPERS:
            self.wrap=WrapperHead(mode,delay,warm_blocks,max_cases,budget=budget);self.pair=GrowthPair(width,delay,warm_blocks,**options)
        else:
            if budget is not None:raise ValueError('standalone single model does not use a budget')
            self.native=WarmStartHead(width,delay,warm_blocks,**options) if mode=='proposal' else amp.AmplitudeHead(width,BASEMODES[mode],delay,warm_blocks,**options)
        self._peak=self._state()

    def _wrap_bytes(self):return self.wrap._pbytes+(self.wrap._lane_odds.nbytes if self.wrap._lane_odds is not None else 0)

    def _state(self):return self.native._state_bytes() if self.native is not None else self.pair._state()+self._wrap_bytes()

    def issue(self,t,q,signs):
        if np.ndim(q)!=1 or len(q)>self.max_cases:raise ValueError('invalid raw panel size')
        if self.native is not None:
            v=_interior_panel(self.native.issue(t,q,signs));return StandalonePanel(v.block_id,v.probabilities,reference=v if self.mode=='reference' else None,
                proposal=v if self.mode=='proposal' else None,native=v)
        before=self._wrap_bytes();v=self.pair.issue(t,q,signs);blend=self.wrap.issue(t,v.reference.probabilities,v.proposal.probabilities)
        self._peak=max(self._peak,self.pair._last_peak+before,self._state())
        return StandalonePanel(v.block_id,blend.probabilities,v.reference,v.proposal,exposure=blend.exposure,receipt=blend.receipt,row_reserves=blend.row_reserves,d=blend.d)

    def release(self,t,y,*,terminal=False):
        if self.native is not None:return self.native.release(t,y,terminal=terminal)
        before=self._wrap_bytes();v=self.pair.release(t,y,terminal=terminal);wrapper=self.wrap.release(t,y,terminal=terminal)
        self._peak=max(self._peak,self.pair._last_peak+before,self._state())
        return {**v,'wrapper':wrapper,'block_id':int(t),'row_count':wrapper['row_count'],'valid_count':wrapper['valid_count'],'terminal':bool(terminal)}

    def accounting(self):
        if self.native is not None:
            native=self.native.accounting();return dict(mode=self.mode,native=native,state_array_bytes=native['state_array_bytes'],peak_state_array_bytes=native['peak_state_array_bytes'])
        return dict(mode=self.mode,pair=self.pair.accounting(),wrapper=self.wrap.accounting(),state_array_bytes=self._state(),peak_state_array_bytes=self._peak)
