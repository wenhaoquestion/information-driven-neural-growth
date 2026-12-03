"""Actual issue scores, paired uncertainty and endpoint support on every registered path."""
import csv
import json
from collections import defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np

HERE=Path(__file__).resolve().parent
OUT=HERE/'results'
LAWS=('replace','persist','reverse','pulse','weak')
MODES=('base','warm_anchor','bank','empty_h8','reference','proposal','half','protected_small',
       'protected','protected_large','no_reinvest','bayes')
WRAPS=MODES[6:]
BUDGETS={'protected_small':.64,'protected':3.2,'protected_large':12.8,'no_reinvest':3.2}
ARMS=(*MODES,'truth')
PRIORITY=('protected','reference','proposal','half','protected_small','protected_large','no_reinvest','bayes',
          'empty_h8','bank','warm_anchor','base','truth')
WINDOWS={'full':(24,216),'stable':(24,56),'changed':(56,216),'early':(56,72),'late':(72,216)}
SEEDS=range(91800,91824)
DELTAS=np.array([-1.,-.5,.5,1.])
LABELS={'base':'Base q','warm_anchor':'Fixed warm pair','bank':'Fixed structural bank','empty_h8':'Empty-start fitted H=8',
        'reference':'Fixed warm fitted reference','proposal':'Unrestricted warm-start proposal','half':'Fixed half mixture',
        'protected_small':'Protected B=0.64','protected':'Protected B=3.2','protected_large':'Protected B=12.8',
        'no_reinvest':'B=3.2, gains discarded','bayes':'Bayesian lane mixture','truth':'Generating probability'}
TITLES=('Replacement','Persistent','Sign reversal','16-block replacement','Weak emergence')


def write(name,rows):
    with (OUT/name).open('w',newline='') as f:
        wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)


def estimate(values,tol=1e-8):
    v=np.asarray(values,float);m=float(v.mean());h=1.96*v.std(ddof=1)/np.sqrt(len(v))
    return dict(n=len(v),mean=m,lo=m-h,hi=m+h,lower=int((v< -tol).sum()),tied=int((abs(v)<=tol).sum()),higher=int((v>tol).sum()))


def xent(p,y):
    return -(y*np.log(p)+(1.-y)*np.log1p(-p))


