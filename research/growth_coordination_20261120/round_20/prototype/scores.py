"""Generate original schedules, hour-level attributions, and complete-window loss and utility comparisons."""
from collections import defaultdict
import csv
import gzip
import json
import zipfile

import numpy as np

from analysis_common import *


def losses(probs,theta,state):
    # Fitted objectives respectively price the true four-way outcome, its discordant direction and two binary marginals.
    logp=-np.log(probs);disc=(state==1)|(state==2);disc_prob=theta[...,1]+theta[...,2]
    obs_joint=np.take_along_axis(logp,np.broadcast_to(state,probs.shape[:-1])[...,None],axis=-1)[...,0]
    cond=probs[...,1:3]/probs[...,1:3].sum(axis=-1,keepdims=True)
    ifnot=-np.log(cond)
    obs_cond=np.where(state==1,ifnot[...,0],np.where(state==2,ifnot[...,1],0.))
    mar=marginals(probs);actual=np.stack(((state==1)|(state==3),(state==2)|(state==3)),axis=-1);target=marginals(theta)
    marr=-np.where(actual,np.log(mar),np.log1p(-mar)).mean(axis=-1)
    exp_marr=-(target*np.log(mar)+(1.-target)*np.log1p(-mar)).mean(axis=-1)
    return {'joint':obs_joint,'conditional':obs_cond,'marginal':marr,'expected_joint':(theta*logp).sum(axis=-1),
            'expected_conditional':(theta[...,1:3]*ifnot).sum(axis=-1),'expected_marginal':exp_marr},disc,disc_prob


def coarsened_loss(probs,readings,state):
    north,south=readings[...,0],readings[...,1]
    mar=marginals(probs);joint=np.take_along_axis(probs,np.broadcast_to(state,probs.shape[:-1])[...,None],axis=-1)[...,0]
    pn=np.where(north==1,mar[...,0],1-mar[...,0]);ps=np.where(south==1,mar[...,1],1-mar[...,1])
    mass=np.where(north>=0,np.where(south>=0,joint,pn),np.where(south>=0,ps,1.))
    return -np.log(mass)


def select_values(values,take):
    fl=values.reshape(values.shape[:-2]+(128,))
    return np.take_along_axis(np.broadcast_to(fl,take.shape[:-1]+(128,)),take,axis=-1)


