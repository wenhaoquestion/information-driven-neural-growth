"""Reconstruct native expert posteriors from a four-release cell table and price the archived bank independently."""
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
from time import perf_counter,process_time
import resource
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from inputs import load_inputs

HERE=Path(__file__).resolve().parent
OLD=HERE.parents[2]/"round_23/evaluation"
F={"fremont":("fremont_bridge_sb","fremont_bridge_nb"),"thomas":("pedestrian_northbound","pedestrian_southbound")}
digest=lambda z:hashlib.sha256(z).hexdigest()
hash64=lambda a:digest(np.array(a,order="C",dtype=">f8").tobytes())
OFFSETS=np.array([-1.5,-1.,-.5,-.25,-.125,0.,.125,.25,.5,1.,1.5])
RANGE=np.arange(72);HH,DD=divmod(RANGE,3)
CATEGORIES=np.column_stack((HH[:,None]>=np.arange(1,24),DD==0,DD==1,DD==2))


def check(site,clock):
    delay={"delayed":2,"prompt":1}[clock];directions=F[site];d=OLD/site
    a=load_inputs(HERE/site/(clock+".npz"));epochs=a["start"]
    native=json.loads((d/"domain.json").read_bytes())
    entries=native["bank_entries"];e=len(entries)
    functions=[]
    for spec in entries:
        if spec[0]==0:functions.append(np.full(72,spec[1],dtype=np.int8))
        else:
            _,j,l,r=spec;assert l[0]==r[0]==0 and l[1]!=r[1]
            functions.append(np.where(CATEGORIES[:,j],r[1],l[1]).astype("i1"))
    functions=np.stack(functions,axis=1);assert len(set(map(bytes,functions.T)))==e==2871
    assert np.array_equal(functions[:,0],np.full(72,5)) and native["raw_stumps"]==26*11**2
    predicted={};posted={}
    with gzip.open(d/"bank_weights.csv.gz","rt") as f:
        for r in csv.DictReader(f):
            if r["clock"]!=clock:continue
            assert r["arm"]=="bank";t=int(r["block"])
            buf=posted.setdefault(t,[]);assert int(r["expert_index"])==len(buf)
            buf.append(float(r["weight"]))
    assert sorted(posted)==list(range(24,48))
    with gzip.open(HERE/site/"feedback.csv.gz","rt") as f:
        tab=csv.DictReader(f);assert tab.fieldnames==["timestamp",*directions]
        labels=np.array([[(-1 if r[j]=="" else int(r[j])) for j in directions] for r in tab],dtype=np.int8)
    surfaces=[];weight_errors=[];mixture_errors=[];joint_errors=[];counts=[];block_details=[]
    with gzip.open(d/"commitments.jsonl.gz","rt") as f:events=[json.loads(l) for l in f if json.loads(l)["clock"]==clock]
    expected=[]
    for t in range(48):
        if t>=delay:expected.append(("release",t-delay,False))
        expected.append(("issue",t,None))
    expected.extend(("release",t,True) for t in range(48-delay,48))
    assert [(r["kind"],r["origin"],r.get("terminal")) for r in events]==expected
    issue={r["origin"]:r for r in events if r["kind"]=="issue"};release={r["origin"]:r for r in events if r["kind"]=="release"}
    for t,(beg,end) in enumerate(zip(epochs[:-1],epochs[1:])):
        se=slice(beg,end);x,b,q,m,y=a["x"][se],a["b"][se],a["q"][se],a["m"][se],labels[se]
        stamps=[s.decode("ascii") for s in a["timestamp"][se]]
        from datetime import datetime
        cell=np.array([3*datetime.fromisoformat(s).hour+max(0,datetime.fromisoformat(s).weekday()-4) for s in stamps])
        np.testing.assert_array_equal(x,CATEGORIES[cell])
        # Every later cost is built solely from the original m, x and released A for that issue.
        denom=m[:,None]*np.exp(OFFSETS);tilts=denom/(1-m[:,None]+denom);tilts[:,5]=m
        known=y[:,0]>=0;observed=y[:,0][known]
        loss=np.where(observed[:,None]==1,-np.log(tilts[known]),-np.log1p(-tilts[known]))
        table=np.zeros((72,11));np.add.at(table,cell[known],loss)
        surfaces.append(table);counts.append(int(known.sum()))
        h=issue[t];assert hash64(q)==h["original_q_sha256"] and hash64(m)==h["original_m_sha256"]
        assert digest(x.tobytes())==h["features_sha256"] and digest(y.tobytes())==release[t]["feedback_sha256"]
        assert hash64(b)==h["arm_m_sha256"]["bank"] and hash64(a["bank_joint"][se])==h["arm_sha256"]["bank"]
        if t<24:
            assert np.array_equal(m,b);continue
        window=list(range(t-delay-3,t-delay+1));assert len(window)==4
        historical=np.add.reduce([surfaces[k] for k in window])
        expert_loss=historical[RANGE[:,None],functions].sum(axis=0)
        logmass=-expert_loss;logmass[1:]-=math.log(e-1)
        weights=np.exp(logmass-logmass.max());weights/=weights.sum()
        original=np.array(posted[t]);assert len(original)==e and abs(original.sum()-1)<1e-12
        pcell=np.stack([np.bincount(row,weights=weights,minlength=11) for row in functions])
        predicted=np.einsum("ij,ij->i",tilts,pcell[cell])
        direct_error=float(np.max(abs(predicted-b)))
        w_error=float(np.max(abs(original-weights)))
        j=a["bank_joint"][se]
        lift=np.column_stack(((1-b)*q[:,0]/(q[:,0]+q[:,2]),b*q[:,1]/(q[:,1]+q[:,3]),(1-b)*q[:,2]/(q[:,0]+q[:,2]),b*q[:,3]/(q[:,1]+q[:,3])))
        j_error=float(np.max(abs(lift-j)))
        assert w_error<1e-10 and direct_error<1e-11 and j_error<3e-15,(site,clock,t,w_error,direct_error,j_error)
        weight_errors.append(w_error);mixture_errors.append(direct_error);joint_errors.append(j_error)
        block_details.append(dict(block=t,history_origins=window,history_known_A=sum(counts[k] for k in window),expert_count=e,
              observed_weights_sha256=hash64(original),known_original_a=int(known.sum()),posterior_max_abs_delta=w_error,bank_max_abs_delta=direct_error))
    work=json.loads((d/"work.json").read_bytes())["scenarios"]["permanent"]["clocks"][clock]["after_terminal"]["arms"]["bank"]
    exposure={}
    for phase,known,n in (("warm",sum(counts[:24]),17516),("scored",sum(counts[24:]),17540)):
        w=work[phase]
        assert w["bank_a_score_rows"]==known and w["bank_expert_rows_scored"]==e*known
        assert w["bank_expert_rows_issued"]==(e*n if phase=="scored" else 0)
        exposure[phase]=dict(intended=n,known_released_A=known,issuer_expert_row_combinations=w["bank_expert_rows_issued"],
                    scored_unique_expert_row_combinations=w["bank_expert_rows_scored"],raw_options_times_known_A_including_base=(3146+1)*known,
                    raw_options_times_issued_hours_including_base=(3146+1)*n if phase=="scored" else 0,
                    operational_issued_offset_probabilities=w["bank_row_offset_probabilities"],operational_release_offset_losses=w["bank_score_offset_rows"],
                    observed_weight_values=w["bank_weights_normalized"])
    return dict(site=site,clock=clock,field_ids=directions,unique_experts=e,raw_stumps=3146,raw_explicit_base_included=3147,
           prior_mass_base=.5,prior_mass_other=.5/(e-1),posterior_values_checked=len(block_details)*e,
           every_scored_bank_row_checked=17540,every_warm_bank_row_checked=17516,maximum_weight_error=max(weight_errors),
           maximum_mixture_error=max(mixture_errors),maximum_conditional_lift_error=max(joint_errors),
           original_controls_sha256_verified=48*9*2,exposure=exposure,issued_blocks=block_details)


if __name__=="__main__":
    start=perf_counter();cpu=process_time()
    result={s:{c:check(s,c) for c in ("delayed","prompt")} for s in F}
    print(json.dumps(dict(clocks=result),indent=2))
    print(json.dumps(dict(wall_seconds=perf_counter()-start,cpu_seconds=process_time()-cpu,maxrss_native_units=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,platform=sys.platform)),file=sys.stderr)
