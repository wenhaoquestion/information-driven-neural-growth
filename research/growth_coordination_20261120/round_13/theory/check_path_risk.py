"""Decompose every released protected-minus-single block; never replay a fitted learner."""

from collections import defaultdict
import csv
import hashlib
import json
from pathlib import Path
import random

import numpy as np

import check_capacity as cap


PROTO = Path(__file__).resolve().parents[1]/"prototype"
OUT = PROTO/"results"
FROZEN = "e0a04311ccb097cf0e9b975284099f67bf04b4ed931cec9c4c8f5cc36e4a01b6"
CONTROLLED = "eef80dbf24e254650fc65967ffc879c325beadafbe96ec011b12c480cbe81265"
LAWS = {"add_cd":"add","replace_cd":"replace","reverse_ab":"reverse","remove_ab":"delete","stationary":"keep"}
FIELDS = ("structure","protected_penalty","single_penalty","inputs","labels","observed")


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def shifts(mask, ids, entries):
    """Build the full served logit shift from its native ordered active-entry IDs."""
    result = np.zeros(mask.shape)
    for t,block in enumerate(ids):
        for ident in block:
            if ident:
                i,j,d = entries[ident]
                xor = ((mask[t] >> i) ^ (mask[t] >> j)) & 1
                result[t] += d*(1-2*xor.astype(int))
    return result


def close(actual,expected,tol):
    assert np.allclose(actual,expected,rtol=0.,atol=tol), float(np.max(abs(np.asarray(actual)-expected)))


def verify_seed(meta,seedrow,archive,grids,floors,rows,occupancy):
    seed,law = seedrow["seed"], seedrow["law"]
    key = f"seed_{seed}_"
    q,mask,y,theta = [archive[key+f] for f in ("bases","feature_masks","labels","true_probabilities")]
    assert archive[key+"valid"].all()
    entries = meta["entries"]
    fwd = list(range(cap.WIDTH))
    random.Random(seed+1_000_000).shuffle(fwd)
    assert seedrow["coordinates"] == dict(zip(("anchor","A","B","C","D"),fwd[:5]))
    bits = ((mask[:,:,None] >> np.arange(cap.WIDTH)) & 1).astype("u1")
    raw = np.empty(q.shape,dtype=[("base",">f8"),("bits","u1",(cap.WIDTH,)),("label","u1")])
    raw["base"],raw["bits"],raw["label"] = q,bits,y
    assert hashlib.sha256(raw.tobytes()).hexdigest()==seedrow["input_sha256"]
    derived_offset = np.log(q)-np.log1p(-q)-.65*(2*bits[:,:,fwd[0]].astype(int)-1)
    close(np.abs(derived_offset),.4,3e-15)
    relabel = np.array([0]+[cap.ENTRIES.index((tuple(sorted((fwd.index(i),fwd.index(j)))),d))
                          for i,j,d in entries[1:]])
    assert sorted(relabel)==list(range(len(entries)))
    old = relabel[seedrow["old_entry"]]
    assert old==cap.ENTRIES.index((cap.U,1.))
    cut,change,n = meta["warm_blocks"],meta["first_change_global"],meta["block_rows"]
    truth_ids=archive[key+"true_entry_ids"]
    ids = relabel[truth_ids]
    assert np.all(ids[:change]==(old,0))
    g,h = cap.LAWS[LAWS[law]]
    expected_true = [cap.ENTRIES.index((edge,d)) for edge,d in ((cap.U,g),(cap.V,h)) if d]
    assert set(relabel[seedrow["post_true_entries"]])-{0} == set(expected_true)
    assert all(set(block)-{0}==set(expected_true) for block in ids[change:])
    logit = np.log(q)-np.log1p(-q)
    close(theta,cap.sigmoid(logit+shifts(mask,truth_ids,entries)),6e-16)

    p, expected, active, anchors, residents, residuals = [archive[key+f] for f in
        ("probabilities","expected_losses","active_ids","anchor_ids","occupant_ids","residual_ids")]
    pi,si = [meta["policies"].index(m) for m in ("protected","single")]
    for ci,delay in enumerate(meta["delays"]):
        c = seedrow["clocks"][str(delay)]
        a = c["anchor_id"]
        native={m:active[ci,k] for m,k in (("protected",pi),("single",si))}
        for mode,k in (("protected",pi),("single",si)):
            assert np.all(anchors[ci,k,cut:]==a)
            assert c["policies"][mode]["anchor_id"] == a == int(occupancy[law,delay,seed,mode]["common_A"])
            assert int(occupancy[law,delay,seed,mode]["true_warm_id"])==seedrow["old_entry"]
            assert hashlib.sha256(p[ci,k].astype(">f8").tobytes()).hexdigest()==c["policies"][mode]["forecast_sha256"]
            close(p[ci,k],cap.sigmoid(logit+shifts(mask,native[mode],entries)),6e-16)
            close(expected[ci,k],-theta*np.log(p[ci,k])-(1-theta)*np.log1p(-p[ci,k]),1e-14)
        single = residents[ci,si,cut:]
        res = residuals[ci,pi,cut:]
        assert np.array_equal(res,residents[ci,pi,cut:])
        assert np.array_equal(native["single"][cut:,0],single) and np.all(native["single"][cut:,1]==0)
        for block,b in zip(native["protected"][cut:],res):
            assert [int(v) for v in block if v] == [v for v in (a,b) if v]
        assert np.all(cap.ALLOWED[relabel[a],relabel[res]]) and np.all(single>=0) and np.all(res>=0)
        ph,sh = p[ci,pi,cut:], p[ci,si,cut:]
        delta_eta = np.log(ph)-np.log1p(-ph)-np.log(sh)+np.log1p(-sh)
        input_ce = (expected[ci,pi,cut:]-expected[ci,si,cut:]).sum(axis=1)
        label_resid = ((theta[cut:]-y[cut:])*delta_eta).sum(axis=1)
        observed = np.where(y[cut:],np.log(sh)-np.log(ph),np.log1p(-sh)-np.log1p(-ph)).sum(axis=1)
        values=[]
        for t,(b,s) in enumerate(zip(relabel[res],relabel[single])):
            regime = LAWS[law] if t+cut >= change else "keep"
            R,K=grids[regime],floors[regime]
            A=relabel[a]
            structure = n*(K[A]-K[0])
            protected = n*(R[A,b]-K[A])
            one = n*(R[0,s]-K[0])
            unconditional = n*(R[A,b]-R[0,s])
            sample_inputs = input_ce[t]-unconditional
            assert min(protected,one) >= -1e-12
            close(structure+protected-one+sample_inputs+label_resid[t],observed[t],1e-12)
            values.append([structure,protected,one,sample_inputs,label_resid[t],observed[t]])
        values=np.array(values)
        periods={"pre":slice(0,change-cut),"post":slice(change-cut,None),"all":slice(None)}
        for name,span in periods.items():
            target=c["contrasts"]["protected_minus_single"]
            close(input_ce[span].sum(),target["risk"][name],2e-10)
            close(observed[span].sum(),target["loss"][name],2e-10)
        csvrow=rows[law,delay,seed]
        close(observed.sum(),float(csvrow["observed_protected_minus_comparator"]),2e-10)
        close(input_ce.sum(),float(csvrow["expected_protected_minus_comparator"]),2e-10)
        yield delay,a==seedrow["old_entry"],{name:values[span].sum(axis=0) for name,span in periods.items()}


