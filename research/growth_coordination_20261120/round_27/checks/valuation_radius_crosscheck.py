"""Primal verification of the R27 misspecification radii using frozen forecasts only."""
from collections import Counter
import csv
from decimal import Decimal as D, getcontext
import gzip
from hashlib import sha256
from itertools import groupby
import json
import math
from pathlib import Path

import numpy as np
from scipy.optimize import brentq, linprog, minimize
from scipy.special import expit, kl_div, logit


HERE = Path(__file__).resolve().parent
P = HERE.parent/'prototype'
FIELD = HERE.parent/'evaluation/broadway_2019'
NATIVE = HERE.parents[1]/'round_26/evaluation/broadway_2019/native'
getcontext().prec = 65
ONE = D(1)
ZERO = D(0)


def radii(data):
    # Grouping is exact: convexity of KL and of the sup norm favors a common rate for
    # equal (g,m,a), and the contrast only depends on their mean.
    groups = Counter((g,m,a) for g,m,a in data if m != a)
    if not groups:
        return dict(rows=len(data), changed=0, status='identical', gain=0., kl_to_tie=0., linf_to_tie=0., strict_reversal_possible=False)
    center, slope, count, base = [], [], [], []
    for (g,m,a), n in groups.items():
        g,m,a = map(D.from_float,(g,m,a))
        z,o = ((ONE-a)/(ONE-m)).ln(), (a/m).ln()
        center.append(g); slope.append(o-z); count.append(n); base.append(z)
    def contrast(r):
        return sum(n*(b+w*x) for n,b,w,x in zip(count,base,slope,r))
    gain=contrast(center)
    out=dict(rows=len(data), changed=sum(count), changed_distinct_groups=len(groups), gain=float(gain), strict_reversal_possible=True)
    if gain <= 0:
        return dict(**out,status='nonpositive at center',kl_to_tie_or_worse=0.,linf_to_tie_or_worse=0.)
    x0=np.array(center,float); n=np.asarray(count); w=np.array(slope,float)
    total_weight=np.sum(n*abs(w)); v=n*w/total_weight; target=float(np.dot(v,x0)-float(gain)/total_weight)
    # Solve the literal minimax linear program in (r, distance), including all box constraints.
    size=len(n); eye=np.eye(size); axes=np.vstack((eye,-eye)); row_count=2*size
    lp=linprog(np.r_[np.zeros(size),1.],A_ub=np.column_stack((axes,-np.ones(row_count))),b_ub=np.r_[x0,-x0],
               A_eq=np.array([np.r_[v,0.]]),b_eq=np.array([target]),bounds=(0,1), method='highs')
    assert lp.success,lp.message
    # Verify LP sharpness with the exact piecewise-linear sum of available signed changes.
    distance=ZERO; remaining=gain
    stops=Counter()
    for g,wj,nj in zip(center,slope,count):stops[g if wj>0 else ONE-g] += nj*abs(wj)
    speed=sum(stops.values())
    for point,spent in sorted(stops.items()):
        room=(point-distance)*speed
        if remaining<=room:
            distance+=remaining/speed;break
        remaining-=room;distance=point;speed-=spent
    else:raise AssertionError('no tie inside probability cube')
    assert abs(float(distance)-lp.fun)<2.e-9

    # A direct constrained primal KL minimization is independent of the exponential-tilt certificate below.
    def obj(r):return np.dot(n,kl_div(r,x0)+kl_div(1-r,1-x0))/sum(n)
    def grad(r):return n*(logit(r)-logit(x0))/sum(n)
    start=x0.copy()
    primal=minimize(obj,start,jac=grad,bounds=[(1e-14,1-1e-14)]*size,
        constraints=[dict(type='eq',fun=lambda r: np.dot(v,r)-target,jac=lambda r:v)],
        method='SLSQP',options=dict(maxiter=1500,ftol=1e-15))
    assert primal.success,primal.message
    # Weak duality lower-bounds the optimum for any multiplier. A feasible witness upper-bounds it.
    # Locate a multiplier in float, then bracket the sign of the original unscaled gain in 65 decimals.
    ws=w/max(abs(w)); gd=logit(x0)
    def balance(lam):return np.dot(v, expit(gd-lam*ws))-target
    upper=1.
    while balance(upper)>0:upper*=2
    multiplier=brentq(balance,0,upper,xtol=1e-15,rtol=1e-15)
    scale=max(map(abs,slope)); lam=D.from_float(multiplier)/scale
    def tilt(lam):
        mass=[(-lam*ww).exp() for ww in slope]
        Z=[ONE+g*(e-ONE) for g,e in zip(center,mass)]
        return [g*e/z for g,e,z in zip(center,mass,Z)],Z
    pad=max(abs(lam),1/scale)*D('1e-15')
    for _ in range(60):
        left,right=max(ZERO,lam-pad),lam+pad
        lo,_=tilt(left);hi,Z=tilt(right)
        if contrast(lo)>=0 and contrast(hi)<=0:break
        pad*=2
    else:raise AssertionError('could not bracket convex minimum')
    def kl_one(r,g):return r*(r/g).ln()+(ONE-r)*((ONE-r)/(ONE-g)).ln()
    feasible=sum(nn*kl_one(r,g) for nn,r,g in zip(count,hi,center))
    lower=sum(nn*(right*b-z.ln()) for nn,b,z in zip(count,base,Z))
    assert ZERO<=feasible-lower<D('1e-9') and abs(primal.fun*sum(n)-float(feasible))<2.e-8
    return dict(**out,status='positive',kl_to_tie=float(feasible),linf_to_tie=float(distance),
        kl_weak_dual_lower=str(lower),kl_feasible_upper=str(feasible),kl_feasible_gain=str(contrast(hi)),
        primal_slsqp_total_kl=float(primal.fun*sum(n)),lp_linf=float(lp.fun),lp_max_gain_residual=abs(float(v@lp.x[:-1]-target)),
        linf_saturated_rows=sum(nn for point,nn in zip((g if ww>0 else ONE-g for g,ww in zip(center,slope)),count) if point<=distance))


