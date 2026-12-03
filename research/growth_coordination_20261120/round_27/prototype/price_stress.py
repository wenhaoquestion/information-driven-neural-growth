"""Measure every registered stress fixture without opening cohort files."""
import json
import math
from pathlib import Path
from statistics import median
import sys
import time
import numpy as np
from allocator_oracle import check,price,both_losses,independent_solve,EPS
from allocator import allocate,menu,oracle
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parents[1]/'round_26/prototype'))
from transform import issue_arm
def calls(src):
    q,g,t=(np.array(src[k]) for k in ('q','g','truth'));k=src['K']
    js=np.stack((.5*(1-q),.5*q,.5*(1-q),.5*q),axis=-1)
    fns={key:(lambda key=key:issue_arm(key,q,g,joint=js)) for key in ('uniform','casewise','common_hour','common_subset')}
    fns.update(menu=lambda:menu(q,g,joint=js),allocator=lambda:allocate(q,g,joint=js),forced_general=lambda:allocate(q,g,joint=js,force_general=True),oracle=lambda:oracle(q,g,t,joint=js))
    outs={};timing={}
    for index in range(13):
        ordering=list(fns) if index%2==0 else list(reversed(fns))
        for name in ordering:
            start=time.perf_counter_ns();cpu=time.process_time_ns();v=fns[name]();dt=time.process_time_ns()-cpu;dw=time.perf_counter_ns()-start
            if index:timing.setdefault(name,[]).append((dw,dt))
            outs[name]=v
    native={'bank':q,'grown':g,**{nm:v.a_probabilities for nm,v in outs.items()}};result={}
    for nm,p in native.items():
        z,o=both_losses(q,p);h=np.maximum(z,o);j=np.argsort(-h,kind='stable');truth_score=price(p,t);self_score=price(p,g)
        r=dict(top_k_risk=float(sum(h[j[:k]])),allowed=k*EPS,largest_risk=float(max(h)),all_zero_gain=float(-z.sum()),all_one_gain=float(-o.sum()),
            objective_under_g=self_score,true_expected_a_loss=truth_score,true_gain_over_bank=price(q,t)-truth_score,
            true_quiet_gain=-float(np.dot(1-t,z)),true_busy_gain=-float(np.dot(t,o)),native_state='reference' if nm in ('bank','grown') else getattr(outs[nm],'path',nm))
        if nm in ('oracle','allocator','forced_general'):
            val=t if nm=='oracle' else g;v=outs[nm];r['independent_gap']=check(q,g,val,p,k,v.certificate['dual_lambda'])[0]
            other=independent_solve(q,g,val,k);r['separate_objective_abs_difference']=abs(price(other,val)-price(p,val))
            r['reported_gap']=v.gap_bound;r['emitted_repair_cost']=v.certificate['repair_objective_cost'];r['iterations']=v.certificate['iterations']
        if nm in timing:
            r['median_wall_us']=median(z[0] for z in timing[nm])/1e3;r['median_cpu_us']=median(z[1] for z in timing[nm])/1e3
        result[nm]=r
    result['menu']['selection']=outs['menu'].menu_choice
    return result
def main():
    panels=json.loads((HERE/'allocator_fixture.json').read_text())['stress'];rr={z['id']:calls(z) for z in panels}
    (HERE/'stress.json').write_text(json.dumps(rr,indent=2)+'\n')
    text=['# Three registered allocation stress panels','',
        'Each panel contains 64 intended cases with bank probability 0.5 and a six-hour budget of 0.292741 nats. Gains below are bank loss minus policy loss, summed over the whole panel. The all-zero and all-one columns price two possible label vectors; the true column averages losses with the predeclared generating probabilities. All costs use the actual issued floats.','']
    for nm in rr:
        text.extend(['## '+nm.replace('_',' ').capitalize(),'','| Policy | Top-six risk | Largest hourly risk | Self-valued loss | True expected loss | True gain | All-zero gain | All-one gain | Median CPU µs |','|---|---:|---:|---:|---:|---:|---:|---:|---:|'])
        result=rr[nm]
        for mode,r in result.items():
            text.append('| '+mode+' | '+' | '.join(f"{r[key]:.6f}" for key in ('top_k_risk','largest_risk','objective_under_g','true_expected_a_loss','true_gain_over_bank','all_zero_gain','all_one_gain'))+' | '+(f"{r['median_cpu_us']:.1f}" if 'median_cpu_us' in r else '—')+' |')
        a=result['allocator'];u=result['forced_general'];m=result['menu'];oracle=result['oracle']
        text.extend(['',f"The menu chose {m['selection']}. Default allocation used {a['native_state']} in {a['median_wall_us']:.1f} µs median elapsed, and forcing the general procedure used {u['median_wall_us']:.1f} µs. Their self-valued losses differ by {abs(a['objective_under_g']-u['objective_under_g']):.3g} nats. The independently bounded default and oracle excesses are at most {a['independent_gap']:.3g} and {oracle['independent_gap']:.3g} nats per issue.",''])
    text+=['The benchmark warms every implementation once and records twelve interleaved calls per policy, alternating order on successive repetitions. Costs include the native joint lift, repair and certificate. Each objective uses all 64 intended rows; these fixtures are analytic examples. [Full precision and repair costs](stress.json) · [Registered inputs](allocator_fixture.json)']
    (HERE/'stress.md').write_text('\n'.join(text)+'\n')
if __name__=='__main__':main()
