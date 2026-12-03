"""Audit sealed native edit reviews against fresh-cube and original-panel true risks."""

import argparse
from collections import Counter
import csv
import hashlib
import json
import math
import mmap
from pathlib import Path
import random
import sys

import numpy as np

ROUND = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROUND.parent/"round_13/theory"))
import check_capacity as cap
from check_path_risk import shifts


PROTO = ROUND/"prototype"
OUT = PROTO/"results"
TOL = 1e-9
CONTROLLED_SHA256 = "24b30f5f428f14dafa6b750af5880ed2f5fd79227529ee92df63ee53c6c8d947"
FREEZE_SHA256 = "9678cfa64c5c2dc043f1ff95cb8f070a2f23ccd0fdbf6f7fe7e21d2cb04e6388"
REGIMES = {
    "add_retire_old":("keep","add","replace"), "add_retire_new":("keep","add","keep"),
    "persistent_add":("keep","add","add"), "replace":("keep","replace","replace"),
    "stationary":("keep","keep","keep"),
}


def file_hash(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def phase(t):
    return "stable" if t<56 else "middle" if t<120 else "final"


def risk_sign(v):
    return "+" if v>TOL else "-" if v < -TOL else "0"


def ids(row):
    return tuple(sorted(int(i) for i in row if i>0))


def proxy_swap(inc,nom,V,entries):
    if V not in inc or V not in nom or len(inc)!=2 or len(nom)!=2:
        return "other"
    old=next(i for i in inc if i!=V)
    new=next(i for i in nom if i!=V)
    if abs(entries[old][2])!=abs(entries[new][2]):
        return "other"
    relation="same" if entries[old][:2]==entries[new][:2] else "distinct"
    return f"{relation}_{abs(entries[old][2]):g}"


def risk(state,grid,remap):
    a,b=(*state,0,0)[:2]
    a,b=remap[a],remap[b]
    assert cap.ALLOWED[a,b]
    return grid[a,b]


def json_object(raw, pos):
    # The release is much larger than an individual seed record. Decode one record at a time.
    size=1<<20
    while pos+size<len(raw):
        try:
            value,n=json.JSONDecoder().raw_decode(raw[pos:pos+size].decode("ascii"))
            return value,pos+n
        except json.JSONDecodeError:
            size*=2
    value,n=json.JSONDecoder().raw_decode(raw[pos:].decode("ascii"))
    return value,pos+n


def score_seed(meta,record,archive,grids,entropy):
    seed,law=record["seed"],record["law"]
    k=f"seed_{seed}_"
    q,mask,y,valid,theta,truth=[archive[k+f] for f in ("bases","feature_masks","labels","valid","true_probabilities","true_entry_ids")]
    assert valid.all() and q.shape==(216,64)
    order=list(range(12))
    random.Random(seed+1_000_000).shuffle(order)
    assert record["coordinates"]==dict(zip(("anchor","A","B","C","D"),order[:5]))
    entries=meta["entries"]
    remap=[0]+[cap.ENTRIES.index((tuple(sorted((order.index(i),order.index(j)))),d)) for i,j,d in entries[1:]]
    U,V=record["U"],record["V"]
    assert cap.ENTRIES[remap[U]]==(cap.U,1.) and cap.ENTRIES[remap[V]]==(cap.V,-1.)
    truth_by_phase=dict(zip(("stable","middle","final"),REGIMES[law]))
    base=np.log(q)-np.log1p(-q)
    np.testing.assert_allclose(theta,cap.sigmoid(base+shifts(mask,truth,entries)),atol=5e-16,rtol=0.)
    actual,active,nominees,shadows=[archive[k+f] for f in ("probabilities","active_ids","nominee_ids","shadow_probabilities")]
    result=[]
    paths=[]
    for ci,L in enumerate(meta["delays"]):
        pi=meta["policies"].index("mutable_two")
        si=meta["search_policies"].index("mutable_two")
        clock=record["clocks"][str(L)]
        path=clock["search"]["mutable_two"]
        reviews=path["reviews"]
        flagged=np.flatnonzero(nominees[ci,si,:,0]>=0)
        assert flagged.tolist()==[r["block_id"] for r in reviews]==[d["block_id"] for d in path["decisions"]]
        assert hashlib.sha256(actual[ci,pi].astype(">f8").tobytes()).hexdigest()==clock["policies"]["mutable_two"]["forecast_sha256"]
        for t,e,c in zip(flagged,reviews,path["decisions"]):
            t=int(t); due=t+L
            inc,nom = ids(active[ci,pi,t]),ids(nominees[ci,si,t])
            assert inc==tuple(e["incumbent_state"])==tuple(c["incumbent_state"])
            assert nom==tuple(e["challenger_state"])==tuple(c["challenger_state"])
            assert inc!=nom and e["valid_count"]==64 and e["terminal"]==(due>=216)
            old,new=actual[ci,pi,t],shadows[ci,si,t]
            for prob,s in ((old,inc),(new,nom)):
                np.testing.assert_allclose(prob,cap.sigmoid(base[t]+shifts(mask[t:t+1],[s],entries)[0]),rtol=0.,atol=5e-16)
            # Positive means the sealed challenger forecasts the target better.
            gain1=np.log(new)-np.log(old)
            gain0=np.log1p(-new)-np.log1p(-old)
            observed=float(np.sum(np.where(y[t],gain1,gain0)))
            panel=float(np.sum(theta[t]*gain1+(1-theta[t])*gain0))
            assert abs(observed-e["gain"])<2e-10 and e["qualified"]==(observed>=math.log(10))
            live=bool(e["installed"])
            assert live==(e["qualified"] and due<216)
            if live:
                assert e["effective_issue_id"]==due and ids(active[ci,pi,due])==nom
            ph=phase(t); regime=truth_by_phase[ph]
            grid=grids[regime]
            population=64*(risk(inc,grid,remap)-risk(nom,grid,remap))
            next_regime=truth_by_phase[phase(due)] if live else None
            later=64*(risk(inc,grids[next_regime],remap)-risk(nom,grids[next_regime],remap)) if live else None
            def ab(s):
                return sum(entries[i][2] for i in s if entries[i][:2]==entries[U][:2])
            before,after=ab(inc),ab(nom)
            added=set(nom)-set(inc)
            result.append(dict(law=law,seed=seed,delay=L,issue=t,phase=ph,regime=regime,
                service_issue=due if live else None,service_phase=phase(due) if live else None,
                service_regime=next_regime,incumbent=inc,challenger=nom,pop=population,panel=panel,gain=observed,
                qualified=bool(e["qualified"]),installed=live,terminal=bool(e["terminal"]),service_gain=later,
                population_sign=risk_sign(population),panel_sign=risk_sign(panel),observed_sign=risk_sign(observed),
                service_sign=risk_sign(later) if live else None,
                retained_V_swap=proxy_swap(inc,nom,V,entries),
                remove_old=bool(before and not after),weaken_old=bool(before*after>0 and abs(after)<abs(before)),
                reach_V=nom==(V,),remove_old_for_nuisance=bool(before and not after and
                         any(entries[i][:2]!=entries[V][:2] for i in added)),
                remove_old_for_CD_edit=bool(before and not after and any(entries[i][:2]==entries[V][:2] for i in added)),
                remove_old_by_deletion=bool(before and not after and not added)))

        if law=="add_retire_old":
            vals=[]
            for mode in ("mutable_two","protected_two"):
                pidx=meta["policies"].index(mode)
                row_risks=[]; excess=0.
                for t in range(24,216):
                    regime=truth_by_phase[phase(t)]
                    R=risk(ids(active[ci,pidx,t]),grids[regime],remap)
                    row_risks.append(R)
                    excess+=64*(R-entropy[regime])
                pp=actual[ci,pidx,24:]
                observed=-np.where(y[24:],np.log(pp),np.log1p(-pp)).sum()
                conditional=-np.sum(theta[24:]*np.log(pp)+(1-theta[24:])*np.log1p(-pp))
                vals.append([excess,conditional,observed])
            pathdiff=np.array(vals[0])-vals[1]
            ref=clock["contrasts"]["mutable_two_minus_protected_two"]
            assert abs(pathdiff[1]-ref["risk"]["all"])<2e-10 and abs(pathdiff[2]-ref["loss"]["all"])<2e-10
            paths.append((L,*pathdiff))
    return result,paths


def summarize(rows):
    def signs(selected,key):
        count=Counter(risk_sign(r[key]) for r in selected)
        return [count[s] for s in ("+","0","-")]
    installed=[r for r in rows if r["installed"]]
    terminal=[r for r in rows if r["qualified"] and r["terminal"]]
    return dict(n=len(rows),all=signs(rows,"pop"),installed=signs(installed,"pop"),
                terminal=signs(terminal,"pop"),service=signs(installed,"service_gain"),
                panel=signs(rows,"panel"),installed_panel=signs(installed,"panel"),
                all_means=[float(np.mean([r[x] for r in rows])) for x in ("pop","panel","gain")] if rows else [],
                installed_means=[float(np.mean([r[x] for r in installed])) for x in ("pop","panel","gain")] if installed else [])


def audit():
    cubes,entropy=cap.reduced_risks()
    events,paths=[],[]
    assert file_hash(OUT/"controlled.json")==CONTROLLED_SHA256
    with (OUT/"controlled.json").open("rb") as f, mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as raw:
        h=raw.find(b',"conditions":')
        assert h>0
        meta=json.loads(raw[:h]+b"}")
        start=raw.rfind(b',"ledgers":')
        assert start>h
        ledgers,_=json_object(raw,start+len(b',"ledgers":'))
        assert meta["freeze_sha256"]==file_hash(PROTO/"freeze.json")==FREEZE_SHA256
        assert meta["seeds"]==list(range(91400,91424)) and meta["laws"]==list(REGIMES)
        assert meta["entries"]==[None]+[[i,j,d] for (i,j),d in cap.ENTRIES[1:]]
        pos=h
        for law in meta["laws"]:
            file=OUT/(law+".npz")
            assert file_hash(file)==ledgers[file.name]
            with np.load(file,allow_pickle=False) as archive:
                for seed in meta["seeds"]:
                    pos=raw.find(f'{{"seed":{seed},"law":"{law}"'.encode(),pos)
                    assert pos>=0
                    record,pos=json_object(raw,pos)
                    new,contrast=score_seed(meta,record,archive,cubes,entropy)
                    events.extend(new);paths.extend(contrast)
    if (OUT/"reviews.csv").is_file():
        with (OUT/"reviews.csv").open() as handle:
            index={(r["law"],int(r["delay"]),int(r["seed"]),int(r["issue"])):r for r in csv.DictReader(handle) if r["arm"]=="mutable_two"}
        assert len(events)==len(index)
        for r in events:
            ref=index[r["law"],r["delay"],r["seed"],r["issue"]]
            assert (ref["installed"]=="True")==r["installed"] and abs(float(ref["gain"])-r["gain"])<2e-10
    return events,paths


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reviews",action="store_true",help="print one CSV row per verified nomination")
    args=parser.parse_args()
    events,paths=audit()
    if args.reviews:
        w=csv.DictWriter(sys.stdout,fieldnames=events[0]);w.writeheader();w.writerows(events)
    else:
        for L in (2,1):
            for law in REGIMES:
                group=[r for r in events if r["delay"]==L and r["law"]==law]
                print(L,law,"all",json.dumps(summarize(group)))
                if law=="add_retire_old":
                    for ph in ("stable","middle","final"):
                        print(L,law,ph,json.dumps(summarize([r for r in group if r["phase"]==ph])))
                    retire=[r for r in group if r["service_phase"]=="final"]
                    print("retirement",L,json.dumps({k:[sum(r[k] for r in retire),len({r["seed"] for r in retire if r[k]})]
                                            for k in ("remove_old","weaken_old","reach_V","remove_old_for_nuisance",
                                                      "remove_old_for_CD_edit","remove_old_by_deletion")}))
                    print("remove_old_and_reach_V",sum(r["remove_old"] and r["reach_V"] for r in retire))
                    tied=[r for r in group if r["phase"]=="final" and r["population_sign"]=="0"]
                    for item in sorted({r["retained_V_swap"] for r in tied}):
                        swaps=[r for r in tied if r["retained_V_swap"]==item]
                        print("tied fresh swaps", L,item,"offered, live installed, terminal qualified",
                              len(swaps),sum(r["installed"] for r in swaps),
                              sum(r["qualified"] and r["terminal"] for r in swaps))
            switches=[r for r in events if r["delay"]==L and r["installed"] and r["regime"]!=r["service_regime"]]
            print("regime-crossing",L,dict(Counter((r["law"],risk_sign(r["pop"]),risk_sign(r["service_gain"])) for r in switches)))
            print("primary full-window mutable-minus-protected cube, panel, observed",L,
                  np.mean([a[1:] for a in paths if a[0]==L],axis=0).tolist())
