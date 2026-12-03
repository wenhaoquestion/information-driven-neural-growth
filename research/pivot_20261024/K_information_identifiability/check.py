#!/usr/bin/env python3
"""One finite exact-rational check of K1; no training or floating tanh."""
import os
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[key]='1'
from fractions import Fraction as F
from pathlib import Path
import datetime
import fcntl
import hashlib
import json
import signal
import sys
import time

HERE=Path(__file__).resolve().parent
PIVOT=HERE.parent
ROOT=HERE.parents[2]
OUT={'checks':[]}

def control():
    for p in (ROOT/'STOP.json',ROOT/'research/STOP.json',PIVOT/'STOP.json',ROOT/'research/continuous_20261012/STOP.json'):
        if p.exists():raise RuntimeError('STOP present: '+str(p))
    state=json.loads((PIVOT/'THREADS.json').read_text())
    if state.get('current_plan')!='CONTINUE05_INFORMATION_IDENTIFIABILITY_ZH.md':raise RuntimeError('Current plan changed')
    if state.get('state') in ('paused','stopped','stop_requested','pause_requested'):raise RuntimeError('Coordinator paused/stopped')
    for w in state['workers']:
        if w['role']=='D_information_value':
            if w.get('task_id')!='P09-K1-INFORMATION-IDENTIFIABILITY':raise RuntimeError('Task changed')
            if w.get('state') in ('paused','stopped','stop_requested','pause_requested'):raise RuntimeError('Worker paused/stopped')
    return state

def record(name,passed,witness):
    OUT['checks'].append({'name':name,'passed':bool(passed),'witness':witness})
    if not passed:raise AssertionError(name)
def dot(a,b):return sum((x*y for x,y in zip(a,b)),F(0))
def odd(v):return [-v[2],-v[1],-v[0],v[0],v[1],v[2]]
def mean(v):return sum(v,F(0))/len(v)
def risk(f,y):return mean([(a-b)**2 for a,b in zip(f,y)])/2
def multiple(t,n):
    value=F(0)
    for _ in range(n):value=(value+t)/(1+value*t)
    return value
def vector(v):return [str(x) for x in v]