def one_case(law,seed,meta,get,score_rows,compare,groups,service,contribution):
    theta,y,valid=(get(k) for k in ('true_probabilities','labels','valid'))
    t,c,a=(get(k) for k in ('residual_tuple_ids','residual_coefficients','anchor_ids'))
    trueid,truec=get('true_residual_tuple_ids'),get('true_residual_coefficients')
    p=get('probabilities');p=np.concatenate([p,np.broadcast_to(theta,(2,1,*theta.shape))],axis=1)
    obs=xent(p,y)*valid;risk=xent(p,theta)*valid;per={}
    for ci,d in enumerate((2,1)):
        r,prop=p[ci,4],p[ci,5]
        same_state=(t[ci,4]==t[ci,5])&(c[ci,4]==c[ci,5])&(a[ci,4]==a[ci,5])
        rmatch=t[ci,4]==trueid;pmatch=t[ci,5]==trueid
        for phase,(lo,hi) in WINDOWS.items():
            sl=slice(lo,hi);n=valid[sl].sum(axis=1);den=int(n.sum())
            l=obs[ci,:,sl].sum(axis=(1,2));e=risk[ci,:,sl].sum(axis=(1,2));per[ci,phase]=(l,e)
            for i,m in enumerate(ARMS):
                key=dict(law=law,seed=seed,delay=d,window=phase,policy=m)
                score_rows.append(dict(**key,cases=den,observed_loss=l[i],expected_loss=e[i],
                    observed_per_case=l[i]/den,expected_per_case=e[i]/den,
                    realized_regret=l[i]-l[-1],expected_regret=e[i]-e[-1]))
                if i<6 and m!='bank':
                    residual=t[ci,i,sl];coef=c[ci,i,sl];anchor=a[ci,i,sl];goal=trueid[sl];amp=truec[sl]
                    use=residual!=0;matches=residual==goal;active=goal!=0;abc_id,def_id=meta['abc_tuple_id'],meta['def_tuple_id']
                    delta=coef*(residual==abc_id)-amp*(goal==abc_id)
                    deldef=coef*(residual==def_id)-amp*(goal==def_id)
                    # Squared L2 distance of distinct Walsh monomials. The residual is always a triple.
                    beta=DELTAS[np.maximum(anchor-1,0)%4]*(anchor>0)
                    physical=np.where(anchor>0,1+(anchor-1)//4,0);upair=1+(meta['U']-1)//4
                    cube=beta*beta+1-2*beta*(physical==upair)+coef*coef+amp*amp-2*coef*amp*matches
                    first=np.flatnonzero(matches);starts=np.flatnonzero(np.diff(np.r_[False,matches,False].astype(int))==1)
                    stops=np.flatnonzero(np.diff(np.r_[False,matches,False].astype(int))==-1)
                    service.append(dict(**key,denominator=den,anchor_id=int(anchor[0]),warm_anchor_correct=int(anchor[0]==meta['U']),
                        initial_issue_tuple=int(t[ci,i,24]),initial_issue_coef=float(c[ci,i,24]),
                        target_matched_cases=int(n@matches),true_nonempty_served_cases=int(n@(matches&active)),
                        missed_nonempty_target_cases=int(n@(active&~matches)),false_residual_cases=int(n@(use&~matches)),
                        wrong_sign_cases=int(n@(active&matches&(np.sign(coef)!=np.sign(amp)))),
                        first_match_lag=int(first[0]) if len(first) else None,censored=int(not len(first)),
                        end_matched=int(matches[-1]),match_episodes=len(starts),
                        first_match_duration=int(stops[0]-starts[0]) if len(starts) else 0,
                        longest_match_duration=int(max(stops-starts,default=0)),
                        mean_abs_ABC_error=float(n@abs(delta)/den),mean_abs_DEF_error=float(n@abs(deldef)/den),
                        mean_squared_full_cube_logit_error=float(n@np.maximum(0,cube)/den)))
            for aa,bb in combinations(PRIORITY,2):
                i,j=ARMS.index(aa),ARMS.index(bb)
                row=dict(law=law,seed=seed,delay=d,window=phase,left=aa,right=bb,observed=l[i]-l[j],expected=e[i]-e[j])
                compare.append(row);groups[law,d,phase,aa,bb].append(row)
            for mi,m in enumerate(MODES[5:],start=5):
                obs_gain=obs[ci,4,sl]-obs[ci,mi,sl];exp_gain=risk[ci,4,sl]-risk[ci,mi,sl]
                rp=r[sl];pp=prop[sl]
                masks={'proposal_above':pp>rp,'proposal_below':pp<rp,'equal_probability':pp==rp,
                       'equal_function':same_state[sl,None],'different_function':~same_state[sl,None],
                       'both_match_target':(rmatch&pmatch)[sl,None],'reference_only_matches':(rmatch&~pmatch)[sl,None],
                       'proposal_only_matches':(~rmatch&pmatch)[sl,None],'neither_matches':(~rmatch&~pmatch)[sl,None]}
                for name,mask in masks.items():
                    keep=valid[sl]&mask
                    contribution.append(dict(law=law,seed=seed,delay=d,window=phase,policy=m,partition=name,
                            cases=int(keep.sum()),observed_gain=float(obs_gain[keep].sum()),expected_gain=float(exp_gain[keep].sum())))
    for w in WINDOWS:
        l,e=per[0,w];ll,ee=per[1,w]
        for j,m in enumerate(ARMS):
            row=dict(law=law,seed=seed,delay='2-minus-1',window=w,left=m,right=m,observed=l[j]-ll[j],expected=e[j]-ee[j])
            compare.append(row);groups[law,row['delay'],w,m,m].append(row)


def main():
    manifest=json.loads((OUT/'controlled.json').read_text())
    scores=[];contrasts=[];groups=defaultdict(list);service=[];parts=[]
    for law in LAWS:
        with np.load(OUT/f'{law}.npz') as pack:
            for seed,meta in zip(SEEDS,manifest['conditions'][law]['seeds'],strict=True):
                one_case(law,seed,meta,lambda k:pack[f'seed_{seed}_{k}'],scores,contrasts,groups,service,parts)
    summary=[]
    for (law,d,w,a,b),rows in groups.items():
        assert len(rows)==24
        for k in ('observed','expected'):
            summary.append(dict(law=law,delay=d,window=w,left=a,right=b,metric=k,**estimate([r[k] for r in rows])))
    write('seed_scores.csv',scores);write('seed_contrasts.csv',contrasts);write('paired_intervals.csv',summary)
    write('endpoint_service.csv',service);write('gain_support.csv',parts)
    print(len(scores),'scores;',len(contrasts),'seed contrasts;',len(parts),'gain partitions')


if __name__=='__main__':main()