def schedule_arrays(probs,theta,state,ranks):
    ids,ties=issue_choices(probs,ranks)
    obs=np.stack((state==1,state==2),axis=-1);busy=np.stack(((state==1)|(state==3),(state==2)|(state==3)),axis=-1)
    data={}
    for name,ex,bu in [('hits',obs,busy),('expected_hits',theta[...,1:3],marginals(theta)),('selected_probability',probs[...,1:3],marginals(probs))]:
        data[name]=np.stack([select_values(val,ids[:,:,idx]) for idx,val in enumerate((ex,ex,bu))],axis=2)
    state_sel=np.take_along_axis(np.broadcast_to(state,ids.shape[:-1]+(64,)),ids//2,axis=-1)
    # Per chosen assignment classify the counterpart or own-direction actual state.
    own=np.where(ids%2==0,state_sel==1,state_sel==2)
    other=np.where(ids%2==0,state_sel==2,state_sel==1)
    # Pair each directed assignment to the complete-only growing tree choice within the same hour.
    root=MODES.index('cc')
    key=ids[:,root:root+1,:,:,:,None];same=(ids[...,None,:]==key);samehour=ids[...,None,:]//2==key//2
    # Ref-slot axis precedes own-slot axis. Assignments are unique within physical hour.
    share= samehour.any(axis=-2);exact=same.any(axis=-2);rshare=samehour.any(axis=-1)
    def gather_ref(v):
        ref=v[:,root:root+1]
        return (samehour*ref[...,None]).sum(axis=-2)
    details=dict(north=ids%2==0,exclusive_ok=own,opposite_only=other,both_busy=state_sel==3,both_quiet=state_sel==0,
        common_hour=share,common_assignment=exact,flipped_direction=share&~exact,
        different_selected_hours=~share)
    for name in ('hits','expected_hits'):
        v=data[name].astype(float);rootv=np.broadcast_to(v[:,root:root+1],v.shape)
        per=dict(shared_switch=np.where(share,v-gather_ref(v),0.),added_hour=np.where(share,0.,v),
                 removed_hour=np.where(rshare,0.,rootv))
        assert np.allclose((v-rootv).sum(axis=-1),(per['shared_switch']+per['added_hour']-per['removed_hour']).sum(axis=-1),atol=1e-12)
        details.update({f'{name}_{k}':vv for k,vv in per.items()})
    data['assignments']=ids
    ties_dir=(probs[...,1]==probs[...,2]).sum(axis=-1)
    busy_p=marginals(probs);ties_busy=(busy_p[...,0]==busy_p[...,1]).sum(axis=-1)
    dir_ties=np.stack((ties_dir,ties_dir,ties_busy),axis=2)
    return data,{**details,**{k:data[k] for k in ('hits','expected_hits')}},ties,dir_ties


def one(law,scenario,seed,pack,rank,archive,scorerows,actions,contrasts,groups):
    get=lambda k:pack[f'seed_{seed}_{k}']
    probs=get('probabilities')[:,:,24:];theta=get('true_probabilities')[24:];state=get('label_states')[24:].astype(np.intp)
    assert np.all(get('native_valid')) and probs.shape==(2,len(MODES),192,64,4)
    ll,disc,qdisc=losses(probs,theta,state)
    readings=get('released_labels')[24:]
    ll['coarsened']=coarsened_loss(probs,readings,state)
    data,decision,bound_ties,dir_ties=schedule_arrays(probs,theta,state,rank)
    for k,arr in data.items():
        with archive.open(f'{law}_{scenario}_{seed}_{k}.npy','w',force_zip64=True) as raw:np.lib.format.write_array(raw,arr,allow_pickle=False)
    def contrast(law,seed,d,window,a,b,v,u):
        dif=v-u
        for met,n in zip(metric_names,dif):
            observed=not met.startswith('expected_') and not met.endswith('_expected_hits')
            contrasts.writerow((law,scenario,seed,d,window,a,b,met,n,n if observed else None,n if observed else None))
        groups[law,scenario,d,window,a,b].append(dif)
    for window,(lo,hi) in WINDOWS.items():
        sl=slice(lo-24,hi-24);hours=(hi-lo)*64;ds=int(disc[sl].sum());feedback_complete=np.all(readings[sl]>=0,axis=-1);dp=float(qdisc[sl].sum());per={}
        freq=np.bincount(state[sl].ravel(),minlength=4)
        sums={k:v[:,:,sl].sum(axis=(-1,-2)) for k,v in ll.items()}
        acts={k:v[:,:,:,sl].sum(axis=(-1,-2)) for k,v in decision.items()}
        omax=np.minimum(6,disc[sl].sum(axis=-1)).sum()
        bmax=np.minimum(6,(state[sl]!=0).sum(axis=-1)).sum()
        for ci,d in enumerate(CLOCKS):
            for mi,m in enumerate(MODES):
                key=dict(law=law,scenario=scenario,seed=seed,delay=d,window=window,policy=m)
                metrics={k:float(arr[ci,mi]) for k,arr in sums.items()}
                scorerows.append(dict(**key,hours=hours,assessment_complete=hours,feedback_complete=int(feedback_complete.sum()),feedback_discordant=int((feedback_complete&disc[sl]).sum()),feedback_any=int((readings[sl]>=0).any(axis=-1).sum()),quiet=int(freq[0]),north_only=int(freq[1]),south_only=int(freq[2]),both=int(freq[3]),
                    discordant=ds,expected_discordant=dp,**metrics,
                    **{k+'_per_hour':v/hours for k,v in metrics.items()},
                    conditional_per_discordant=metrics['conditional']/ds if ds else None,
                    expected_conditional_per_discordant=metrics['expected_conditional']/dp if dp else None,
                    coarsened_per_observed=metrics['coarsened']/max(1,(readings[sl]>=0).any(axis=-1).sum())))
                for j,s in enumerate(SCHEDULES):
                    col={k:v[ci,mi,j].item() for k,v in acts.items()}
                    # Base-hours also reports maximum on its restricted original slot set.
                    maxhit=omax if j!=2 else bmax
                    if j==1:
                        hr=data['assignments'][ci,mi,j,sl]//2
                        maxhit=np.take_along_axis(disc[sl],hr,axis=-1).sum()
                    actions.append(dict(**key,schedule=s,slots=(hi-lo)*6,**col,hindsight_hits=int(maxhit),
                        direction_ties=int(dir_ties[ci,mi,j,sl].sum()),cutoff_tied_panels=int(bound_ties[ci,mi,j,sl].sum())))
                    for k in ('hits','expected_hits'):metrics[s+'_'+k]=col[k]
                metric_names=list(metrics)
                per[d,m]=np.array(list(metrics.values()))
        all_pairs(per,law,seed,window,contrast)
    return metric_names


def main():
    rank=tie_ranks();scores=[];actions=[];groups=defaultdict(list)
    with zipfile.ZipFile(OUT/'issued_schedules.npz','w',compression=zipfile.ZIP_DEFLATED,compresslevel=4) as archive,gzip.open(OUT/'seed_contrasts.csv.gz','wt',newline='') as f:
        wr=csv.writer(f);wr.writerow(('law','scenario','seed','delay','window','left','right','metric','difference','completion_low','completion_high'))
        for law in LAWS:
            for scenario in SCENARIOS:
                with np.load(OUT/f'{law}_{scenario}.npz',allow_pickle=False) as pack:
                    for s in SEEDS:metrics=one(law,scenario,s,pack,rank,archive,scores,actions,wr,groups)
    summary=[]
    for (law,scenario,d,w,a,b),rows in groups.items():
        arr=np.array(rows);assert len(arr)==24
        for j,met in enumerate(metrics):summary.append(dict(law=law,scenario=scenario,delay=d,window=w,left=a,right=b,metric=met,**estimate(arr[:,j])))
    write(OUT/'seed_scores.csv',scores);write(OUT/'seed_decisions.csv',actions);write(OUT/'paired_intervals.csv',summary)
    print('scored',len(scores),'loss rows,',len(actions),'decision rows,',len(summary),'paired interval rows')


if __name__=='__main__':main()