def check():
    h=[multiple(F(1,2),x) for x in (1,2,3)]
    d=[F(x)*(1-t*t) for x,t in zip((1,2,3),h)]
    q=[-2*x*x*t*(1-t*t) for x,t in zip((1,2,3),h)]
    n=[F(69),F(-100),F(49)]
    minor=h[0]*d[1]-h[1]*d[0]
    kappa=dot(q,n)/dot(n,n);r=[kappa*v for v in n]
    Q=dot(r,q)/3;rr=dot(r,r)/3
    record('exact_hidden_values',h==[F(1,2),F(4,5),F(13,14)],vector(h))
    record('h_d_independent',minor==F(-6,25),str(minor))
    record('orthogonal_vector',dot(n,h)==0 and dot(n,d)==0,{'n_h':str(dot(n,h)),'n_d':str(dot(n,d))})
    record('q_not_in_span',dot(n,q)==F(2304,35),{'n_q':str(dot(n,q)),'n_norm2':str(dot(n,n))})
    record('residual_coefficient',kappa==F(1152,300335),str(kappa))
    record('projection_residual',dot(r,h)==0 and dot(r,d)==0 and dot([a-b for a,b in zip(q,r)],n)==0,
           {'r':vector(r),'q':vector(q),'d':vector(d)})
    record('positive_Q',Q==rr and Q==F(884736,10511725) and Q>F(2,25),{'Q':str(Q),'norm2':str(rr)})
    record('uniform_residual_bound',max(abs(v) for v in r)<F(2,5),str(max(abs(v) for v in r)))
    hh,dd,qq,rr6=map(odd,(h,d,q,r))
    f=[2*t for t in hh];y=[a-b for a,b in zip(f,rr6)]
    record('six_distinct_labels',len(set(y))==6,vector(y))
    for name,weights in [('positive',(F(1),F(1))),('signed',(F(-1),F(3)))]:
        pred=[(weights[0]+weights[1])*t for t in hh]
        residual=[a-b for a,b in zip(pred,y)]
        gradients=[mean([e*t for e,t in zip(residual,hh)])]*2
        gradients += [a*mean([e*t for e,t in zip(residual,dd)]) for a in weights]
        record(name+'_same_predictions',pred==f,vector(pred))
        record(name+'_stationary',gradients==[F(0)]*4,vector(gradients))
    gram=[[mean([a*b for a,b in zip(u,v)]) for v in (hh,dd)] for u in (hh,dd)]
    determinant=gram[0][0]*gram[1][1]-gram[0][1]**2
    record('gram_positive',determinant>0,{'gram':[[str(v) for v in row] for row in gram],'determinant':str(determinant)})
    # Direction order: (delta_a1,delta_a2,delta_w1,delta_w2).
    def hessian_form(a,u):
        B=u[0]+u[1];D=a[0]*u[2]+a[1]*u[3]
        first=mean([(B*t+D*s)**2 for t,s in zip(hh,dd)])
        return first+Q*(a[0]*u[2]**2+a[1]*u[3]**2)
    negative=hessian_form((-1,3),(0,0,3,1));positive=hessian_form((1,1),(0,0,1,-1))
    record('ordinary_width2_negative_direction',negative==-6*Q and negative<0,str(negative))
    record('positive_point_split_direction',positive==2*Q and positive>0,str(positive))
    record('outgoing_redistribution_flat',hessian_form((-1,3),(1,-1,0,0))==0,'0')
    fourth_moment=mean([F(x)**4 for x in (-3,-2,-1,1,2,3)])
    K=F(80,24)*F(2,5)*fourth_moment+fourth_moment/2
    record('uniform_risk_remainder_constant',K==F(539,9) and K<60,str(K))
    record('finite_interval_certificate',Q/2-F(60,40**2)>F(1,400),
           {'epsilon_max':'1/40','lower_bound_of_Delta_over_epsilon2':str(Q/2-F(60,40**2))})
    s=F(1,100);eps_upper=s/(1-s*s)
    record('chosen_epsilon_in_interval',eps_upper<F(1,40),{'epsilon':'atanh(1/100)','analytic_upper_bound':str(eps_upper)})
    tplus=(F(1,2)+s)/(1+F(1,2)*s);tminus=(F(1,2)-s)/(1-F(1,2)*s)
    hp=odd([multiple(tplus,x) for x in (1,2,3)])
    hm=odd([multiple(tminus,x) for x in (1,2,3)])
    baseline=risk(f,y)
    finite={}
    for name,weights in [('positive',(F(1),F(1))),('signed',(F(-1),F(3)))]:
        pred=[weights[0]*(p+m)/2+weights[1]*old for p,m,old in zip(hp,hm,hh)]
        after=risk(pred,y);delta=after-baseline
        finite[name]={'outgoing_before':vector(weights),'outgoing_after':vector([weights[0]/2,weights[0]/2,weights[1]]),
                      'predictions_after':vector(pred),'risk_after':str(after),'risk_change':str(delta),'second_order_coefficient':str(weights[0]*Q/2)}
        record(name+'_finite_split_sign',delta>0 if name=='positive' else delta<0,str(delta))
    OUT['exact_construction']={'positive_support':[1,2,3],'h':vector(h),'d':vector(d),'q':vector(q),'n':vector(n),
      'r':vector(r),'kappa':str(kappa),'Q':str(Q),'Y_on_full_support':vector(y),'parent_half_mse':str(baseline),
      'support':[-3,-2,-1,1,2,3],'probability_each':'1/6','w':'atanh(1/2)','epsilon_check':'atanh(1/100)',
      'tanh_w_plus_epsilon':str(tplus),'tanh_w_minus_epsilon':str(tminus),'finite_split':finite}

def main():
    if (HERE/'check_results.json').exists():raise RuntimeError('Unique finite check already recorded; refuse rerun')
    state=control();lock=open(PIVOT/'TRAINING.lock','a+')
    try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BlockingIOError:print('lock_busy; finite check not started');return 75
    start=time.perf_counter();failure=None
    def alarm(*_):raise TimeoutError('K1 finite arithmetic30s ceiling')
    signal.signal(signal.SIGALRM,alarm);signal.setitimer(signal.ITIMER_REAL,30)
    try:control();check()
    except BaseException as exc:failure={'type':type(exc).__name__,'message':str(exc)}
    finally:
        signal.setitimer(signal.ITIMER_REAL,0);elapsed=time.perf_counter()-start
        fcntl.flock(lock,fcntl.LOCK_UN);lock.close()
    OUT['metadata']={'status':'failed' if failure else 'completed','failure':failure,'arithmetic':'stdlib fractions.Fraction; no floating scientific arithmetic',
      'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'numerical_seconds':elapsed,'python':sys.version,'executable':sys.executable,
      'code_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'protocol_sha256':hashlib.sha256((HERE/'protocol.md').read_bytes()).hexdigest(),
      'initial_control':state,'command':sys.argv,'thread_env':{k:os.environ[k] for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS')}}
    (HERE/'check_results.json').write_text(json.dumps(OUT,indent=2)+'\n')
    wall=time.perf_counter()-start
    (HERE/'execution.json').write_text(json.dumps({'numerical_seconds':elapsed,'wall_including_serialization_seconds':wall,'failure':failure,'finite_scientific_runs':1},indent=2)+'\n')
    print(json.dumps({'status':OUT['metadata']['status'],'checks':len(OUT['checks']),'numerical_seconds':elapsed,'wall_seconds':wall,'failure':failure}))
    return 1 if failure else 0

if __name__=='__main__':sys.exit(main())