def source_fixtures():
    inputs=json.loads((P/'allocator_fixture.json').read_bytes())['stress'];prices=json.loads((P/'stress.json').read_bytes());out={}
    for src in inputs:
        key=src['id']; reports=prices[key]; g=src['g']; k=src['K']; size=len(g)
        pred={}
        for name in ('allocator','menu'):
            r=reports[name]
            if key=='near_uniform':
                assert reports['allocator']['native_state']=='equal_cap' and reports['menu']['selection']=='casewise'
                # Copies of the identical hourly cap. The radius is independent of their shared float.
                pred[name]=[math.nextafter(float(ONE-D(10)/21 if x>.5 else D(10)/21),.5) for x in g]
            else:
                # Two symmetry classes with q=.5, both moving upward. The single rare hour takes
                # the reported maximum risk, then top-K contains K-1 identical common risks.
                c0=r['largest_risk'];c1=(r['top_k_risk']-c0)/(k-1)
                pred[name]=[.5-.5*math.expm1(-c) for c in [c0]+[c1]*(size-1)]
            a=pred[name]
            assert abs(math.fsum(math.log1p(-p)+math.log(2.) for p in a)-r['all_zero_gain'])<1e-12
            assert abs(math.fsum(math.log(2*p) for p in a)-r['all_one_gain'])<1e-12
            assert abs(-math.fsum(zz*math.log(p)+(1-zz)*math.log1p(-p) for zz,p in zip(g,a))-r['objective_under_g'])<1e-12
        data=list(zip(g,pred['menu'],pred['allocator']));out[key]=radii(data)
        forecast_digest=sha256(np.asarray([pred['menu'],pred['allocator']],dtype='>f8').tobytes()).hexdigest()
        out[key]['reconstructed_menu_allocator_sha256']=forecast_digest
        reference=HERE/'valuation_radius_fixture.json'
        if reference.exists():
            published=json.loads(reference.read_bytes())['cases'][key]
            assert forecast_digest==published['menu_allocator_digest']
            assert abs(out[key]['kl_to_tie']-published['kl_to_tie'])<2e-12
            assert abs(out[key]['linf_to_tie']-published['uniform_to_tie'])<2e-13
        out[key]['gain_under_registered_truth']=math.fsum(t*math.log(a/m)+(1-t)*math.log((1-a)/(1-m)) for t,(_,m,a) in zip(src['truth'],data))
        assert abs(out[key]['gain_under_registered_truth']-(reports['menu']['true_expected_a_loss']-reports['allocator']['true_expected_a_loss']))<1e-12
    assert out['rare_aligned']['kl_to_tie']==out['rare_reversed']['kl_to_tie']
    return out