def audit():
    assert digest(PROTO/"freeze.json")==FROZEN and digest(OUT/"controlled.json")==CONTROLLED
    meta=json.loads((OUT/"controlled.json").read_text())
    assert meta["freeze_sha256"]==FROZEN and meta["seeds"]==list(range(91300,91324))
    assert meta["entries"]==[None]+[[i,j,d] for (i,j),d in cap.ENTRIES[1:]]
    with (OUT/"seed_contrasts.csv").open() as f:
        rows={(r["law"],int(r["delay"]),int(r["seed"])):r for r in csv.DictReader(f) if r["comparator"]=="single"}
    with (OUT/"seed_occupancy.csv").open() as f:
        occupancy={(r["law"],int(r["delay"]),int(r["seed"]),r["policy"]):r for r in csv.DictReader(f)}
    grids,_=cap.reduced_risks()
    floors={regime:np.where(cap.ALLOWED,R,np.inf).min(axis=1) for regime,R in grids.items()}
    print("law delay anchors window "+" ".join(FIELDS))
    for law in meta["laws"]:
        ledger=OUT/(law+".npz")
        assert digest(ledger)==meta["ledgers"][ledger.name]
        by=defaultdict(list)
        with np.load(ledger,allow_pickle=False) as archive:
            seeds=meta["conditions"][law]["seeds"]
            assert [r["seed"] for r in seeds]==meta["seeds"] and all(r["law"]==law for r in seeds)
            for seedrow in seeds:
                for delay,correct,periods in verify_seed(meta,seedrow,archive,grids,floors,rows,occupancy):
                    by[delay].append((correct,periods))
        for delay,records in by.items():
            for name in ("pre","post","all"):
                means=np.mean([r[1][name] for r in records],axis=0)
                print(law, delay, sum(r[0] for r in records), name, *(f"{x:.8f}" for x in means))


if __name__=="__main__":
    audit()