def tests():
    # One positive weight has a closed-form tie rate; two opposite weights permit direct 1D minimization.
    one=[(.8,.32,.49)];single=radii(one);g,m,a=one[0];y0=math.log((1-m)/(1-a))/math.log(a*(1-m)/(m*(1-a)))
    known=y0*math.log(y0/g)+(1-y0)*math.log((1-y0)/(1-g))
    assert abs(single['kl_to_tie']-known)<2e-14 and abs(single['linf_to_tie']-abs(y0-g))<2e-14
    mix=[(.8,.5,.67),(.18,.5,.34)];checked=radii(mix)
    from scipy.optimize import minimize_scalar
    gs,ms,aa=np.array(mix).T;intercept=np.log((1-aa)/(1-ms)).sum();ww=logit(aa)-logit(ms)
    def point(x):return np.array([x,(-intercept-ww[0]*x)/ww[1]])
    def value(x):
        r=point(x)
        return np.sum(kl_div(r,gs)+kl_div(1-r,1-gs)) if np.all((r>=0)&(r<=1)) else math.inf
    other=minimize_scalar(value,bounds=(0,1),method='bounded',options={'xatol':1e-14})
    assert other.success and abs(other.fun-checked['kl_to_tie'])<2e-13
    assert radii([(.3,.7,.7)])['status']=='identical' and radii([(.1,.7,.8)])['status']=='nonpositive at center'
    clipped=radii([(.01,.2,.3),(.99,.2,.3)])
    point=math.log(.8/.7)/math.log(12/7)
    assert clipped['linf_saturated_rows']==1 and abs(clipped['linf_to_tie']-(.99-2*point))<2e-14
    return dict(one_hour_analytic_kl=known,one_hour_analytic_linf=abs(y0-g),mixed_sign_line_minimum_KL=float(other.fun),mixed_sign=checked,
                box_saturation_example=clipped)


def sha(path):return sha256(path.read_bytes()).hexdigest()


def field():
    receipt=FIELD/'allocation_receipt.json'
    if not receipt.is_file():
        return dict(status='awaiting_sealed_forecasts',required='evaluation/broadway_2019/allocation_receipt.json and its allocated.csv.gz and allocation_issues.jsonl.gz')
    rec=json.loads(receipt.read_bytes()); assert rec['status']=='passed'
    allocated,ledger=FIELD/'allocated.csv.gz',FIELD/'allocation_issues.jsonl.gz'
    ns=NATIVE/'panels.csv.gz'; cs=NATIVE/'commitments.jsonl.gz'
    files={p.name:sha(p) for p in [allocated,ledger,receipt,ns,cs]}
    assert all(files[p.name]==rec['sha256'][p.name] for p in [allocated,ledger])
    assert files[ns.name]==rec['native_panel_sha256'] and files[cs.name]==rec['native_commitments_sha256']
    with gzip.open(ledger,'rt') as f:refs={(r['block'],r['arm']):r for r in map(json.loads,f) if r['clock']=='delayed'}
    with gzip.open(cs,'rt') as f:native_refs={r['block']:r['sha256']['domain_direct'] for r in map(json.loads,f) if r['kind']=='issue' and r['clock']=='delayed'}
    keys=['clock','scenario','phase','block','timestamp','issue_time','month','cell'];data=[];seen=[]
    with gzip.open(allocated,'rt') as f,gzip.open(ns,'rt') as h:
        for (clock,block), raw in groupby(zip(csv.DictReader(f),csv.DictReader(h),strict=True),key=lambda z:(z[0]['clock'],int(z[0]['block']))):
            if clock!='delayed':break
            if block<24:continue
            pairs=list(raw);aa,nn=zip(*pairs);seen.append(block)
            assert all(all(a[k]==b[k] for k in keys) and a['phase']=='scored' for a,b in pairs)
            vals={}
            for arm,rows,ref in [('allocator',aa,refs[block,'allocator']['sha256']),('menu',aa,refs[block,'menu']['sha256']),('domain_direct',nn,native_refs[block])]:
                joint=np.asarray([[r[f'p_{arm}_{s}'] for s in ('00','10','01','11')] for r in rows],dtype='>f8');marg=np.asarray([r['m_'+arm] for r in rows],dtype='>f8')
                assert sha256(joint.tobytes()+marg.tobytes()).hexdigest()==ref
                vals[arm]=marg.tolist()
            data.extend(zip(*(vals[name] for name in ['domain_direct','menu','allocator'])))
    assert seen==list(range(24,48)) and len(data)==17540
    return dict(source_sha256=files,verified_joint_and_marginal_commitments=3*len(seen),primary=radii(data))


if __name__=='__main__':
    p=Path(__file__);report=dict(script_sha256=sha(p),source_sha256={k:sha(P/k) for k in ['allocator_fixture.json','stress.json']},
                              mathematical_checks=tests(),fixtures=source_fixtures(),broadway_2019_delayed=field())
    p.with_suffix('.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
